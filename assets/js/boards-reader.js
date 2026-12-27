/**
 * Guru Kula Desam — 100% Local Indian Education Boards Web Library & Chapter Reader (v14.0)
 * Loads local JSON textbooks from /data/boards/catalog.json & /data/boards/<board>.json
 * Features:
 *   - 2-click jump from any Board × Class 1–12 directly into Subjects & Full Web Chapters
 *   - Instant local search across chapters & subjects
 *   - Official NCERT / TNSCERT Textbook Excerpts, Structured Concept Cards, Formulas, Worked Examples
 *   - Interactive Self-Check Practice Q&As + Local Completion Tracker (localStorage)
 *   - URL Deep-Linking (?board=cbse&class=10&subject=science&ch=1) + Keyboard [ / ] chapter navigation
 *   - "Ask Guru About This Chapter" handoff + Resume Tracking (gkd_last_study_v1)
 */
(() => {
  "use strict";

  const mount = document.getElementById("gkdBoardsApp");
  if (!mount) return;

  const ROOT = (window.VWA_ROOT || "..").replace(/\/+$/, "");
  const DONE_KEY = "gkd_boards_done_v1";
  const AI_ENDPOINT = "https://ai.gurukuladesam.org/api/chat";
  const TTS_ENDPOINT = "https://ai.gurukuladesam.org/api/tts";
  const cache = new Map();
  let catalog = null;
  let ttsActive = false;
  let ttsStopFlag = false;
  let ttsAudio = null;
  let ttsRate = 1.0;
  let state = {
    boardId: "cbse",
    classNum: 10,
    subjectSlug: null,
    chapterNum: null,
    query: "",
  };

  function stopBoardVoice() {
    ttsStopFlag = true;
    ttsActive = false;
    if (ttsAudio) {
      try { ttsAudio.pause(); } catch {}
      ttsAudio = null;
    }
    if ("speechSynthesis" in window) {
      try { window.speechSynthesis.cancel(); } catch {}
    }
    const stEl = document.getElementById("gkdBdTtsStatus");
    if (stEl) stEl.textContent = "";
    document.querySelectorAll(".gkd-bd-sec-card.is-speaking").forEach((el) => el.classList.remove("is-speaking"));
  }

  async function speakBoardChunk(text) {
    const clean = String(text || "").replace(/\s+/g, " ").trim().slice(0, 620);
    if (!clean || ttsStopFlag) return;
    try {
      const resp = await fetch(TTS_ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: clean, lang: curLang() }),
      });
      if (resp.ok && (resp.headers.get("content-type") || "").includes("audio")) {
        const blob = await resp.blob();
        if (ttsStopFlag) return;
        const url = URL.createObjectURL(blob);
        await new Promise((resolve) => {
          ttsAudio = new Audio(url);
          ttsAudio.playbackRate = ttsRate;
          ttsAudio.onended = () => { URL.revokeObjectURL(url); resolve(); };
          ttsAudio.onerror = () => { URL.revokeObjectURL(url); resolve(); };
          ttsAudio.play().catch(() => resolve());
        });
        return;
      }
    } catch {}
    if ("speechSynthesis" in window && !ttsStopFlag) {
      await new Promise((resolve) => {
        const u = new SpeechSynthesisUtterance(clean);
        const _l = curLang();
        u.lang = _l === "ta" ? "ta-IN" : _l === "hi" ? "hi-IN" : _l === "te" ? "te-IN" : "en-IN";
        u.rate = ttsRate;
        u.onend = resolve;
        u.onerror = resolve;
        window.speechSynthesis.speak(u);
      });
    }
  }

  async function playChapterAudio(ch) {
    stopBoardVoice();
    ttsStopFlag = false;
    ttsActive = true;
    const stEl = document.getElementById("gkdBdTtsStatus");
    const chunks = [];
    chunks.push({ idx: -1, text: `Chapter ${ch.num}: ${ch.title}. ${ch.summary || ""}` });
    (ch.sections || []).forEach((s, i) => {
      const pts = (s.points || []).slice(0, 5).join(". ");
      const txt = `${s.heading}. ${s.overview || ""} ${pts} ${(s.body || "").slice(0, 320)}`.trim();
      if (txt) chunks.push({ idx: i, text: txt });
    });
    const cards = Array.from(document.querySelectorAll(".gkd-bd-sec-card"));
    for (let k = 0; k < chunks.length; k++) {
      if (ttsStopFlag) break;
      const item = chunks[k];
      cards.forEach((c, ci) => c.classList.toggle("is-speaking", ci === item.idx));
      if (stEl) stEl.textContent = t(`Reading part ${k + 1}/${chunks.length}…`, `பகுதி ${k + 1}/${chunks.length} வாசிக்கப்படுகிறது…`);
      await speakBoardChunk(item.text);
    }
    if (!ttsStopFlag && stEl) stEl.textContent = t("Finished reading chapter.", "இயல் வாசிப்பு நிறைவுற்றது.");
    ttsActive = false;
    cards.forEach((c) => c.classList.remove("is-speaking"));
  }

  async function askBoardTutor(board, clsObj, subj, ch, userPrompt) {
    const out = document.getElementById("gkdBdTutorOut");
    if (!out) return;
    out.style.display = "block";
    out.textContent = t("Thinking through this chapter…", "இந்த இயலை ஆராய்ந்து விளக்குகிறது…");
    const secDigest = (ch.sections || [])
      .slice(0, 5)
      .map((s) => `${s.heading}: ${s.overview || ""} ${(s.points || []).slice(0, 3).join("; ")}`)
      .join("\n");
    const excerptSnippet = (ch.textbookExcerpt || "").slice(0, 700);
    const fullPrompt = `You are a calm, clear Indian school teacher tutoring ${board.nameEn} Class ${clsObj.classNum} ${subj.subject}, Chapter ${ch.num}: "${ch.title}".\nChapter summary: ${ch.summary || ""}\nKey sections:\n${secDigest}\n${excerptSnippet ? `Textbook passage:\n${excerptSnippet}\n` : ""}\nStudent request: ${userPrompt}\nRespond clearly, accurately, and concisely with structured points (under 220 words).`;
    try {
      const resp = await fetch(AI_ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: fullPrompt,
          agentId: "l1",
          lang: curLang(),
          pageTitle: `${board.nameEn} Class ${clsObj.classNum} ${subj.subject} Ch.${ch.num}`,
        }),
      });
      if (resp.ok) {
        const data = await resp.json();
        const reply = (data.reply || data.answer || data.text || "").trim();
        if (reply) {
          out.textContent = reply;
          return;
        }
      }
    } catch {}
    out.textContent = `Chapter ${ch.num}: ${ch.title}\n\nSummary: ${ch.summary || ""}\n\nKey Takeaways:\n${(ch.sections || []).slice(0, 4).map((s, i) => `${i + 1}. ${s.heading} — ${s.overview || (s.points && s.points[0]) || ""}`).join("\n")}`;
  }

  const esc = (s) =>
    String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

  function getDoneSet() {
    try {
      return new Set(JSON.parse(localStorage.getItem(DONE_KEY) || "[]"));
    } catch {
      return new Set();
    }
  }
  function saveDoneSet(set) {
    try {
      localStorage.setItem(DONE_KEY, JSON.stringify([...set]));
    } catch {}
  }

  const BOARD_I18N_CACHE = {};
  const BOARD_I18N_PROMISE = {};

  function curLang() {
    const l = document.documentElement.dataset.lang || "en";
    return (l === "ta" || l === "hi" || l === "te") ? l : "en";
  }
  function isTa() {
    return curLang() === "ta";
  }
  function ensureBoardI18n(lang) {
    if (lang === "en") return Promise.resolve({});
    if (BOARD_I18N_CACHE[lang]) return Promise.resolve(BOARD_I18N_CACHE[lang]);
    if (BOARD_I18N_PROMISE[lang]) return BOARD_I18N_PROMISE[lang];
    BOARD_I18N_PROMISE[lang] = fetch(`${ROOT}/data/boards/i18n_${lang}.json?v=24.0`)
      .then((r) => (r.ok ? r.json() : {}))
      .then((d) => {
        BOARD_I18N_CACHE[lang] = d || {};
        return BOARD_I18N_CACHE[lang];
      })
      .catch(() => {
        BOARD_I18N_CACHE[lang] = {};
        return {};
      });
    return BOARD_I18N_PROMISE[lang];
  }
  function trTxt(s) {
    if (!s || typeof s !== "string") return s || "";
    const l = curLang();
    if (l === "en") return s;
    const tbl = BOARD_I18N_CACHE[l];
    if (tbl) {
      const k = s.trim();
      if (tbl[k]) return tbl[k];
    }
    return s;
  }
  function t(en, ta, hi, te) {
    if (window.VWA_TR) return window.VWA_TR(en, ta, hi, te);
    const l = curLang();
    if (l === "ta" && ta) return ta;
    if (l === "hi" && hi) return hi;
    if (l === "te" && te) return te;
    const rt = window.__GKD_I18N__ && window.__GKD_I18N__[en];
    if (rt && rt[l]) return rt[l];
    return en;
  }

  function readUrlState() {
    const p = new URLSearchParams(location.search);
    const b = p.get("board");
    const c = parseInt(p.get("class") || "", 10);
    const s = p.get("subject");
    const ch = parseInt(p.get("ch") || "", 10);
    if (b) state.boardId = b;
    if (c >= 1 && c <= 12) state.classNum = c;
    state.subjectSlug = s || null;
    state.chapterNum = ch >= 1 ? ch : null;
  }

  function pushUrlState(replace = false) {
    const p = new URLSearchParams();
    p.set("board", state.boardId);
    p.set("class", String(state.classNum));
    if (state.subjectSlug) p.set("subject", state.subjectSlug);
    if (state.chapterNum) p.set("ch", String(state.chapterNum));
    const url = `${location.pathname}?${p.toString()}`;
    try {
      if (replace) history.replaceState(null, "", url);
      else history.pushState(null, "", url);
    } catch {}
  }

  async function loadBoard(boardId) {
    if (cache.has(boardId)) return cache.get(boardId);
    const meta = (catalog.boards || []).find((b) => b.id === boardId) || catalog.boards[0];
    const resp = await fetch(`${ROOT}/${meta.dataFile}?v=14.0`);
    if (!resp.ok) throw new Error(`Failed to load ${meta.dataFile}`);
    const data = await resp.json();
    cache.set(meta.id, data);
    return data;
  }

  function sourceBadge(srcType) {
    if (srcType === "ncert_pdf_blueprint")
      return `<span class="gkd-bd-pill red">✦ ${t("NCERT Textbook + Study Guide", "NCERT பாடநூல் + விளக்கம்")}</span>`;
    if (srcType === "tnscert_pdf_blueprint")
      return `<span class="gkd-bd-pill red">✦ ${t("TNSCERT Samacheer + Study Guide", "சமச்சீர் பாடநூல் + விளக்கம்")}</span>`;
    if (srcType === "structured_blueprint" || srcType === "cbse_script")
      return `<span class="gkd-bd-pill red">✦ ${t("Full Classroom Study Edition", "முழு வகுப்பறைப் பாடம்")}</span>`;
    return `<span class="gkd-bd-pill">📖 ${t("Local Web Textbook", "உள்ளூர் வலைப் பாடநூல்")}</span>`;
  }

  function saveLastStudy(title) {
    try {
      localStorage.setItem(
        "gkd_last_study_v1",
        JSON.stringify({
          url: location.pathname + location.search,
          title: title.slice(0, 68),
          ts: Date.now(),
        })
      );
    } catch {}
  }

  function updateHeroCounters() {
    const elTotal = document.getElementById("gkdBoardsTotalChapters");
    const elRich = document.getElementById("gkdBoardsRichCount");
    if (elTotal && catalog) elTotal.textContent = `${catalog.totalChapters.toLocaleString()}+ ${t("Chapters", "இயல்கள்")}`;
    if (elRich && catalog)
      elRich.textContent = `${catalog.ingestedBlueprints} ${t("Deep Textbook Editions", "முழு பாடநூல் இயல்கள்")}`;
  }

  async function render() {
    if (!catalog) return;
    const l = curLang();
    const [board] = await Promise.all([loadBoard(state.boardId), ensureBoardI18n(l)]);
    const clsObj =
      (board.classes || []).find((c) => c.classNum === state.classNum) || board.classes[0];
    const doneSet = getDoneSet();

    // Board Selector Tabs
    const tabsHtml = (catalog.boards || [])
      .map(
        (b) => `
      <button type="button" class="gkd-bd-tab${b.id === board.id ? " active" : ""}" data-select-board="${esc(b.id)}">
        ${esc(t(b.nameEn, b.nameTa, b.nameHi, b.nameTe))}
        <span style="opacity:0.78;font-weight:600;margin-left:5px;font-size:0.76rem;">(${b.totalChapters})</span>
      </button>`
      )
      .join("");

    // Class 1–12 Selector Pills
    const classPillsHtml = (board.classes || [])
      .map(
        (c) => `
      <button type="button" class="gkd-bd-class-btn${c.classNum === clsObj.classNum ? " active" : ""}" data-select-class="${c.classNum}">
        ${t(`Class ${c.classNum}`, `வகுப்பு ${c.classNum}`)}
      </button>`
      )
      .join("");

    // Check if we are in Chapter Reader Mode
    let activeSubj = null;
    let activeCh = null;
    if (state.subjectSlug) {
      activeSubj = (clsObj.subjects || []).find((s) => s.slug === state.subjectSlug) || null;
      if (activeSubj) {
        activeCh =
          activeSubj.chapters.find((ch) => ch.num === state.chapterNum) ||
          activeSubj.chapters[0] ||
          null;
      }
    }

    let mainBodyHtml = "";
    document.body.classList.toggle("gkd-boards-reading", Boolean(activeSubj && activeCh));

    if (activeSubj && activeCh) {
      // === FULL LOCAL WEB-MODE CHAPTER READER ===
      const chIdx = activeSubj.chapters.findIndex((c) => c.num === activeCh.num);
      const prevCh = chIdx > 0 ? activeSubj.chapters[chIdx - 1] : null;
      const nextCh = chIdx >= 0 && chIdx < activeSubj.chapters.length - 1 ? activeSubj.chapters[chIdx + 1] : null;
      const isDone = doneSet.has(activeCh.id);

      saveLastStudy(`${board.nameEn} Class ${clsObj.classNum} · ${activeSubj.subject}: Ch.${activeCh.num} ${activeCh.title}`);

      const tocHtml = activeSubj.chapters
        .map((ch) => {
          const dMark = doneSet.has(ch.id) ? "✓" : "";
          return `
          <button type="button" class="gkd-bd-toc-item${ch.num === activeCh.num ? " active" : ""}" data-open-ch="${esc(activeSubj.slug)}::${ch.num}">
            <span><strong>Ch.${ch.num}</strong> ${esc(ch.title)}</span>
            <span style="font-size:0.72rem;opacity:0.85;">${dMark || `${ch.readMins}m`}</span>
          </button>`;
        })
        .join("");

      const pairsHtml =
        activeCh.conceptPairs && activeCh.conceptPairs.length
          ? `<div style="display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 18px;">
              ${activeCh.conceptPairs
                .map(
                  (p) =>
                    `<span class="gkd-bd-pill"><strong>${esc(trTxt(p[0]))}</strong> ↔ <strong>${esc(trTxt(p[1]))}</strong></span>`
                )
                .join("")}
            </div>`
          : "";

      const sectionsHtml = (activeCh.sections || [])
        .map((s) => {
          const pts =
            s.points && s.points.length
              ? `<ul style="margin:8px 0 10px 18px;padding:0;color:#1E293B;line-height:1.68;font-size:0.93rem;">
                  ${s.points.map((pt) => `<li style="margin-bottom:5px;">${esc(trTxt(pt))}</li>`).join("")}
                </ul>`
              : "";
          const fms =
            s.formulas && s.formulas.length
              ? `<div class="gkd-bd-formula-box">${s.formulas.map((f) => esc(f)).join("\n")}</div>`
              : "";
          const bodyParas = (s.body || "")
            .split(/\n+/)
            .filter(Boolean)
            .map((p) => `<p>${esc(trTxt(p))}</p>`)
            .join("");
          return `
          <div class="gkd-bd-sec-card">
            <h3>${esc(trTxt(s.heading))}</h3>
            ${s.overview ? `<p style="font-weight:600;color:#0F172A;">${esc(trTxt(s.overview))}</p>` : ""}
            ${fms}
            ${pts}
            ${bodyParas}
          </div>`;
        })
        .join("");

      const excerptHtml = activeCh.textbookExcerpt
        ? `<details class="gkd-bd-textbook-excerpt" open>
            <summary>📘 ${t("Official Textbook Reading Passage (100% Local Web Text)", "அதிகாரப்பூர்வ பாடநூல் வாசிப்புப் பகுதி (உள்ளூர் வலைப் பதிப்பு)")} — ${esc(activeCh.pages)}</summary>
            <div style="margin-top:12px;white-space:pre-line;">${esc(trTxt(activeCh.textbookExcerpt))}</div>
          </details>`
        : "";

      const workedHtml = activeCh.workedExample
        ? `<div class="gkd-bd-sec-card" style="border-left-color:#E63222;background:#FFFDFC;">
            <h3 style="color:#C82517;">✎ ${esc(trTxt(activeCh.workedExample.prompt))}</h3>
            <p style="white-space:pre-line;margin:0;">${esc(trTxt(activeCh.workedExample.solution))}</p>
          </div>`
        : "";

      const qaHtml =
        activeCh.practiceQA && activeCh.practiceQA.length
          ? `<div style="margin-top:22px;">
              <h3 style="margin:0 0 10px;font-size:1.05rem;color:#0F766E;">✦ ${t("Self-Check Practice Q&A (Click to Reveal)", "சுயமதிப்பீட்டுப் பயிற்சி வினா-விடை")}</h3>
              ${activeCh.practiceQA
                .map(
                  (qa, idx) => `
                <details class="gkd-bd-qa-item">
                  <summary>Q${idx + 1}. ${esc(trTxt(qa.q))}</summary>
                  <div class="gkd-bd-qa-ans">${esc(trTxt(qa.a))}</div>
                </details>`
                )
                .join("")}
            </div>`
          : "";

      mainBodyHtml = `
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;">
          <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" data-back-subjects="1">
            ← ${t(`All Class ${clsObj.classNum} Subjects`, `வகுப்பு ${clsObj.classNum} அனைத்துப் பாடங்கள்`)}
          </button>
          <div style="font-size:0.82rem;color:#475569;">
            <strong>${esc(t(board.nameEn, board.nameTa, board.nameHi, board.nameTe))}</strong> · ${t(`Class ${clsObj.classNum}`, `வகுப்பு ${clsObj.classNum}`, `कक्षा ${clsObj.classNum}`, `${clsObj.classNum}వ తరగతి`)} · <strong>${esc(activeSubj.subject)}</strong>
          </div>
        </div>

        <div class="gkd-bd-reader">
          <aside class="gkd-bd-toc" aria-label="Chapter Table of Contents">
            <h4>${esc(trTxt(activeSubj.subject))} · ${activeSubj.chapters.length} ${t("Chapters", "இயல்கள்")}</h4>
            <div style="font-size:0.75rem;color:#475569;margin-bottom:10px;">${esc(trTxt(activeSubj.textbook))}</div>
            ${tocHtml}
          </aside>

          <article class="gkd-bd-article">
            <div class="gkd-bd-art-head">
              <div>
                <div class="gkd-bd-badge-row">
                  ${sourceBadge(activeCh.sourceType)}
                  <span class="gkd-bd-pill">⏱ ${activeCh.readMins} ${t("min read", "நிமிடம்")}</span>
                  <span class="gkd-bd-pill">${esc(activeCh.pages)}</span>
                </div>
                <h2 class="gkd-bd-art-title">${t("Chapter", "இயல்")} ${activeCh.num}: ${esc(trTxt(activeCh.title))}</h2>
                <p style="margin:6px 0 0;color:#475569;font-size:0.94rem;line-height:1.58;">${esc(trTxt(activeCh.summary))}</p>
              </div>
              <div style="display:flex;gap:8px;flex-wrap:wrap;">
                <button type="button" class="vwa-btn vwa-btn-sm ${isDone ? "vwa-btn-primary" : "vwa-btn-outline"}" data-toggle-done="${esc(activeCh.id)}">
                  ${isDone ? "✓ " + t("Completed", "முடிந்தது") : "○ " + t("Mark Complete", "முடிந்ததாகக் குறி")}
                </button>
                <button type="button" class="vwa-btn vwa-btn-sm vwa-btn-primary" data-ask-chapter="${esc(`${board.nameEn} Class ${clsObj.classNum} ${activeSubj.subject} — Chapter ${activeCh.num}: ${activeCh.title}`)}" data-ask-board="${esc(board.id)}" data-ask-grade="${clsObj.classNum}" data-ask-subject="${esc(activeSubj.slug)}" data-ask-chnum="${activeCh.num}">
                  🪷 ${(() => {
                    if (window.GKD_BOARDS_GURU && clsObj.classNum >= 6) {
                      const ch = window.GKD_BOARDS_GURU.findChair(board.id, clsObj.classNum, activeSubj.slug);
                      const g = ch && window.GKD_BOARDS_GURU.lookupGuru(ch.guruId);
                      if (g) return t(`Ask ${window.GKD_BOARDS_GURU.guruDisplayName(g)}`, `${window.GKD_BOARDS_GURU.guruDisplayName(g)} இடம் கேள்`);
                    }
                    return t("Ask Guru", "குருவிடம் கேள்");
                  })()}
                </button>
              </div>
            </div>

            ${pairsHtml}

            <!-- Chapter Voice Narration & Chapter-Aware AI Study Tutor Studio -->
            <div class="gkd-bd-studio-bar">
              <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
                <button type="button" id="gkdBdTtsPlay" class="vwa-btn vwa-btn-crimson vwa-btn-sm">▶ ${t("Listen to Chapter", "இயலைக் கேளுங்கள்")}</button>
                <button type="button" id="gkdBdTtsStop" class="vwa-btn vwa-btn-outline vwa-btn-sm">⏹ ${t("Stop", "நிறுத்து")}</button>
                <select id="gkdBdTtsSpeed" aria-label="Narration Speed" style="padding:5px 8px;border-radius:8px;border:1px solid #CBD5E1;font-size:0.78rem;font-weight:700;background:#FFFFFF;color:#1E293B;">
                  <option value="0.85">0.85× ${t("Calm", "நிதானம்")}</option>
                  <option value="1.0" selected>1.0× ${t("Normal", "சாதாரணம்")}</option>
                  <option value="1.15">1.15× ${t("Brisk", "வேகம்")}</option>
                </select>
                <span id="gkdBdTtsStatus" style="font-size:0.78rem;font-weight:700;color:#1D4ED8;"></span>
              </div>
              <div style="font-size:0.76rem;color:#475569;font-weight:600;">
                🎧 ${t("Chapter Narration + Grounded AI Study Tutor", "இயல் ஒலி வாசிப்பு + பாட AI ஆசிரியர்")}
              </div>
            </div>

            <div class="gkd-bd-tutor-box">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:10px;">
                <strong style="font-size:0.88rem;color:#1E1B4B;">🪷 ${t(`Chapter ${activeCh.num} AI Study Tutor`, `இயல் ${activeCh.num} AI பாட ஆசிரியர்`)}</strong>
                <div style="display:flex;gap:6px;flex-wrap:wrap;">
                  <button type="button" class="vwa-pill" data-bd-q="Explain this chapter simply in 5 easy bullet points with one everyday example.">${t("Explain Simply", "எளிய விளக்கம்")}</button>
                  <button type="button" class="vwa-pill" data-bd-q="List the most important definitions, laws, or formulas to memorize from this chapter.">${t("Key Formulas & Terms", "முக்கிய சூத்திரங்கள்")}</button>
                  <button type="button" class="vwa-pill" data-bd-q="Write one model 5-mark exam question and a clean point-by-point full-score answer for this chapter.">${t("5-Mark Exam Answer", "5-மதிப்பெண் மாதிரி விடை")}</button>
                </div>
              </div>
              <form id="gkdBdTutorForm" style="display:flex;gap:8px;flex-wrap:wrap;">
                <input id="gkdBdTutorInput" type="text" placeholder="${esc(t(`Ask any doubt about "${activeCh.title}"…`, `"${activeCh.title}" குறித்து எந்தச் சந்தேகமும் கேளுங்கள்…`))}" style="flex:1 1 240px;padding:9px 12px;border-radius:10px;border:1px solid #CBD5E1;font-size:0.88rem;background:#FFFFFF;color:#0F172A;">
                <button type="submit" class="vwa-btn vwa-btn-primary vwa-btn-sm">${t("Ask Tutor", "கேள்")}</button>
              </form>
              <div id="gkdBdTutorOut" style="display:none;margin-top:12px;padding:14px 16px;border-radius:10px;background:#FFFFFF;border:1px solid #CBD5E1;border-left:4px solid #1D4ED8;font-size:0.89rem;line-height:1.68;color:#1E293B;white-space:pre-line;"></div>
            </div>

            ${sectionsHtml}
            ${excerptHtml}
            ${workedHtml}
            ${qaHtml}

            <div class="gkd-bd-nav-foot">
              <div>
                ${
                  prevCh
                    ? `<button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" data-open-ch="${esc(activeSubj.slug)}::${prevCh.num}">← Ch.${prevCh.num}: ${esc(prevCh.title.slice(0, 32))}</button>`
                    : `<span style="font-size:0.8rem;color:#64748B;">${t("First Chapter", "முதல் இயல்")}</span>`
                }
              </div>
              <span style="font-size:0.76rem;color:#64748B;">${t("Tip: Press [ or ] to switch chapters", "குறிப்பு: [ அல்லது ] அழுத்தி இயல் மாறலாம்")}</span>
              <div>
                ${
                  nextCh
                    ? `<button type="button" class="vwa-btn vwa-btn-primary vwa-btn-sm" data-open-ch="${esc(activeSubj.slug)}::${nextCh.num}">Ch.${nextCh.num}: ${esc(nextCh.title.slice(0, 32))} →</button>`
                    : `<span style="font-size:0.8rem;color:#0F766E;font-weight:700;">✦ ${t("Subject Completed!", "பாடம் நிறைவுற்றது!")}</span>`
                }
              </div>
            </div>
          </article>
        </div>`;
    } else {
      // === SUBJECT SHELF FOR SELECTED BOARD + CLASS ===
      const q = state.query.trim().toLowerCase();
      const subjects = clsObj.subjects || [];
      const cardsHtml = subjects
        .map((s) => {
          const matchingChs = q
            ? s.chapters.filter(
                (ch) =>
                  ch.title.toLowerCase().includes(q) ||
                  s.subject.toLowerCase().includes(q) ||
                  (ch.summary || "").toLowerCase().includes(q)
              )
            : s.chapters;
          if (q && !matchingChs.length) return "";
          const doneInSubj = s.chapters.filter((ch) => doneSet.has(ch.id)).length;
          return `
          <article class="gkd-bd-subj-card${s.richCount > 0 ? " rich-source" : ""}">
            <div class="gkd-bd-badge-row">
              <span class="gkd-bd-pill">${t(`Class ${clsObj.classNum}`, `வகுப்பு ${clsObj.classNum}`)}</span>
              ${
                s.richCount > 0
                  ? `<span class="gkd-bd-pill red">✦ ${s.richCount} ${t("Deep Textbook Editions", "முழு பாடநூல் இயல்கள்")}</span>`
                  : `<span class="gkd-bd-pill">📖 ${s.chapterCount} ${t("Web Chapters", "வலை இயல்கள்")}</span>`
              }
              ${doneInSubj > 0 ? `<span class="gkd-bd-pill">✓ ${doneInSubj}/${s.chapterCount}</span>` : ""}
            </div>
            <div>
              <h3 class="vwa-h3" style="margin:2px 0 3px;font-size:1.12rem;">${esc(s.subject)}</h3>
              <div style="font-size:0.78rem;color:#475569;">${esc(s.textbook)}</div>
              ${window.GKD_BOARDS_GURU ? window.GKD_BOARDS_GURU.renderSubjectGuruStrip(board.id, clsObj.classNum, s.slug) : ""}
            </div>
            <div class="gkd-bd-ch-list">
              ${matchingChs
                .map((ch) => {
                  const isD = doneSet.has(ch.id);
                  const star =
                    ch.sourceType === "ncert_pdf_blueprint" || ch.sourceType === "tnscert_pdf_blueprint"
                      ? "★ "
                      : "";
                  return `
                  <button type="button" class="gkd-bd-ch-btn${isD ? " done" : ""}" data-open-ch="${esc(s.slug)}::${ch.num}">
                    <span><strong>Ch.${ch.num}</strong> ${star}${esc(ch.title)}</span>
                    <span class="gkd-bd-ch-meta">${isD ? "✓" : `${ch.readMins}m →`}</span>
                  </button>`;
                })
                .join("")}
            </div>
          </article>`;
        })
        .filter(Boolean)
        .join("");

      const councilBannerHtml =
        window.GKD_BOARDS_GURU && clsObj.classNum >= 6
          ? window.GKD_BOARDS_GURU.renderCouncilBanner(clsObj.classNum)
          : "";

      mainBodyHtml =
        councilBannerHtml +
        (cardsHtml ||
          `<div class="vwa-card" style="text-align:center;padding:32px;">
          <p style="margin:0;color:#475569;">${t("No chapters matched your search in this class. Clear the filter or pick another Class 1–12 above.", "இந்த வகுப்பில் தேடலுக்குப் பொருந்தும் இயல்கள் இல்லை.")}</p>
        </div>`);
    }

    // Complete Board Directory Cards (clickable Class 1..12 pills!)
    const directoryHtml = !activeCh
      ? `
      <div style="margin-top:18px;padding-top:26px;border-top:1.5px solid #DCEEEB;">
        <div class="vwa-section-head" style="margin-bottom:18px;">
          <div>
            <div class="vwa-eyebrow">${t("All 6 Indian Board Groups · 100% Local Web Books", "6 இந்திய வாரியக் குழுக்கள் · 100% உள்ளூர் வலைப் பாடநூல்கள்")}</div>
            <h2 class="vwa-h2" style="margin:4px 0 0;">${t("Jump Directly to Any Board & Class", "எந்த வாரியம் & வகுப்பிற்கும் நேரடியாகச் செல்லவும்")}</h2>
          </div>
        </div>
        <div class="vwa-boards-grid">
          ${(catalog.boards || [])
            .map(
              (b) => `
            <article class="vwa-board-card${b.featured ? " featured" : ""}">
              <span class="vwa-board-status">✓ ${b.totalChapters} ${t("Local Web Chapters Live", "உள்ளூர் வலை இயல்கள் தயார்")}</span>
              <h3 class="vwa-h3" style="margin:2px 0 0;">${esc(t(b.nameEn, b.nameTa, b.nameHi, b.nameTe))}</h3>
              <p style="margin:0;font-size:0.88rem;color:var(--ink-2);line-height:1.56;">${esc(t(b.taglineEn, b.taglineTa, b.taglineHi, b.taglineTe))}</p>
              <div class="vwa-class-pills">
                ${Array.from({ length: 12 }, (_, i) => i + 1)
                  .map(
                    (c) =>
                      `<button type="button" class="vwa-class-pill${b.id === board.id && c === clsObj.classNum ? " active" : ""}" data-jump-bc="${esc(b.id)}::${c}" style="cursor:pointer;">${t(`Class ${c}`, `வகுப்பு ${c}`)}</button>`
                  )
                  .join("")}
              </div>
              <div style="margin-top:auto;padding-top:12px;border-top:1px solid #DCEEEB;font-size:0.78rem;font-weight:700;color:#0F766E;">
                ${esc(b.region)} · ${b.totalSubjects} ${t("Grade-Subject Books", "வகுப்புப் பாடநூல்கள்")} ${b.richTextbookChapters ? `· ★ ${b.richTextbookChapters} ${t("Official PDF Deep Editions", "அதிகாரப்பூர்வ பாடநூல் பதிப்புகள்")}` : ""}
              </div>
            </article>`
            )
            .join("")}
        </div>
      </div>`
      : "";

    mount.innerHTML = `
      <div class="gkd-bd-shell">
        <div class="gkd-bd-tabs" role="tablist" aria-label="Indian Education Boards">${tabsHtml}</div>
        <div class="gkd-bd-toolbar">
          <div class="gkd-bd-class-strip" role="group" aria-label="Choose Class 1 to 12">
            <span style="font-size:0.76rem;font-weight:800;color:#0F766E;text-transform:uppercase;letter-spacing:0.05em;margin-right:4px;">${t("Class:", "வகுப்பு:")}</span>
            ${classPillsHtml}
          </div>
          ${
            !activeCh
              ? `<input type="search" id="gkdBoardsSearchInput" class="gkd-bd-search" value="${esc(state.query)}" placeholder="${esc(t(`Filter Class ${clsObj.classNum} subjects or chapters…`, `வகுப்பு ${clsObj.classNum} பாடங்களைத் தேடுக…`))}" aria-label="Filter chapters">`
              : ""
          }
        </div>
        ${mainBodyHtml}
        ${directoryHtml}
      </div>`;

    bindEvents(board, clsObj, activeSubj, activeCh);
  }

  function bindEvents(board, clsObj, activeSubj, activeCh) {
    stopBoardVoice();
    const ttsPlay = document.getElementById("gkdBdTtsPlay");
    if (ttsPlay && activeCh) ttsPlay.onclick = () => playChapterAudio(activeCh);
    const ttsStop = document.getElementById("gkdBdTtsStop");
    if (ttsStop) ttsStop.onclick = stopBoardVoice;
    const ttsSpeed = document.getElementById("gkdBdTtsSpeed");
    if (ttsSpeed) {
      ttsSpeed.value = String(ttsRate);
      ttsSpeed.onchange = () => {
        ttsRate = parseFloat(ttsSpeed.value) || 1.0;
        if (ttsAudio) ttsAudio.playbackRate = ttsRate;
      };
    }
    if (activeSubj && activeCh) {
      mount.querySelectorAll("[data-bd-q]").forEach((btn) => {
        btn.onclick = () => askBoardTutor(board, clsObj, activeSubj, activeCh, btn.dataset.bdQ);
      });
      const tForm = document.getElementById("gkdBdTutorForm");
      if (tForm) {
        tForm.onsubmit = (ev) => {
          ev.preventDefault();
          const inp = document.getElementById("gkdBdTutorInput");
          const q = (inp && inp.value || "").trim();
          if (!q) return;
          askBoardTutor(board, clsObj, activeSubj, activeCh, q);
        };
      }
    }
    mount.querySelectorAll("[data-select-board]").forEach((btn) => {
      btn.onclick = () => {
        state.boardId = btn.dataset.selectBoard;
        state.subjectSlug = null;
        state.chapterNum = null;
        state.query = "";
        pushUrlState();
        render();
      };
    });
    mount.querySelectorAll("[data-select-class]").forEach((btn) => {
      btn.onclick = () => {
        state.classNum = parseInt(btn.dataset.selectClass, 10) || 10;
        state.subjectSlug = null;
        state.chapterNum = null;
        state.query = "";
        pushUrlState();
        render();
      };
    });
    mount.querySelectorAll("[data-jump-bc]").forEach((btn) => {
      btn.onclick = () => {
        const [bid, c] = btn.dataset.jumpBc.split("::");
        state.boardId = bid;
        state.classNum = parseInt(c, 10) || 10;
        state.subjectSlug = null;
        state.chapterNum = null;
        state.query = "";
        pushUrlState();
        render().then(() => {
          mount.scrollIntoView({ behavior: "smooth", block: "start" });
        });
      };
    });
    mount.querySelectorAll("[data-open-ch]").forEach((btn) => {
      btn.onclick = () => {
        const [slug, num] = btn.dataset.openCh.split("::");
        state.subjectSlug = slug;
        state.chapterNum = parseInt(num, 10) || 1;
        pushUrlState();
        render().then(() => {
          mount.scrollIntoView({ behavior: "smooth", block: "start" });
        });
      };
    });
    mount.querySelectorAll("[data-back-subjects]").forEach((btn) => {
      btn.onclick = () => {
        state.subjectSlug = null;
        state.chapterNum = null;
        pushUrlState();
        render();
      };
    });
    mount.querySelectorAll("[data-toggle-done]").forEach((btn) => {
      btn.onclick = () => {
        const id = btn.dataset.toggleDone;
        const set = getDoneSet();
        if (set.has(id)) set.delete(id);
        else set.add(id);
        saveDoneSet(set);
        render();
      };
    });
    mount.querySelectorAll("[data-open-guru-chair]").forEach((btn) => {
      btn.onclick = () => {
        const [bid, gr, slug] = btn.dataset.openGuruChair.split("::");
        if (window.GKD_BOARDS_GURU) {
          window.GKD_BOARDS_GURU.openChair({
            boardId: bid,
            grade: parseInt(gr, 10) || 10,
            subjectSlug: slug,
          });
        }
      };
    });
    mount.querySelectorAll("[data-ask-chapter]").forEach((btn) => {
      btn.onclick = () => {
        const gradeNum = parseInt(btn.dataset.askGrade || "", 10) || state.classNum;
        if (window.GKD_BOARDS_GURU && gradeNum >= 6 && btn.dataset.askBoard && btn.dataset.askSubject) {
          window.GKD_BOARDS_GURU.openChair({
            boardId: btn.dataset.askBoard,
            grade: gradeNum,
            subjectSlug: btn.dataset.askSubject,
            chapterNum: parseInt(btn.dataset.askChnum || "", 10) || null,
          });
          return;
        }
        const topic = btn.dataset.askChapter;
        const fab = document.getElementById("gkdFabOpen");
        if (fab) fab.click();
        setTimeout(() => {
          const inp = document.getElementById("gkdAskInput") || document.getElementById("gkdInlineInput");
          if (inp) {
            inp.value = `Explain key concepts & exam tips for ${topic}`;
            inp.focus();
          }
        }, 120);
      };
    });
    const searchEl = document.getElementById("gkdBoardsSearchInput");
    if (searchEl) {
      searchEl.oninput = () => {
        state.query = searchEl.value;
        const pos = searchEl.selectionStart || state.query.length;
        render().then(() => {
          const nextEl = document.getElementById("gkdBoardsSearchInput");
          if (nextEl) {
            nextEl.focus();
            nextEl.setSelectionRange(pos, pos);
          }
        });
      };
    }

    // Store active chapter navigation for keyboard [ / ]
    window.__GKD_BOARDS_NAV__ = activeSubj && activeCh ? { activeSubj, activeCh } : null;
  }

  document.addEventListener("keydown", (ev) => {
    const ctx = window.__GKD_BOARDS_NAV__;
    if (!ctx) return;
    const tag = (ev.target && ev.target.tagName) || "";
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(tag)) return;
    const idx = ctx.activeSubj.chapters.findIndex((c) => c.num === ctx.activeCh.num);
    if (ev.key === "[" && idx > 0) {
      ev.preventDefault();
      state.chapterNum = ctx.activeSubj.chapters[idx - 1].num;
      pushUrlState();
      render();
    } else if (ev.key === "]" && idx >= 0 && idx < ctx.activeSubj.chapters.length - 1) {
      ev.preventDefault();
      state.chapterNum = ctx.activeSubj.chapters[idx + 1].num;
      pushUrlState();
      render();
    }
  });

  window.addEventListener("popstate", () => {
    readUrlState();
    render();
  });
  window.addEventListener("vwa:lang-changed", () => { updateHeroCounters(); render(); });
  window.addEventListener("vwa:i18n-ready", () => { updateHeroCounters(); render(); });

  async function init() {
    readUrlState();
    try {
      const [resp] = await Promise.all([
        fetch(`${ROOT}/data/boards/catalog.json?v=14.0`),
        window.GKD_BOARDS_GURU ? window.GKD_BOARDS_GURU.init().catch(() => null) : Promise.resolve(null),
      ]);
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      catalog = await resp.json();
      if (window.GKD_BOARDS_GURU && window.GKD_BOARDS_GURU.setJumpChapterHandler) {
        window.GKD_BOARDS_GURU.setJumpChapterHandler((bid, gr, slug, chNum) => {
          state.boardId = bid;
          state.classNum = Number(gr) || 10;
          state.subjectSlug = slug;
          state.chapterNum = Number(chNum) || 1;
          pushUrlState();
          render().then(() => {
            mount.scrollIntoView({ behavior: "smooth", block: "start" });
          });
        });
      }
      updateHeroCounters();
      await render();
    } catch (err) {
      mount.innerHTML = `<div class="vwa-card" style="color:#C82517;">Unable to load local Indian Education Boards catalog (${esc(err.message)}).</div>`;
    }
  }

  init();
})();
