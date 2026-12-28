/**
 * Guru Kula Desam (https://gurukuladesam.org/boards/)
 * Dedicated Grade 6–12 Rishi & Matha Local SLM Guru Classroom UI (v1.0)
 *
 * Features:
 *   - 18-Guru Faculty Council (11 Rishis [Intelligent Mind] + 7 Annai Saptha Mathar [Emotional Mind])
 *   - Dedicated Board × Grade (6–12) × Subject Chair Drawer with Text Mode default
 *   - 14-Language Selector (English + 13 Indian languages) + auto-script detection
 *   - NotebookLM-style clickable chapter citations jumping directly to /boards/ chapters
 *   - Deterministic STEM/Commerce symbolic verification proof cards (zero-hallucination badge)
 *   - Compassionate Rishi ↔ Matha emotional handoff banner (Annai Samundi / Kaumari)
 *   - Zero-Frontier Engine selector: Open-Weight Server SLM (Default) · On-Device WebGPU SLM · Offline Brain Mode
 *   - Private Local Mastery Memory (localStorage + IndexedDB) + future local Voice Bridge slot
 */
(() => {
  "use strict";
  if (window.__GKD_BOARDS_GURU_CLASSROOM__) return;
  window.__GKD_BOARDS_GURU_CLASSROOM__ = true;

  const ROOT = (window.VWA_ROOT || "..").replace(/\/+$/, "");
  let registry = null;
  let activeChair = null;
  let activeBrain = null;
  let activeChapterNum = null;
  let activeLang = "auto";
  let engineMode = "server_slm"; // "server_slm" (Self-Owned Open-Weight Free) | "webgpu" | "offline"
  let activeHandoff = null;
  let isBusy = false;
  let onJumpChapterCb = null;

  const esc = (s) =>
    String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

  function siteLang() {
    const l = document.documentElement.dataset.lang || "en";
    return l === "ta" || l === "hi" || l === "te" ? l : "en";
  }

  function guruDisplayName(g) {
    if (!g) return "Maharishi Vasishtar";
    const l = siteLang();
    if (l === "ta") return g.nameTa || (g.name && g.name.ta) || g.nameEn || g.guruName;
    if (l === "hi") return g.nameHi || (g.name && g.name.hi) || g.nameEn || g.guruName;
    if (l === "te") return g.nameTe || (g.name && g.name.te) || g.nameEn || g.guruName;
    return g.nameEn || (g.name && g.name.en) || g.guruName || "Maharishi Vasishtar";
  }

  function lookupGuru(guruId) {
    if (!registry || !Array.isArray(registry.gurus)) return null;
    return registry.gurus.find((g) => g.id === guruId) || null;
  }

  const BOARD_ID_ALIASES = {
    pan_india: "pan_india_states",
    nios: "nios_bridge",
  };

  function normalizeBoardId(boardId) {
    const raw = String(boardId || "cbse").trim().toLowerCase();
    return BOARD_ID_ALIASES[raw] || raw || "cbse";
  }

  function lookupBoardInfo(boardId) {
    const id = normalizeBoardId(boardId);
    if (registry && Array.isArray(registry.boards)) {
      const hit = registry.boards.find((b) => b && b.id === id);
      if (hit) return hit;
    }
    const fallbacks = {
      cbse: { id: "cbse", nameEn: "CBSE / NCERT", nameTa: "சி.பி.எஸ்.இ / NCERT" },
      tn_samacheer: { id: "tn_samacheer", nameEn: "Tamil Nadu State Board (Samacheer Kalvi)", nameTa: "தமிழ்நாடு சமச்சீர் கல்வி வாரியம்" },
      icse: { id: "icse", nameEn: "ICSE / ISC (CISCE)", nameTa: "ஐ.சி.எஸ்.இ / ஐ.எஸ்.சி (CISCE)" },
      south_states: { id: "south_states", nameEn: "South Indian State Boards", nameTa: "தென்னிந்திய மாநில வாரியங்கள்" },
      pan_india_states: { id: "pan_india_states", nameEn: "Pan-India State Boards", nameTa: "பிற இந்திய மாநில வாரியங்கள்" },
      nios_bridge: { id: "nios_bridge", nameEn: "NIOS & International Bridge", nameTa: "NIOS & சர்வதேசப் பாடத்திட்டம்" },
    };
    return fallbacks[id] || { id, nameEn: id.toUpperCase(), nameTa: id.toUpperCase() };
  }

  function findBestChairForGuru(guruId, boardId, grade, subjectSlug) {
    if (!registry || !registry.chairs || !guruId) return null;
    const normBoard = normalizeBoardId(boardId);
    const normGrade = Number(grade) || 10;

    if (subjectSlug) {
      const explicit = findChair(normBoard, normGrade, subjectSlug);
      if (explicit && explicit.guruId === guruId) return explicit;
    }

    const matching = [];
    for (const [k, c] of Object.entries(registry.chairs)) {
      if (c && c.guruId === guruId) {
        matching.push(Object.assign({ chairId: k }, c));
      }
    }
    if (!matching.length) return null;

    // 1. Exact board + exact grade
    const exactBoth = matching.find((c) => c.boardId === normBoard && Number(c.grade) === normGrade);
    if (exactBoth) return exactBoth;

    // 2. Exact board, closest grade
    const sameBoard = matching
      .filter((c) => c.boardId === normBoard)
      .sort((a, b) => Math.abs(Number(a.grade) - normGrade) - Math.abs(Number(b.grade) - normGrade));
    if (sameBoard.length) return sameBoard[0];

    // 3. Any board, exact grade first, else closest grade
    matching.sort((a, b) => Math.abs(Number(a.grade) - normGrade) - Math.abs(Number(b.grade) - normGrade));
    return matching[0];
  }

  function buildVirtualBrainPack(guru, chair) {
    const boardLabel = chair.boardNameEn || chair.boardId.toUpperCase();
    const grade = Number(chair.grade) || 10;
    const subjects = Array.isArray(guru.subjects) && guru.subjects.length ? guru.subjects : [chair.subject || guru.role];
    const primarySubject = subjects[0] || guru.role;

    const starterMap = {
      "rishi-vasishtar": [
        `Design a balanced weekly ${boardLabel} Class ${grade} study roadmap connecting Maths, Science, and Languages.`,
        `How do concepts in ${boardLabel} Class ${grade} connect across subjects so I understand deeply instead of memorizing?`,
        `Which specialist Rishi or Annai Matha should I consult for my toughest Class ${grade} chapter, and how should I prepare?`,
        `Compare ${boardLabel} Class ${grade} exam weightage priorities and help me plan my next 14 days cleanly.`,
      ],
      "rishi-aryabhattar": [
        `Guide me step-by-step through Class ${grade} Statistics (Mean, Median, Mode & Standard Deviation) under ${boardLabel}.`,
        `Explain the intuitive difference between Probability, Permutations, and Data Distributions with a Class ${grade} example.`,
        `Give me a tricky Class ${grade} Applied Maths / Data Interpretation problem and verify my calculation steps.`,
        `How does classical Indian astronomy and trigonometry connect to Class ${grade} ${boardLabel} Mathematics?`,
      ],
      "rishi-agaththiyar": [
        `Explain Tamil Ilakkanam (எழுத்து, சொல், பொருள், யாப்பு, அணி) rules tested in ${boardLabel} Class ${grade} with clear examples.`,
        `Teach me Vallinam Migum & Miga Idangal (வல்லினம் மிகும் / மிகா இடங்கள்) and Sandhi rules so I never lose grammar marks.`,
        `Help me master active/passive voice, clauses, and error-spotting for ${boardLabel} Class ${grade} grammar exams.`,
        `Quiz me on 3 tricky Class ${grade} classical grammar & syntax rules and explain each correction cleanly.`,
      ],
      "matha-samundi": [
        `I feel anxious and overwhelmed before my ${boardLabel} Class ${grade} exams. Guide me through a 2-minute calm reset.`,
        `I keep thinking I am behind in my syllabus and might fail. Help me reframe this fear into one small 10-minute action.`,
        `Explain the psychology of exam stress and memory recall for Class ${grade} students in warm, practical steps.`,
        `Help me build a gentle pre-exam night routine so I enter the ${boardLabel} hall calm, clear, and steady.`,
      ],
      "matha-kaumari": [
        `Build a distraction-free 25-minute Pomodoro + Active Recall study routine for my ${boardLabel} Class ${grade} exams.`,
        `I struggle with phone distractions and procrastination while revising Class ${grade} chapters. Give me a guilt-free restart plan.`,
        `How should I structure NIOS / self-study TMA assignments and weekly revision checkpoints for Class ${grade}?`,
        `Create a practical 7-day exam-week revision timetable balancing tough subjects and rest for Class ${grade}.`,
      ],
      "matha-indhirani": [
        `How can I improve my expressive writing, speech delivery, and presentation clarity for ${boardLabel} Class ${grade}?`,
        `Guide me through Indian classical fine arts, music traditions, and cultural heritage topics with exam-ready notes.`,
        `How do ethics, aesthetics, and respectful communication strengthen both academic answers and daily character?`,
        `Give me a short reflective prompt on Indian heritage and help me craft a crisp, dignified Class ${grade} response.`,
      ],
      "matha-mahesuwari": [
        `Guide me through classical Indian philosophical schools and ethical reasoning relevant to Class ${grade} learners.`,
        `I am unsure about choosing my stream and long-term path after ${boardLabel} Class ${grade}. Help me reflect clearly.`,
        `How can timeless Vedic discernment (Viveka) help a Class ${grade} student balance ambition with inner peace?`,
        `Give me a thoughtful ethical dilemma to analyze step by step using calm, principled reasoning.`,
      ],
    };

    const starterPrompts = starterMap[guru.id] || [
      `Introduce the core foundations of ${primarySubject} for ${boardLabel} Class ${grade} step by step.`,
      `What are the most important habits and exam presentation keys for ${primarySubject} in Class ${grade}?`,
      `Give me a practical ${boardLabel} Class ${grade} check-question in ${primarySubject} and guide my reasoning.`,
      `Connect ${primarySubject} to everyday life and clear conceptual understanding for Class ${grade}.`,
    ];

    const misconceptionsByMind =
      guru.mindType === "emotional"
        ? [
            {
              trap: "Believing exam fear or slow progress means lack of ability.",
              fix: "Stress narrows working memory; a 60-second slow breath + one tiny 5-minute task restores clarity immediately.",
            },
            {
              trap: "Cramming passively for hours without active recall or calm breaks.",
              fix: "Short 25-minute focused blocks with 3-bullet self-recall outperform marathon passive reading.",
            },
          ]
        : [
            {
              trap: "Memorizing rules or formulas without checking their underlying condition or domain.",
              fix: "Always state the governing rule, boundary conditions, and units before substituting values.",
            },
            {
              trap: "Skipping intermediate reasoning steps in Indian board exams.",
              fix: "Write Given -> Rule/Theorem -> Step-by-Step Verification -> Final Answer for full step-marking credit.",
            },
          ];

    return {
      version: "1.0.0-virtual",
      isVirtual: true,
      chairId: chair.chairId,
      boardId: chair.boardId,
      boardNameEn: boardLabel,
      boardNameTa: chair.boardNameTa || boardLabel,
      grade,
      subject: primarySubject,
      subjectSlug: chair.subjectSlug,
      guruId: guru.id,
      mindType: guru.mindType,
      loraAdapter: guru.loraAdapter,
      tools: chair.tools || [],
      boardExamRubric: {
        pattern: `${guru.role} · Dedicated ${boardLabel} Class ${grade} Mentorship & Guided Practice`,
        boardSystem: boardLabel,
        markingRules: guru.teachingStyle || `Guided ${boardLabel} Class ${grade} mentorship by ${guru.nameEn}.`,
      },
      starterPrompts,
      misconceptions: misconceptionsByMind,
      examTips: [
        guru.mantra || `Stay calm, structured, and clear in ${boardLabel} Class ${grade} ${primarySubject}.`,
        guru.teachingStyle || `Break every ${primarySubject} question into clear first principles before answering.`,
      ],
      glossary: [
        { en: "Concept Clarity", ta: "கருத்துத் தெளிவு", hi: "अवधारणा स्पष्टता", te: "భావన స్పష్టత", meaning: "Understanding why a rule works before memorizing it." },
        { en: "Active Recall", ta: "செயல்பாட்டு நினைவுகூரல்", hi: "सक्रिय स्मरण", te: "క్రియాశీల స్మరణ", meaning: "Testing yourself from memory to build durable mastery." },
        { en: "Step Marking", ta: "படிநிலை மதிப்பெண்", hi: "चरणबद्ध अंकन", te: "దశలవారీ మార్కింగ్", meaning: "Earning credit for each valid intermediate reasoning step." },
        { en: "Equanimity", ta: "மன அமைதி", hi: "समत्व / शांति", te: "సమత్వం / శాంతి", meaning: "Calm, steady composure during study and exams." },
      ],
      chapters: [
        {
          num: 1,
          title: `${primarySubject} — Core Foundations (${boardLabel} Class ${grade})`,
          summary: `${guru.role}. ${guru.teachingStyle || ""} Mantra: ${guru.mantra || ""}`.trim(),
          keywords: subjects.concat([guru.nameEn, boardLabel, `Class ${grade}`, guru.role]),
          sections: [
            {
              heading: `Guided Mentorship with ${guru.nameEn}`,
              overview: guru.teachingStyle || `${guru.role} supporting ${boardLabel} Class ${grade} learners.`,
              body: `Domain focus: ${subjects.join(", ")}. Guiding principle: ${guru.mantra || "Clarity, discipline, and calm progress."}`,
              points: [
                `Dedicated Role: ${guru.role}`,
                `Core Areas Covered: ${subjects.join(" · ")}`,
                `Board & Grade Context: ${boardLabel} · Class ${grade}`,
              ],
            },
          ],
          practiceQA: [
            {
              q: `How should a ${boardLabel} Class ${grade} student approach ${primarySubject} with ${guru.nameEn}?`,
              a: `${guru.teachingStyle || ""} Start with one focused question, break it into clear steps, and verify understanding before moving ahead.`,
            },
          ],
          examTips: [guru.mantra || `Steady daily focus builds mastery in ${primarySubject}.`],
        },
      ],
    };
  }

  function findChair(boardId, grade, subjectSlug) {
    if (!registry || !registry.chairs) return null;
    const normBoard = normalizeBoardId(boardId);
    const normSlug = String(subjectSlug || "")
      .toLowerCase()
      .replace(/_/g, "-")
      .replace(/[^a-z0-9-]+/g, "-")
      .replace(/^-+|-+$/g, "");
    const directKey = `${normBoard}:c${grade}:${normSlug}`;
    if (registry.chairs[directKey]) {
      return Object.assign({ chairId: directKey }, registry.chairs[directKey]);
    }
    // Fallback search across chairs
    for (const [k, c] of Object.entries(registry.chairs)) {
      if (
        c.boardId === normBoard &&
        Number(c.grade) === Number(grade) &&
        (c.subjectSlug === normSlug ||
          String(c.subject || "").toLowerCase().replace(/[^a-z0-9]+/g, "-") === normSlug)
      ) {
        return Object.assign({ chairId: k }, c);
      }
    }
    return null;
  }

  function cleanLatexToReadable(str) {
    return String(str || "")
      .replace(/\$\$([\s\S]*?)\$\$/g, "$1")
      .replace(/\$([^$\n]+)\$/g, "$1")
      .replace(/\\text\{([^{}]+)\}/g, "$1")
      .replace(/\\xrightarrow\{([^{}]+)\}/g, " —($1)→ ")
      .replace(/\\frac\{([^{}]+)\}\{([^{}]+)\}/g, "$1/$2")
      .replace(/\\sqrt\{([^{}]+)\}/g, "√($1)")
      .replace(/\\times\b/g, "×")
      .replace(/\\div\b/g, "÷")
      .replace(/\\pm\b/g, "±")
      .replace(/\\cdot\b/g, "·")
      .replace(/\\leq?\b/g, "≤")
      .replace(/\\geq?\b/g, "≥")
      .replace(/\\neq\b/g, "≠")
      .replace(/\\approx\b/g, "≈")
      .replace(/\\pi\b/g, "π")
      .replace(/\\theta\b/g, "θ")
      .replace(/\\rightarrow|\\to\b/g, "→")
      .replace(/\^2\b/g, "²")
      .replace(/\^3\b/g, "³");
  }

  function renderMarkdownLite(md) {
    const safe = esc(cleanLatexToReadable(md || ""));
    const lines = safe.split(/\r?\n/);
    const out = [];
    let inList = false;
    for (const raw of lines) {
      const line = raw.trimEnd();
      if (/^---+$|^\*\*\*+$/.test(line.trim())) {
        if (inList) { out.push("</ul>"); inList = false; }
        out.push('<hr style="border:none;border-top:1px solid #E2E8F0;margin:10px 0;">');
        continue;
      }
      if (/^&gt;\s?/.test(line.trim())) {
        if (inList) { out.push("</ul>"); inList = false; }
        const body = inlineFmt(line.trim().replace(/^&gt;\s?/, ""));
        out.push(`<div class="gkd-gc-callout">${body}</div>`);
        continue;
      }
      if (/^[-*•]\s+/.test(line.trim())) {
        if (!inList) { out.push('<ul class="gkd-gc-list">'); inList = true; }
        out.push(`<li>${inlineFmt(line.trim().replace(/^[-*•]\s+/, ""))}</li>`);
        continue;
      }
      if (inList) { out.push("</ul>"); inList = false; }
      if (!line.trim()) {
        continue;
      }
      if (/^###\s+/.test(line.trim())) {
        out.push(`<h5 class="gkd-gc-h">${inlineFmt(line.trim().replace(/^###\s+/, ""))}</h5>`);
      } else if (/^##\s+/.test(line.trim())) {
        out.push(`<h4 class="gkd-gc-h">${inlineFmt(line.trim().replace(/^##\s+/, ""))}</h4>`);
      } else {
        out.push(`<p class="gkd-gc-p">${inlineFmt(line)}</p>`);
      }
    }
    if (inList) out.push("</ul>");
    return out.join("");
  }

  function inlineFmt(str) {
    return str
      .replace(/`([^`]+)`/g, '<code class="gkd-gc-code">$1</code>')
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/\*([^*]+)\*/g, "<em>$1</em>");
  }

  function injectStyles() {
    if (document.getElementById("gkdGuruClassroomStyles")) return;
    const style = document.createElement("style");
    style.id = "gkdGuruClassroomStyles";
    style.textContent = `
      .gkd-guru-chip-row{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:9px 11px;margin:8px 0 4px;border-radius:10px;border:1px solid #DCEEEB;background:#F8FFFE;}
      .gkd-guru-chip-row.mind-intelligent{background:linear-gradient(135deg,#F0F7FF 0%,#F5F3FF 100%);border-color:#C7D2FE;}
      .gkd-guru-chip-row.mind-emotional{background:linear-gradient(135deg,#FFF5F7 0%,#FFFBEB 100%);border-color:#FBCFE8;}
      .gkd-guru-chip-left{display:flex;align-items:center;gap:9px;min-width:0;}
      .gkd-guru-chip-av{width:34px;height:34px;border-radius:50%;object-fit:cover;border:2px solid #FFF;box-shadow:0 1px 4px rgba(15,23,42,0.16);flex-shrink:0;}
      .gkd-guru-chip-name{font-weight:800;font-size:0.84rem;color:#0F172A;line-height:1.2;}
      .gkd-guru-chip-mind{font-size:0.7rem;font-weight:700;letter-spacing:0.02em;}
      .mind-intelligent .gkd-guru-chip-mind{color:#3730A3;}
      .mind-emotional .gkd-guru-chip-mind{color:#9D174D;}
      .gkd-guru-open-btn{border:none;border-radius:999px;padding:6px 12px;font-size:0.75rem;font-weight:700;cursor:pointer;white-space:nowrap;transition:transform .14s ease,box-shadow .14s ease;}
      .mind-intelligent .gkd-guru-open-btn{background:#312E81;color:#FFF;}
      .mind-emotional .gkd-guru-open-btn{background:#9D174D;color:#FFF;}
      .gkd-guru-open-btn:hover{transform:translateY(-1px);box-shadow:0 4px 10px rgba(15,23,42,0.16);}

      .gkd-council-banner{margin:14px 0 18px;border:1px solid #DCEEEB;border-radius:14px;background:linear-gradient(135deg,#F8FAFC 0%,#F0FDFA 60%,#FFF7ED 100%);padding:14px 16px;}
      .gkd-council-summary{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;cursor:pointer;list-style:none;}
      .gkd-council-summary::-webkit-details-marker{display:none;}
      .gkd-council-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px;margin-top:14px;}
      .gkd-council-card{background:#FFF;border:1px solid #E2E8F0;border-radius:11px;padding:10px 12px;display:flex;gap:10px;align-items:flex-start;}
      .gkd-council-card.mind-intelligent{border-left:3.5px solid #4338CA;}
      .gkd-council-card.mind-emotional{border-left:3.5px solid #BE185D;}

      .gkd-gc-backdrop{position:fixed;top:0;right:0;bottom:0;left:0;background:rgba(15,23,42,0.52);backdrop-filter:blur(4px);z-index:10040;display:none;justify-content:flex-end;}
      .gkd-gc-backdrop.open{display:flex;}
      .gkd-gc-drawer{position:fixed;top:0;right:0;bottom:0;width:min(680px,100%);height:100%;max-height:100%;background:#FFF;display:flex;flex-direction:column;box-shadow:-12px 0 42px rgba(15,23,42,0.34);font-family:var(--font-sans,Inter,system-ui,sans-serif);overflow:hidden;}
      .gkd-gc-head{flex:0 0 auto;padding:12px 16px;border-bottom:1px solid #E2E8F0;display:flex;align-items:center;justify-content:space-between;gap:12px;}
      .gkd-gc-head.mind-intelligent{background:linear-gradient(135deg,#1E1B4B 0%,#0F766E 100%);color:#FFF;}
      .gkd-gc-head.mind-emotional{background:linear-gradient(135deg,#831843 0%,#7C2D12 100%);color:#FFF;}
      .gkd-gc-head-left{display:flex;align-items:center;gap:11px;min-width:0;}
      .gkd-gc-head-av{width:42px;height:42px;border-radius:50%;object-fit:cover;border:2px solid rgba(255,255,255,0.85);flex-shrink:0;}
      .gkd-gc-close{background:rgba(255,255,255,0.16);color:#FFF;border:1px solid rgba(255,255,255,0.3);border-radius:50%;width:32px;height:32px;font-size:1.25rem;cursor:pointer;display:flex;align-items:center;justify-content:center;flex-shrink:0;}
      .gkd-gc-controls{flex:0 0 auto;padding:7px 14px;background:#F8FAFC;border-bottom:1px solid #E2E8F0;display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;font-size:0.74rem;}
      .gkd-gc-select{border:1px solid #CBD5E1;border-radius:8px;padding:4px 8px;background:#FFF;color:#0F172A;font-size:0.74rem;font-weight:600;max-width:210px;}
      .gkd-gc-handoff{flex:0 0 auto;padding:8px 14px;background:#FFF1F2;border-bottom:1px solid #FECDD3;color:#9F1239;font-size:0.78rem;display:none;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;}
      .gkd-gc-handoff.show{display:flex;}
      .gkd-gc-chips{flex:0 0 auto;padding:7px 14px;display:flex;flex-wrap:wrap;gap:6px;border-bottom:1px solid #F1F5F9;background:#FFFFFF;}
      .gkd-gc-chips.hidden{display:none;}
      .gkd-gc-chip{border:1px solid #CBD5E1;background:#F8FAFC;color:#0F172A;border-radius:999px;padding:4px 10px;font-size:0.73rem;font-weight:600;cursor:pointer;transition:all .14s ease;}
      .gkd-gc-chip:hover{background:#0F766E;color:#FFF;border-color:#0F766E;}
      .gkd-gc-msgs{flex:1 1 0;min-height:0;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:12px;background:#FAFBFD;}
      .gkd-gc-msg{max-width:92%;padding:11px 14px;border-radius:13px;font-size:0.88rem;line-height:1.58;word-wrap:break-word;}
      .gkd-gc-msg.user{align-self:flex-end;background:#0F766E;color:#FFF;border-bottom-right-radius:4px;}
      .gkd-gc-msg.guru{align-self:flex-start;background:#FFF;color:#0F172A;border:1px solid #E2E8F0;border-bottom-left-radius:4px;box-shadow:0 2px 6px rgba(15,23,42,0.04);}
      .gkd-gc-meta{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;padding-top:7px;border-top:1px dashed #E2E8F0;font-size:0.71rem;color:#475569;}
      .gkd-gc-badge{display:inline-flex;align-items:center;gap:4px;padding:2px 8px;border-radius:999px;background:#F1F5F9;color:#334155;font-weight:700;}
      .gkd-gc-badge.verified{background:#ECFDF5;color:#065F46;border:1px solid #A7F3D0;}
      .gkd-gc-cite{border:1px solid #99F6E4;background:#F0FDFA;color:#0F766E;border-radius:999px;padding:2px 9px;font-size:0.71rem;font-weight:700;cursor:pointer;}
      .gkd-gc-cite:hover{background:#0F766E;color:#FFF;}
      .gkd-gc-callout{background:#F0FDF4;border-left:3px solid #16A34A;padding:7px 10px;border-radius:6px;margin:6px 0;font-size:0.83rem;color:#14532D;}
      .gkd-gc-list{margin:4px 0 8px 18px;padding:0;}
      .gkd-gc-list li{margin-bottom:4px;}
      .gkd-gc-p{margin:0 0 7px;}
      .gkd-gc-h{margin:6px 0 4px;font-weight:800;color:#0F172A;}
      .gkd-gc-code{background:#F1F5F9;padding:1px 5px;border-radius:4px;font-family:ui-monospace,monospace;font-size:0.84em;}
      .gkd-gc-composer-wrap{flex:0 0 auto;border-top:2px solid #CBD5E1;background:#FFFFFF;padding:10px 14px 8px;box-shadow:0 -6px 20px rgba(15,23,42,0.06);}
      .gkd-gc-form{display:flex;gap:8px;align-items:flex-end;margin:0;}
      .gkd-gc-input{flex:1;border:2px solid #0F766E;border-radius:12px;padding:10px 13px;font-size:0.9rem;font-family:inherit;line-height:1.4;resize:none;min-height:46px;max-height:110px;background:#FFFFFF;color:#0F172A;box-sizing:border-box;}
      .gkd-gc-input:focus{outline:none;border-color:#B83814;box-shadow:0 0 0 3px rgba(184,56,20,0.14);}
      .gkd-gc-send{background:linear-gradient(135deg,#0F766E 0%,#0B5C56 100%);color:#FFF;border:none;border-radius:12px;padding:0 18px;font-weight:800;font-size:0.86rem;cursor:pointer;height:46px;white-space:nowrap;flex-shrink:0;transition:transform .14s ease,background .14s ease;}
      .gkd-gc-send:hover:not(:disabled){background:linear-gradient(135deg,#B83814 0%,#962B0E 100%);transform:translateY(-1px);}
      .gkd-gc-send:disabled{opacity:0.55;cursor:not-allowed;}
      .gkd-gc-foot{margin-top:6px;font-size:0.7rem;color:#64748B;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;}
      .gkd-gc-progress{flex:0 0 auto;padding:6px 14px;background:#EFF6FF;color:#1E40AF;font-size:0.75rem;font-weight:600;display:none;border-bottom:1px solid #BFDBFE;}
      .gkd-gc-progress.show{display:block;}
    `;
    document.head.appendChild(style);
  }

  function ensureDrawerDom() {
    injectStyles();
    let backdrop = document.getElementById("gkdGuruClassroomBackdrop");
    if (backdrop) return backdrop;

    backdrop = document.createElement("div");
    backdrop.id = "gkdGuruClassroomBackdrop";
    backdrop.className = "gkd-gc-backdrop no-print";
    backdrop.setAttribute("role", "dialog");
    backdrop.setAttribute("aria-modal", "true");
    backdrop.setAttribute("aria-label", "Dedicated Subject Guru Classroom");

    backdrop.innerHTML = `
      <div class="gkd-gc-drawer">
        <div class="gkd-gc-head mind-intelligent" id="gkdGcHead">
          <div class="gkd-gc-head-left">
            <img id="gkdGcAvatar" class="gkd-gc-head-av" src="${ROOT}/assets/avatars/sapta_rishi.jpg" alt="Guru">
            <div style="min-width:0;">
              <div id="gkdGcTitle" style="font-weight:800;font-size:1.02rem;line-height:1.2;">Maharishi Vasishtar</div>
              <div id="gkdGcSub" style="font-size:0.76rem;opacity:0.92;margin-top:2px;">Dedicated Local Brain · Zero Frontier Models</div>
            </div>
          </div>
          <button type="button" id="gkdGcClose" class="gkd-gc-close" aria-label="Close Guru Classroom">×</button>
        </div>

        <div class="gkd-gc-controls">
          <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
            <label for="gkdGcLang" style="font-weight:700;color:#334155;">Language:</label>
            <select id="gkdGcLang" class="gkd-gc-select" aria-label="Response Language">
              <option value="auto">Auto (Match My Language)</option>
            </select>
          </div>
          <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
            <label for="gkdGcEngine" style="font-weight:700;color:#334155;">AI Brain:</label>
            <select id="gkdGcEngine" class="gkd-gc-select" aria-label="AI Engine">
              <option value="server_slm" selected>Self-Owned Open AI · 27B Free</option>
              <option value="webgpu">On-Device Browser AI (WebGPU)</option>
              <option value="offline">Offline Curriculum Brain</option>
            </select>
          </div>
        </div>

        <div id="gkdGcProgress" class="gkd-gc-progress"></div>

        <div id="gkdGcHandoff" class="gkd-gc-handoff">
          <span id="gkdGcHandoffText"></span>
          <button type="button" id="gkdGcReturnBtn" class="gkd-gc-chip" style="background:#FFF;border-color:#FDA4AF;color:#9F1239;">Return to Subject Guru</button>
        </div>

        <div id="gkdGcChips" class="gkd-gc-chips"></div>

        <div id="gkdGcMsgs" class="gkd-gc-msgs" aria-live="polite"></div>

        <div class="gkd-gc-composer-wrap">
          <form id="gkdGcForm" class="gkd-gc-form">
            <textarea id="gkdGcInput" class="gkd-gc-input" rows="2" placeholder="Ask anything freely — homework, concepts, parenting, Tamil/Hindi/Telugu, or follow-up questions…"></textarea>
            <button type="submit" id="gkdGcSend" class="gkd-gc-send">Send ➤</button>
          </form>
          <div class="gkd-gc-foot">
            <span id="gkdGcMemStats">✦ Live Guru AI Ready · Type any question freely &amp; press Enter</span>
            <button type="button" id="gkdGcClearMem" style="background:none;border:none;color:#0F766E;font-weight:700;text-decoration:underline;cursor:pointer;font-size:0.72rem;">New Chat</button>
          </div>
        </div>
      </div>
    `;

    document.body.appendChild(backdrop);

    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) closeClassroom();
    });
    document.getElementById("gkdGcClose").onclick = closeClassroom;
    document.getElementById("gkdGcLang").onchange = (e) => {
      activeLang = e.target.value;
    };
    document.getElementById("gkdGcEngine").onchange = (e) => {
      engineMode = e.target.value;
    };
    document.getElementById("gkdGcReturnBtn").onclick = () => {
      activeHandoff = null;
      document.getElementById("gkdGcHandoff").classList.remove("show");
      updateHeaderFromChair();
    };
    document.getElementById("gkdGcClearMem").onclick = () => {
      if (window.GKD_KULAGURU && activeChair) {
        const mem = window.GKD_KULAGURU.getMemory();
        if (mem.recentTurns) delete mem.recentTurns[activeChair.chairId];
        window.GKD_KULAGURU.saveMemory(mem);
      }
      renderChips();
      renderWelcomeMessage();
    };

    const form = document.getElementById("gkdGcForm");
    const inp = document.getElementById("gkdGcInput");
    inp.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        form.requestSubmit();
      }
    });
    form.onsubmit = (e) => {
      e.preventDefault();
      const q = inp.value.trim();
      if (!q || isBusy) return;
      inp.value = "";
      sendQuestion(q);
    };

    return backdrop;
  }

  function populateLanguageOptions() {
    const sel = document.getElementById("gkdGcLang");
    if (!sel || sel.dataset.populated === "1" || !registry) return;
    sel.dataset.populated = "1";
    const langs = registry.supportedLanguages || [];
    for (const l of langs) {
      const opt = document.createElement("option");
      opt.value = l.code;
      opt.textContent = `${l.nativeName} (${l.nameEn})`;
      sel.appendChild(opt);
    }
  }

  function updateHeaderFromChair(overrideGuru) {
    if (!activeChair) return;
    const guru = overrideGuru || lookupGuru(activeChair.guruId);
    const mind = (overrideGuru && overrideGuru.mindType) || activeChair.mindType || "intelligent";
    const head = document.getElementById("gkdGcHead");
    head.classList.remove("mind-intelligent", "mind-emotional");
    head.classList.add(mind === "emotional" ? "mind-emotional" : "mind-intelligent");

    const av = document.getElementById("gkdGcAvatar");
    av.src = `${ROOT}/${(guru && guru.avatar) || (mind === "emotional" ? "assets/avatars/deity_saraswati.jpg" : "assets/avatars/sapta_rishi.jpg")}`;
    av.alt = guruDisplayName(guru);

    const mindLabel = mind === "emotional" ? "🪷 Emotional & Expressive Mind · Matha" : "🧠 Intelligent & Inquiring Mind · Rishi";
    document.getElementById("gkdGcTitle").textContent = guruDisplayName(guru);
    const chTag = activeChapterNum ? ` · Ch.${activeChapterNum}` : "";
    document.getElementById("gkdGcSub").textContent = `${activeChair.boardNameEn || activeChair.boardId.toUpperCase()} · Class ${activeChair.grade} ${activeChair.subject}${chTag} · ${mindLabel}`;
  }

  const GURU_SAMPLE_QUESTIONS = {
    "rishi-vasishtar": [
      { label: "Build a daily study plan", q: "Help me build a calm 30-minute daily study routine for my child." },
      { label: "How to focus better?", q: "What are 3 practical ways to stay focused while studying without distractions?" },
      { label: "Tell a wisdom story", q: "Share a short, meaningful story from Indian wisdom about patience and discipline." },
    ],
    "rishi-gauthamar": [
      { label: "Explain fractions simply", q: "How do I explain adding fractions like 3/4 + 2/5 visually to a child?" },
      { label: "Solve 2x + 5 = 17", q: "Solve 2x + 5 = 17 step by step and explain why each step works." },
      { label: "Why Pythagoras works", q: "Explain Pythagoras theorem simply with an everyday real-life example." },
    ],
    "rishi-aththiri": [
      { label: "Newton's 3 laws simply", q: "Explain Newton's three laws of motion with simple everyday examples." },
      { label: "Why is the sky blue?", q: "Why is the sky blue during the day and orange at sunset? Explain simply." },
      { label: "Electricity basics", q: "Explain voltage, current, and resistance using a water pipe analogy." },
    ],
    "rishi-paraththuvasar": [
      { label: "How photosynthesis works", q: "Explain photosynthesis in simple steps a school student will never forget." },
      { label: "States of matter", q: "How do solids, liquids, and gases differ at the particle level?" },
      { label: "Practice science quiz", q: "Give me 3 fun conceptual science questions to test my understanding." },
    ],
    "rishi-kanadhar": [
      { label: "Atoms & molecules", q: "Explain the difference between atoms, elements, and compounds simply." },
      { label: "Acids vs bases", q: "What makes something an acid or a base? Give everyday kitchen examples." },
      { label: "Balance a chemical equation", q: "Walk me through balancing H2 + O2 -> H2O step by step." },
    ],
    "rishi-visuvamiththirar": [
      { label: "How does AI work?", q: "Explain how AI works in simple words that a 12-year-old can understand." },
      { label: "Learn Python loops", q: "Explain Python for-loops with one tiny practical example." },
      { label: "Stay safe online", q: "What are the 5 most important online safety habits for students?" },
    ],
    "matha-pirami": [
      { label: "Improve English writing", q: "Give me 3 simple habits to write clearer, stronger English essays." },
      { label: "Tamil Tirukkural meaning", q: "Explain one beautiful Thirukkural about kindness in simple Tamil and English." },
      { label: "Speak with confidence", q: "How can a shy student become confident speaking in front of class?" },
    ],
    "matha-varahi": [
      { label: "How the human heart works", q: "Explain how blood circulates through the human heart simply." },
      { label: "Plant vs animal cells", q: "What are the 4 key differences between plant cells and animal cells?" },
      { label: "Why sleep matters", q: "What happens in our brain while we sleep, and why do students need good sleep?" },
    ],
    "matha-vaishnavi": [
      { label: "Remember history dates", q: "What is an easy story-based method to remember history timelines without mugging up?" },
      { label: "How democracy works", q: "Explain how Parliament and State Governments work in India simply." },
      { label: "Why monsoons happen", q: "Explain how the Indian monsoon brings rain every year." },
    ],
    "matha-samundi": [
      { label: "Calm exam nerves", q: "I feel nervous before exams. Give me a gentle 2-minute reset to feel calm and clear." },
      { label: "Handle parenting stress", q: "How can a parent guide a child calmly without shouting when homework gets frustrating?" },
      { label: "Build self-confidence", q: "How can a student bounce back calmly after getting lower marks than expected?" },
    ],
    "matha-kaumari": [
      { label: "Reduce phone distraction", q: "Give me a practical, gentle plan to cut down mobile/gaming time and focus on study." },
      { label: "Beat procrastination", q: "How do I start studying when I keep putting it off?" },
      { label: "Memory tricks for exams", q: "Share 3 active-recall techniques that actually improve exam memory." },
    ],
  };

  function renderChips() {
    const box = document.getElementById("gkdGcChips");
    if (!box || !activeChair) return;
    box.classList.remove("hidden");
    const custom = GURU_SAMPLE_QUESTIONS[activeChair.guruId] || [
      { label: `Explain ${activeChair.subject} simply`, q: `Explain the most important foundation concept of ${activeChair.subject} simply with a real-life example.` },
      { label: "Help with a doubt", q: `I have a question in ${activeChair.subject}. Ask me what topic I need help with so we can work through it together.` },
      { label: "Give me a 3-question quiz", q: `Give me 3 fun conceptual questions in ${activeChair.subject} and wait for my answers.` },
    ];

    box.innerHTML = `<span style="font-size:0.71rem;font-weight:700;color:#64748B;align-self:center;margin-right:2px;">Try asking:</span>` + custom
      .map(
        (c, idx) =>
          `<button type="button" class="gkd-gc-chip" data-chip-idx="${idx}" title="${esc(c.q)}">${esc(c.label)}</button>`
      )
      .join("");

    box.querySelectorAll("[data-chip-idx]").forEach((btn) => {
      btn.onclick = () => {
        const item = custom[Number(btn.dataset.chipIdx)];
        if (item && !isBusy) sendQuestion(item.q);
      };
    });
  }

  function renderWelcomeMessage() {
    const msgs = document.getElementById("gkdGcMsgs");
    if (!msgs || !activeChair) return;
    const guru = lookupGuru(activeChair.guruId);
    const l = siteLang();
    const greeting =
      (guru && guru.greeting && (guru.greeting[l] || guru.greeting.en)) ||
      `Namaskaram! I am ${guruDisplayName(guru)}. Ask me anything freely — homework, concepts, parenting, stories, or everyday doubts.`;

    const mantra = (guru && guru.mantra) || "";

    msgs.innerHTML = `
      <div class="gkd-gc-msg guru">
        <p class="gkd-gc-p"><strong>${esc(guruDisplayName(guru))}</strong>${guru && guru.role ? ` <span style="font-size:0.78rem;color:#64748B;font-weight:600;">· ${esc(guru.role)}</span>` : ""}</p>
        <p class="gkd-gc-p">${esc(greeting)}</p>
        ${mantra ? `<p class="gkd-gc-p" style="font-size:0.8rem;color:#475569;font-style:italic;">“${esc(mantra)}”</p>` : ""}
        <div class="gkd-gc-meta">
          <span class="gkd-gc-badge verified">✦ Live Guru AI Ready · Free Chat</span>
          <span class="gkd-gc-badge">🌐 English · தமிழ் · हिन्दी · తెలుగు · 14 Languages</span>
        </div>
      </div>`;

    // Restore any saved private local history for this exact chair
    if (window.GKD_KULAGURU) {
      const prev = window.GKD_KULAGURU.getChairHistory(activeChair.chairId) || [];
      if (prev.length > 0) {
        const chipsBox = document.getElementById("gkdGcChips");
        if (chipsBox) chipsBox.classList.add("hidden");
      }
      for (const turn of prev.slice(-6)) {
        appendMessage(turn.role === "user" ? "user" : "guru", turn.content, null);
      }
      updateMemoryFooter();
    }
  }

  function updateMemoryFooter() {
    const el = document.getElementById("gkdGcMemStats");
    if (!el) return;
    el.textContent = "✦ Live Guru AI · Type anything freely & press Enter (Shift+Enter for new line)";
  }

  function appendMessage(role, text, meta) {
    const msgs = document.getElementById("gkdGcMsgs");
    if (!msgs) return null;
    const div = document.createElement("div");
    div.className = `gkd-gc-msg ${role}`;

    if (role === "user") {
      div.textContent = text;
    } else {
      let html = renderMarkdownLite(text);
      if (meta) {
        const badges = [];
        if (meta.guru && meta.guru.guruName) {
          badges.push(`<span class="gkd-gc-badge">${esc(meta.guru.guruName)}</span>`);
        }
        if (meta.stage3 && meta.stage3.ran && meta.stage3.verifiedFacts && meta.stage3.verifiedFacts.length) {
          badges.push(`<span class="gkd-gc-badge verified">✓ Symbolically Verified (${meta.stage3.toolsUsed.join(", ")})</span>`);
        }
        if (meta.engine) {
          const engLabel =
            meta.engine === "server_slm"
              ? `✦ ${meta.model || "Guru Kula Open AI · 27B"}`
              : meta.engine === "webgpu"
              ? `✦ On-Device WebGPU (${meta.model || "Local SLM"})`
              : meta.engine === "crisis_guardrail"
              ? "Immediate Safety Care"
              : "Offline Reference";
          badges.push(`<span class="gkd-gc-badge${meta.engine === "server_slm" || meta.engine === "webgpu" ? " verified" : ""}">${esc(engLabel)}</span>`);
        }

        let citesHtml = "";
        if (meta.engine !== "server_slm" && meta.engine !== "webgpu" && Array.isArray(meta.citations) && meta.citations.length) {
          citesHtml = meta.citations
            .slice(0, 3)
            .map((c) => {
              if (activeChair && activeChair.isVirtualChair) {
                return `<span class="gkd-gc-badge" title="${esc(c.snippet || "")}">📖 ${esc(String(c.chapterTitle || "").slice(0, 36))}</span>`;
              }
              return `<button type="button" class="gkd-gc-cite" data-cite-ch="${Number(c.chapterNum || 1)}" title="${esc(c.snippet || "")}">📖 Ch.${Number(c.chapterNum || 1)}: ${esc(String(c.chapterTitle || "").slice(0, 32))}</button>`;
            })
            .join("");
        }

        let toolProofHtml = "";
        if (meta.stage3 && meta.stage3.ran && meta.stage3.verifiedFacts && meta.stage3.verifiedFacts.length) {
          const stepsHtml = meta.stage3.verifiedFacts
            .map((f) => `<div><strong>${esc(f.summary)}</strong>${f.steps && f.steps.length ? `<br>${f.steps.map(esc).join("<br>")}` : ""}</div>`)
            .join("<hr style='border:none;border-top:1px solid #D1FAE5;margin:6px 0;'>");
          toolProofHtml = `<details style="margin-top:8px;font-size:0.78rem;background:#F0FDF4;border:1px solid #BBF7D0;border-radius:8px;padding:6px 10px;"><summary style="cursor:pointer;font-weight:700;color:#065F46;">View Deterministic Symbolic Proof Steps</summary><div style="margin-top:6px;color:#14532D;">${stepsHtml}</div></details>`;
        }

        html += `${toolProofHtml}<div class="gkd-gc-meta">${badges.join("")}${citesHtml}</div>`;
      }
      div.innerHTML = html;

      div.querySelectorAll("[data-cite-ch]").forEach((btn) => {
        btn.onclick = () => {
          const chNum = Number(btn.dataset.citeCh);
          if (typeof onJumpChapterCb === "function" && activeChair && chNum >= 1) {
            closeClassroom();
            onJumpChapterCb(activeChair.boardId, activeChair.grade, activeChair.subjectSlug, chNum);
          }
        };
      });
    }

    msgs.appendChild(div);
    msgs.scrollTop = msgs.scrollHeight;
    return div;
  }

  async function sendQuestion(question) {
    if (!activeChair || !window.GKD_KULAGURU) return;
    isBusy = true;
    const sendBtn = document.getElementById("gkdGcSend");
    const progEl = document.getElementById("gkdGcProgress");
    if (sendBtn) sendBtn.disabled = true;

    const chipsBox = document.getElementById("gkdGcChips");
    if (chipsBox) chipsBox.classList.add("hidden");

    appendMessage("user", question, null);
    const thinking = appendMessage("guru", "*Thinking…*", null);

    try {
      const activeGuruProfile = lookupGuru(activeChair.guruId);
      const res = await window.GKD_KULAGURU.ask({
        question,
        chairId: activeChair.chairId,
        board: activeChair.boardId,
        boardName: activeChair.boardNameEn,
        grade: activeChair.grade,
        subject: activeChair.subject,
        guruId: activeChair.guruId,
        guruName: (activeGuruProfile && activeGuruProfile.nameEn) || guruDisplayName(activeGuruProfile),
        mindType: activeChair.mindType,
        loraAdapter: activeChair.loraAdapter,
        tools: activeChair.tools,
        brainFile: activeChair.brainFile,
        chapterNum: activeChapterNum,
        lang: activeLang === "auto" ? undefined : activeLang,
        registry,
        brainPack: activeBrain,
        options: {
          root: ROOT,
          engineMode,
          onModelProgress: (report) => {
            if (!progEl) return;
            progEl.classList.add("show");
            progEl.textContent = (report && report.text) || "Loading on-device WebGPU SLM…";
          },
        },
      });

      if (progEl) progEl.classList.remove("show");
      if (thinking && thinking.parentNode) thinking.parentNode.removeChild(thinking);

      if (res.handoff && res.handoff.active) {
        activeHandoff = res.handoff;
        const hGuru = lookupGuru(res.handoff.toGuruId);
        if (hGuru) updateHeaderFromChair(hGuru);
        const hBar = document.getElementById("gkdGcHandoff");
        document.getElementById("gkdGcHandoffText").textContent =
          `🪷 ${res.handoff.toGuruName} stepped in with calm emotional support (${res.handoff.reason || "stress detected"}).`;
        hBar.classList.add("show");
      }

      appendMessage("guru", res.reply, res);
      updateMemoryFooter();
    } catch (err) {
      if (progEl) progEl.classList.remove("show");
      if (thinking && thinking.parentNode) thinking.parentNode.removeChild(thinking);
      appendMessage("guru", `I ran into a temporary connection hiccup (${err.message || "network"}). Switch "Local Brain" to **100% Offline Brain + Tools** to continue studying smoothly.`, null);
    } finally {
      isBusy = false;
      if (sendBtn) sendBtn.disabled = false;
    }
  }

  async function openChair({ boardId, grade, subjectSlug, chapterNum = null, initialQuestion = "" }) {
    await init();
    ensureDrawerDom();
    populateLanguageOptions();

    const chair = findChair(boardId, grade, subjectSlug);
    if (!chair) return false;

    activeChair = chair;
    activeChapterNum = chapterNum ? Number(chapterNum) : null;
    activeHandoff = null;
    document.getElementById("gkdGcHandoff").classList.remove("show");

    activeBrain = null;
    if (window.GKD_KULAGURU && chair.brainFile) {
      try {
        activeBrain = await window.GKD_KULAGURU.loadBrainPack(chair, { root: ROOT });
      } catch {}
    }

    updateHeaderFromChair();
    renderChips();
    renderWelcomeMessage();

    document.getElementById("gkdGuruClassroomBackdrop").classList.add("open");
    if (initialQuestion) {
      sendQuestion(initialQuestion);
    }
    setTimeout(() => {
      const inp = document.getElementById("gkdGcInput");
      if (inp) inp.focus();
    }, 60);
    return true;
  }

  async function openDirectGuru({ guruId, boardId = "cbse", grade = 10, subjectSlug = null, initialQuestion = "" } = {}) {
    await init();
    ensureDrawerDom();
    populateLanguageOptions();

    const guru = lookupGuru(guruId);
    if (!guru) return false;

    const normBoardId = normalizeBoardId(boardId);
    const parsedGrade = Number(grade);
    const normGrade = Number.isFinite(parsedGrade) ? Math.min(12, Math.max(6, parsedGrade)) : 10;
    const boardInfo = lookupBoardInfo(normBoardId);

    let chair = findBestChairForGuru(guru.id, normBoardId, normGrade, subjectSlug);
    let brain = null;

    if (chair) {
      if (window.GKD_KULAGURU && chair.brainFile) {
        try {
          brain = await window.GKD_KULAGURU.loadBrainPack(chair, { root: ROOT });
        } catch {}
      }
      if (!brain) {
        brain = buildVirtualBrainPack(guru, chair);
      }
    } else {
      chair = {
        chairId: `${normBoardId}:c${normGrade}:${guru.id}`,
        boardId: normBoardId,
        boardNameEn: boardInfo.nameEn,
        boardNameTa: boardInfo.nameTa || boardInfo.nameEn,
        grade: normGrade,
        subject: (Array.isArray(guru.subjects) && guru.subjects[0]) || guru.role,
        subjectSlug: guru.id,
        guruId: guru.id,
        mindType: guru.mindType || "intelligent",
        loraAdapter: guru.loraAdapter || `lora_${guru.id.replace(/[^a-z0-9]+/g, "_")}`,
        tools: Array.isArray(guru.tools) ? guru.tools : [],
        chapterCount: 0,
        brainFile: null,
        isVirtualChair: true,
      };
      brain = buildVirtualBrainPack(guru, chair);
    }

    activeChair = chair;
    activeBrain = brain;
    activeChapterNum = null;
    activeHandoff = null;
    document.getElementById("gkdGcHandoff").classList.remove("show");

    updateHeaderFromChair();
    renderChips();
    renderWelcomeMessage();

    document.getElementById("gkdGuruClassroomBackdrop").classList.add("open");
    if (initialQuestion) {
      sendQuestion(initialQuestion);
    }
    setTimeout(() => {
      const inp = document.getElementById("gkdGcInput");
      if (inp) inp.focus();
    }, 60);
    return true;
  }

  function closeClassroom() {
    const bd = document.getElementById("gkdGuruClassroomBackdrop");
    if (bd) bd.classList.remove("open");
  }

  function renderSubjectGuruStrip(boardId, grade, subjectSlug) {
    if (!registry || Number(grade) < 6 || Number(grade) > 12) return "";
    const chair = findChair(boardId, grade, subjectSlug);
    if (!chair) return "";
    const guru = lookupGuru(chair.guruId);
    if (!guru) return "";
    const mind = chair.mindType || guru.mindType || "intelligent";
    const isEmotional = mind === "emotional";
    const mindTag = isEmotional ? "🪷 Emotional Mind · Matha" : "🧠 Intelligent Mind · Rishi";
    const av = `${ROOT}/${guru.avatar || (isEmotional ? "assets/avatars/deity_saraswati.jpg" : "assets/avatars/sapta_rishi.jpg")}`;
    return `
      <div class="gkd-guru-chip-row ${isEmotional ? "mind-emotional" : "mind-intelligent"}">
        <div class="gkd-guru-chip-left">
          <img class="gkd-guru-chip-av" src="${esc(av)}" alt="${esc(guruDisplayName(guru))}">
          <div style="min-width:0;">
            <div class="gkd-guru-chip-name">${esc(guruDisplayName(guru))}</div>
            <div class="gkd-guru-chip-mind">${mindTag}</div>
          </div>
        </div>
        <button type="button" class="gkd-guru-open-btn" data-open-guru-chair="${esc(boardId)}::${Number(grade)}::${esc(chair.subjectSlug)}">
          Ask Guru
        </button>
      </div>`;
  }

  function renderCouncilBanner(classNum) {
    if (!registry || Number(classNum) < 6 || Number(classNum) > 12) return "";
    const rishis = (registry.gurus || []).filter((g) => g.mindType === "intelligent");
    const mathas = (registry.gurus || []).filter((g) => g.mindType === "emotional");
    const stats = registry.stats || {};
    return `
      <details class="gkd-council-banner">
        <summary class="gkd-council-summary">
          <div>
            <div style="font-size:0.74rem;font-weight:800;text-transform:uppercase;letter-spacing:0.05em;color:#0F766E;">
              Dedicated Grade 6–12 Local SLM Guru Faculty · Zero Frontier Models · 14 Indian Languages
            </div>
            <div style="font-size:1.02rem;font-weight:800;color:#0F172A;margin-top:2px;">
              ${rishis.length} Rishis (Intelligent Mind) · ${mathas.length} Annai Saptha Mathar (Emotional Mind) · ${stats.totalChairs || 205} Board-Subject Local Brains
            </div>
          </div>
          <span class="vwa-btn vwa-btn-outline vwa-btn-sm" style="pointer-events:none;">Inspect 18-Guru Council ▾</span>
        </summary>
        <div class="gkd-council-grid">
          ${(registry.gurus || [])
            .map((g) => {
              const isEmo = g.mindType === "emotional";
              const subjs = (g.subjects || []).slice(0, 3).join(" · ");
              return `
                <div class="gkd-council-card ${isEmo ? "mind-emotional" : "mind-intelligent"}">
                  <img class="gkd-guru-chip-av" src="${esc(`${ROOT}/${g.avatar}`)}" alt="${esc(guruDisplayName(g))}">
                  <div style="min-width:0;">
                    <div style="font-weight:800;font-size:0.84rem;color:#0F172A;">${esc(guruDisplayName(g))}</div>
                    <div style="font-size:0.71rem;font-weight:700;color:${isEmo ? "#9D174D" : "#3730A3"};">
                      ${isEmo ? "🪷 Emotional Mind · Matha" : "🧠 Intelligent Mind · Rishi"}
                    </div>
                    <div style="font-size:0.73rem;color:#475569;margin-top:3px;line-height:1.38;">${esc(subjs)}</div>
                  </div>
                </div>`;
            })
            .join("")}
        </div>
      </details>`;
  }

  async function init() {
    if (registry) return registry;
    injectStyles();
    if (window.GKD_KULAGURU) {
      try {
        registry = await window.GKD_KULAGURU.loadRegistry({ root: ROOT });
        return registry;
      } catch {}
    }
    try {
      const resp = await fetch(`${ROOT}/data/gurus/registry.json?v=1.0`);
      if (resp.ok) registry = await resp.json();
    } catch {}
    return registry;
  }

  window.GKD_BOARDS_GURU = {
    init,
    openChair,
    openDirectGuru,
    closeClassroom,
    findChair,
    lookupGuru,
    guruDisplayName,
    renderSubjectGuruStrip,
    renderCouncilBanner,
    setJumpChapterHandler: (fn) => { onJumpChapterCb = fn; },
  };
})();
