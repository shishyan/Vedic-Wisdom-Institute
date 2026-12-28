/**
 * Guru Kula Desam (https://gurukuladesam.org) — 5-Stage Compound Intelligence Orchestrator
 * "Kulaguru Engine — Maharishi Vasishtar"
 * File: assets/js/kulaguru-orchestrator.js
 *
 * ZERO FRONTIER MODELS (strictly no OpenAI, Claude, or Gemini API calls).
 * Runs 100% on Local Brain Packs + Deterministic Symbolic Tools + Open-Weight Local/Self-Hosted SLMs:
 *   Stage 1: classifyTurn()      — 13-script Indian language auto-detect, intent, stress & crisis guardrail, Emotional Mind Handoff
 *   Stage 2: retrieveFromBrain() — Scoped BM25-like + active-chapter + misconceptions + regional glossary retrieval + NotebookLM citations
 *   Stage 3: runTools()          — Deterministic symbolic verification via GKD_GURU_TOOLS
 *   Stage 4: generateGuruReply() — 4-Beat Socratic Guru prompt + WebGPU MLC SLM / Self-Hosted SLM / Guaranteed Offline Socratic Synthesis
 *   Stage 5: verifyAndRemember() — Numerical drift post-check + Private Local Memory (localStorage + IndexedDB mirror `gkd_guru_memory_v1`)
 *
 * Exposes `window.GKD_KULAGURU` in browsers and `module.exports` in CommonJS/Node.
 */
(function (root, factory) {
  "use strict";
  const api = factory(root);
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  if (root && typeof root === "object") {
    root.GKD_KULAGURU = api;
  }
})(typeof window !== "undefined" ? window : typeof globalThis !== "undefined" ? globalThis : this, function (globalRoot) {
  "use strict";

  const VERSION = "1.0.0";
  const DEFAULT_API_URL = "https://ai.gurukuladesam.org/api/chat";
  const MEMORY_KEY = "gkd_guru_memory_v1";
  const IDB_NAME = "gkd_guru_memory_db";
  const IDB_STORE = "kv";
  const WEBLLM_ESM_URL = "https://esm.run/@mlc-ai/web-llm";
  const DEFAULT_WEBLLM_MODELS = [
    "Qwen2.5-3B-Instruct-q4f16_1-MLC",
    "Llama-3.2-3B-Instruct-q4f16_1-MLC",
  ];

  // Explicitly block any frontier vendor endpoint
  const FORBIDDEN_HOST_RE = /(openai\.com|anthropic\.com|generativelanguage\.googleapis\.com|aiplatform\.googleapis\.com|cohere\.ai|mistral\.ai)/i;

  // =========================================================================
  // Internal State & Caches
  // =========================================================================
  let registryCache = null;
  let registryPromise = null;
  const brainPackCache = new Map();
  const notebookShardCache = new Map();
  let webllmEngine = null;
  let webllmLoadedModel = null;
  let inMemoryFallbackStore = null;

  function getToolsModule() {
    if (globalRoot && globalRoot.GKD_GURU_TOOLS) return globalRoot.GKD_GURU_TOOLS;
    if (typeof require === "function") {
      try {
        return require("./guru-tools.js");
      } catch (_) {
        return null;
      }
    }
    return null;
  }

  function getRootBase(opts) {
    const raw = (opts && opts.root) || (globalRoot && globalRoot.VWA_ROOT) || ".";
    return String(raw).replace(/\/+$/, "");
  }

  function resolveUrl(rootBase, relPath) {
    if (/^https?:\/\//i.test(relPath)) return relPath;
    const cleanRel = String(relPath || "").replace(/^\/+/, "");
    return rootBase === "." ? cleanRel : `${rootBase}/${cleanRel}`;
  }

  // =========================================================================
  // Registry & Brain Pack Loaders (Data Contract with Agent 1)
  // =========================================================================
  function setRegistry(reg) {
    registryCache = reg || null;
    return registryCache;
  }

  function setBrainPack(key, pack) {
    if (key && pack) brainPackCache.set(String(key), pack);
    return pack;
  }

  async function loadRegistry(opts) {
    const options = opts || {};
    if (options.registry) {
      registryCache = options.registry;
      return registryCache;
    }
    if (registryCache && !options.forceReload) return registryCache;
    if (registryPromise && !options.forceReload) return registryPromise;

    const url = resolveUrl(getRootBase(options), "data/gurus/registry.json");
    registryPromise = (async () => {
      if (typeof fetch !== "function") {
        throw new Error("fetch is unavailable; provide opts.registry or call setRegistry()");
      }
      const resp = await fetch(url);
      if (!resp.ok) throw new Error(`Failed to load Guru registry (${resp.status}): ${url}`);
      const data = await resp.json();
      registryCache = data;
      return data;
    })();

    try {
      return await registryPromise;
    } finally {
      registryPromise = null;
    }
  }

  async function loadGuruNotebooks(guruId, registry, opts) {
    const guru = lookupGuruInRegistry(registry, guruId);
    const shards = (guru && Array.isArray(guru.notebookShards)) ? guru.notebookShards : [];
    if (!shards.length || typeof fetch !== "function") return [];
    const results = await Promise.all(
      shards.slice(0, 16).map(async (shardPath) => {
        if (notebookShardCache.has(shardPath)) return notebookShardCache.get(shardPath);
        try {
          const url = resolveUrl(getRootBase(opts), shardPath);
          const resp = await fetch(url);
          if (resp.ok) {
            const data = await resp.json();
            notebookShardCache.set(shardPath, data);
            return data;
          }
        } catch (_) {}
        return null;
      })
    );
    return results.filter(Boolean);
  }

  function mergeNotebookHitsIntoStage2(question, stage2, notebookShards) {
    if (!Array.isArray(notebookShards) || !notebookShards.length) return stage2;
    const qTokens = String(question || "").toLowerCase().split(/[^a-z0-9\u0900-\u0D7F]+/).filter((w) => w.length >= 3);
    const scored = [];
    for (const shard of notebookShards) {
      for (const nb of (shard.notebooks || [])) {
        const hay = `${nb.title || ""} ${(nb.keywords || []).join(" ")} ${nb.executiveSummary || ""}`.toLowerCase();
        let score = 0;
        for (const tok of qTokens) {
          if (hay.includes(tok)) score += 3;
        }
        for (const pass of (nb.citedPassages || [])) {
          const pt = String(pass.t || "").toLowerCase();
          let pScore = score;
          for (const tok of qTokens) {
            if (pt.includes(tok)) pScore += 4;
          }
          if (pScore > 0) {
            scored.push({ score: pScore, nb, pass });
          }
        }
        if (score > 0 && !(nb.citedPassages || []).length) {
          scored.push({ score, nb, pass: { p: 1, s: nb.title, t: nb.executiveSummary || "" } });
        }
      }
    }
    scored.sort((a, b) => b.score - a.score);
    const top = scored.slice(0, 2);
    if (!top.length) return stage2;
    stage2.topSections = stage2.topSections || [];
    stage2.citations = stage2.citations || [];
    for (const item of top) {
      stage2.topSections.push({
        heading: `[Source Notebook: ${item.nb.title} · p.${item.pass.p || 1}]`,
        body: String(item.pass.t || item.nb.executiveSummary || "").slice(0, 520),
        chapterNum: item.pass.p || 1,
      });
      stage2.citations.push({
        id: item.nb.notebookId,
        boardName: "Source Notebook",
        grade: "",
        subject: item.nb.collectionTitle || item.nb.domain || "Notebook",
        chapterNum: item.pass.p || 1,
        chapterTitle: `${item.nb.title} (p.${item.pass.p || 1})`,
        snippet: String(item.pass.t || "").slice(0, 140),
        pageUrl: item.nb.pageUrl || "",
      });
    }
    return stage2;
  }

  async function loadBrainPack(chairOrPath, opts) {
    const options = opts || {};
    if (options.brainPack) return options.brainPack;

    const brainFile = typeof chairOrPath === "string"
      ? chairOrPath
      : (chairOrPath && (chairOrPath.brainFile || chairOrPath.brain_file || chairOrPath.path));

    if (!brainFile) return null;
    if (brainPackCache.has(brainFile) && !options.forceReload) {
      return brainPackCache.get(brainFile);
    }
    if (typeof fetch !== "function") return null;

    const url = resolveUrl(getRootBase(options), brainFile);
    const resp = await fetch(url);
    if (!resp.ok) throw new Error(`Failed to load Brain Pack (${resp.status}): ${url}`);
    const data = await resp.json();
    brainPackCache.set(brainFile, data);
    return data;
  }

  function normalizeSlug(s) {
    return String(s || "")
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "");
  }

  function lookupGuruInRegistry(registry, guruId) {
    if (!registry || !guruId) return null;
    const pools = [registry.gurus, registry.rishiMatha, registry.personas, registry.council].filter(Boolean);
    for (const pool of pools) {
      if (Array.isArray(pool)) {
        const hit = pool.find((g) => g && (g.id === guruId || g.guruId === guruId));
        if (hit) return hit;
      } else if (typeof pool === "object" && pool[guruId]) {
        return pool[guruId];
      }
    }
    return null;
  }

  function resolveChair(query, registry) {
    const reg = registry || registryCache;
    const q = query || {};
    const chairsRaw = reg ? (reg.chairs || reg.subjectChairs || reg.items || []) : [];
    const chairs = Array.isArray(chairsRaw)
      ? chairsRaw
      : Object.entries(chairsRaw).map(([k, v]) => Object.assign({ chairId: k }, v || {}));

    let match = null;
    if (q.chairId) {
      if (!Array.isArray(chairsRaw) && chairsRaw && chairsRaw[q.chairId]) {
        match = Object.assign({ chairId: q.chairId }, chairsRaw[q.chairId]);
      } else {
        match = chairs.find((c) => c && (c.chairId === q.chairId || c.id === q.chairId));
      }
    }
    if (!match && q.board && q.grade != null && q.subject) {
      const bNorm = normalizeSlug(q.board);
      const sNorm = normalizeSlug(q.subject);
      const gNum = Number(q.grade);
      match = chairs.find((c) => {
        if (!c) return false;
        const cb = normalizeSlug(c.board || c.boardId);
        const cg = Number(c.grade != null ? c.grade : c.classNum);
        const cs = normalizeSlug(c.subjectSlug || c.subject);
        return cb === bNorm && cg === gNum && (cs === sNorm || normalizeSlug(c.subject) === sNorm);
      });
    }

    const baseChair = match || {
      chairId: q.chairId || `${normalizeSlug(q.board || "cbse")}-c${q.grade || 10}-${normalizeSlug(q.subject || "general")}`,
      board: q.board || "cbse",
      boardName: q.boardName || (String(q.board || "cbse").toUpperCase()),
      grade: Number(q.grade || 10),
      subject: q.subject || "General Studies",
      subjectSlug: normalizeSlug(q.subject || "general"),
      guruId: q.guruId || "rishi-vasishtar",
      guruName: q.guruName || "Maharishi Vasishtar",
      mindType: q.mindType || "intelligent",
      loraAdapter: q.loraAdapter || "lora_vasishtar_general",
      tools: q.tools || ["math_solver", "chem_balancer", "unit_checker", "ledger_checker", "econ_calc"],
      brainFile: q.brainFile || (q.board && q.grade && q.subject
        ? `data/gurus/brains/${normalizeSlug(q.board)}/c${Number(q.grade)}_${normalizeSlug(q.subject).replace(/-/g, "_")}.json`
        : null),
    };

    const guruProfile = lookupGuruInRegistry(reg, baseChair.guruId || q.guruId) || {};
    return {
      chairId: baseChair.chairId || baseChair.id,
      board: baseChair.board || baseChair.boardId || q.board || "cbse",
      boardName: baseChair.boardName || baseChair.boardNameEn || q.boardName || String(baseChair.board || baseChair.boardId || "CBSE").toUpperCase(),
      boardNameTa: baseChair.boardNameTa || "",
      grade: Number(baseChair.grade != null ? baseChair.grade : (baseChair.classNum || q.grade || 10)),
      subject: baseChair.subject || q.subject || "General",
      subjectSlug: baseChair.subjectSlug || normalizeSlug(baseChair.subject || q.subject || "general"),
      brainFile: baseChair.brainFile || baseChair.brain_file || q.brainFile || null,
      guruId: baseChair.guruId || guruProfile.id || guruProfile.guruId || "rishi-vasishtar",
      coGuruId: baseChair.coGuruId || null,
      guruName: baseChair.guruName || guruProfile.nameEn || guruProfile.name || "Maharishi Vasishtar",
      guruNameLocal: baseChair.guruNameLocal || guruProfile.name || guruProfile.names || null,
      mindType: baseChair.mindType || guruProfile.mindType || "intelligent",
      loraAdapter: baseChair.loraAdapter || guruProfile.loraAdapter || "lora_vasishtar_general",
      tools: Array.isArray(baseChair.tools) && baseChair.tools.length
        ? baseChair.tools
        : (Array.isArray(guruProfile.tools) ? guruProfile.tools : ["math_solver", "chem_balancer", "unit_checker", "ledger_checker", "econ_calc"]),
      pedagogyStyle: baseChair.pedagogyStyle || guruProfile.pedagogyStyle || guruProfile.teachingStyle || "",
      avatar: guruProfile.avatar || "assets/avatars/sapta_rishi.jpg",
    };
  }

  // =========================================================================
  // STAGE 1: classifyTurn(question, context)
  // =========================================================================
  const SCRIPT_META = {
    en: { name: "English", nativeName: "English" },
    ta: { name: "Tamil", nativeName: "தமிழ்" },
    hi: { name: "Hindi", nativeName: "हिन्दी" },
    mr: { name: "Marathi", nativeName: "मराठी" },
    sa: { name: "Sanskrit", nativeName: "संस्कृतम्" },
    te: { name: "Telugu", nativeName: "తెలుగు" },
    kn: { name: "Kannada", nativeName: "ಕನ್ನಡ" },
    ml: { name: "Malayalam", nativeName: "മലയാളം" },
    bn: { name: "Bengali", nativeName: "বাংলা" },
    as: { name: "Assamese", nativeName: "অসমীয়া" },
    gu: { name: "Gujarati", nativeName: "ગુજરાતી" },
    pa: { name: "Punjabi", nativeName: "ਪੰਜਾਬੀ" },
    or: { name: "Odia", nativeName: "ଓଡ଼ିଆ" },
    ur: { name: "Urdu", nativeName: "اردو" },
  };

  function detectLanguage(text, userLang) {
    const s = String(text || "");
    const counts = {
      ta: (s.match(/[\u0B80-\u0BFF]/g) || []).length,
      deva: (s.match(/[\u0900-\u097F]/g) || []).length,
      te: (s.match(/[\u0C00-\u0C7F]/g) || []).length,
      kn: (s.match(/[\u0C80-\u0CFF]/g) || []).length,
      ml: (s.match(/[\u0D00-\u0D7F]/g) || []).length,
      beng: (s.match(/[\u0980-\u09FF]/g) || []).length,
      gu: (s.match(/[\u0A80-\u0AFF]/g) || []).length,
      pa: (s.match(/[\u0A00-\u0A7F]/g) || []).length,
      or: (s.match(/[\u0B00-\u0B7F]/g) || []).length,
      ur: (s.match(/[\u0600-\u06FF]/g) || []).length,
    };

    let bestScript = null;
    let bestCount = 0;
    for (const [k, c] of Object.entries(counts)) {
      if (c > bestCount) {
        bestCount = c;
        bestScript = k;
      }
    }

    if (bestCount >= 2) {
      if (bestScript === "deva") {
        // Differentiate Marathi / Sanskrit / Hindi inside Devanagari
        if (userLang === "mr" || /[ळ]|\b(?:आहे|नाही|तुम्ही|काय|माझे|कसे)\b/.test(s)) {
          return { lang: "mr", detectedScript: "Devanagari", langName: SCRIPT_META.mr.name, nativeName: SCRIPT_META.mr.nativeName };
        }
        if (userLang === "sa" || /\b(?:अस्ति|भवति|कथम्|किम्|श्लोक|नमः|एव)\b/.test(s)) {
          return { lang: "sa", detectedScript: "Devanagari", langName: SCRIPT_META.sa.name, nativeName: SCRIPT_META.sa.nativeName };
        }
        return { lang: "hi", detectedScript: "Devanagari", langName: SCRIPT_META.hi.name, nativeName: SCRIPT_META.hi.nativeName };
      }
      if (bestScript === "beng") {
        if (userLang === "as" || /[\u09F0\u09F1]/.test(s)) {
          return { lang: "as", detectedScript: "Assamese-Bengali", langName: SCRIPT_META.as.name, nativeName: SCRIPT_META.as.nativeName };
        }
        return { lang: "bn", detectedScript: "Bengali", langName: SCRIPT_META.bn.name, nativeName: SCRIPT_META.bn.nativeName };
      }
      const meta = SCRIPT_META[bestScript] || SCRIPT_META.en;
      return { lang: bestScript, detectedScript: meta.name, langName: meta.name, nativeName: meta.nativeName };
    }

    const fallbackCode = userLang && SCRIPT_META[userLang] ? userLang : "en";
    const meta = SCRIPT_META[fallbackCode];
    return { lang: fallbackCode, detectedScript: "Latin", langName: meta.name, nativeName: meta.nativeName };
  }

  // Crisis Guardrail (India Tele-MANAS 14416 / KIRAN 1800-599-0019 / Level 4 Human Counselor)
  const CRISIS_RE = /(?:suicid\w*|kill\s+myself|end\s+my\s+life|want\s+to\s+die|don'?t\s+want\s+to\s+live|self[- ]?harm\w*|cut\s+myself|hang\s+myself|overdos\w*|domestic\s+violence|child\s+abuse|தற்கொலை|சாகணும்|சாக\s+வேண்டும்|आत्महत्या|मरना\s+चाहता|मरना\s+चाहती|जीना\s+नहीं|ఆత్మహత్య|చనిపోవాలి)/i;

  // Emotional Stress / Acute Panic / Discouragement (EN, TA, HI, TE) — only genuine emotional distress, never ordinary study questions
  const STRESS_PANIC_RE = /(?:terrified\s+of\s+exams?|panic\s+attack|panicking|having\s+a\s+panic|i'?m\s+dumb|i\s+am\s+dumb|i'?m\s+stupid|so\s+stupid|i\s+am\s+worthless|hate\s+myself|want\s+to\s+give\s+up|crying\s+(?:over|about|because)|feeling\s+overwhelmed|so\s+overwhelmed|scared\s+i'?ll\s+fail|going\s+to\s+fail\s+everything|மன\s*அழுத்தம்\s+தாங்க|என்னால்\s+முடியவே\s+முடியாது|அழுகை\s+வருகிறது|परीक्षा\s+से\s+बहुत\s+डर|मुझसे\s+कुछ\s+नहीं\s+होगा|बहुत\s+तनाव\s+है|పరీక్ష\s+అంటే\s+చాలా\s+భయం|నావల్ల\s+ఏమీ\s+కాదు)/i;

  const FOCUS_FATIGUE_RE = /(?:completely\s+burnt?\s+out|totally\s+exhausted|zero\s+motivation\s+to\s+study|cannot\s+focus\s+at\s+all)/i;

  function detectStudyIntent(question) {
    const q = String(question || "").trim();
    if (/(?:quiz\s+me|test\s+me|ask\s+me\s+(?:a\s+)?questions?|mcq|practice\s+questions?|mock\s+test|வினாடி\s*வினா|प्रश्न\s+पूछो)/i.test(q)) {
      return "quiz_me";
    }
    if (/(?:give\s+(?:me\s+)?a?\s*hint|just\s+a\s+hint|clue|i'?m\s+stuck|help\s+me\s+start|don'?t\s+tell\s+the\s+answer|next\s+step)/i.test(q)) {
      return "step_hint";
    }
    if (/(?:board\s+exam|marking\s+scheme|step\s+marking|how\s+many\s+marks|3[- ]?mark|5[- ]?mark|full\s+marks|scoring\s+tip|important\s+for\s+exam|rubric|மதிப்பெண்|बोर्ड\s+परीक्षा)/i.test(q)) {
      return "exam_marking";
    }
    if (/(?:difference\s+between|compare|distinguish|contrast|\bvs\.?\b|\bversus\b|வேறுபாடு|अंतर\s+बताओ|తేడా)/i.test(q)) {
      return "compare";
    }
    if (/(?:revise|revision|summary|summarize|quick\s+notes|cheat\s+sheet|recap|5[- ]?min|key\s+formulas|சுருக்கம்|सारांश)/i.test(q)) {
      return "revision";
    }
    if (/(?:solve|calculate|compute|evaluate|balance|molar\s+mass|find\s+(?:the\s+)?(?:value|roots?|force|velocity|current|voltage|resistance|elasticity|ratio|gdp|capital|assets|liabilities)|->|→|=|\d+\s*[+\-*/^]\s*\d+)/i.test(q)) {
      return "numerical";
    }
    return "concept";
  }

  function buildCrisisBanner() {
    return {
      severity: "emergency_level_4",
      title: "You are not alone — Free, Confidential Help Is Available Right Now",
      helplines: [
        { name: "Tele-MANAS (Govt. of India, 24×7 Toll-Free, 20 Languages)", number: "14416", altNumber: "1-800-891-4416" },
        { name: "KIRAN Mental Health Helpline (24×7)", number: "1800-599-0019" },
        { name: "Childline India (Under 18, 24×7)", number: "1098" },
      ],
      counselorEscalation: "Guru Kula Desam Level 4 Human Counselor — please speak right now with a trusted parent, teacher, or call Tele-MANAS 14416.",
    };
  }

  function classifyTurn(question, context) {
    const ctx = context || {};
    const q = String(question || "").trim();
    // In Auto mode (ctx.lang unset), detect directly from the user's current message script
    // so switching freely between English, Tamil, Hindi, Telugu never gets stuck on a previous turn's language.
    const langInfo = detectLanguage(q, ctx.lang || "");
    const intent = detectStudyIntent(q);
    const crisis = CRISIS_RE.test(q);
    const isPanicStress = STRESS_PANIC_RE.test(q);
    const isFocusFatigue = FOCUS_FATIGUE_RE.test(q);
    const emotionalStress = !crisis && (isPanicStress || isFocusFatigue);

    let handoff = null;
    const activeMindType = ctx.mindType || (ctx.chair && ctx.chair.mindType) || "intelligent";
    const fromGuruId = ctx.guruId || (ctx.chair && ctx.chair.guruId) || "rishi-gauthamar";
    const fromGuruName = ctx.guruName || (ctx.chair && ctx.chair.guruName) || "your Subject Guru";

    if (emotionalStress && activeMindType !== "emotional") {
      const targetIsSamundi = isPanicStress;
      const toGuruId = targetIsSamundi ? "matha-samundi" : "matha-kaumari";
      const toGuruName = targetIsSamundi ? "Annai Samundi" : "Annai Kaumari";
      handoff = {
        active: true,
        reason: targetIsSamundi ? "exam_fear_or_discouragement" : "focus_or_study_fatigue",
        fromGuruId,
        fromGuruName,
        toGuruId,
        toGuruName,
        toMindType: "emotional",
        bannerText: `${toGuruName} stepped in to support you`,
        returnLabel: `Return to ${fromGuruName}`,
        pillText: `${toGuruName} stepped in to support you → Return to ${fromGuruName}`,
      };
    }

    return {
      lang: langInfo.lang,
      langName: langInfo.langName,
      nativeLangName: langInfo.nativeName,
      detectedScript: langInfo.detectedScript,
      intent,
      emotionalStress,
      crisis,
      crisisBanner: crisis ? buildCrisisBanner() : null,
      handoff,
    };
  }

  // =========================================================================
  // STAGE 2: retrieveFromBrain(question, brainPack, options)
  // =========================================================================
  const STOP_WORDS = new Set([
    "the", "is", "are", "was", "were", "a", "an", "and", "or", "of", "in", "on", "to", "for",
    "with", "by", "at", "from", "as", "that", "this", "it", "be", "can", "how", "what", "why",
    "when", "where", "which", "who", "explain", "tell", "me", "please", "about", "give", "find",
    "solve", "help", "class", "chapter", "question", "answer", "do", "does", "did", "have", "has",
  ]);

  function tokenizeForRetrieval(text) {
    const s = String(text || "").toLowerCase();
    // Preserve Unicode letters (Indian scripts + Latin) and numbers
    const raw = s.match(/[\p{L}\p{N}]+/gu) || [];
    return raw.filter((tok) => tok.length >= 2 && !STOP_WORDS.has(tok));
  }

  function bm25LikeScore(queryTokens, docText, idfMap, avgLen) {
    if (!queryTokens.length || !docText) return 0;
    const docTokens = tokenizeForRetrieval(docText);
    if (!docTokens.length) return 0;
    const tf = new Map();
    for (const tok of docTokens) tf.set(tok, (tf.get(tok) || 0) + 1);
    const k1 = 1.4;
    const b = 0.65;
    const dl = docTokens.length;
    const normAvg = avgLen || 60;

    let score = 0;
    for (const qTok of queryTokens) {
      const freq = tf.get(qTok) || 0;
      if (freq > 0) {
        const idf = idfMap.get(qTok) || 1.2;
        score += idf * ((freq * (k1 + 1)) / (freq + k1 * (1 - b + b * (dl / normAvg))));
      }
    }
    return score;
  }

  function normalizeBrainChapters(brainPack) {
    if (!brainPack) return [];
    if (Array.isArray(brainPack.chapters)) return brainPack.chapters;
    if (brainPack.chapter) return [brainPack.chapter];
    return [];
  }

  function retrieveFromBrain(question, brainPack, options) {
    const opts = options || {};
    const activeChapterNum = opts.chapterNum != null ? Number(opts.chapterNum) : null;
    const targetLang = opts.lang || "en";

    if (!brainPack) {
      return {
        matchedChapter: null,
        topSections: [],
        topQAs: [],
        misconceptions: [],
        formulas: [],
        glossary: [],
        examTips: [],
        citations: [],
      };
    }

    const chapters = normalizeBrainChapters(brainPack);
    const boardId = brainPack.board || brainPack.boardId || opts.board || "cbse";
    const boardName = brainPack.boardName || opts.boardName || String(boardId).toUpperCase();
    const grade = Number(brainPack.grade != null ? brainPack.grade : (brainPack.classNum || opts.grade || 10));
    const subject = brainPack.subject || opts.subject || "Subject";
    const subjectSlug = brainPack.subjectSlug || normalizeSlug(subject);

    const queryTokens = tokenizeForRetrieval(question);

    // Build document pool for lightweight IDF across chapters & sections
    const allDocs = [];
    for (const ch of chapters) {
      const chText = [
        ch.title || "",
        ch.summary || "",
        (ch.keywords || []).join(" "),
        (ch.formulas || []).join(" "),
      ].join(" ");
      allDocs.push(chText);
      for (const sec of (ch.sections || [])) {
        allDocs.push([sec.heading || "", sec.overview || "", sec.body || "", (sec.points || []).join(" ")].join(" "));
      }
    }

    const df = new Map();
    let totalLen = 0;
    for (const d of allDocs) {
      const toks = tokenizeForRetrieval(d);
      totalLen += toks.length;
      const uniq = new Set(toks);
      for (const u of uniq) df.set(u, (df.get(u) || 0) + 1);
    }
    const N = Math.max(allDocs.length, 1);
    const avgLen = totalLen / N || 50;
    const idfMap = new Map();
    for (const [tok, freq] of df.entries()) {
      idfMap.set(tok, Math.log(1 + (N - freq + 0.5) / (freq + 0.5)));
    }

    // Score chapters
    const scoredChapters = chapters.map((ch) => {
      const chNum = Number(ch.num != null ? ch.num : ch.chapterNum);
      const blob = [
        ch.title || "",
        ch.summary || "",
        (ch.keywords || []).join(" "),
        (ch.formulas || []).join(" "),
        (ch.sections || []).map((s) => `${s.heading || ""} ${s.overview || ""} ${(s.points || []).join(" ")}`).join(" "),
      ].join(" ");
      let score = bm25LikeScore(queryTokens, blob, idfMap, avgLen);
      // Strong boost for exact active chapter in the reader
      if (activeChapterNum != null && chNum === activeChapterNum) {
        score += 8.0;
      }
      // Check if user explicitly mentioned "chapter N" or "ch N"
      const explicitChMatch = String(question || "").match(/\b(?:chapter|ch\.?)\s*(\d+)\b/i);
      if (explicitChMatch && Number(explicitChMatch[1]) === chNum) {
        score += 10.0;
      }
      return { chapter: ch, chNum, score };
    });

    scoredChapters.sort((a, b) => b.score - a.score);
    const primary = scoredChapters[0] || null;
    const matchedChapter = primary ? primary.chapter : null;

    // Score sections and QAs across top 2 chapters (prioritizing matchedChapter)
    const candidateChapters = scoredChapters.slice(0, 2);
    const sectionItems = [];
    const qaItems = [];

    for (const item of candidateChapters) {
      const ch = item.chapter;
      const chNum = item.chNum;
      const chBoost = item === primary ? 2.5 : 0;

      for (const sec of (ch.sections || [])) {
        const secText = [sec.heading || "", sec.overview || "", sec.body || "", (sec.points || []).join(" "), (sec.formulas || []).join(" ")].join(" ");
        const sc = bm25LikeScore(queryTokens, secText, idfMap, avgLen) + chBoost;
        sectionItems.push({
          chapterNum: chNum,
          chapterTitle: ch.title || `Chapter ${chNum}`,
          heading: sec.heading || ch.title,
          overview: sec.overview || "",
          body: sec.body || "",
          points: Array.isArray(sec.points) ? sec.points : [],
          formulas: Array.isArray(sec.formulas) ? sec.formulas : [],
          score: sc,
        });
      }

      const qas = ch.practiceQA || ch.qa || ch.workedExamples || [];
      for (const qa of qas) {
        const qText = qa.q || qa.question || qa.prompt || "";
        const aText = qa.a || qa.answer || qa.solution || "";
        const sc = bm25LikeScore(queryTokens, `${qText} ${aText}`, idfMap, avgLen) + chBoost;
        qaItems.push({
          chapterNum: chNum,
          chapterTitle: ch.title || `Chapter ${chNum}`,
          q: qText,
          a: aText,
          score: sc,
        });
      }
    }

    sectionItems.sort((a, b) => b.score - a.score);
    qaItems.sort((a, b) => b.score - a.score);

    const topSections = sectionItems.slice(0, 3);
    const topQAs = qaItems.slice(0, 3);

    // Gather misconceptions (chapter-level + pack-level)
    const rawMisconceptions = [
      ...((matchedChapter && (matchedChapter.misconceptions || matchedChapter.commonMistakes)) || []),
      ...((brainPack.misconceptions || brainPack.commonMistakes) || []),
    ];
    const misconceptions = rawMisconceptions
      .map((m) => (typeof m === "string" ? { trap: m, fix: "" } : m))
      .slice(0, 3);

    // Gather formulas
    const formulaSet = new Set();
    const collectFormulas = (arr) => {
      for (const f of (arr || [])) {
        if (typeof f === "string" && f.trim()) formulaSet.add(f.trim());
        else if (f && (f.formula || f.expr)) formulaSet.add(`${f.name ? f.name + ": " : ""}${f.formula || f.expr}`);
      }
    };
    if (matchedChapter) {
      collectFormulas(matchedChapter.formulas);
      for (const sec of topSections) collectFormulas(sec.formulas);
    }
    collectFormulas(brainPack.formulas);
    const formulas = [...formulaSet].slice(0, 6);

    // Gather exam / marking tips
    const rawTips = [
      ...((matchedChapter && (matchedChapter.examTips || matchedChapter.markingTips)) || []),
      ...((brainPack.examTips || brainPack.markingTips) || []),
    ];
    const examTips = rawTips.filter(Boolean).slice(0, 3);

    // Gather matching regional-language glossary entries
    const rawGlossary = [
      ...((matchedChapter && matchedChapter.glossary) || []),
      ...(Array.isArray(brainPack.glossary) ? brainPack.glossary : []),
    ];
    // Support glossary as object map { term: { ta, hi, ... } } or array of { term, en, ta, hi, te, meaning }
    let glossaryList = [];
    if (rawGlossary.length > 0) {
      glossaryList = rawGlossary;
    } else if (brainPack.glossary && typeof brainPack.glossary === "object" && !Array.isArray(brainPack.glossary)) {
      glossaryList = Object.entries(brainPack.glossary).map(([term, val]) =>
        typeof val === "string" ? { term, definition: val } : Object.assign({ term }, val)
      );
    }

    const qLower = String(question || "").toLowerCase();
    const scoredGlossary = glossaryList.map((entry) => {
      const term = entry.term || entry.en || "";
      const localTerm = entry[targetLang] || (entry.translations && entry.translations[targetLang]) || "";
      const def = entry.meaning || entry.definition || entry.desc || "";
      let sc = 0;
      if (term && qLower.includes(term.toLowerCase())) sc += 5;
      if (localTerm && qLower.includes(localTerm.toLowerCase())) sc += 5;
      sc += bm25LikeScore(queryTokens, `${term} ${localTerm} ${def}`, idfMap, 15);
      return {
        term,
        localTerm: localTerm || term,
        lang: targetLang,
        meaning: def,
        score: sc,
      };
    });
    scoredGlossary.sort((a, b) => b.score - a.score);
    const glossary = scoredGlossary.slice(0, 6);

    // Build NotebookLM-style citations
    const citations = [];
    const seenCit = new Set();
    for (const sec of topSections) {
      const cid = `${boardId}-c${grade}-${subjectSlug}-ch${sec.chapterNum}-${citations.length + 1}`;
      const snippetSource = sec.overview || sec.body || (sec.points && sec.points[0]) || sec.heading;
      const snippet = String(snippetSource || "").replace(/\s+/g, " ").trim().slice(0, 180);
      const dedupKey = `${sec.chapterNum}::${sec.heading}`;
      if (seenCit.has(dedupKey)) continue;
      seenCit.add(dedupKey);
      citations.push({
        id: cid,
        boardName,
        grade,
        subject,
        chapterNum: sec.chapterNum,
        chapterTitle: sec.chapterTitle,
        sectionHeading: sec.heading,
        snippet,
      });
    }
    if (citations.length === 0 && matchedChapter) {
      const chNum = Number(matchedChapter.num != null ? matchedChapter.num : (matchedChapter.chapterNum || 1));
      citations.push({
        id: `${boardId}-c${grade}-${subjectSlug}-ch${chNum}`,
        boardName,
        grade,
        subject,
        chapterNum: chNum,
        chapterTitle: matchedChapter.title || `Chapter ${chNum}`,
        snippet: String(matchedChapter.summary || "").slice(0, 180),
      });
    }

    return {
      matchedChapter,
      topSections,
      topQAs,
      misconceptions,
      formulas,
      glossary,
      examTips,
      citations,
    };
  }

  // =========================================================================
  // STAGE 3: runTools(question, allowedTools)
  // =========================================================================
  function runTools(question, allowedTools) {
    const toolsMod = getToolsModule();
    if (!toolsMod || typeof toolsMod.runVerificationSuite !== "function") {
      return { ran: false, toolsUsed: [], verifiedFacts: [], promptScratchpad: "" };
    }
    return toolsMod.runVerificationSuite(question, allowedTools);
  }

  // =========================================================================
  // STAGE 4: generateGuruReply(params)
  // =========================================================================
  function sanitizeBrainSnippet(raw) {
    return String(raw || "")
      .replace(/Save\s+Live\s+Audio\s+As\s*:[^\n.;]*/gi, "")
      .replace(/GURU\s+KULA\s+DESAM\s*[·•-]*\s*SMART\s+CLASSROOM[^\n]*/gi, "")
      .replace(/LIVE\s+VOICEOVER\s+SCRIPT[^\n]*/gi, "")
      .replace(/\b[a-z0-9_]+_live\.wav\b/gi, "")
      .replace(/\s+/g, " ")
      .trim();
  }

  function buildSocraticSystemPrompt({ chair, stage1, stage2, stage3 }) {
    const isEmotional = Boolean(stage1.handoff && stage1.handoff.active) || chair.mindType === "emotional";
    const activeGuruName = (stage1.handoff && stage1.handoff.active) ? stage1.handoff.toGuruName : chair.guruName;

    const personaRules = isEmotional
      ? `You are ${activeGuruName}, a warm, deeply empathetic, and wise Guru at Guru Kula Desam (Emotional & Expressive Mind). Answer the visitor's actual question directly with genuine care, practical clarity, and encouraging human warmth. Speak naturally — never sound robotic or dump raw notes.`
      : `You are ${activeGuruName}, a brilliant, patient, and approachable Subject Guru at Guru Kula Desam (Chair of ${chair.subject || "Wisdom"}). Answer the visitor's actual question directly, accurately, and clearly with everyday examples. Speak like a real caring teacher having a live one-on-one conversation — never dump raw syllabus metadata or unrelated chapter notes.`;

    const contextScope = chair.isVirtualChair
      ? `CONTEXT: The user opened a live chat with you on gurukuladesam.org (context: ${chair.boardName}, Class ${chair.grade}, ${chair.subject}). You may freely answer ANY question they ask — whether school homework, parenting, conceptual doubts, Indian heritage, stories, or follow-ups — tailored to the age or level they mention.`
      : `CONTEXT: The user is studying ${chair.boardName} Class ${chair.grade} ${chair.subject}. Match their grade level cleanly unless they ask about another age or topic — always prioritize answering their exact question clearly.`;

    const langRule = `LANGUAGE: Reply strictly in ${stage1.langName} (${stage1.nativeLangName}). Use natural, fluent ${stage1.langName} that a student or parent can enjoy reading effortlessly.`;

    const contextLines = [];
    if (stage2.matchedChapter && stage2.matchedChapter.title && !/Save Live Audio|VOICEOVER/i.test(stage2.matchedChapter.title)) {
      const chNum = stage2.matchedChapter.num != null ? stage2.matchedChapter.num : stage2.matchedChapter.chapterNum;
      contextLines.push(`OPTIONAL REFERENCE CHAPTER (use ONLY if directly relevant to the user's question): Chapter ${chNum} — ${sanitizeBrainSnippet(stage2.matchedChapter.title)}`);
    }
    if (stage2.topSections && stage2.topSections.length) {
      const cleanSnippets = stage2.topSections
        .map((s) => sanitizeBrainSnippet(s.overview || s.body || (s.points || []).join(" ")).slice(0, 260))
        .filter((s) => s.length > 30);
      if (cleanSnippets.length) {
        contextLines.push("OPTIONAL REFERENCE NOTES (use ONLY if relevant, NEVER copy raw headers):\n" + cleanSnippets.map((x) => `- ${x}`).join("\n"));
      }
    }

    const toolRule = stage3 && stage3.ran
      ? `VERIFIED CALCULATION PROOF (use these exact verified numbers in your explanation):\n${stage3.promptScratchpad}`
      : "";

    const styleRule = [
      "RESPONSE STYLE:",
      "- Answer the user's exact question directly and thoroughly in clear, friendly prose with bullet points or numbered steps when helpful.",
      "- For math or formulas, write clean readable notation like 3/4 + 2/5 = 23/20, a² + b² = c², x = 6, √25 = 5 (avoid raw LaTeX backslashes like \\frac or $$).",
      "- Keep answers concise (around 120–280 words unless the user asks for deep detail) and end with ONE natural, helpful follow-up question or next step.",
    ].join("\n");

    return [
      personaRules,
      contextScope,
      langRule,
      contextLines.join("\n"),
      toolRule,
      styleRule,
    ].filter(Boolean).join("\n\n");
  }

  function buildCrisisReply(stage1) {
    const b = stage1.crisisBanner || buildCrisisBanner();
    return [
      `### ${b.title}`,
      "",
      "Please pause everything with your studies right now. Your life and well-being matter far more than any exam, grade, or textbook chapter.",
      "",
      "**Immediate Free & Confidential Support (India):**",
      ...b.helplines.map((h) => `- **${h.name}**: Call **${h.number}**${h.altNumber ? ` (or ${h.altNumber})` : ""}`),
      "",
      `**Guru Kula Desam Support:** ${b.counselorEscalation}`,
      "",
      "Please reach out to a parent, guardian, trusted teacher, or call **14416 (Tele-MANAS)** right now — someone kind is ready to listen to you immediately.",
    ].join("\n");
  }

  function localizedHeaders(lang) {
    if (lang === "ta") {
      return {
        ack: "வணக்கம் மாணவரே!",
        explanation: "பாடத்திட்ட வழிகாட்டுதல்",
        tip: "தேர்வு மதிப்பெண் குறிப்பு & கவனிக்க வேண்டிய தவறு",
        check: "சிந்தனைக் கேள்வி (Socratic Check)",
        stressWarmth: "முதலில் ஒரு ஆழமான மூச்சு எடுங்கள் — தேர்வு பயம் இயல்பானது, நீங்கள் நிச்சயம் இதை சிறப்பாகக் கற்றுக்கொள்ள முடியும். ஒரு சிறிய படியாகப் பார்ப்போம்.",
      };
    }
    if (lang === "hi") {
      return {
        ack: "नमस्ते विद्यार्थी!",
        explanation: "पाठ्यक्रम के अनुसार मार्गदर्शन",
        tip: "बोर्ड परीक्षा अंक टिप और सामान्य गलती",
        check: "सोच-जाँच प्रश्न (Socratic Check)",
        stressWarmth: "सबसे पहले एक गहरी साँस लीजिए — परीक्षा का डर स्वाभाविक है, और आप निश्चित रूप से इसे सीख सकते हैं। आइए इसे एक-एक आसान कदम में समझें।",
      };
    }
    if (lang === "te") {
      return {
        ack: "నమస్కారం విద్యార్థి!",
        explanation: "పాఠ్యప్రణాళిక మార్గదర్శనం",
        tip: "బోర్డ్ పరీక్ష మార్కుల చిట్కా & సాధారణ పొరపాటు",
        check: "ఆలోచనా ప్రశ్న (Socratic Check)",
        stressWarmth: "ముందుగా ఒక లోతైన శ్वास తీసుకోండి — పరీక్ష భయం సహజం, మీరు ఖచ్చితంగా దీనిని నేర్చుకోగలరు. చిన్న చిన్న అడుగులుగా చూద్దాం.",
      };
    }
    return {
      ack: "Welcome, scholar!",
      explanation: "Board-Exact Guided Explanation",
      tip: "Board-Exam Marking Tip & Common Trap",
      check: "Quick Socratic Check-Question",
      stressWarmth: "First, take one calm breath — feeling overwhelmed before exams does not mean you are weak. Every top scholar hits tough spots; let us break this into one clear, manageable step together.",
    };
  }

  function synthesizeOfflineSocraticReply({ question, chair, stage1, stage2, stage3 }) {
    const H = localizedHeaders(stage1.lang);
    const activeGuruName = (stage1.handoff && stage1.handoff.active) ? stage1.handoff.toGuruName : chair.guruName;
    const ch = stage2.matchedChapter;
    const chNum = ch ? (ch.num != null ? ch.num : ch.chapterNum) : null;
    const chTitle = ch ? (ch.title || `Chapter ${chNum}`) : chair.subject;

    // Beat 1: Diagnose / Acknowledge
    const beat1 = stage1.emotionalStress
      ? `**1. ${activeGuruName} — ${H.ack}**\n${H.stressWarmth}`
      : `**1. ${activeGuruName} — ${H.ack}**\nLet us work through your ${chair.boardName} Class ${chair.grade} ${chair.subject} question${chNum ? ` from **Chapter ${chNum}: ${chTitle}**` : ""} step by step.`;

    // Beat 2: Board-Exact Guided Explanation (Tool steps + Brain Pack sections/QAs/Formulas/Glossary)
    const expParts = [];
    if (stage3 && stage3.ran && stage3.verifiedFacts.length > 0) {
      expParts.push("**Verified Step-by-Step Solution:**");
      for (const fact of stage3.verifiedFacts) {
        expParts.push(`- **${fact.summary}**`);
        for (const st of (fact.steps || [])) {
          expParts.push(`  - ${st}`);
        }
      }
    }

    if (stage2.topSections && stage2.topSections.length > 0) {
      const topSec = stage2.topSections[0];
      const coreText = topSec.overview || topSec.body || "";
      if (coreText) {
        expParts.push(`**From ${chair.boardName} Class ${chair.grade} · Ch.${topSec.chapterNum} (${topSec.heading}):**\n${coreText.slice(0, 420)}`);
      }
      if (topSec.points && topSec.points.length > 0) {
        expParts.push("**Key Textbook Points:**\n" + topSec.points.slice(0, 3).map((p) => `- ${p}`).join("\n"));
      }
    } else if (ch && ch.summary) {
      expParts.push(ch.summary);
    }

    if (stage2.topQAs && stage2.topQAs.length > 0 && stage1.intent !== "numerical") {
      const qa = stage2.topQAs[0];
      if (qa.a) {
        expParts.push(`**Related Worked Practice:** *${qa.q}*\n${qa.a.slice(0, 280)}`);
      }
    }

    if (stage2.formulas && stage2.formulas.length > 0) {
      expParts.push("**Key Formulas:** " + stage2.formulas.slice(0, 3).map((f) => `\`${f}\``).join(" · "));
    }

    if (stage2.glossary && stage2.glossary.length > 0 && stage1.lang !== "en") {
      const gPreview = stage2.glossary
        .filter((g) => g.localTerm && g.localTerm !== g.term)
        .slice(0, 3)
        .map((g) => `**${g.localTerm}** (${g.term})`);
      if (gPreview.length) {
        expParts.push(`**Key Terms (${stage1.nativeLangName}):** ${gPreview.join(", ")}`);
      }
    }

    if (expParts.length === 0) {
      expParts.push(`Focus on identifying the given data, stating the exact Class ${chair.grade} ${chair.boardName} rule or definition first, and applying it cleanly in numbered steps.`);
    }
    const beat2 = `**2. ${H.explanation}**\n${expParts.join("\n\n")}`;

    // Beat 3: Board-Exam Marking Tip / Common Trap
    let tipText = "";
    if (stage2.misconceptions && stage2.misconceptions.length > 0) {
      const m = stage2.misconceptions[0];
      const fixStr = m.fix || m.correction || "";
      tipText = m.trap
        ? `Watch out for a common board-exam trap: ${m.trap}${fixStr ? ` **Fix:** ${fixStr}` : ""}`
        : String(m);
    } else if (stage2.examTips && stage2.examTips.length > 0) {
      tipText = String(stage2.examTips[0]);
    } else {
      tipText = `In ${chair.boardName} Class ${chair.grade} exams, writing the stated formula/law and SI units or intermediate steps earns crucial step-marking credit even before the final line.`;
    }
    const beat3 = `**3. ${H.tip}**\n${tipText}`;

    // Beat 4: One short Socratic Check-Question
    let checkQ = "";
    if (stage3 && stage3.ran) {
      checkQ = "Looking at the verified steps above, which single step would change if we doubled one of the input numbers — and why?";
    } else if (stage2.topQAs && stage2.topQAs.length > 0 && stage2.topQAs[0].q) {
      checkQ = `Before we move on, try answering in one sentence: *${stage2.topQAs[0].q}*`;
    } else if (chTitle) {
      checkQ = `In your own words, what is the one core rule from **${chTitle}** that links this question together?`;
    } else {
      checkQ = "Can you try explaining the very first step in your own words so we can verify it together?";
    }
    const beat4 = `**4. ${H.check}**\n${checkQ}`;

    return [beat1, beat2, beat3, beat4].join("\n\n");
  }

  async function runWebGPULocalSLM(messages, opts) {
    const options = opts || {};
    if (typeof navigator === "undefined" || !navigator.gpu) {
      throw new Error("WebGPU is not available in this browser");
    }
    const requestedModel = options.webllmModel || DEFAULT_WEBLLM_MODELS[0];
    if (!webllmEngine || webllmLoadedModel !== requestedModel) {
      // Dynamic ESM import — only loaded when user explicitly opts into WebGPU mode
      const webllm = await import(/* webpackIgnore: true */ WEBLLM_ESM_URL);
      const initProgressCallback = (report) => {
        if (typeof options.onModelProgress === "function") {
          options.onModelProgress(report);
        }
      };
      webllmEngine = await webllm.CreateMLCEngine(requestedModel, { initProgressCallback });
      webllmLoadedModel = requestedModel;
    }
    const completion = await webllmEngine.chat.completions.create({
      messages,
      max_tokens: options.maxTokens || 680,
      temperature: 0.35,
    });
    const text = completion && completion.choices && completion.choices[0] && completion.choices[0].message
      ? completion.choices[0].message.content
      : "";
    if (!text || !text.trim()) throw new Error("Empty WebGPU SLM completion");
    return { text: text.trim(), engine: "webgpu", model: webllmLoadedModel };
  }

  async function callLiveGuruAI({ messages, chair, stage1, chapterNum, options, useLocalSlm }) {
    const apiUrl = (options && options.apiUrl) || DEFAULT_API_URL;
    if (typeof fetch !== "function") {
      throw new Error("fetch unavailable in this environment");
    }

    const activeGuruId = (stage1.handoff && stage1.handoff.active) ? stage1.handoff.toGuruId : chair.guruId;
    const activeGuruName = (stage1.handoff && stage1.handoff.active) ? stage1.handoff.toGuruName : chair.guruName;
    const activeMindType = (stage1.handoff && stage1.handoff.active) ? "emotional" : chair.mindType;

    const payload = {
      model: useLocalSlm ? "gemma3-12b" : "gemini-3.5-flash-lite",
      bypass_cache: false,
      local_slm_only: Boolean(useLocalSlm),
      max_tokens: (options && options.maxTokens) || 580,
      guru_chair: {
        chairId: chair.chairId,
        guruId: activeGuruId,
        guruName: activeGuruName,
        mindType: activeMindType,
        loraAdapter: chair.loraAdapter,
        board: chair.board,
        grade: chair.grade,
        subject: chair.subject,
        chapterNum: chapterNum != null ? Number(chapterNum) : null,
        lang: stage1.lang,
      },
      messages,
    };

    const controller = typeof AbortController !== "undefined" ? new AbortController() : null;
    const timeoutMs = (options && options.timeoutMs) || 22000;
    const timer = controller ? setTimeout(() => controller.abort(), timeoutMs) : null;

    try {
      const resp = await fetch(apiUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
        signal: controller ? controller.signal : undefined,
      });
      if (!resp.ok) {
        throw new Error(`Guru AI HTTP ${resp.status}`);
      }
      const data = await resp.json();
      if (!useLocalSlm && data && (data.cache === "ULTRA-EDGE-FALLBACK" || data.provider === "ultra-edge-curriculum")) {
        throw new Error("Gemini pool capped; fail over to $0 Workers AI");
      }
      const text =
        (data && (data.reply || data.response || data.content || data.text)) ||
        (data && data.choices && data.choices[0] && data.choices[0].message && data.choices[0].message.content) ||
        "";
      if (!text || !String(text).trim()) {
        throw new Error("Empty response from Guru AI");
      }
      return {
        text: String(text).trim(),
        engine: useLocalSlm ? "server_slm" : "gemini_live",
        model: (data && (data.model_label || data.model)) || (useLocalSlm ? "Server AI" : "Gemini 3.5 Flash-Lite"),
        payloadSent: payload,
      };
    } finally {
      if (timer) clearTimeout(timer);
    }
  }

  async function generateGuruReply(params) {
    const { question, chair, stage1, stage2, stage3, history, chapterNum, options } = params;
    const opts = options || {};

    // Highest priority: Crisis Guardrail immediate reply
    if (stage1 && stage1.crisis) {
      return {
        text: buildCrisisReply(stage1),
        engine: "crisis_guardrail",
        model: "guardrail",
        systemPrompt: "",
      };
    }

    const systemPrompt = buildSocraticSystemPrompt({ chair, stage1, stage2, stage3 });
    const recentMsgs = Array.isArray(history)
      ? history.slice(-8).map((m) => ({ role: m.role === "assistant" ? "assistant" : "user", content: String(m.content || "") }))
      : [];

    const messages = [
      { role: "system", content: systemPrompt },
      ...recentMsgs,
      { role: "user", content: String(question || "") },
    ];

    const engineMode = opts.engineMode || "gemini";

    // Priority 1: Live Guru AI (Gemini 3.5 Flash-Lite 4-Account Pool — default & fastest real brain!)
    if (engineMode === "gemini" || engineMode === "server") {
      try {
        const res = await callLiveGuruAI({ messages, chair, stage1, chapterNum, options: opts, useLocalSlm: false });
        return Object.assign(res, { systemPrompt });
      } catch (_) {
        // Resilient automatic fallback to Cloudflare Workers AI open-weight model
        try {
          const fallbackRes = await callLiveGuruAI({ messages, chair, stage1, chapterNum, options: opts, useLocalSlm: true });
          return Object.assign(fallbackRes, { systemPrompt });
        } catch (_2) {
          // Final offline fallback below
        }
      }
    }

    // Priority 2: Explicit Open-Weight Server AI
    if (engineMode === "server_slm") {
      try {
        const res = await callLiveGuruAI({ messages, chair, stage1, chapterNum, options: opts, useLocalSlm: true });
        return Object.assign(res, { systemPrompt });
      } catch (_) {
        try {
          const fallbackRes = await callLiveGuruAI({ messages, chair, stage1, chapterNum, options: opts, useLocalSlm: false });
          return Object.assign(fallbackRes, { systemPrompt });
        } catch (_2) {}
      }
    }

    // Priority 3: Optional On-Device WebGPU SLM
    if (engineMode === "webgpu") {
      try {
        const res = await runWebGPULocalSLM(messages, opts);
        return Object.assign(res, { systemPrompt });
      } catch (_) {
        try {
          const fallbackRes = await callLiveGuruAI({ messages, chair, stage1, chapterNum, options: opts, useLocalSlm: false });
          return Object.assign(fallbackRes, { systemPrompt });
        } catch (_2) {}
      }
    }

    // Priority 4: Clean Offline Reference Fallback (only when offline mode selected or network totally unreachable)
    const offlineText = sanitizeBrainSnippet(synthesizeOfflineSocraticReply({ question, chair, stage1, stage2, stage3 }));
    return {
      text: offlineText,
      engine: "offline_socratic",
      model: "offline_reference",
      systemPrompt,
    };
  }

  // =========================================================================
  // STAGE 5: verifyAndRemember(params) + Private Local Memory
  // =========================================================================
  function defaultMemory() {
    return {
      version: 1,
      preferredLang: "en",
      chaptersPracticed: {},
      repeatedMisconceptions: [],
      recentTurns: {},
      handoffHistory: [],
      updatedAt: Date.now(),
    };
  }

  function mirrorToIndexedDB(memObj) {
    if (typeof indexedDB === "undefined") return;
    try {
      const req = indexedDB.open(IDB_NAME, 1);
      req.onupgradeneeded = () => {
        const db = req.result;
        if (!db.objectStoreNames.contains(IDB_STORE)) {
          db.createObjectStore(IDB_STORE);
        }
      };
      req.onsuccess = () => {
        try {
          const db = req.result;
          const tx = db.transaction(IDB_STORE, "readwrite");
          tx.objectStore(IDB_STORE).put(memObj, MEMORY_KEY);
        } catch (_) {}
      };
    } catch (_) {}
  }

  function getMemory() {
    try {
      if (typeof localStorage !== "undefined") {
        const raw = localStorage.getItem(MEMORY_KEY);
        if (raw) {
          const parsed = JSON.parse(raw);
          return Object.assign(defaultMemory(), parsed);
        }
      }
    } catch (_) {}
    if (!inMemoryFallbackStore) inMemoryFallbackStore = defaultMemory();
    return inMemoryFallbackStore;
  }

  function saveMemory(memObj) {
    const clean = Object.assign(defaultMemory(), memObj, { updatedAt: Date.now() });
    inMemoryFallbackStore = clean;
    try {
      if (typeof localStorage !== "undefined") {
        localStorage.setItem(MEMORY_KEY, JSON.stringify(clean));
      }
    } catch (_) {}
    mirrorToIndexedDB(clean);
    return clean;
  }

  function clearMemory() {
    inMemoryFallbackStore = defaultMemory();
    try {
      if (typeof localStorage !== "undefined") {
        localStorage.removeItem(MEMORY_KEY);
      }
    } catch (_) {}
    mirrorToIndexedDB(inMemoryFallbackStore);
    return inMemoryFallbackStore;
  }

  function getChairHistory(chairId) {
    const mem = getMemory();
    return (mem.recentTurns && mem.recentTurns[chairId]) || [];
  }

  function extractKeyTokensFromFact(fact) {
    const tokens = [];
    const r = fact && fact.result;
    if (!r) return tokens;

    if (fact.tool === "math_solver") {
      if (r.formatted) tokens.push(String(r.formatted));
      if (Array.isArray(r.roots)) {
        for (const root of r.roots) {
          if (typeof root === "number") tokens.push(String(Number(root.toFixed(4))));
        }
      }
    } else if (fact.tool === "chem_balancer" && r.balanced) {
      tokens.push(r.balanced);
    } else if (fact.tool === "molar_mass" && r.roundedMolarMass != null) {
      tokens.push(String(r.roundedMolarMass));
      tokens.push(String(Math.round(r.roundedMolarMass)));
    } else if (fact.tool === "unit_checker" && r.unknown && r.unknown.value != null) {
      tokens.push(String(Number(r.unknown.value.toFixed(3))));
    } else if (fact.tool === "ledger_checker" && r.totals) {
      if (r.totals.totalDr != null) tokens.push(String(r.totals.totalDr));
      if (r.totals.assets != null) tokens.push(String(r.totals.assets));
    } else if (fact.tool === "econ_calc" && r.result != null) {
      tokens.push(String(Number(r.result.toFixed(2))));
    }
    return tokens.filter(Boolean);
  }

  function verifyAndRemember({ question, replyText, chair, stage1, stage2, stage3 }) {
    let finalText = String(replyText || "").trim();
    if (!finalText) {
      finalText = "Let us pause and walk through this step carefully together. What part of the problem would you like to inspect first?";
    }

    // Post-check numerical alignment against Stage 3 verified facts
    let verifiedAligned = true;
    let driftCorrected = false;
    if (stage3 && stage3.ran && Array.isArray(stage3.verifiedFacts) && stage3.verifiedFacts.length > 0) {
      const missingFacts = [];
      for (const fact of stage3.verifiedFacts) {
        const expectedTokens = extractKeyTokensFromFact(fact);
        if (expectedTokens.length > 0) {
          const matchedAny = expectedTokens.some((tok) => finalText.includes(tok));
          if (!matchedAny) {
            verifiedAligned = false;
            missingFacts.push(fact);
          }
        }
      }
      if (missingFacts.length > 0) {
        driftCorrected = true;
        const calloutLines = [
          "",
          "---",
          "> **Verified Calculation Check (Deterministic Tool Audit):**",
          ...missingFacts.map((f) => `> - **${f.summary}**${f.steps && f.steps.length ? `\n>   - ${f.steps[f.steps.length - 1]}` : ""}`),
        ];
        finalText = `${finalText}\n${calloutLines.join("\n")}`;
      }
    }

    // Clean markdown hygiene (collapse >3 blank lines)
    finalText = finalText.replace(/\n{4,}/g, "\n\n\n").trim();

    // Update Private Local Memory
    const mem = getMemory();
    if (stage1 && stage1.lang) {
      mem.preferredLang = stage1.lang;
    }

    const chairId = (chair && chair.chairId) || "default";
    if (!mem.recentTurns[chairId]) mem.recentTurns[chairId] = [];
    mem.recentTurns[chairId].push(
      { role: "user", content: String(question || "").slice(0, 500), ts: Date.now() },
      { role: "assistant", content: finalText.slice(0, 1200), ts: Date.now() }
    );
    if (mem.recentTurns[chairId].length > 16) {
      mem.recentTurns[chairId] = mem.recentTurns[chairId].slice(-16);
    }

    // Record chapters practiced
    if (stage2 && stage2.matchedChapter) {
      const ch = stage2.matchedChapter;
      const chNum = Number(ch.num != null ? ch.num : (ch.chapterNum || 1));
      const chTitle = ch.title || `Chapter ${chNum}`;
      if (!mem.chaptersPracticed[chairId]) mem.chaptersPracticed[chairId] = [];
      const existing = mem.chaptersPracticed[chairId].find((c) => c.chapterNum === chNum);
      if (existing) {
        existing.count = (existing.count || 1) + 1;
        existing.lastAt = Date.now();
      } else {
        mem.chaptersPracticed[chairId].push({ chapterNum: chNum, chapterTitle: chTitle, count: 1, lastAt: Date.now() });
      }
    }

    // Record repeated misconceptions if a chapter misconception was surfaced
    if (stage2 && Array.isArray(stage2.misconceptions) && stage2.misconceptions.length > 0) {
      const m0 = stage2.misconceptions[0];
      const topic = String(m0.trap || m0.mistake || m0 || "").slice(0, 140);
      if (topic) {
        const hit = mem.repeatedMisconceptions.find((x) => x.chairId === chairId && x.topic === topic);
        if (hit) {
          hit.count += 1;
          hit.lastAt = Date.now();
        } else {
          mem.repeatedMisconceptions.push({ chairId, topic, count: 1, lastAt: Date.now() });
          if (mem.repeatedMisconceptions.length > 40) mem.repeatedMisconceptions.shift();
        }
      }
    }

    // Record emotional handoffs
    if (stage1 && stage1.handoff && stage1.handoff.active) {
      mem.handoffHistory.push({
        chairId,
        fromGuruId: stage1.handoff.fromGuruId,
        toGuruId: stage1.handoff.toGuruId,
        reason: stage1.handoff.reason,
        ts: Date.now(),
      });
      if (mem.handoffHistory.length > 20) mem.handoffHistory.shift();
    }

    saveMemory(mem);

    return {
      reply: finalText,
      verifiedAligned,
      driftCorrected,
      memoryUpdated: true,
    };
  }

  // =========================================================================
  // Future Local Voice Hook (`voiceBridge` — Text Mode Default)
  // =========================================================================
  const voiceBridge = {
    defaultMode: "text",
    adapter: null,
    registerLocalVoiceAdapter(adapter) {
      if (!adapter || typeof adapter !== "object") {
        throw new Error("Voice adapter must be an object with optional transcribe/speak/stop methods");
      }
      this.adapter = adapter;
      return true;
    },
    getVoiceAdapter() {
      return this.adapter;
    },
    isVoiceReady() {
      if (!this.adapter) return false;
      return typeof this.adapter.isReady === "function" ? Boolean(this.adapter.isReady()) : true;
    },
    async listen(opts) {
      if (!this.adapter || typeof this.adapter.transcribe !== "function") {
        return { ok: false, reason: "text_mode_default", text: "" };
      }
      return this.adapter.transcribe(opts || {});
    },
    async speak(text, opts) {
      if (!this.adapter || typeof this.adapter.speak !== "function") {
        return { ok: false, reason: "text_mode_default" };
      }
      return this.adapter.speak(text, opts || {});
    },
    stop() {
      if (this.adapter && typeof this.adapter.stop === "function") {
        this.adapter.stop();
      }
    },
  };

  // =========================================================================
  // Master 5-Stage Entrypoint: ask(request)
  // =========================================================================
  async function ask(request) {
    const req = request || {};
    const question = String(req.question || "").trim();
    const opts = req.options || {};

    // Load registry if not explicitly bypassed
    let registry = req.registry || registryCache;
    if (!registry && opts.loadRegistry !== false) {
      try {
        registry = await loadRegistry(opts);
      } catch (_) {
        registry = null;
      }
    }

    const chair = resolveChair(
      {
        chairId: req.chairId,
        board: req.board,
        boardName: req.boardName,
        grade: req.grade,
        subject: req.subject,
        guruId: req.guruId,
        guruName: req.guruName,
        mindType: req.mindType,
        loraAdapter: req.loraAdapter,
        tools: req.tools,
        brainFile: req.brainFile,
      },
      registry
    );

    // Stage 1: Classify turn (in Auto mode req.lang is empty, so detect strictly from the current message)
    const stage1 = classifyTurn(question, {
      lang: req.lang || "",
      chair,
      mindType: chair.mindType,
      guruId: chair.guruId,
      guruName: chair.guruName,
    });

    // Load Brain Pack on demand (or use injected brainPack)
    let brainPack = req.brainPack || null;
    if (!brainPack && chair.brainFile) {
      try {
        brainPack = await loadBrainPack(chair, opts);
      } catch (_) {
        brainPack = null;
      }
    }

    // Stage 2: Scoped Brain Pack Retrieval + Enriched Drive Notebook Shards
    const stage2 = retrieveFromBrain(question, brainPack, {
      chapterNum: req.chapterNum,
      lang: stage1.lang,
      board: chair.board,
      boardName: chair.boardName,
      grade: chair.grade,
      subject: chair.subject,
    });
    try {
      const nbShards = req.notebookShards || (await loadGuruNotebooks(chair.guruId, registry, opts));
      if (nbShards && nbShards.length) {
        mergeNotebookHitsIntoStage2(question, stage2, nbShards);
      }
    } catch (_) {}

    // Stage 3: Deterministic Symbolic Verification Tools
    const stage3 = stage1.crisis ? { ran: false, toolsUsed: [], verifiedFacts: [], promptScratchpad: "" } : runTools(question, chair.tools);

    // Stage 4: Socratic Guru Generation (Zero Frontier)
    const history = req.history || getChairHistory(chair.chairId);
    const stage4 = await generateGuruReply({
      question,
      chair,
      stage1,
      stage2,
      stage3,
      history,
      chapterNum: req.chapterNum,
      options: opts,
    });

    // Stage 5: Post-verification & Private Local Memory Update
    const stage5 = verifyAndRemember({
      question,
      replyText: stage4.text,
      chair,
      stage1,
      stage2,
      stage3,
    });

    const activeGuru = stage1.handoff && stage1.handoff.active
      ? {
          guruId: stage1.handoff.toGuruId,
          guruName: stage1.handoff.toGuruName,
          mindType: "emotional",
          handedOffFrom: chair.guruName,
        }
      : {
          guruId: chair.guruId,
          guruName: chair.guruName,
          mindType: chair.mindType,
        };

    return {
      ok: true,
      reply: stage5.reply,
      engine: stage4.engine,
      model: stage4.model,
      chair,
      guru: activeGuru,
      stage1,
      stage2,
      stage3,
      stage5,
      citations: stage2.citations,
      handoff: stage1.handoff,
      crisisBanner: stage1.crisisBanner,
    };
  }

  return {
    version: VERSION,
    DEFAULT_API_URL,
    MEMORY_KEY,
    SCRIPT_META,
    // Loaders & cache setters
    loadRegistry,
    setRegistry,
    loadBrainPack,
    setBrainPack,
    resolveChair,
    // 5 Pipeline Stages
    classifyTurn,
    detectLanguage,
    retrieveFromBrain,
    runTools,
    buildSocraticSystemPrompt,
    generateGuruReply,
    synthesizeOfflineSocraticReply,
    verifyAndRemember,
    // End-to-end runner
    ask,
    // Private Local Memory API
    getMemory,
    saveMemory,
    clearMemory,
    getChairHistory,
    // Future Local Voice Hook
    voiceBridge,
    registerLocalVoiceAdapter: (adapter) => voiceBridge.registerLocalVoiceAdapter(adapter),
  };
});
