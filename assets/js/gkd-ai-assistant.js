/**
 * Vedic Wisdom Institute (https://gurukuladesam.org) — Native AI Vedic Teacher (v2.0)
 * Embedded natively across ALL 98 pages via editorial.js.
 *
 * ZERO FRONTIER MODELS (no OpenAI, no Claude, no paid Gemini API):
 *   1. Self-Hosted Google Cloud LLM / Open-Weight Server AI via https://ai.gurukuladesam.org/api/chat
 *   2. Active Book & Chapter Grounded Curriculum Fallback (zero client GPU/WASM load)
 *
 * Native Teacher Surfaces:
 *   - Top Navigation "Ask Teacher" button + Mobile Drawer entry (all 98 pages)
 *   - Contextual Inline "Ask Your Vedic Teacher" bar (Text + Voice Mic + Page-Specific Prompts)
 *   - Unobtrusive Bottom-Right Teacher + Quick-Mic Bar (hidden on pages with docked Teacher panels)
 *   - Bidirectional Voice (SpeechRecognition en-IN/ta-IN + SpeechSynthesis read-aloud & Voice Mode)
 *   - In-Page Grounded Source Reader Modal (students never leave gurukuladesam.org)
 */
(() => {
  "use strict";
  if (window.__GKD_AI_ASSISTANT_MOUNTED__) return;
  window.__GKD_AI_ASSISTANT_MOUNTED__ = true;

  const AI_API_BASE = "https://ai.gurukuladesam.org";
  const INDEX_URL = `${AI_API_BASE}/data/skills-index.json`;
  const CHAT_API = `${AI_API_BASE}/api/chat`;
  const TTS_API = `${AI_API_BASE}/api/tts`;
  const STT_API = `${AI_API_BASE}/api/stt`;
  const AI_CFG_KEY = "vwa_ai_config_v1";
  const AI_LOG_KEY = "vwa_ai_history_v1";
  const LMS_KEY = "gkd_univ_lms_v2";

  const CRISIS_RE = /\b(suicid\w*|kill myself|end my life|self[- ]?harm\w*|overdos\w*|delirium tremens|seizures?|hallucinat\w*|domestic violence|child abuse|hang myself)\b/i;

  const AGENTS = [
    {
      id: "auto",
      nameEn: "Maharishi Vasishtar",
      nameTa: "மகரிஷி வசிஷ்டர்",
      nameHi: "महर्षि वसिष्ठर",
      nameTe: "మహర్షి వసిష్ఠర్",
      roleEn: "Master Kulaguru · Complete Vedic & Campus Guide",
      roleTa: "தலைமை குலகுரு · முழு வேத & கழக வழிகாட்டி",
      roleHi: "कुलगुरु · संपूर्ण वैदिक एवं संस्थान मार्गदर्शक",
      roleTe: "కులగురువు · సంపూర్ణ వైదిక & సంస్థ మార్గదర్శి",
      en: "Maharishi Vasishtar — Master Kulaguru (Complete Vedic & Campus Guide)",
      ta: "மகரிஷி வசிஷ்டர் — தலைமை குலகுரு (முழு வேத & கழக வழிகாட்டி)",
      hi: "महर्षि वसिष्ठर — कुलगुरु (संपूर्ण वैदिक एवं संस्थान मार्गदर्शक)",
      te: "మహర్షి వసిష్ఠర్ — కులగురువు (సంపూర్ణ వైదిక & సంస్థ మార్గదర్శి)",
      slugs: null
    },
    {
      id: "site",
      nameEn: "Annai Pirami",
      nameTa: "அன்னை பிராமி",
      nameHi: "अन्नै पिरामि",
      nameTe: "అన్నై పిరామి",
      roleEn: "Gurukulam Guide · 82 Books, School & Family Path",
      roleTa: "குருகுல வழிகாட்டி · 82 நூல்கள் & குடும்பப் பாதை",
      roleHi: "गुरुकुल मार्गदर्शिका · 82 पुस्तकें एवं परिवार पथ",
      roleTe: "గురుకుల మార్గదర్శి · 82 పుస్తకాలు & కుటుంబ మార్గం",
      en: "Annai Pirami — Gurukulam Guide (82 Books, School & Family Path)",
      ta: "அன்னை பிராமி — குருகுல வழிகாட்டி (82 நூல்கள் & குடும்பப் பாதை)",
      hi: "अन्नै पिरामि — गुरुकुल मार्गदर्शिका (82 पुस्तकें एवं परिवार पथ)",
      te: "అన్నై పిరామి — గురుకుల మార్గదర్శి (82 పుస్తకాలు & కుటుంబ మార్గం)",
      slugs: ["gkd-skill-vedic-wisdom-institute-site"]
    },
    {
      id: "l1",
      nameEn: "Annai Kaumari",
      nameTa: "அன்னை கௌமாரி",
      nameHi: "अन्नै कौमारि",
      nameTe: "అన్నై కౌమారి",
      roleEn: "Student Mentor · Focus, Study & Daily Dharma",
      roleTa: "மாணவர் வழிகாட்டி · கவனம், கல்வி & அன்றாட அறம்",
      roleHi: "विद्यार्थी मार्गदर्शिका · एकाग्रता, अध्ययन एवं दैनिक धर्म",
      roleTe: "విద్యార్థి మార్గదర్శి · ఏకాగ్రత, అధ్యయనం & దైనందిన ధర్మం",
      en: "Annai Kaumari — Student Mentor (Focus, Study & Daily Dharma)",
      ta: "அன்னை கௌமாரி — மாணவர் வழிகாட்டி (கவனம் & அன்றாட அறம்)",
      hi: "अन्नै कौमारि — विद्यार्थी मार्गदर्शिका (एकाग्रता एवं दैनिक धर्म)",
      te: "అన్నై కౌమారి — విద్యార్థి మార్గదర్శి (ఏకాగ్రత & దైనందిన ధర్మం)",
      slugs: ["gkd-counselor-l1-student-life-coach", "gkd-skill-thirukkural", "gkd-skill-chanakya-vidura-niti", "gkd-skill-vedic-wisdom-institute-site"]
    },
    {
      id: "l2",
      nameEn: "Annai Vaishnavi",
      nameTa: "அன்னை வைஷ்ணவி",
      nameHi: "अन्नै वैष्णवि",
      nameTe: "అన్నై వైష్ణవి",
      roleEn: "Family & Life Counselor · Emotions & Harmony",
      roleTa: "வாழ்வியல் & குடும்ப ஆலோசகர் · மன அமைதி",
      roleHi: "परिवार एवं जीवन परामर्शिका · भावनात्मक शांति",
      roleTe: "కుటుంబ & జీవన సలహాదారు · భావోద్వేగ ప్రశాంతత",
      en: "Annai Vaishnavi — Family & Life Counselor (Emotions & Harmony)",
      ta: "அன்னை வைஷ்ணவி — வாழ்வியல் & குடும்ப ஆலோசகர்",
      hi: "अन्नै वैष्णवि — परिवार एवं जीवन परामर्शिका",
      te: "అన్నై వైష్ణవి — కుటుంబ & జీవన సలహాదారు",
      slugs: ["gkd-counselor-l2-life-counseling", "gkd-skill-thirukkural", "gkd-skill-yoga-vasishtha", "gkd-skill-itihasa-dharma-ramayana-mahabharata", "gkd-skill-vedic-wisdom-institute-site"]
    },
    {
      id: "l3",
      nameEn: "Annai Varahi",
      nameTa: "அன்னை வாராகி",
      nameHi: "अन्नै वारागि",
      nameTe: "అన్నై వారాహి",
      roleEn: "Discipline & Recovery Mentor · Willpower & Clarity",
      roleTa: "மனவலிமை & மீட்பு வழிகாட்டி · சுயகட்டுப்பாடு",
      roleHi: "संयम एवं पुनरुद्धार मार्गदर्शिका · आत्मबल व स्पष्टता",
      roleTe: "క్రమశిక్షణ & పునరుద్ధరణ మార్గదర్శి · ఆత్మస్థైర్యం",
      en: "Annai Varahi — Discipline & Recovery Mentor (Willpower & Clarity)",
      ta: "அன்னை வாராகி — மனவலிமை & மீட்பு வழிகாட்டி",
      hi: "अन्नै वारागि — संयम एवं पुनरुद्धार मार्गदर्शिका",
      te: "అన్నై వారాహి — క్రమశిక్షణ & పునరుద్ధరణ మార్గదర్శి",
      slugs: ["gkd-counselor-l3-addiction-recovery", "gkd-skill-ayurveda-sattvavajaya-dinacharya", "gkd-skill-yoga-vasishtha", "gkd-skill-vedic-wisdom-institute-site"]
    },
    {
      id: "v1",
      nameEn: "Maharishi Aththiri",
      nameTa: "மகரிஷி அத்திரி",
      nameHi: "महर्षि अत्तिरि",
      nameTe: "మహర్షి అత్తిరి",
      roleEn: "Sanatana Dharma & Karma Yoga Acharya",
      roleTa: "சனாதன தர்ம & கர்ம யோக ஆசாரியர்",
      roleHi: "सनातन धर्म एवं कर्मयोग आचार्य",
      roleTe: "సనాతన ధర్మ & కర్మయోగ ఆచార్యుడు",
      en: "Maharishi Aththiri — Sanatana Dharma & Karma Yoga Acharya",
      ta: "மகரிஷி அத்திரி — சனாதன தர்ம & கர்ம யோக ஆசாரியர்",
      hi: "महर्षि अत्तिरि — सनातन धर्म एवं कर्मयोग आचार्य",
      te: "మహర్షి అత్తిరి — సనాతన ధర్మ & కర్మయోగ ఆచార్యుడు",
      slugs: ["gkd-vedic-l1-sanatana-foundations", "gkd-skill-thirukkural", "gkd-skill-itihasa-dharma-ramayana-mahabharata", "gkd-skill-ayurveda-sattvavajaya-dinacharya"]
    },
    {
      id: "v2",
      nameEn: "Maharishi Paraththuvasar",
      nameTa: "மகரிஷி பரத்துவாசர்",
      nameHi: "महर्षि परत्तुवासर",
      nameTe: "మహర్షి పరత్తువాసర్",
      roleEn: "Bhagavad Gita, Yoga Sutras & Upanishads Acharya",
      roleTa: "பகவத் கீதை, யோக சூத்திரம் & உபநிடத ஆசாரியர்",
      roleHi: "भगवद्गीता, योगसूत्र एवं उपनिषद आचार्य",
      roleTe: "భగవద్గీత, యోగసూత్రాలు & ఉపనిషత్తుల ఆచార్యుడు",
      en: "Maharishi Paraththuvasar — Bhagavad Gita, Yoga Sutras & Upanishads Acharya",
      ta: "மகரிஷி பரத்துவாசர் — கீதை, யோக சூத்திரம் & உபநிடத ஆசாரியர்",
      hi: "महर्षि परत्तुवासर — भगवद्गीता, योगसूत्र एवं उपनिषद आचार्य",
      te: "మహర్షి పరత్తువాసర్ — భగవద్గీత, యోగసూత్రాలు & ఉపనిషత్తుల ఆచార్యుడు",
      slugs: ["gkd-vedic-l2-gita-yoga-upanishads", "gkd-skill-chanakya-vidura-niti", "gkd-skill-yoga-vasishtha"]
    },
    {
      id: "v3",
      nameEn: "Annai Mahesuwari",
      nameTa: "அன்னை மகேசுவரி",
      nameHi: "अन्नै महेसुवरि",
      nameTe: "అన్నై మహేశువరి",
      roleEn: "Advaita Vedanta, Adi Shankaracharya & Brahma Sutras",
      roleTa: "அத்வைதம், ஆதி சங்கரர் & பிரம்ம சூத்திர ஆசாரியர்",
      roleHi: "अद्वैत वेदांत, शंकराचार्य एवं ब्रह्मसूत्र आचार्या",
      roleTe: "అద్వైత వేదాంతం, శంకరాచార్య & బ్రహ్మసూత్రాల ఆచార్య",
      en: "Annai Mahesuwari — Advaita, Adi Shankaracharya & Brahma Sutras Acharya",
      ta: "அன்னை மகேசுவரி — அத்வைதம், ஆதி சங்கரர் & பிரம்ம சூத்திர ஆசாரியர்",
      hi: "अन्नै महेसुवरि — अद्वैत, आदि शंकराचार्य एवं ब्रह्मसूत्र आचार्या",
      te: "అన్నై మహేశువరి — అద్వైత, ఆది శంకరాచార్య & బ్రహ్మసూత్రాల ఆచార్య",
      slugs: ["gkd-vedic-l3-vedanta-brahma-sutras", "gkd-skill-adi-shankaracharya", "gkd-skill-brahma-sutras", "gkd-skill-ashtavakra-avadhuta-gita"]
    },
  ];

  function getLangCode() {
    const l = document.documentElement.dataset.lang;
    return (l === "ta" || l === "hi" || l === "te") ? l : "en";
  }
  function agentName(ag) {
    const l = getLangCode();
    if (l === "ta") return ag.nameTa || ag.nameEn;
    if (l === "hi") return ag.nameHi || ag.nameEn;
    if (l === "te") return ag.nameTe || ag.nameEn;
    return ag.nameEn;
  }
  function agentRole(ag) {
    const l = getLangCode();
    if (l === "ta") return ag.roleTa || ag.roleEn;
    if (l === "hi") return ag.roleHi || ag.roleEn;
    if (l === "te") return ag.roleTe || ag.roleEn;
    return ag.roleEn;
  }
  function agentFull(ag) {
    const l = getLangCode();
    return ag[l] || ag.en;
  }
  function quad(en, ta, hi, te) {
    return `<span class="t-en">${en}</span><span class="t-ta">${ta}</span><span class="t-hi">${hi || en}</span><span class="t-te">${te || en}</span>`;
  }

  // SVG Icons (crisp, zero emoji clutter)
  const ICO_MIC = `<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" x2="12" y1="19" y2="22"/></svg>`;
  const ICO_VOL = `<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>`;
  const ICO_STOP = `<svg viewBox="0 0 24 24" width="14" height="14" fill="currentColor" aria-hidden="true"><rect x="6" y="6" width="12" height="12" rx="2"/></svg>`;
  const ICO_SEND = `<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>`;
  const ICO_SLIDERS = `<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/><line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="17" y1="16" x2="23" y2="16"/></svg>`;
  const ICO_BOOK = `<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/></svg>`;

  let INDEX = null;
  let chatHistory = [];
  let voiceMode = false;
  let activeRec = null;
  let isListening = false;
  let isSpeaking = false;
  const mdCache = new Map();

  const rootBase = () => (window.VWA_ROOT || ".").replace(/\/$/, "");
  const isTa = () => document.documentElement.dataset.lang === "ta";
  const bi = (en, ta) => `<span class="t-en">${en}</span><span class="t-ta">${ta}</span>`;
  const t = (en, ta) => (isTa() ? (ta || en) : (en || ta));

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function loadCfg() {
    try {
      const saved = JSON.parse(localStorage.getItem(AI_CFG_KEY) || "{}");
      let engineSpec = saved.engineSpec || "";
      // Server-first invariant: never default to client-side WebGPU or WASM downloads on visitors' PCs
      if (!engineSpec || engineSpec.startsWith("webllm:") || engineSpec.startsWith("onnx:") || engineSpec === "auto") {
        engineSpec = "cloud:auto";
      }
      return Object.assign(
        { model: "auto", engineSpec, agentId: "", ollamaUrl: "", endpoint: "", apiKey: "", voiceRate: 0.94, autoSpeak: false },
        saved,
        { engineSpec }
      );
    } catch {
      return { model: "auto", engineSpec: "cloud:auto", agentId: "", ollamaUrl: "", endpoint: "", apiKey: "", voiceRate: 0.94, autoSpeak: false };
    }
  }

  function saveCfg(patch) {
    try {
      const cur = loadCfg();
      const next = Object.assign({}, cur, patch || {});
      localStorage.setItem(AI_CFG_KEY, JSON.stringify(next));
      return next;
    } catch {
      return loadCfg();
    }
  }

  function logTeacherQA(question, answer, modeLabel) {
    try {
      const lms = JSON.parse(localStorage.getItem(LMS_KEY) || "{}");
      const stu = (lms.students || []).find((s) => s.id === lms.activeStudentId) || (lms.students || [])[0];
      const logs = JSON.parse(localStorage.getItem(AI_LOG_KEY) || "[]");
      logs.unshift({
        student: (stu && stu.name) || "Learner",
        book: (document.title || "Vedic Wisdom Institute").split("|")[0].trim(),
        lesson: location.pathname || "/",
        question: String(question || "").slice(0, 220),
        answer: String(answer || "").slice(0, 320),
        mode: modeLabel || (voiceMode ? "voice" : "text"),
        at: new Date().toISOString(),
      });
      localStorage.setItem(AI_LOG_KEY, JSON.stringify(logs.slice(0, 60)));
    } catch {}
  }

  function detectDefaultAgent() {
    const p = (location.pathname || "/").toLowerCase();
    if (/addiction|alcohol|smoking|vaping|gambling|pornography|gaming|social-media/.test(p)) return "l3";
    if (/anger|fear|marital|parent|burnout|inlaws|loneliness|grief|elderly/.test(p)) return "l2";
    if (/exam|study|student|focus|peer|school|assessment|classroom/.test(p)) return "l1";
    if (/university|college|book1[6-9]|book2[0-8]/.test(p)) return "v2";
    if (/books|reader|pdf/.test(p)) return "v1";
    if (/enroll|about|levels|courses|academy|study-plan/.test(p)) return "site";
    return "auto";
  }

  function getPageContext() {
    const path = location.pathname || "/";
    const title = (document.title || "").trim();
    const h1 = (document.querySelector("h1")?.textContent || "").replace(/\s+/g, " ").trim().slice(0, 180);
    const desc = (document.querySelector('meta[name="description"]')?.content || "").trim().slice(0, 260);
    const mainText = (document.querySelector("main, article, .vwa-hero-split, body")?.textContent || "")
      .replace(/\s+/g, " ")
      .trim()
      .slice(0, 950);
    return { path, title, h1, desc, mainText };
  }

  function getPageStarterPrompts() {
    const p = (location.pathname || "/").toLowerCase();
    if (p.includes("/courses/")) {
      return [
        { en: "Which mini-book helps overcome distraction or stress?", ta: "கவனச் சிதறல் அல்லது மன அழுத்தத்திற்கு எந்தச் சிறுநூல் உதவும்?", q: "Which counseling mini-book on gurukuladesam.org helps overcome phone/gaming distraction or stress, and how do I start?" },
        { en: "How do the 6 sessions and Recovery Badges work?", ta: "6 அமர்வுகள் & மீட்புப் பதக்கங்கள் எவ்வாறு செயல்படுகின்றன?", q: "Explain how the 40 counseling mini-books, 6 sessions, and Recovery Badges work." },
        { en: "Give me a 2-minute Vedic calm practice right now", ta: "இப்போதே 2 நிமிட வேத அமைதிப் பயிற்சி கூறுங்கள்", q: "Guide me through a practical 2-minute Vedic calm & breath reset grounded in Sivananda and Yoga Sutras." },
      ];
    }
    if (p.includes("/books/")) {
      return [
        { en: "Which textbook should a beginner start with?", ta: "புதிய மாணவர் எந்தப் பாடநூலில் தொடங்க வேண்டும்?", q: "Which of the 82 textbooks on gurukuladesam.org should a beginner start with, and how do I read or download Chapter PDFs?" },
        { en: "Summarize Thirukkural's key advice on learning", ta: "கல்வி குறித்து திருக்குறள் கூறும் முக்கிய நெறி என்ன?", q: "Summarize Thirukkural's core guidance on education, wisdom, and self-discipline with exact Adhikaram context." },
        { en: "How does Bhagavad Gita explain Karma Yoga?", ta: "பகவத் கீதை கர்ம யோகத்தை எவ்வாறு விளக்குகிறது?", q: "Explain Karma Yoga from the Bhagavad Gita clearly for a student." },
      ];
    }
    if (p.includes("/levels/") || p.includes("/assessment/") || p.includes("/study-plan/")) {
      return [
        { en: "Help me pick the right Academy Level for my age", ta: "என் வயதிற்கு ஏற்ற நிலையைத் தேர்வு செய்ய உதவுங்கள்", q: "Explain the 7 Academy Levels on gurukuladesam.org and help me choose the right level by age and experience." },
        { en: "How many hours per week does study take?", ta: "வாரம் எத்தனை மணி நேரம் படிக்க வேண்டும்?", q: "How many hours per week do the Academy levels require?" },
        { en: "What is the 3D Dharma framework?", ta: "3D அறப் பயிற்சி என்றால் என்ன?", q: "Explain Duty, Discipline, and Dignity in Vedic student life." },
      ];
    }
    if (p.includes("/student/")) {
      return [
        { en: "Build a daily student Dinacharya for focus", ta: "கவனத்திற்கான அன்றாட மாணவர் தினசரி அமை", q: "Give me a practical student Dinacharya (daily routine) for concentration, memory, and exam calm." },
        { en: "How do I beat exam anxiety using Vedic tools?", ta: "தேர்வு பயத்தை வெல்ல வேத வழிமுறைகள் என்ன?", q: "How can a student overcome exam anxiety and fear of failure using Vedic Life Coaching principles?" },
        { en: "Explain a famous Thirukkural for students", ta: "மாணவர்களுக்கான சிறந்த திருக்குறள் ஒன்றை விளக்குங்கள்", q: "Share and explain a practical Thirukkural couplet for students building discipline and focus." },
      ];
    }
    if (p.includes("/parent/")) {
      return [
        { en: "How can parents gently reduce screen addiction?", ta: "திரை பழக்கத்தை அன்புடன் குறைக்க பெற்றோர் என்ன செய்யலாம்?", q: "What Vedic parenting strategies help reduce children's screen or gaming addiction gently without conflict?" },
        { en: "Which books fit ages 5–12 at home?", ta: "5–12 வயது குழந்தைகளுக்கு வீட்டில் எந்த நூல்கள் ஏற்றவை?", q: "Which books and courses on gurukuladesam.org are best for children aged 5 to 12?" },
        { en: "How do we practice calm family harmony?", ta: "குடும்ப அமைதி & மரியாதையை எவ்வாறு வளர்ப்பது?", q: "Share Vedic Grihastha and family harmony practices for calm communication at home." },
      ];
    }
    if (p.includes("/classroom/") || p.includes("/enroll/")) {
      return [
        { en: "How do I enroll right now?", ta: "இப்போதே எவ்வாறு சேர்க்கை பெறுவது?", q: "Walk me step by step through enrollment and Live Q&A classes on gurukuladesam.org." },
        { en: "Who teaches the classes and in what languages?", ta: "வகுப்புகளை யார் எந்த மொழிகளில் கற்பிக்கிறார்கள்?", q: "Explain the classes, teachers, and English/Tamil bilingual learning options on gurukuladesam.org." },
        { en: "What makes Vedic Wisdom Institute unique?", ta: "வேத ஞானக் கழகத்தின் தனித்துவம் என்ன?", q: "What makes Vedic Wisdom Institute by Guru Kula Desam unique across its 7 levels and 40 counseling mini-books?" },
      ];
    }
    return [
      { en: "Guide me where to start on this site", ta: "இத்தளத்தில் எங்கிருந்து தொடங்குவது?", q: "I am new to Vedic Wisdom Institute (gurukuladesam.org). Guide me clearly on where to start based on my goals." },
      { en: "How do I build deep focus & overcome habits?", ta: "ஆழ்ந்த கவனம் & நல்ல பழக்கங்களை எவ்வாறு வளர்ப்பது?", q: "How do Vedic student coaching and counseling skills help build deep focus and overcome distracting habits?" },
      { en: "Teach me a verse from Gita or Thirukkural", ta: "கீதை அல்லது திருக்குறள் நல்வழி ஒன்று கற்பியுங்கள்", q: "Teach me one timeless practical lesson from Thirukkural or the Bhagavad Gita that I can apply today." },
    ];
  }

  /* =====================================================================
     UNIVERSAL NEURAL VOICE ENGINE (Cloudflare Deepgram Aura-2 TTS + Whisper STT)
     Works on 100% of browsers & OSes (Linux, Mac, Windows, iOS, Android)
     with zero broken OS speechSynthesis or blocked SpeechRecognition!
     ===================================================================== */
  let currentAudio = null;
  let currentAudioUrl = null;
  let ttsSessionSeq = 0;
  let ttsPaused = false;
  let ttsRate = 0.96;
  let ttsListeners = new Set();
  let ttsState = { active: false, paused: false, loading: false, chunk: 0, total: 0, label: "" };

  let mediaRecorder = null;
  let mediaStream = null;
  let recordedChunks = [];
  let recordTimer = null;

  function emitTtsState(patch) {
    ttsState = Object.assign({}, ttsState, patch);
    isSpeaking = ttsState.active && !ttsState.paused;
    document.querySelectorAll(".gkd-speak-indicator").forEach((el) => el.classList.toggle("active", isSpeaking));
    const stopBtn = document.getElementById("gkdVoiceStopBtn");
    if (stopBtn) stopBtn.style.display = (ttsState.active || ttsState.loading) ? "inline-flex" : "none";
    ttsListeners.forEach((fn) => { try { fn(ttsState); } catch {} });
  }

  function onTtsStateChange(fn) {
    ttsListeners.add(fn);
    return () => ttsListeners.delete(fn);
  }

  function stripForSpeech(md) {
    return String(md || "")
      .replace(/```[\s\S]*?```/g, " ")
      .replace(/`([^`]+)`/g, "$1")
      .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1")
      .replace(/https?:\/\/\S+/g, "")
      .replace(/^[#>*\-\d.]+\s+/gm, "")
      .replace(/[*_~|✦★✓→←]/g, " ")
      .replace(/\s+/g, " ")
      .trim();
  }

  function chunkForSpeech(cleanText, maxLen = 580) {
    const sentences = cleanText.split(/(?<=[.!?।])\s+/);
    const chunks = [];
    let buf = "";
    for (const rawS of sentences) {
      const s = rawS.trim();
      if (!s) continue;
      if (buf && (buf.length + 1 + s.length) > maxLen) {
        chunks.push(buf);
        buf = s;
      } else {
        buf = buf ? `${buf} ${s}` : s;
      }
      while (buf.length > maxLen) {
        const cut = buf.lastIndexOf(" ", maxLen);
        const idx = cut > 120 ? cut : maxLen;
        chunks.push(buf.slice(0, idx).trim());
        buf = buf.slice(idx).trim();
      }
    }
    if (buf) chunks.push(buf);
    return chunks.length ? chunks : [cleanText.slice(0, maxLen)];
  }

  function pickBrowserVoice(hasTamil) {
    if (!("speechSynthesis" in window)) return null;
    const voices = window.speechSynthesis.getVoices() || [];
    if (!voices.length) return null;
    if (hasTamil) {
      return voices.find((v) => /^ta[-_]IN/i.test(v.lang)) || voices.find((v) => /^ta/i.test(v.lang)) || null;
    }
    return (
      voices.find((v) => /^en[-_]IN/i.test(v.lang) && /natural|google|female|neerja/i.test(v.name)) ||
      voices.find((v) => /^en[-_]IN/i.test(v.lang)) ||
      voices.find((v) => /^en[-_](US|GB)/i.test(v.lang)) ||
      null
    );
  }

  function stopSpeaking() {
    ttsSessionSeq++;
    ttsPaused = false;
    if (currentAudio) {
      try { currentAudio.pause(); currentAudio.src = ""; } catch {}
      currentAudio = null;
    }
    if (currentAudioUrl) {
      try { URL.revokeObjectURL(currentAudioUrl); } catch {}
      currentAudioUrl = null;
    }
    if ("speechSynthesis" in window) {
      try { window.speechSynthesis.cancel(); } catch {}
    }
    emitTtsState({ active: false, paused: false, loading: false, chunk: 0, total: 0, label: "" });
  }

  function pauseOrResumeSpeaking() {
    if (!ttsState.active) return false;
    if (currentAudio) {
      if (currentAudio.paused) {
        ttsPaused = false;
        currentAudio.play().catch(() => {});
        emitTtsState({ paused: false });
      } else {
        ttsPaused = true;
        currentAudio.pause();
        emitTtsState({ paused: true });
      }
      return true;
    }
    if ("speechSynthesis" in window) {
      if (window.speechSynthesis.paused) {
        ttsPaused = false;
        window.speechSynthesis.resume();
        emitTtsState({ paused: false });
      } else {
        ttsPaused = true;
        window.speechSynthesis.pause();
        emitTtsState({ paused: true });
      }
      return true;
    }
    return false;
  }

  function setSpeakingRate(rate) {
    ttsRate = Math.max(0.75, Math.min(1.25, Number(rate) || 0.96));
    if (currentAudio) currentAudio.playbackRate = ttsRate;
  }

  const MALE_SPEAKERS = new Set(["orion", "zeus", "apollo"]);

  function resolveTtsOpts(cleanText, optsOrSpeaker) {
    const opts = typeof optsOrSpeaker === "string"
      ? { speaker: optsOrSpeaker }
      : (optsOrSpeaker || {});
    const hasTamil = /[\u0B80-\u0BFF]/.test(cleanText);
    const rawLang = String(opts.lang || "").toLowerCase();
    const lang = rawLang.startsWith("ta")
      ? "ta"
      : (rawLang.startsWith("en") ? "en" : (hasTamil ? "ta" : "en"));
    const speaker = String(
      opts.speaker || (opts.gender === "male" ? "orion" : "helena")
    ).toLowerCase();
    const gender = opts.gender
      ? String(opts.gender).toLowerCase()
      : (MALE_SPEAKERS.has(speaker) ? "male" : "female");
    return { lang, gender, speaker };
  }

  async function fetchNeuralTtsBlob(chunkText, opts) {
    const clean = String(chunkText || "").trim();
    if (!clean) throw new Error("Empty TTS text");
    const { lang, gender, speaker } = resolveTtsOpts(clean, opts);
    const resp = await fetch(TTS_API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: clean, lang, gender, speaker }),
    });
    if (!resp.ok) throw new Error(`TTS HTTP ${resp.status}`);
    const ct = resp.headers.get("content-type") || "";
    if (!ct.includes("audio")) throw new Error("Non-audio TTS response");
    return await resp.blob();
  }

  async function fetchChunkUrl(text, opts) {
    const clean = stripForSpeech(text);
    if (!clean) return null;
    try {
      const blob = await fetchNeuralTtsBlob(clean, opts);
      if (!blob || blob.size < 200) return null;
      return URL.createObjectURL(blob);
    } catch {
      return null;
    }
  }

  function speakBrowserFallback(chunks, seq, hasTamil, onDone) {
    if (!("speechSynthesis" in window)) {
      emitTtsState({ active: false, loading: false });
      if (onDone) onDone();
      return;
    }
    const voice = pickBrowserVoice(hasTamil);
    if (!voice && hasTamil) {
      // No Tamil OS voice installed; emit cleanly
      emitTtsState({ active: false, loading: false });
      if (onDone) onDone();
      return;
    }
    let idx = 0;
    const playNext = () => {
      if (seq !== ttsSessionSeq || idx >= chunks.length) {
        if (seq === ttsSessionSeq) {
          emitTtsState({ active: false, paused: false, loading: false, chunk: 0, total: 0 });
          if (onDone) onDone();
        }
        return;
      }
      emitTtsState({ active: true, paused: false, loading: false, chunk: idx + 1, total: chunks.length });
      const u = new SpeechSynthesisUtterance(chunks[idx++]);
      u.lang = hasTamil ? "ta-IN" : "en-IN";
      u.rate = ttsRate;
      if (voice) u.voice = voice;
      u.onend = playNext;
      u.onerror = playNext;
      window.speechSynthesis.speak(u);
    };
    playNext();
  }

  async function speakText(text, optsOrCb) {
    const opts = typeof optsOrCb === "function" ? { onDone: optsOrCb } : (optsOrCb || {});
    stopSpeaking();
    const clean = stripForSpeech(text);
    if (!clean) return;
    const cfg = loadCfg();
    ttsRate = Math.max(0.75, Math.min(1.25, Number(opts.rate || cfg.voiceRate || 0.96)));
    const seq = ++ttsSessionSeq;
    const ttsOpts = resolveTtsOpts(clean, opts);
    const isTamil = ttsOpts.lang === "ta";
    const speakChunks = chunkForSpeech(clean, isTamil ? 360 : 560);
    const label = opts.label || "";

    emitTtsState({ active: true, paused: false, loading: true, chunk: 1, total: speakChunks.length, label });

    // Pre-fetch next chunk while current chunk plays for gapless studio narration
    // (English via Deep Male/Female Aura-2 + Tamil via Free Google Tamil TTS MP3 on /api/tts)
    let nextPromise = fetchNeuralTtsBlob(speakChunks[0], ttsOpts).catch(() => null);

    for (let i = 0; i < speakChunks.length; i++) {
      if (seq !== ttsSessionSeq) return;
      emitTtsState({ active: true, paused: false, loading: i === 0, chunk: i + 1, total: speakChunks.length, label });
      const blob = await nextPromise;
      if (seq !== ttsSessionSeq) return;
      if (i + 1 < speakChunks.length) {
        nextPromise = fetchNeuralTtsBlob(speakChunks[i + 1], ttsOpts).catch(() => null);
      }
      if (!blob || blob.size < 200) {
        // Offline emergency fallback to chunked browser speech if /api/tts is unreachable
        speakBrowserFallback(speakChunks.slice(i), seq, isTamil, opts.onDone);
        return;
      }

      emitTtsState({ active: true, paused: false, loading: false, chunk: i + 1, total: speakChunks.length, label });
      const url = URL.createObjectURL(blob);
      currentAudioUrl = url;
      const audio = new Audio(url);
      audio.playbackRate = ttsRate;
      currentAudio = audio;

      const played = await new Promise((resolve) => {
        audio.onended = () => resolve(true);
        audio.onerror = () => resolve(false);
        audio.play().catch(() => resolve(false));
      });

      try { URL.revokeObjectURL(url); } catch {}
      if (currentAudioUrl === url) currentAudioUrl = null;
      if (currentAudio === audio) currentAudio = null;
      if (seq !== ttsSessionSeq) return;
      if (!played) {
        speakBrowserFallback(speakChunks.slice(i), seq, isTamil, opts.onDone);
        return;
      }
    }

    if (seq === ttsSessionSeq) {
      emitTtsState({ active: false, paused: false, loading: false, chunk: 0, total: 0, label: "" });
      if (opts.onDone) opts.onDone();
    }
  }

  function stopVoiceCapture() {
    if (recordTimer) { clearTimeout(recordTimer); recordTimer = null; }
    if (mediaRecorder && mediaRecorder.state === "recording") {
      try { mediaRecorder.stop(); } catch {}
      return true;
    }
    if (activeRec) {
      try { activeRec.stop(); } catch {}
      return true;
    }
    return false;
  }

  /**
   * Universal Microphone Capture:
   * Uses MediaRecorder + Cloudflare Whisper-v3-Turbo (/api/stt) which works across ALL browsers
   * (Linux Chrome, Firefox, Edge, Safari, Android, iOS) in both English & Tamil!
   */
  function startVoiceCapture({ onInterim, onFinal, onState }) {
    stopSpeaking();
    if (isListening) {
      stopVoiceCapture();
      return true;
    }

    if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia && typeof MediaRecorder !== "undefined") {
      navigator.mediaDevices.getUserMedia({ audio: true }).then((stream) => {
        mediaStream = stream;
        recordedChunks = [];
        const mime = ["audio/webm;codecs=opus", "audio/webm", "audio/ogg;codecs=opus", "audio/mp4"]
          .find((m) => MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(m)) || "";
        const rec = mime ? new MediaRecorder(stream, { mimeType: mime }) : new MediaRecorder(stream);
        mediaRecorder = rec;
        isListening = true;
        if (onState) onState("listening");
        if (onInterim) onInterim(t("Recording… speak naturally, then tap the Mic button again to send.", "பதிவு செய்கிறேன்… பேசி முடித்ததும் மைக் பொத்தானை மீண்டும் அழுத்தவும்."));

        rec.ondataavailable = (ev) => {
          if (ev.data && ev.data.size > 0) recordedChunks.push(ev.data);
        };
        rec.onstop = async () => {
          isListening = false;
          if (recordTimer) { clearTimeout(recordTimer); recordTimer = null; }
          try { stream.getTracks().forEach((tr) => tr.stop()); } catch {}
          mediaStream = null;
          mediaRecorder = null;

          const blob = new Blob(recordedChunks, { type: mime || "audio/webm" });
          recordedChunks = [];
          if (blob.size < 600) {
            if (onState) onState("idle");
            return;
          }
          if (onState) onState("transcribing");
          if (onInterim) onInterim(t("Understanding your voice…", "உங்கள் குரலைப் புரிந்துகொள்கிறேன்…"));
          try {
            const resp = await fetch(STT_API, {
              method: "POST",
              headers: {
                "Content-Type": blob.type || "audio/webm",
                "X-STT-Lang": isTa() ? "ta" : "en",
              },
              body: blob,
            });
            const data = await resp.json();
            if (onState) onState("idle");
            const txt = String((data && data.text) || "").trim();
            if (txt && onFinal) onFinal(txt);
            else if (onState) onState("error", "no_speech");
          } catch {
            if (onState) onState("error", "stt_network");
          }
        };

        rec.start(250);
        // Auto-stop after 14s so students don't accidentally leave mic open
        recordTimer = setTimeout(() => {
          if (rec.state === "recording") rec.stop();
        }, 14000);
      }).catch((err) => {
        isListening = false;
        const code = err && (err.name === "NotAllowedError" || err.name === "PermissionDeniedError") ? "not-allowed" : "mic_unavailable";
        if (onState) onState("error", code);
      });
      return true;
    }

    // Legacy fallback if MediaRecorder is missing
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
      if (onState) onState("unsupported");
      return false;
    }
    const rec = new SR();
    activeRec = rec;
    rec.lang = isTa() ? "ta-IN" : "en-IN";
    rec.continuous = false;
    rec.interimResults = true;
    let finalTxt = "";
    rec.onstart = () => { isListening = true; if (onState) onState("listening"); };
    rec.onresult = (ev) => {
      let interim = "";
      for (let i = ev.resultIndex; i < ev.results.length; i++) {
        const chunk = ev.results[i][0]?.transcript || "";
        if (ev.results[i].isFinal) finalTxt += chunk;
        else interim += chunk;
      }
      if (onInterim) onInterim((finalTxt + " " + interim).trim());
    };
    rec.onerror = (ev) => { isListening = false; activeRec = null; if (onState) onState("error", ev.error || "mic_error"); };
    rec.onend = () => {
      isListening = false; activeRec = null;
      if (onState) onState("idle");
      if (finalTxt.trim() && onFinal) onFinal(finalTxt.trim());
    };
    try { rec.start(); return true; } catch { isListening = false; activeRec = null; return false; }
  }

  window.GKD_VOICE = {
    speak: speakText,
    stop: stopSpeaking,
    pauseOrResume: pauseOrResumeSpeaking,
    setRate: setSpeakingRate,
    fetchChunkUrl: fetchChunkUrl,
    getState: () => ttsState,
    onStateChange: onTtsStateChange,
    startMic: startVoiceCapture,
    stopMic: stopVoiceCapture,
  };

  /* =====================================================================
     CLEAN MARKDOWN RENDERER (headings, bold, lists, internal links)
     ===================================================================== */
  function renderMarkdown(raw) {
    // Extract optional <think>...</think> Chain-of-Thought blocks into collapsible frontier-style disclosure
    let thinkHtml = "";
    let bodyRaw = String(raw || "");
    const thinkMatch = bodyRaw.match(/<think>([\s\S]*?)<\/think>/i);
    if (thinkMatch) {
      const thought = thinkMatch[1].trim();
      bodyRaw = bodyRaw.replace(/<think>[\s\S]*?<\/think>/gi, "").trim();
      if (thought) {
        thinkHtml = `<details class="gkd-think-box"><summary>✦ ${t("Reasoning & Reflection", "சிந்தனைப் பகுப்பாய்வு")}</summary><div class="gkd-think-body">${esc(thought).replace(/\n/g, "<br>")}</div></details>`;
      }
    } else if (/^<think>/i.test(bodyRaw) && !/<\/think>/i.test(bodyRaw)) {
      const partial = bodyRaw.replace(/^<think>/i, "").trim();
      return `<details class="gkd-think-box" open><summary>✦ ${t("Thinking deeply…", "ஆழமாகச் சிந்திக்கிறேன்…")}</summary><div class="gkd-think-body">${esc(partial).replace(/\n/g, "<br>")}</div></details>`;
    }

    const root = rootBase();
    const resolveHref = (href) => {
      const h = String(href || "").trim();
      if (/^https?:\/\//i.test(h)) return h;
      if (h.startsWith("/")) return `${root}${h}`;
      return h;
    };
    const inlineFmt = (line) => {
      let s = esc(line);
      // Markdown links [label](url)
      s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_, lbl, url) => {
        const safeUrl = resolveHref(url);
        const ext = /^https?:\/\//i.test(safeUrl) && !safeUrl.includes("gurukuladesam.org");
        return `<a href="${esc(safeUrl)}"${ext ? ' target="_blank" rel="noopener"' : ""}>${lbl}</a>`;
      });
      // Bare internal site paths like `/courses/` or `/books/book1/`
      s = s.replace(/(^|[\s(])(\/(?:courses|books|levels|assessment|classroom|student|parent|teacher|admin|enroll|reader|study-plan|school|college|university|about|my-learning|boards|videos|audio|settings)(?:\/[a-z0-9\-_]*)*\/?)/gi, (m, pre, path) => {
        return `${pre}<a href="${esc(resolveHref(path))}">${path}</a>`;
      });
      // Inline code
      s = s.replace(/`([^`]+)`/g, "<code>$1</code>");
      // Bold + Italic
      s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
      s = s.replace(/(^|[^*])\*([^*]+)\*(?!\*)/g, "$1<em>$2</em>");
      return s;
    };

    const lines = bodyRaw.replace(/\r\n/g, "\n").split("\n");
    const out = [];
    let inUl = false;
    let inOl = false;
    const closeLists = () => {
      if (inUl) { out.push("</ul>"); inUl = false; }
      if (inOl) { out.push("</ol>"); inOl = false; }
    };

    for (const rawLine of lines) {
      const line = rawLine.trim();
      if (!line) { closeLists(); continue; }
      const hMatch = line.match(/^(#{1,4})\s+(.+)$/);
      if (hMatch) {
        closeLists();
        const lvl = Math.min(4, hMatch[1].length + 1);
        out.push(`<h${lvl} class="gkd-md-h">${inlineFmt(hMatch[2])}</h${lvl}>`);
        continue;
      }
      const ulMatch = line.match(/^(?:[-*•])\s+(.+)$/);
      if (ulMatch) {
        if (inOl) { out.push("</ol>"); inOl = false; }
        if (!inUl) { out.push('<ul class="gkd-md-list">'); inUl = true; }
        out.push(`<li>${inlineFmt(ulMatch[1])}</li>`);
        continue;
      }
      const olMatch = line.match(/^\d+[.)]\s+(.+)$/);
      if (olMatch) {
        if (inUl) { out.push("</ul>"); inUl = false; }
        if (!inOl) { out.push('<ol class="gkd-md-list">'); inOl = true; }
        out.push(`<li>${inlineFmt(olMatch[1])}</li>`);
        continue;
      }
      if (line.startsWith("> ")) {
        closeLists();
        out.push(`<blockquote class="gkd-md-quote">${inlineFmt(line.slice(2))}</blockquote>`);
        continue;
      }
      closeLists();
      out.push(`<p class="gkd-md-p">${inlineFmt(line)}</p>`);
    }
    closeLists();
    return thinkHtml + out.join("");
  }

  /* =====================================================================
     15-SKILL GROUNDED RETRIEVAL + SERVER-FIRST OPEN-WEIGHT AI + FALLBACK
     ===================================================================== */
  async function ensureIndex() {
    if (INDEX) return INDEX;
    try {
      const r = await fetch(INDEX_URL);
      if (r.ok) {
        INDEX = await r.json();
        return INDEX;
      }
    } catch {}
    const base = rootBase();
    INDEX = {
      total_skills: 1,
      total_chapters: 1,
      skills: [{
        slug: "gkd-skill-vedic-wisdom-institute-site",
        title: "Vedic Wisdom Institute Site Skill",
        description: "Complete website directory & curriculum guide",
        cheatsheet_file: `${base}/skill/cheatsheet.md`,
        keywords: ["vedic", "courses", "books", "enroll", "levels", "school", "university", "counseling"],
        chapters: [{ id: "SKILL", file: `${base}/skill/SKILL.md`, title: "Website Skill Master Index", core_idea: "Complete guide to gurukuladesam.org", keywords: [] }]
      }]
    };
    return INDEX;
  }

  async function fetchSkillFile(relPath) {
    if (!relPath) return "";
    const url = relPath.startsWith("http") || relPath.startsWith(".") || relPath.startsWith("/") ? relPath : `${AI_API_BASE}/${relPath}`;
    if (mdCache.has(url)) return mdCache.get(url);
    try {
      const r = await fetch(url);
      const txt = r.ok ? await r.text() : "";
      mdCache.set(url, txt);
      return txt;
    } catch {
      return "";
    }
  }

  function retrieveTopChapters(query, agentId, pageCtx) {
    if (!INDEX || !INDEX.skills) return [];
    const agent = AGENTS.find((a) => a.id === agentId) || AGENTS[0];
    const pool = agent.slugs ? INDEX.skills.filter((s) => agent.slugs.includes(s.slug)) : INDEX.skills;
    const rawTerms = `${query} ${pageCtx.h1 || ""}`.toLowerCase().split(/[^a-z0-9\u0B80-\u0BFF]+/).filter((x) => x.length >= 3);
    const qTerms = String(query || "").toLowerCase().split(/[^a-z0-9\u0B80-\u0BFF]+/).filter((x) => x.length >= 3);
    const hits = [];

    for (const s of pool) {
      const sHay = `${s.title} ${s.description} ${(s.keywords || []).join(" ")}`.toLowerCase();
      let sScore = 0;
      for (const term of qTerms) if (sHay.includes(term)) sScore += 2;
      for (const ch of (s.chapters || [])) {
        const cHay = `${ch.title} ${ch.core_idea || ""} ${(ch.keywords || []).join(" ")}`.toLowerCase();
        let sc = sScore * 0.45;
        for (const term of qTerms) {
          if (ch.title.toLowerCase().includes(term)) sc += 6;
          else if (cHay.includes(term)) sc += (term.length > 5 ? 3.5 : 2);
        }
        for (const term of rawTerms) if (cHay.includes(term)) sc += 0.35;
        if (sc > 0.6) hits.push({ score: sc, skill: s, chapter: ch });
      }
    }
    hits.sort((a, b) => b.score - a.score);
    return hits.slice(0, 4);
  }

  function extractGroundedBullets(md, query) {
    const qTerms = String(query || "").toLowerCase().split(/[^a-z0-9\u0B80-\u0BFF]+/).filter((x) => x.length >= 3);
    const lines = String(md || "").split("\n").map((l) => l.trim()).filter(Boolean);
    const scored = [];
    for (const ln of lines) {
      if (ln.startsWith("#") || ln.startsWith("|---") || ln.startsWith("<!--") || ln.length < 20) continue;
      const low = ln.toLowerCase();
      let sc = 0;
      for (const term of qTerms) if (low.includes(term)) sc += (term.length > 5 ? 3 : 2);
      if (ln.startsWith("-") || ln.startsWith("1.") || ln.startsWith("|")) sc += 0.6;
      if (sc > 0) scored.push({ sc, ln });
    }
    scored.sort((a, b) => b.sc - a.sc);
    return scored.slice(0, 4).map((x) => x.ln.replace(/^\s*[-*]\s*/, ""));
  }

  async function runZeroModelAnswer(query, hits, pageCtx) {
    if (!hits.length) {
      return isTa()
        ? `நான் குரு குல தேசத்தின் 15 வேத மற்றும் ஆலோசனைத் திறன்களிலும் தேடினேன்.\n\nநீங்கள் இவற்றைப் பற்றிக் கேட்கலாம்:\n- மாணவர் சேர்க்கை, 7 நிலைகள், 82 பாடநூல்கள் அல்லது 40 ஆலோசனைச் சிறுநூல்கள்\n- மாணவர் கவனம், தேர்வு பயம், கோபம், குடும்ப அமைதி அல்லது அடிமைத்தன மீட்பு\n- திருக்குறள், பகவத் கீதை, பதஞ்சலி யோகம், ஆதி சங்கரர், பிரம்ம சூத்திரம் அல்லது ஆயுர்வேதம்`
        : `I searched all 15 verified Guru Kula Desam skills locally while viewing **${pageCtx.title}**.\n\nTry asking about:\n- Student enrollment, the 7 Academy Levels, 82 Textbooks, or 40 Counseling Mini-Books\n- Student study focus, exam anxiety, anger, fear, family harmony, or addiction recovery\n- Thirukkural, Chanakya/Vidura Niti, Bhagavad Gita, Patanjali Yoga Sutras, Adi Shankaracharya, Brahma Sutras, Yoga Vasishtha, or Ayurveda`;
    }
    const blocks = [];
    for (const h of hits.slice(0, 2)) {
      const md = await fetchSkillFile(h.chapter.file);
      const bullets = extractGroundedBullets(md, query);
      let b = `### ${h.chapter.title}\n${h.chapter.core_idea || ""}`;
      if (bullets.length) b += `\n- ${bullets.slice(0, 3).join("\n- ")}`;
      blocks.push(b);
    }
    return `${blocks.join("\n\n")}\n\n*Grounded directly from verified Guru Kula Desam skills (Local Zero-Model Mode).*`;
  }

  async function buildSystemPrompt(hits, agentId, pageCtx, extraLessonContext, compactLocal) {
    const agent = AGENTS.find((a) => a.id === agentId) || AGENTS[0];
    const langInstruction = isTa()
      ? "Respond warmly in clear, natural Tamil (you may include key Sanskrit/English terms in parentheses when helpful)."
      : "Respond warmly in clear, concise, practical English (include original Tamil/Sanskrit terms with plain meaning when helpful).";
    const activeRole = (window.GkdAuth && window.GkdAuth.getRole && window.GkdAuth.getRole()) || document.documentElement.dataset.role || "admin";

    if (compactLocal) {
      const topHit = hits[0] ? `${hits[0].chapter.title}: ${(hits[0].chapter.core_idea || "").slice(0, 220)}` : "";
      const extra = extraLessonContext ? `\nLesson: ${extraLessonContext.slice(0, 260)}` : "";
      return `You are ${agent.en} at Guru Kula Desam (gurukuladesam.org — Duty. Dignity. Discipline. Divinity.).
Active User Role: ${activeRole.toUpperCase()}. ${langInstruction}
FORMAT (STRICT — NEVER A WALL OF TEXT):
1. Start with a 1-sentence **Summary**.
2. Then list 3-4 concise bullet points (- **Concept:** clear explanation).
3. End with 1 short **Takeaway** (total under 140 words).
Page: ${pageCtx.title}${topHit ? `\nContext: ${topHit}` : ""}${extra}`;
    }

    const parts = [
      `CURRENT PAGE ON gurukuladesam.org: ${pageCtx.path} | Title: ${pageCtx.title} | Heading: ${pageCtx.h1}\nSummary: ${pageCtx.desc || pageCtx.mainText.slice(0, 450)}`
    ];
    if (extraLessonContext) {
      parts.push(`=== ACTIVE LESSON / COURSE CONTEXT ===\n${extraLessonContext}`);
    }
    for (const h of hits.slice(0, 2)) {
      const md = await fetchSkillFile(h.chapter.file);
      if (md) parts.push(`=== SKILL CHAPTER (${h.skill.slug} / ${h.chapter.title}) ===\n${md.slice(0, 1450)}`);
    }
    if (hits[0]?.skill?.cheatsheet_file) {
      const cs = await fetchSkillFile(hits[0].skill.cheatsheet_file);
      if (cs) parts.push(`=== AGENT CHEATSHEET (${hits[0].skill.slug}) ===\n${cs.slice(0, 900)}`);
    }
    return `You are the deeply thoughtful, reasoning Vedic Acharya & Mentor (${agent.en}) inside https://gurukuladesam.org (Guru Kula Desam — Duty. Dignity. Discipline. Divinity.).
ACTIVE USER ROLE: ${activeRole.toUpperCase()} (tailor your tone, examples, and recommended pages specifically for a ${activeRole}).
REASONING & FORMATTING RULES (STRICT — NEVER WRITE A WALL OF TEXT):
1. ${langInstruction}
2. ALWAYS format every reply with scannable structure for students:
   - **Summary:** 1 clear sentence answering the question directly.
   - **Key Concepts:** 3 to 5 crisp bullet points (\`- **Concept Name:** short explanation\`).
   - **Next Step / Practice:** 1 brief actionable takeaway (include relative site links like /boards/, /books/, /courses/, /levels/, /reader/, /audio/ when helpful).
3. Keep replies concise (100–180 words unless deep scholarly analysis is explicitly requested) and never dump raw markdown or unbroken long paragraphs.
4. Ground references in the active page/lesson context and verified skill chapters below. Never invent verse numbers, URLs, or medical diagnoses.
5. CRISIS SAFETY GATE: For self-harm, suicide, severe alcohol/substance withdrawal (seizures, delirium tremens, hallucinations), domestic violence, or abuse, IMMEDIATELY lead with Level 4 Human Counselor (Founder/Guru) + India Tele-MANAS 14416 / KIRAN 1800-599-0019 / Emergency 112.

${parts.join("\n\n")}`;
  }

  function formatStudentReply(raw) {
    const txt = String(raw || "").trim();
    if (!txt) return txt;
    // Preserve <think> block separately while ensuring body is scannable (summary + bullets, never a wall of text)
    const thinkM = txt.match(/^(\s*<think>[\s\S]*?<\/think>\s*)/i);
    const prefix = thinkM ? thinkM[1] : "";
    const body = (thinkM ? txt.slice(prefix.length) : txt).trim();
    // Already structured with markdown bullets, numbered lists, or headings
    if (/^\s*(?:[-*•]|\d+[.)]|#{1,4})\s+/m.test(body)) return txt;
    // Split unbroken multi-sentence paragraphs into a 1-line summary + clean bullet list
    const sentences = body
      .replace(/\s+/g, " ")
      .split(/(?<=[.!?।])\s+/)
      .map((s) => s.trim())
      .filter((s) => s.length > 4);
    if (sentences.length <= 2 && body.length < 220) return txt;
    const summary = sentences[0];
    const bullets = sentences.slice(1, 6).map((s) => `- ${s}`).join("\n");
    return `${prefix}**${t("Summary:", "சுருக்கம்:")}** ${summary}\n\n${bullets}`;
  }

  async function callOpenAICompatible(endpoint, apiKey, modelId, messages, opts = {}) {
    const headers = { "Content-Type": "application/json" };
    if (apiKey) headers["Authorization"] = `Bearer ${apiKey}`;
    const bodyObj = {
      model: modelId || "auto",
      max_tokens: opts.maxTokens || 720,
      temperature: 0.35,
      messages,
    };
    if (opts.edgeContext && typeof opts.edgeContext === "object") {
      bodyObj.context = opts.edgeContext;
    }
    const resp = await fetch(endpoint, {
      method: "POST",
      headers,
      body: JSON.stringify(bodyObj),
    });
    const data = await resp.json();
    const content = data?.content || data?.choices?.[0]?.message?.content || "";
    if (!resp.ok || !content) throw new Error(data?.error?.message || data?.error || `HTTP ${resp.status}`);
    return { text: content, label: data.model_label || modelId || "Server AI", cache: data.cache || "" };
  }

  function buildReaderContextSummary(q) {
    const api = window.GKD_PORTAL_API;
    if (!api || !api.getCurrentContext) return "";
    const ctx = api.getCurrentContext();
    if (!ctx || (!ctx.bookTitleEn && !ctx.bookTitleTa && !ctx.chapterTitleEn)) return "";
    const chapters = Array.isArray(ctx.allChapters) ? ctx.allChapters : [];
    let ch = chapters.find((c) => Number(c.num) === Number(ctx.chapterNumber)) || chapters[ctx.chapterIndex || 0] || null;
    const chM = String(q || "").match(/(?:chapter|ch\.?|இயல்)\s*(\d{1,2})/i);
    if (chM && chapters.length) {
      const req = Number(chM[1]);
      ch = chapters.find((c) => Number(c.num) === req) || chapters[req - 1] || ch;
    }
    const chNum = (ch && ch.num) || ctx.chapterNumber || 1;
    const chTitleEn = (ch && ch.title_en) || ctx.chapterTitleEn || "";
    const chTitleTa = (ch && ch.title_ta) || ctx.chapterTitleTa || "";
    const chIntro = (ch && ch.intro) || ctx.chapterIntro || "";
    const lessons = (ch && Array.isArray(ch.lessons)) ? ch.lessons : (ctx.chapterLessons || []);
    const lines = [
      `STRICT INSTRUCTION: The student is actively reading this textbook chapter. Answer strictly about this textbook and chapter — never substitute another book or scripture.`,
      `Active Textbook: ${ctx.bookTitleEn || ""}${ctx.bookTitleTa ? ` (${ctx.bookTitleTa})` : ""}`,
      `Target Chapter: Chapter ${chNum}: ${chTitleEn}${chTitleTa ? ` (${chTitleTa})` : ""}`,
    ];
    if (chIntro) lines.push(`Chapter Overview: ${chIntro}`);
    if (lessons.length) {
      lines.push(`Lessons in Chapter ${chNum}:`);
      lessons.forEach((l, i) => {
        const code = l.num || `${chNum}.${i + 1}`;
        lines.push(`- ${code} ${l.title_en || l.title_ta}: ${(l.meaning || l.key_takeaway || "").slice(0, 140)}`);
      });
    }
    return lines.join("\n");
  }

  async function queryOpenWeight(question, opts = {}) {
    const pageCtx = getPageContext();
    const agentId = opts.agentId || detectDefaultAgent();
    const cfg = loadCfg();
    const engineSpec = opts.engine || cfg.engineSpec || "cloud:auto";
    const readerCtx = opts.extraContext || buildReaderContextSummary(question);
    const skipSkills = Boolean(opts.skipSkillRetrieval || readerCtx);
    let hits = [];
    if (!skipSkills) {
      await ensureIndex();
      hits = retrieveTopChapters(question, agentId, pageCtx);
    }
    const history = Array.isArray(opts.history) ? opts.history : [];

    if (engineSpec === "zero") {
      if (readerCtx) {
        const ctxLines = readerCtx.split("\n").filter((l) => !l.startsWith("STRICT INSTRUCTION:"));
        const head = ctxLines.slice(0, 3).join(" — ");
        const items = ctxLines.filter((l) => l.startsWith("- ")).slice(0, 8);
        return {
          text: `**${t("Summary:", "சுருக்கம்:")}** ${head}\n\n${items.join("\n")}`,
          hits: [],
          engineLabel: t("Active Chapter Guide", "பாட இயல் வழிகாட்டி"),
        };
      }
      const text = await runZeroModelAnswer(question, hits, pageCtx);
      return { text, hits, engineLabel: t("Grounded Skills", "வேதத் திறன்கள்") };
    }

    const sysPrompt = await buildSystemPrompt(hits, agentId, pageCtx, readerCtx, false);
    const messages = [
      { role: "system", content: sysPrompt },
      ...history.slice(-6),
      { role: "user", content: question },
    ];

    // 1. Custom Server Endpoint (e.g., Self-Hosted Google Cloud LLM VM / vLLM / Ollama Server)
    if (cfg.endpoint && /^https?:\/\//i.test(cfg.endpoint) && !cfg.endpoint.includes("googleapis.com")) {
      const r = await callOpenAICompatible(cfg.endpoint, cfg.apiKey || "", cfg.model || "auto", messages, opts);
      return { text: r.text, hits, engineLabel: r.label };
    }

    // 2. Primary Server AI Worker (https://ai.gurukuladesam.org/api/chat — Ultra Edge Cache + GCP LLM / Cloudflare AI)
    // Strictly ZERO client-side WebGPU or ONNX model downloads so old PCs & phones stay fast and light!
    const apiCtx = (window.GKD_PORTAL_API && window.GKD_PORTAL_API.getCurrentContext) ? window.GKD_PORTAL_API.getCurrentContext() : null;
    const activeRole = (window.GkdAuth && window.GkdAuth.getRole && window.GkdAuth.getRole()) || document.documentElement.dataset.role || "student";
    const edgeContext = opts.edgeContext || {
      bookKey: (apiCtx && apiCtx.bookKey) || "",
      chapterNum: (apiCtx && apiCtx.chapterNumber) || 0,
      lessonNum: (apiCtx && apiCtx.lesson && apiCtx.lesson.num) || "",
      lang: isTa() ? "ta" : "en",
      role: activeRole,
    };
    const modelId = engineSpec.startsWith("cloud:") ? engineSpec.slice(6) : (engineSpec === "auto" ? "auto" : engineSpec);
    const r = await callOpenAICompatible(CHAT_API, "", modelId || "auto", messages, { ...opts, edgeContext });
    return { text: r.text, hits, engineLabel: r.label, cache: r.cache };
  }

  /* =====================================================================
     STYLES — 100% Native to editorial.css v5.0 Executive Optical-White
     ===================================================================== */
  function injectStyles() {
    if (document.getElementById("gkd-teacher-native-css")) return;
    const style = document.createElement("style");
    style.id = "gkd-teacher-native-css";
    style.textContent = `
      /* Prevent off-canvas drawer from ever creating horizontal scrollbar */
      html, body { overflow-x: clip; }

      /* Header Native Ask Teacher Button */
      .gkd-nav-teacher-btn{
        display:inline-flex;align-items:center;gap:6px;height:32px;padding:0 10px;
        border-radius:999px;border:1px solid #E5E7EB;background:#F6F7F9;color:#0B0D12;
        font:600 12px/1 var(--font-sans,"Instrument Sans",system-ui,sans-serif);
        cursor:pointer;white-space:nowrap;transition:all .15s ease;flex-shrink:0;
      }
      .gkd-nav-teacher-btn:hover{border-color:#9F1239;color:#9F1239;background:#FFF1F2;}
      .gkd-nav-teacher-btn .gkd-live-dot{width:7px;height:7px;border-radius:50%;background:#047857;box-shadow:0 0 0 3px rgba(4,120,87,.14);}
      @media(max-width:1280px){html[data-lang="ta"] .gkd-nav-teacher-btn{display:none;}}
      @media(max-width:960px){.gkd-nav-teacher-btn{display:none;}}

      /* Inline Contextual "Ask Your Vedic Teacher" Strip */
      .gkd-inline-teacher-sec{
        padding:22px 0;background:#FFFFFF;border-bottom:1px solid var(--border,#E5E7EB);
      }
      .gkd-inline-teacher-card{
        background:linear-gradient(180deg,#FFFFFF 0%,#F8FAFC 100%);
        border:1px solid var(--border-strong,#CBD5E1);border-radius:16px;
        padding:18px 22px;box-shadow:0 6px 24px rgba(11,13,18,.04);
        display:grid;grid-template-columns:minmax(220px,0.95fr) minmax(300px,1.55fr);gap:18px 26px;align-items:center;
      }
      @media(max-width:920px){.gkd-inline-teacher-card{grid-template-columns:1fr;padding:16px;}}
      .gkd-it-brand{display:flex;align-items:flex-start;gap:12px;}
      .gkd-it-avatar{
        width:42px;height:42px;border-radius:50%;border:1px solid var(--border,#E5E7EB);
        background:#FFFFFF;padding:2px;flex-shrink:0;position:relative;
      }
      .gkd-it-avatar img{width:100%;height:100%;border-radius:50%;object-fit:cover;}
      .gkd-it-avatar::after{
        content:"";position:absolute;right:0;bottom:0;width:10px;height:10px;border-radius:50%;
        background:#047857;border:2px solid #FFFFFF;
      }
      .gkd-it-kicker{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:#9F1239;margin-bottom:2px;}
      .gkd-it-title{margin:0;font-family:var(--font-display,"Plus Jakarta Sans",sans-serif);font-size:1.05rem;font-weight:700;color:#0B0D12;letter-spacing:-.015em;}
      .gkd-it-sub{margin:3px 0 0;font-size:.83rem;color:#3F4450;line-height:1.45;}

      .gkd-it-form{display:flex;gap:8px;align-items:center;background:#FFFFFF;border:1px solid #CBD5E1;border-radius:12px;padding:5px 6px 5px 14px;transition:border-color .15s,box-shadow .15s;}
      .gkd-it-form:focus-within{border-color:#9F1239;box-shadow:0 0 0 3px rgba(159,18,57,.1);}
      .gkd-it-form input{flex:1;min-width:0;border:none;background:transparent;color:#0B0D12;font:500 14px/1.4 var(--font-sans,sans-serif);outline:none;padding:6px 0;}
      .gkd-it-form input::placeholder{color:#6B7280;}
      .gkd-icon-btn{
        display:inline-flex;align-items:center;justify-content:center;gap:5px;
        height:36px;min-width:36px;padding:0 10px;border-radius:9px;
        border:1px solid #E5E7EB;background:#F6F7F9;color:#0B0D12;
        font:600 12.5px/1 var(--font-sans,sans-serif);cursor:pointer;transition:all .15s;flex-shrink:0;
      }
      .gkd-icon-btn:hover{border-color:#9F1239;color:#9F1239;background:#FFF1F2;}
      .gkd-icon-btn.listening{background:#9F1239;border-color:#9F1239;color:#FFFFFF;animation:gkdPulse 1.2s infinite;}
      .gkd-ask-submit{
        display:inline-flex;align-items:center;gap:6px;height:36px;padding:0 15px;border-radius:9px;
        border:none;background:#0F172A;color:#FFFFFF;font:600 13px/1 var(--font-sans,sans-serif);
        cursor:pointer;transition:background .15s;flex-shrink:0;
      }
      .gkd-ask-submit:hover{background:#9F1239;}
      .gkd-ask-submit:disabled{opacity:.5;cursor:not-allowed;}
      .gkd-it-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:9px;}
      .gkd-chip{
        background:#FFFFFF;color:#3F4450;border:1px solid #E5E7EB;border-radius:999px;
        padding:5px 11px;font:600 11.5px/1.2 var(--font-sans,sans-serif);cursor:pointer;transition:all .14s;
      }
      .gkd-chip:hover{border-color:#9F1239;color:#9F1239;background:#FFF1F2;}

      /* Floating Guru Emblem Button (bottom-right) */
      .gkd-fab-dock{
        position:fixed;right:20px;bottom:20px;z-index:99980;
        display:inline-flex;align-items:center;
        background:linear-gradient(135deg,#9E2414 0%,#B8321A 60%,#7F1B0E 100%);
        color:#FFFFFF;
        border:2px solid rgba(245,204,92,.82);border-radius:999px;padding:5px 14px 5px 6px;
        box-shadow:0 12px 32px rgba(127,27,14,.36), 0 0 0 3px rgba(245,204,92,.16);
        transition:transform .18s ease, box-shadow .18s ease;
      }
      .gkd-fab-dock:hover{transform:translateY(-2px);box-shadow:0 16px 38px rgba(127,27,14,.46), 0 0 0 4px rgba(245,204,92,.28);}
      .gkd-fab-main{
        display:inline-flex;align-items:center;gap:9px;border:none;background:transparent;color:#FFFFFF;
        padding:2px 2px;border-radius:999px;
        font:700 13px/1.15 var(--font-display,"Plus Jakarta Sans",sans-serif);cursor:pointer;
      }
      .gkd-fab-avatar{
        width:36px;height:36px;border-radius:50%;overflow:hidden;flex-shrink:0;
        border:2px solid #F7D98B;background:#091228;padding:1px;
        display:inline-flex;align-items:center;justify-content:center;
      }
      .gkd-fab-avatar img{width:100%;height:100%;border-radius:50%;object-fit:cover;}
      .gkd-fab-meta{display:flex;flex-direction:column;align-items:flex-start;text-align:left;line-height:1.15;}
      .gkd-fab-kicker{font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:#FDE68A;}
      .gkd-fab-name{font-size:13px;font-weight:800;color:#FFFFFF;}
      .gkd-fab-main .dot{width:8px;height:8px;border-radius:50%;background:#34D399;flex-shrink:0;box-shadow:0 0 0 3px rgba(52,211,153,.28);}
      .gkd-fab-mic{
        display:inline-flex;align-items:center;justify-content:center;width:36px;height:36px;
        border-radius:50%;border:none;background:#9F1239;color:#FFFFFF;cursor:pointer;
        transition:transform .14s,background .14s;
      }
      .gkd-fab-mic:hover{background:#BE123C;transform:scale(1.05);}
      .gkd-fab-mic.listening{background:#DC2626;animation:gkdPulse 1.1s infinite;}

      /* Slide-Over Native Teacher Panel */
      .gkd-backdrop{
        position:fixed;inset:0;z-index:99985;background:rgba(11,13,18,.32);
        backdrop-filter:blur(2px);display:none;
      }
      .gkd-backdrop.open{display:block;}
      .gkd-drawer{
        position:fixed;top:0;right:0;bottom:0;width:min(460px,100vw);z-index:99990;
        display:flex;flex-direction:column;background:#FFFFFF;color:#0B0D12;
        border-left:1px solid #CBD5E1;box-shadow:-18px 0 54px rgba(11,13,18,.16);
        font-family:var(--font-sans,"Instrument Sans","Noto Sans Tamil",system-ui,sans-serif);
        transform:translateX(104%);transition:transform .22s cubic-bezier(.22,1,.36,1);
      }
      .gkd-drawer.open{transform:translateX(0);}

      .gkd-d-head{
        padding:14px 16px;background:#FFFFFF;border-bottom:1px solid #E5E7EB;
        display:flex;align-items:center;justify-content:space-between;gap:10px;
      }
      .gkd-d-id{display:flex;align-items:center;gap:10px;min-width:0;}
      .gkd-d-crest{width:36px;height:36px;border-radius:50%;border:1px solid #E5E7EB;overflow:hidden;flex-shrink:0;position:relative;}
      .gkd-d-crest img{width:100%;height:100%;object-fit:cover;}
      .gkd-d-crest.active{box-shadow:0 0 0 3px rgba(159,18,57,.28);border-color:#9F1239;}
      .gkd-d-title{margin:0;font:700 15px/1.2 var(--font-display,"Plus Jakarta Sans",sans-serif);color:#0B0D12;}
      .gkd-d-sub{font-size:11.5px;color:#047857;font-weight:600;margin-top:2px;}
      .gkd-d-actions{display:flex;align-items:center;gap:6px;flex-shrink:0;}
      .gkd-pill-toggle{
        display:inline-flex;align-items:center;gap:5px;height:30px;padding:0 10px;border-radius:999px;
        border:1px solid #E5E7EB;background:#F6F7F9;color:#3F4450;
        font:600 11.5px/1 var(--font-sans,sans-serif);cursor:pointer;transition:all .14s;
      }
      .gkd-pill-toggle:hover{border-color:#9F1239;color:#9F1239;}
      .gkd-pill-toggle.on{background:#FFF1F2;border-color:#9F1239;color:#9F1239;}
      .gkd-close-btn{
        width:30px;height:30px;border-radius:8px;border:1px solid transparent;background:transparent;
        color:#6B7280;font-size:20px;line-height:1;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;
      }
      .gkd-close-btn:hover{background:#F6F7F9;color:#0B0D12;}

      /* Collapsible Settings Strip (keeps UI calm by default) */
      .gkd-d-meta-bar{
        padding:7px 16px;background:#F6F7F9;border-bottom:1px solid #E5E7EB;
        display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:11.5px;color:#3F4450;
      }
      .gkd-settings-toggle{
        display:inline-flex;align-items:center;gap:5px;background:#FFFFFF;border:1px solid #E5E7EB;
        border-radius:7px;padding:4px 9px;font:600 11px/1 var(--font-sans,sans-serif);color:#3F4450;cursor:pointer;
      }
      .gkd-settings-toggle:hover{border-color:#9F1239;color:#9F1239;}
      .gkd-d-settings{
        display:none;padding:10px 16px;background:#F8FAFC;border-bottom:1px solid #E5E7EB;gap:8px;
      }
      .gkd-d-settings.open{display:grid;}
      .gkd-d-settings label{display:block;font-size:10.5px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:#6B7280;margin-bottom:3px;}
      .gkd-d-settings select{
        width:100%;background:#FFFFFF;color:#0B0D12;border:1px solid #CBD5E1;border-radius:8px;
        padding:7px 9px;font:600 12px/1.3 var(--font-sans,sans-serif);
      }

      .gkd-d-crisis{
        display:none;background:#FFF1F2;border-bottom:1px solid #FECDD3;
        padding:10px 16px;font-size:12px;line-height:1.5;color:#881337;
      }
      .gkd-d-crisis strong{color:#9F1239;}

      .gkd-d-msgs{
        flex:1;overflow-y:auto;padding:16px;display:flex;flex-direction:column;gap:12px;background:#FFFFFF;
      }
      .gkd-msg{padding:11px 14px;border-radius:14px;font-size:13.5px;line-height:1.58;word-break:break-word;}
      .gkd-msg.u{
        background:#0F172A;color:#FFFFFF;align-self:flex-end;max-width:85%;border-radius:14px 14px 4px 14px;
      }
      .gkd-msg.a{
        background:#F8FAFC;border:1px solid #E5E7EB;color:#0B0D12;align-self:flex-start;max-width:96%;border-radius:14px 14px 14px 4px;
      }
      .gkd-msg-head{
        display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px;
      }
      .gkd-msg-tag{font-size:10.5px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:#9F1239;}
      .gkd-msg.u .gkd-msg-tag{color:#CBD5E1;}
      .gkd-think-box{margin:0 0 10px;padding:8px 11px;border-radius:10px;background:#F1F5F9;border:1px solid #CBD5E1;font-size:12px;color:#334155;}
      .gkd-think-box summary{cursor:pointer;font-weight:700;color:#1E3A8A;user-select:none;}
      .gkd-think-body{margin-top:6px;padding-top:6px;border-top:1px dashed #CBD5E1;line-height:1.5;color:#475569;font-size:11.8px;}
      .gkd-msg-speak{
        display:inline-flex;align-items:center;gap:4px;background:#FFFFFF;border:1px solid #E5E7EB;
        border-radius:999px;padding:3px 8px;font:600 10.5px/1 var(--font-sans,sans-serif);color:#3F4450;cursor:pointer;
      }
      .gkd-msg-speak:hover{border-color:#9F1239;color:#9F1239;background:#FFF1F2;}

      /* Markdown inside messages */
      .gkd-md-p{margin:0 0 8px;}
      .gkd-md-p:last-child{margin-bottom:0;}
      .gkd-md-h{margin:10px 0 5px;font-family:var(--font-display,sans-serif);font-size:.92rem;font-weight:700;color:#0B0D12;}
      .gkd-md-list{margin:4px 0 8px;padding-left:18px;}
      .gkd-md-list li{margin-bottom:4px;}
      .gkd-md-quote{margin:6px 0;padding:6px 10px;border-left:3px solid #9F1239;background:#FFF1F2;border-radius:0 6px 6px 0;font-size:.88em;}
      .gkd-msg a{color:#9F1239;font-weight:600;text-decoration:underline;text-underline-offset:2px;}
      .gkd-msg code{background:#EEF2F6;padding:1px 5px;border-radius:4px;font-size:.88em;}

      .gkd-srcs{margin-top:9px;padding-top:8px;border-top:1px solid #E5E7EB;display:flex;flex-wrap:wrap;gap:5px;}
      .gkd-src-btn{
        display:inline-flex;align-items:center;gap:5px;font:600 11px/1.2 var(--font-sans,sans-serif);
        background:#FFFFFF;color:#3F4450;border:1px solid #E5E7EB;border-radius:8px;padding:4px 8px;cursor:pointer;
      }
      .gkd-src-btn:hover{border-color:#9F1239;color:#9F1239;background:#FFF1F2;}

      .gkd-d-quick{
        padding:8px 14px;background:#F6F7F9;border-top:1px solid #E5E7EB;
        display:flex;gap:6px;flex-wrap:wrap;
      }
      .gkd-d-foot{
        padding:10px 12px;background:#FFFFFF;border-top:1px solid #E5E7EB;
        display:flex;align-items:center;gap:7px;
      }
      .gkd-d-foot input{
        flex:1;min-width:0;background:#F6F7F9;color:#0B0D12;border:1px solid #CBD5E1;
        border-radius:10px;padding:9px 11px;font:500 13.5px/1.3 var(--font-sans,sans-serif);
      }
      .gkd-d-foot input:focus{outline:none;border-color:#9F1239;background:#FFFFFF;}
      .gkd-voice-hint{
        display:none;padding:6px 14px;background:#FFF1F2;border-top:1px solid #FECDD3;
        font-size:11.5px;font-weight:600;color:#9F1239;align-items:center;justify-content:space-between;
      }
      .gkd-voice-hint.show{display:flex;}

      /* In-Page Source Chapter Modal (zero external navigation) */
      .gkd-src-modal{
        position:fixed;inset:0;z-index:99995;background:rgba(11,13,18,.48);backdrop-filter:blur(3px);
        display:none;align-items:center;justify-content:center;padding:20px;
      }
      .gkd-src-modal.open{display:flex;}
      .gkd-src-sheet{
        width:min(760px,100%);max-height:min(82vh,760px);background:#FFFFFF;color:#0B0D12;
        border:1px solid #CBD5E1;border-radius:16px;box-shadow:0 24px 64px rgba(11,13,18,.24);
        display:flex;flex-direction:column;overflow:hidden;
      }
      .gkd-src-sheet-head{
        padding:14px 18px;background:#F6F7F9;border-bottom:1px solid #E5E7EB;
        display:flex;align-items:center;justify-content:space-between;gap:12px;
      }
      .gkd-src-sheet-body{
        padding:18px 22px;overflow-y:auto;font-size:14px;line-height:1.68;color:#0B0D12;
      }

      @keyframes gkdPulse{
        0%{box-shadow:0 0 0 0 rgba(159,18,57,.45);}
        70%{box-shadow:0 0 0 10px rgba(159,18,57,0);}
        100%{box-shadow:0 0 0 0 rgba(159,18,57,0);}
      }
      @media print{
        .gkd-nav-teacher-btn,.gkd-inline-teacher-sec,.gkd-fab-dock,.gkd-backdrop,.gkd-drawer,.gkd-src-modal{display:none!important;}
      }
    `;
    document.head.appendChild(style);
  }

  /* =====================================================================
     MOUNT NATIVE SURFACES ACROSS THE WEBSITE
     ===================================================================== */
  async function mountNativeTeacher() {
    injectStyles();

    // Strictly Server-First: Zero client-side WebGPU probing or localhost scanning on student PCs
    const cfg = loadCfg();
    voiceMode = false;
    const defaultAgent = cfg.agentId && AGENTS.some((a) => a.id === cfg.agentId) ? cfg.agentId : detectDefaultAgent();
    const selectedEngine = cfg.engineSpec || "cloud:auto";
    const pageCtx = getPageContext();
    const prompts = getPageStarterPrompts();
    const logoUrl = `${rootBase()}/assets/avatars/sapta_rishi.jpg`;
    const hasDockedPanel = Boolean(document.getElementById("vwaAiTeacherPanel") || document.getElementById("vwaAiCounselorPanel"));

    const initAg = AGENTS.find((a) => a.id === defaultAgent) || AGENTS[0];

    /* 1. Build Slide-Over Guru Council Panel + Backdrop + In-Page Source Modal */
    const backdrop = document.createElement("div");
    backdrop.className = "gkd-backdrop no-print";

    const drawer = document.createElement("aside");
    drawer.className = "gkd-drawer no-print";
    drawer.setAttribute("aria-label", "Saptha Rishi & Saptha Mathar Annai Council");
    drawer.innerHTML = `
      <div class="gkd-d-head">
        <div class="gkd-d-id">
          <div class="gkd-d-crest gkd-speak-indicator"><img src="${esc(logoUrl)}" alt="${esc(initAg.nameEn)}"></div>
          <div>
            <h3 class="gkd-d-title" id="gkdDrawerGuruName">${quad(esc(initAg.nameEn), esc(initAg.nameTa), esc(initAg.nameHi), esc(initAg.nameTe))}</h3>
            <div class="gkd-d-sub" id="gkdDrawerGuruRole">${quad(esc(initAg.roleEn), esc(initAg.roleTa), esc(initAg.roleHi), esc(initAg.roleTe))}</div>
          </div>
        </div>
        <div class="gkd-d-actions">
          <button type="button" id="gkdDrawerClose" class="gkd-close-btn" aria-label="Close">×</button>
        </div>
      </div>

      <div class="gkd-d-meta-bar">
        <span id="gkdActiveRoleSummary">${quad(esc(initAg.nameEn), esc(initAg.nameTa), esc(initAg.nameHi), esc(initAg.nameTe))}</span>
        <button type="button" id="gkdSettingsBtn" class="gkd-settings-toggle">${ICO_SLIDERS}<span>${quad("Choose Guru", "குருவைத் தேர்", "गुरु चुनें", "గురువును ఎంచుకోండి")}</span></button>
      </div>

      <div class="gkd-d-settings" id="gkdSettingsPanel">
        <div>
          <label for="gkdAgentSel">${quad("Saptha Rishi & Annai Saptha Mathar Council", "சப்தரிஷி & அன்னை சப்தமாதர் குரு மன்றம்", "सप्तऋषि एवं अन्नै सप्तमातर गुरु परिषद", "సప్తర్షి & అన్నై సప్తమాతర్ గురు పరిషత్")}</label>
          <select id="gkdAgentSel">
            ${AGENTS.map((a) => `<option value="${a.id}" ${a.id === defaultAgent ? "selected" : ""}>${esc(agentFull(a))}</option>`).join("")}
          </select>
        </div>
        <div>
          <label for="gkdEngineSel">${quad("Knowledge Reasoning Engine", "அறிவு வழிகாட்டு இயந்திரம்", "ज्ञान मार्गदर्शन इंजन", "జ్ఞాన మార్గదర్శక ఇంజిన్")}</label>
          <select id="gkdEngineSel">
            <option value="cloud:auto" ${selectedEngine === "cloud:auto" ? "selected" : ""}>Auto-Balanced Scholarly Engine (Recommended)</option>
            <option value="cloud:llama3.2-3b" ${selectedEngine === "cloud:llama3.2-3b" ? "selected" : ""}>Swift Study Guide (Ultra-Fast)</option>
            <option value="cloud:gemma-sea-lion" ${selectedEngine === "cloud:gemma-sea-lion" ? "selected" : ""}>Indic &amp; Tamil Classical Scholar (27B)</option>
            <option value="cloud:qwen3.8-27b" ${selectedEngine === "cloud:qwen3.8-27b" ? "selected" : ""}>Deep Commentary Engine (27B)</option>
            <option value="cloud:gemma4-26b" ${selectedEngine === "cloud:gemma4-26b" ? "selected" : ""}>Deep Scriptural Reasoning (26B)</option>
            <option value="zero" ${selectedEngine === "zero" ? "selected" : ""}>Direct Curriculum &amp; Scripture Lookup</option>
          </select>
        </div>
      </div>

      <div class="gkd-d-crisis" id="gkdCrisisBar">
        <strong>${quad("Level 4 Human Counselor & Urgent Support:", "நிலை 4 மனித ஆலோசகர் & அவசர உதவி:", "स्तर 4 मानवीय परामर्शदाता एवं आपातकालीन सहायता:", "స్థాయి 4 మానవ కౌన్సెలర్ & అత్యవసర సహాయం:")}</strong>
        ${quad("Please reach out right now — India Tele-MANAS <strong>14416</strong> · KIRAN <strong>1800-599-0019</strong> · Emergency <strong>112</strong> · or connect with our Founder/Guru directly.", "உடனே உதவி பெறுங்கள் — Tele-MANAS <strong>14416</strong> · KIRAN <strong>1800-599-0019</strong> · அவசரம் <strong>112</strong>.", "कृपया तुरंत संपर्क करें — Tele-MANAS <strong>14416</strong> · KIRAN <strong>1800-599-0019</strong> · आपातकाल <strong>112</strong>।", "దయచేసి వెంటనే సంప్రదించండి — Tele-MANAS <strong>14416</strong> · KIRAN <strong>1800-599-0019</strong> · అత్యవసరం <strong>112</strong>.")}
      </div>

      <div class="gkd-d-msgs" id="gkdMsgs" aria-live="polite">
        <div class="gkd-msg a">
          <div class="gkd-msg-head">
            <span class="gkd-msg-tag" id="gkdWelcomeTag">${quad(`${esc(initAg.nameEn)} · Ready`, `${esc(initAg.nameTa)} · தயார்`, `${esc(initAg.nameHi)} · तत्पर`, `${esc(initAg.nameTe)} · సిద్ధం`)}</span>
          </div>
          <div class="gkd-msg-body">
            <p class="gkd-md-p">${quad(
              `Namaskaram! I am <strong>${esc(initAg.nameEn)}</strong>, guiding you here inside <strong>gurukuladesam.org</strong> alongside our Saptha Rishi &amp; Annai Saptha Mathar Council. Ask any question about our 82 illustrated books, 40 life mini-books, Thirukkural, Bhagavad Gita, Yoga, or daily student discipline.`,
              `வணக்கம்! நான் <strong>${esc(initAg.nameTa)}</strong>. <strong>gurukuladesam.org</strong> தளத்தின் 82 பாடநூல்கள், 40 வாழ்வியல் சிறுநூல்கள், திருக்குறள், பகவத் கீதை மற்றும் மாணவர் ஒழுக்கம் குறித்து எதை வேண்டுமானாலும் கேளுங்கள்.`,
              `नमस्कारम्! मैं <strong>${esc(initAg.nameHi)}</strong> हूँ। <strong>gurukuladesam.org</strong> की 82 पुस्तकों, 40 जीवन लघु-पुस्तकों, तिरुक्कुरल, भगवद्गीता, योग या विद्यार्थी अनुशासन के विषय में कोई भी प्रश्न पूछें।`,
              `నమస్కారం! నేను <strong>${esc(initAg.nameTe)}</strong>. <strong>gurukuladesam.org</strong> లోని 82 పుస్తకాలు, 40 జీవన మినీ-పుస్తకాలు, తిరుక్కురళ్, భగవద్గీత, యోగా లేదా విద్యార్థి క్రమశిక్షణ గురించి ఏదైనా అడగండి.`
            )}</p>
          </div>
        </div>
      </div>

      <div class="gkd-d-quick" id="gkdDrawerQuick">
        ${prompts.map((p) => `<button type="button" class="gkd-chip" data-q="${esc(p.q)}">${bi(esc(p.en), esc(p.ta))}</button>`).join("")}
      </div>

      <form class="gkd-d-foot" id="gkdDrawerForm">
        <input id="gkdDrawerInput" type="text" placeholder="Ask ${esc(initAg.nameEn)}..." data-placeholder-en="Ask ${esc(initAg.nameEn)}..." data-placeholder-ta="${esc(initAg.nameTa)} அவர்களிடம் கேளுங்கள்..." autocomplete="off">
        <button type="submit" id="gkdDrawerSend" class="gkd-ask-submit">${ICO_SEND}<span>${quad("Ask", "கேள்", "पूछें", "అడగండి")}</span></button>
      </form>
    `;

    const srcModal = document.createElement("div");
    srcModal.className = "gkd-src-modal no-print";
    srcModal.innerHTML = `
      <div class="gkd-src-sheet" role="dialog" aria-modal="true" aria-label="Grounded Skill Reference">
        <div class="gkd-src-sheet-head">
          <div>
            <div style="font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:#9F1239;" id="gkdSrcModalSkill">Verified Skill Chapter</div>
            <div style="font-family:var(--font-display,sans-serif);font-weight:700;font-size:1rem;color:#0B0D12;" id="gkdSrcModalTitle">Reference</div>
          </div>
          <div style="display:flex;gap:8px;align-items:center;">
            <button type="button" id="gkdSrcSpeakBtn" class="gkd-pill-toggle">${ICO_VOL}<span>${bi("Listen", "கேள்")}</span></button>
            <button type="button" id="gkdSrcCloseBtn" class="gkd-close-btn" aria-label="Close">×</button>
          </div>
        </div>
        <div class="gkd-src-sheet-body" id="gkdSrcModalBody">Loading reference…</div>
      </div>
    `;

    document.body.appendChild(backdrop);
    document.body.appendChild(drawer);
    document.body.appendChild(srcModal);

    const msgsEl = drawer.querySelector("#gkdMsgs");
    const inputEl = drawer.querySelector("#gkdDrawerInput");
    const sendBtn = drawer.querySelector("#gkdDrawerSend");
    const agentSel = drawer.querySelector("#gkdAgentSel");
    const engineSel = drawer.querySelector("#gkdEngineSel");
    const crisisBar = drawer.querySelector("#gkdCrisisBar");
    const settingsBtn = drawer.querySelector("#gkdSettingsBtn");
    const settingsPanel = drawer.querySelector("#gkdSettingsPanel");

    const openDrawer = () => {
      drawer.classList.add("open");
      backdrop.classList.add("open");
      ensureIndex();
      setTimeout(() => inputEl.focus(), 120);
    };
    const closeDrawer = () => {
      drawer.classList.remove("open");
      backdrop.classList.remove("open");
    };

    const openSourceModal = async (skillTitle, chTitle, relFile) => {
      srcModal.classList.add("open");
      document.getElementById("gkdSrcModalSkill").textContent = skillTitle;
      document.getElementById("gkdSrcModalTitle").textContent = chTitle;
      const body = document.getElementById("gkdSrcModalBody");
      body.innerHTML = `<p style="color:#6B7280;">Loading verified reference…</p>`;
      const md = await fetchSkillFile(relFile);
      body.innerHTML = md ? renderMarkdown(md) : `<p>Reference text is currently unavailable offline.</p>`;
      const speakBtn = document.getElementById("gkdSrcSpeakBtn");
      speakBtn.onclick = () => speakText(md || chTitle);
    };

    document.getElementById("gkdSrcCloseBtn").onclick = () => srcModal.classList.remove("open");
    srcModal.addEventListener("click", (e) => { if (e.target === srcModal) srcModal.classList.remove("open"); });

    /* 2. Preferred Guru Opener (Header stays uncluttered; Ask Guru lives in Bottom-Right Vertical Dock!) */
    const openPreferredGuru = () => {
      if (hasDockedPanel) {
        if (window.VWA_TOGGLE_GURU_PANEL) { window.VWA_TOGGLE_GURU_PANEL(true); return; }
        const sh = document.getElementById("vwaStudioShell");
        if (sh) { sh.classList.remove("ai-collapsed"); return; }
        const cs = document.querySelector(".vwa-counsel-studio");
        if (cs) { cs.classList.remove("ai-collapsed"); return; }
      }
      openDrawer();
    };
    window.GKD_OPEN_GURU = openPreferredGuru;

    const mobileDrawer = document.getElementById("vwaMobileDrawer");
    if (mobileDrawer && !document.getElementById("gkdMobileTeacherBtn")) {
      const mBtn = document.createElement("button");
      mBtn.type = "button";
      mBtn.id = "gkdMobileTeacherBtn";
      mBtn.className = "vwa-btn vwa-btn-crimson";
      mBtn.style.cssText = "width:100%;margin-top:6px;";
      mBtn.innerHTML = quad("Ask Maharishi Vasishtar & Gurus", "மகரிஷி வசிஷ்டர் & குரு மன்றம்", "महर्षि वसिष्ठर एवं गुरु परिषद", "మహర్షి వసిష్ఠర్ & గురు పరిషత్");
      mBtn.onclick = () => {
        mobileDrawer.classList.remove("open");
        openPreferredGuru();
      };
      mobileDrawer.prepend(mBtn);
    }

    /* 3. Inject Inline "Ask Maharishi Vasishtar & Acharyas" Section cleanly at the BOTTOM of <main> (NEVER on top!) */
    const shouldShowInline = !hasDockedPanel && !document.body.classList.contains("vwa-workspace");
    if (shouldShowInline && !document.getElementById("gkdInlineTeacherSec")) {
      const mainHost = document.querySelector("main");
      if (mainHost) {
        const sec = document.createElement("section");
        sec.id = "gkdInlineTeacherSec";
        sec.className = "gkd-inline-teacher-sec gkd-inline-teacher-bottom no-print";
        sec.setAttribute("aria-label", "Ask Maharishi Vasishtar and the Saptha Rishi & Annai Saptha Mathar Council");
        sec.innerHTML = `
          <div class="vwa-container">
            <div class="gkd-inline-teacher-card">
              <div class="gkd-it-brand">
                <div class="gkd-it-avatar gkd-speak-indicator"><img src="${esc(logoUrl)}" alt="${esc(initAg.nameEn)}"></div>
                <div>
                  <div class="gkd-it-kicker">${quad("Saptha Rishi & Annai Saptha Mathar Council · Direct Guidance", "சப்தரிஷி & அன்னை சப்தமாதர் குரு மன்றம் · நேரடி வழிகாட்டல்", "सप्तऋषि एवं अन्नै सप्तमातर गुरु परिषद · प्रत्यक्ष मार्गदर्शन", "సప్తర్షి & అన్నై సప్తమాతర్ గురు పరిషత్ · ప్రత్యక్ష మార్గదర్శనం")}</div>
                  <h2 class="gkd-it-title">${quad(`Ask ${esc(initAg.nameEn)} &amp; our Acharyas right here`, `${esc(initAg.nameTa)} &amp; குரு மன்றத்திடம் இங்கேயே கேளுங்கள்`, `${esc(initAg.nameHi)} एवं हमारे आचार्यों से यहीं पूछें`, `${esc(initAg.nameTe)} &amp; మా ఆచార్యులను ఇక్కడే అడగండి`)}</h2>
                  <p class="gkd-it-sub">${quad("Guided by Maharishi Vasishtar, Maharishi Aththiri, Maharishi Paraththuvasar, Annai Pirami, Annai Kaumari, Annai Vaishnavi, Annai Varahi &amp; Annai Mahesuwari across our sacred library &amp; life courses.", "மகரிஷி வசிஷ்டர், மகரிஷி அத்திரி, மகரிஷி பரத்துவாசர், அன்னை பிராமி, அன்னை கௌமாரி, அன்னை வைஷ்ணவி, அன்னை வாராகி &amp; அன்னை மகேசுவரி வழிகாட்டலில் எமது பாடநூல்கள் &amp; வாழ்வியல் பாடங்கள்.", "महर्षि वसिष्ठर, महर्षि अत्तिरि, महर्षि परत्तुवासर, अन्नै पिरामि, अन्नै कौमारि, अन्नै वैष्णवि, अन्नै वारागि एवं अन्नै महेसुवरि के मार्गदर्शन में हमारी पुस्तकें एवं जीवन पाठ्यक्रम।", "మహర్షి వసిష్ఠర్, మహర్షి అత్తిరి, మహర్షి పరత్తువాసర్, అన్నై పిరామి, అన్నై కౌమారి, అన్నై వైష్ణవి, అన్నై వారాహి &amp; అన్నై మహేశువరి మార్గదర్శకత్వంలో మా పుస్తకాలు &amp; జీవన కోర్సులు.")}</p>
                </div>
              </div>
              <div>
                <form class="gkd-it-form" id="gkdInlineForm">
                  <input id="gkdInlineInput" type="text" placeholder="Ask ${esc(initAg.nameEn)} a question..." data-placeholder-en="Ask ${esc(initAg.nameEn)} a question..." data-placeholder-ta="${esc(initAg.nameTa)} அவர்களிடம் கேளுங்கள்..." autocomplete="off">
                  <button type="submit" class="gkd-ask-submit">${ICO_SEND}<span>${quad("Ask", "கேள்", "पूछें", "అడగండి")}</span></button>
                </form>
                <div class="gkd-it-chips">
                  ${prompts.map((p) => `<button type="button" class="gkd-chip" data-inline-q="${esc(p.q)}">${bi(esc(p.en), esc(p.ta))}</button>`).join("")}
                </div>
              </div>
            </div>
          </div>
        `;
        mainHost.appendChild(sec);

        const inlineForm = sec.querySelector("#gkdInlineForm");
        const inlineInput = sec.querySelector("#gkdInlineInput");

        inlineForm.addEventListener("submit", (e) => {
          e.preventDefault();
          const q = inlineInput.value.trim();
          if (!q) { openDrawer(); return; }
          inlineInput.value = "";
          openDrawer();
          ask(q, { fromVoice: false });
        });
        sec.querySelectorAll("[data-inline-q]").forEach((btn) => {
          btn.addEventListener("click", () => {
            openDrawer();
            ask(btn.dataset.inlineQ, { fromVoice: false });
          });
        });
      }
    }

    /* 4. Mount Clean Bottom-Right Vertical Utility Icon Dock (Search · Ask Guru · Language · Enroll · Time-Saver Guide) */
    if (!document.getElementById("gkdVertDock")) {
      const basePath = (window.VWA_ROOT || ".").replace(/\/+$/, "");
      // Track last visited study page for instant "Continue where you left off" time-respecting helper
      try {
        const pth = location.pathname + location.search;
        if (/\/(reader|boards|books|courses|classroom|levels)\//.test(location.pathname)) {
          localStorage.setItem("gkd_last_study_v1", JSON.stringify({
            url: pth,
            title: document.title.split("|")[0].trim().slice(0, 68),
            ts: Date.now()
          }));
        }
      } catch {}

      const curLang = (document.documentElement.dataset.lang || "en").toUpperCase();
      const langBadge = curLang === "TA" ? "த" : curLang === "HI" ? "हि" : curLang === "TE" ? "తె" : "EN";

      const dock = document.createElement("aside");
      dock.id = "gkdVertDock";
      dock.className = "gkd-vert-dock no-print";
      dock.setAttribute("aria-label", "Quick Tools");
      dock.innerHTML = `
        <button type="button" class="gkd-vd-btn" data-open-search title="Search (Ctrl+K)" aria-label="Search">
          <span class="gkd-vd-ico">⌕</span>
          <span class="gkd-vd-tip">${quad("Search (Ctrl+K)", "தேடல் (Ctrl+K)", "खोजें (Ctrl+K)", "వెతకండి (Ctrl+K)")}</span>
        </button>

        <button type="button" id="gkdFabOpen" class="gkd-vd-btn gkd-vd-guru" title="Ask ${esc(initAg.nameEn)} (G)" aria-label="Ask Guru">
          <span class="gkd-vd-avatar"><img src="${esc(logoUrl)}" alt="${esc(initAg.nameEn)}"></span>
          <span class="gkd-vd-dot"></span>
          <span class="gkd-vd-tip">${quad(`Ask ${esc(initAg.nameEn)}`, `${esc(initAg.nameTa)} கேள்`, `${esc(initAg.nameHi)} पूछें`, `${esc(initAg.nameTe)} అడగండి`)}</span>
        </button>

        <div class="gkd-vd-pop-wrap" id="gkdDockLangWrap">
          <button type="button" class="gkd-vd-btn" id="gkdDockLangBtn" aria-haspopup="listbox" aria-expanded="false" title="Switch Language" aria-label="Switch Language">
            <span class="gkd-vd-lang-code" id="gkdDockLangCode">${langBadge}</span>
            <span class="gkd-vd-tip">${quad("Language (EN · தமிழ் · हि · తె)", "மொழி (EN · தமிழ் · हि · తె)", "भाषा (EN · தமிழ் · हि · తె)", "భాష (EN · தமிழ் · हि · తె)")}</span>
          </button>
          <div class="gkd-vd-popover" id="gkdDockLangMenu" role="listbox" aria-label="Choose Language">
            <div class="gkd-vd-pop-title">🌐 ${quad("Language", "மொழி", "भाषा", "భాష")}</div>
            <button type="button" class="gkd-vd-lang-opt" data-dock-lang="en"><strong>English</strong><small>EN</small></button>
            <button type="button" class="gkd-vd-lang-opt" data-dock-lang="ta"><strong>தமிழ்</strong><small>TA</small></button>
            <button type="button" class="gkd-vd-lang-opt" data-dock-lang="hi"><strong>हिन्दी</strong><small>HI</small></button>
            <button type="button" class="gkd-vd-lang-opt" data-dock-lang="te"><strong>తెలుగు</strong><small>TE</small></button>
          </div>
        </div>

        <a class="gkd-vd-btn gkd-vd-enroll" href="${basePath}/enroll/" title="Admissions" aria-label="Admissions">
          <span class="gkd-vd-ico">🎓</span>
          <span class="gkd-vd-tip">${quad("Admissions", "சேர்க்கை", "प्रवेश", "ప్రవేశం")}</span>
        </a>

        <div class="gkd-vd-pop-wrap" id="gkdDockGuideWrap">
          <button type="button" class="gkd-vd-btn gkd-vd-guide" id="gkdDockGuideBtn" aria-expanded="false" title="Quick Guide &amp; Time-Savers" aria-label="Quick Guide">
            <span class="gkd-vd-ico">?</span>
            <span class="gkd-vd-tip">${quad("Quick Guide & Shortcuts", "விரைவு வழிகாட்டி", "त्वरित मार्गदर्शिका", "త్వరిత గైడ్")}</span>
          </button>
          <div class="gkd-vd-popover gkd-vd-guide-pop" id="gkdDockGuideMenu">
            <div class="gkd-vd-pop-title">✦ ${quad("Quick Start · Respect Your Time", "விரைவு வழிகாட்டி · நேரச் சேமிப்பு", "त्वरित प्रारंभ · समय बचाएँ", "త్వరిత ప్రారంభం · సమయం ఆదా")}</div>
            <div id="gkdDockResumeSlot"></div>
            <a class="gkd-vd-guide-link" href="${basePath}/reader/?book=A&ch=1&lesson=1">
              <strong>⏱ ${quad("5-Min Family / Kids Class", "5-நிமிட குடும்ப / குழந்தைகள் வகுப்பு", "5-मिनट परिवार / बाल कक्षा", "5-నిమిషాల కుటుంబ / పిల్లల తరగతి")}</strong>
              <small>${quad("Book A Pre-KG · Audio, 1080p Video & Slides", "நூல் A Pre-KG · ஒலி, 1080p காணொளி & படங்கள்", "पुस्तक A प्री-केजी · ऑडियो, 1080p वीडियो एवं स्लाइड", "పుస్తకం A ప్రీ-కేజీ · ఆడియో, 1080p వీడియో & స్లైడ్‌లు")}</small>
            </a>
            <a class="gkd-vd-guide-link" href="${basePath}/boards/">
              <strong>📚 ${quad("Indian Board Fast Lookup", "இந்தியப் பள்ளி வாரிய விரைவுத் தேடல்", "भारतीय बोर्ड त्वरित अध्ययन", "భారతీయ బోర్డు త్వరిత శోధన")}</strong>
              <small>${quad("CBSE/NCERT · TN Samacheer · ICSE (Classes 1–12)", "CBSE/NCERT · தமிழ்நாடு சமச்சீர் · ICSE (வகுப்பு 1–12)", "CBSE/NCERT · तमिलनाडु समचीर · ICSE (कक्षा 1–12)", "CBSE/NCERT · తమిళనాడు సమచీర్ · ICSE (1–12 తరగతులు)")}</small>
            </a>
            <a class="gkd-vd-guide-link" href="${basePath}/courses/">
              <strong>🪷 ${quad("2-Min Calm & Life Counsel", "2-நிமிட அமைதி & வாழ்வியல் வழிகாட்டி", "2-मिनट शांति एवं जीवन परामर्श", "2-నిమిషాల శాంతి & జీవన కౌన్సెలింగ్")}</strong>
              <small>${quad("Focus, Habits, Parenting & Gita/Thirukkural", "கவனம், நற்பழக்கம், பெற்றோர் & கீதை/திருக்குறள்", "एकाग्रता, सद्आदतें, अभिभावकत्व एवं गीता/तिरुक्कुरल", "ఏకాగ్రత, అలవాట్లు, తల్లిదండ్రులు & గీత/తిరుక్కురళ్")}</small>
            </a>
            <div class="gkd-vd-shortcuts">
              <span><kbd>Ctrl+K</kbd> ${quad("Search", "தேடல்", "खोजें", "వెతకండి")}</span>
              <span><kbd>G</kbd> ${quad("Ask Guru", "குருவிடம் கேள்", "गुरु से पूछें", "గురువును అడగండి")}</span>
              <span><kbd>Esc</kbd> ${quad("Close", "மூடு", "बंद करें", "మూసివేయి")}</span>
            </div>
          </div>
        </div>

        <button type="button" class="gkd-vd-btn gkd-vd-settings" data-open-settings title="Settings &amp; Personalization" aria-label="Settings">
          <span class="gkd-vd-ico">⚙</span>
          <span class="gkd-vd-tip">${quad("Settings", "அமைப்புகள்", "सेटिंग्स", "సెట్టింగ్స్")}</span>
        </button>
      `;
      document.body.appendChild(dock);

      // Wire Ask Guru icon
      dock.querySelector("#gkdFabOpen").onclick = openPreferredGuru;

      // Wire Language popover
      const langWrap = dock.querySelector("#gkdDockLangWrap");
      const langBtn = dock.querySelector("#gkdDockLangBtn");
      const langCodeEl = dock.querySelector("#gkdDockLangCode");
      const syncDockLang = (l) => {
        const up = String(l || "en").toUpperCase();
        if (langCodeEl) langCodeEl.textContent = up === "TA" ? "த" : up === "HI" ? "हि" : up === "TE" ? "తె" : "EN";
        dock.querySelectorAll("[data-dock-lang]").forEach((b) => {
          b.classList.toggle("active", b.dataset.dockLang === String(l || "en").toLowerCase());
        });
      };
      syncDockLang(document.documentElement.dataset.lang || "en");
      window.addEventListener("vwa:lang-changed", (e) => syncDockLang(e.detail && e.detail.lang));

      langBtn.onclick = (ev) => {
        ev.stopPropagation();
        dock.querySelector("#gkdDockGuideWrap").classList.remove("open");
        const open = !langWrap.classList.contains("open");
        langWrap.classList.toggle("open", open);
        langBtn.setAttribute("aria-expanded", String(open));
      };
      dock.querySelectorAll("[data-dock-lang]").forEach((opt) => {
        opt.onclick = () => {
          if (window.VWA_SET_LANG) window.VWA_SET_LANG(opt.dataset.dockLang);
          syncDockLang(opt.dataset.dockLang);
          langWrap.classList.remove("open");
          langBtn.setAttribute("aria-expanded", "false");
        };
      });

      // Wire Quick Guide popover + Last Study Resume
      const guideWrap = dock.querySelector("#gkdDockGuideWrap");
      const guideBtn = dock.querySelector("#gkdDockGuideBtn");
      const renderResume = () => {
        const slot = dock.querySelector("#gkdDockResumeSlot");
        if (!slot) return;
        try {
          const last = JSON.parse(localStorage.getItem("gkd_last_study_v1") || "null");
          if (last && last.url && last.url !== (location.pathname + location.search)) {
            slot.innerHTML = `<a class="gkd-vd-guide-link gkd-vd-resume" href="${esc(last.url)}"><strong>▶ Continue Where You Left Off</strong><small>${esc(last.title || "Resume Study")}</small></a>`;
          } else {
            slot.innerHTML = "";
          }
        } catch { slot.innerHTML = ""; }
      };
      guideBtn.onclick = (ev) => {
        ev.stopPropagation();
        langWrap.classList.remove("open");
        renderResume();
        const open = !guideWrap.classList.contains("open");
        guideWrap.classList.toggle("open", open);
        guideBtn.setAttribute("aria-expanded", String(open));
      };

      document.addEventListener("click", (ev) => {
        if (!ev.target.closest("#gkdVertDock")) {
          langWrap.classList.remove("open");
          guideWrap.classList.remove("open");
          langBtn.setAttribute("aria-expanded", "false");
          guideBtn.setAttribute("aria-expanded", "false");
        }
      });
      document.addEventListener("keydown", (ev) => {
        if (ev.key === "Escape") {
          langWrap.classList.remove("open");
          guideWrap.classList.remove("open");
        } else if ((ev.key === "g" || ev.key === "G") && !ev.ctrlKey && !ev.metaKey && !ev.altKey) {
          const tag = (ev.target && ev.target.tagName) || "";
          if (!/^(INPUT|TEXTAREA|SELECT)$/.test(tag) && !(ev.target && ev.target.isContentEditable)) {
            ev.preventDefault();
            openPreferredGuru();
          }
        }
      });
    }

    /* 5. Message Rendering & Ask Flow */
    const addMsg = (cls, tagText, rawText, hits = []) => {
      const d = document.createElement("div");
      d.className = `gkd-msg ${cls}`;
      d.innerHTML = `
        <div class="gkd-msg-head">
          <span class="gkd-msg-tag">${esc(tagText)}</span>
        </div>
        <div class="gkd-msg-body"></div>
      `;
      const bodyEl = d.querySelector(".gkd-msg-body");
      bodyEl.innerHTML = cls === "u" ? `<p class="gkd-md-p">${esc(rawText)}</p>` : renderMarkdown(rawText);

      let latestRaw = rawText;

      if (hits.length) {
        const s = document.createElement("div");
        s.className = "gkd-srcs";
        for (const h of hits.slice(0, 3)) {
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = "gkd-src-btn";
          btn.innerHTML = `${ICO_BOOK}<span>${esc(h.chapter.title.slice(0, 36))}</span>`;
          btn.title = `${h.skill.title} — ${h.chapter.title}`;
          btn.onclick = () => openSourceModal(h.skill.title, h.chapter.title, h.chapter.file);
          s.appendChild(btn);
        }
        d.appendChild(s);
      }

      msgsEl.appendChild(d);
      msgsEl.scrollTop = msgsEl.scrollHeight;
      return {
        el: d,
        setText: (txt) => {
          latestRaw = txt;
          bodyEl.innerHTML = renderMarkdown(txt);
          msgsEl.scrollTop = msgsEl.scrollHeight;
        },
        setTag: (tg) => {
          const tEl = d.querySelector(".gkd-msg-tag");
          if (tEl) tEl.textContent = tg;
        }
      };
    };

    async function ask(text, opts = {}) {
      const q = String(text || inputEl.value || "").trim();
      if (!q) return;
      inputEl.value = "";
      crisisBar.style.display = CRISIS_RE.test(q) ? "block" : "none";

      addMsg("u", t("You", "நீங்கள்"), q);
      sendBtn.disabled = true;

      await ensureIndex();
      const ctx = getPageContext();
      const readerCtx = buildReaderContextSummary(q);
      const hits = readerCtx ? [] : retrieveTopChapters(q, agentSel.value, ctx);
      const activeAg = AGENTS.find((a) => a.id === agentSel.value) || AGENTS[0];
      const agDisp = agentName(activeAg);
      const placeholder = addMsg("a", `${agDisp} · ${t("Contemplating…", "சிந்திக்கிறேன்…")}`, t("Consulting verified texts and curriculum…", "வேத நூல்களையும் பாடத்திட்டத்தையும் பார்க்கிறேன்…"), hits);

      let finalAnswer = "";
      try {
        const res = await queryOpenWeight(q, {
          agentId: agentSel.value,
          engine: engineSel.value,
          extraContext: readerCtx,
          skipSkillRetrieval: Boolean(readerCtx),
          history: chatHistory,
          onStatus: (s) => placeholder.setText(`*${s}*`),
          onDelta: (partial) => placeholder.setText(partial),
        });
        finalAnswer = formatStudentReply(res.text);
        placeholder.setTag(`${agDisp} · ${t("Gurukulam Guide", "குருகுல வழிகாட்டி")}`);
        placeholder.setText(finalAnswer);
        chatHistory.push({ role: "user", content: q }, { role: "assistant", content: finalAnswer });
      } catch (err) {
        let grounded = "";
        if (readerCtx) {
          const ctxLines = readerCtx.split("\n").filter((l) => !l.startsWith("STRICT INSTRUCTION:"));
          const head = ctxLines.slice(0, 3).join(" — ");
          const items = ctxLines.filter((l) => l.startsWith("- ")).slice(0, 8);
          grounded = `**${t("Summary:", "சுருக்கம்:")}** ${head}\n\n${items.join("\n")}`;
        } else {
          grounded = await runZeroModelAnswer(q, hits, ctx);
        }
        finalAnswer = formatStudentReply(grounded);
        placeholder.setTag(`${agDisp} · ${t("Scriptural Curriculum", "வேத பாடத்திட்டம்")}`);
        placeholder.setText(finalAnswer);
      } finally {
        sendBtn.disabled = false;
        logTeacherQA(q, finalAnswer, "text");
      }
    }

    function triggerDrawerMic() {
      const fabMic = document.getElementById("gkdFabMic");
      const ok = startVoiceCapture({
        onInterim: (txt) => {
          inputEl.value = txt;
          voiceStatusText.textContent = txt || t("Listening… speak your question clearly.", "கேட்கிறேன்… தெளிவாகப் பேசுங்கள்.");
        },
        onFinal: (txt) => {
          inputEl.value = "";
          ask(txt, { fromVoice: true });
        },
        onState: (state, detail) => {
          const active = state === "listening" || state === "transcribing";
          micBtn.classList.toggle("listening", state === "listening");
          if (fabMic) fabMic.classList.toggle("listening", state === "listening");
          voiceStatus.classList.toggle("show", active);
          if (state === "listening") {
            voiceStatusText.textContent = t("Listening… speak your question, then tap the Mic again to send.", "கேட்கிறேன்… பேசி முடித்ததும் மைக்கை மீண்டும் அழுத்தவும்.");
          } else if (state === "transcribing") {
            voiceStatusText.textContent = t("Transcribing your voice via Whisper…", "உங்கள் குரலைப் புரிந்துகொள்கிறேன்…");
          } else if (state === "unsupported") {
            addMsg("a", t("Voice Info", "குரல் தகவல்"), t(
              "Your browser did not expose a microphone. You can type below and click **Listen** on any answer to hear studio neural voice playback.",
              "மைக் வசதி கிடைக்கவில்லை. கீழே தட்டச்சு செய்து எந்தப் பதிலையும் **கேள்** பொத்தான் மூலம் ஒலியாகக் கேட்கலாம்."
            ));
          } else if (state === "error" && detail === "not-allowed") {
            addMsg("a", t("Microphone Permission", "மைக் அனுமதி"), t(
              "Please allow microphone access in your browser address bar to speak with your Vedic Teacher.",
              "வேத ஆசிரியருடன் பேச உங்கள் உலாவியில் மைக் அனுமதியை வழங்கவும்."
            ));
          } else if (state === "error" && detail === "no_speech") {
            voiceStatus.classList.remove("show");
          }
        }
      });
      if (!ok) inputEl.focus();
    }

    /* Wire Drawer Events — INCLUDING Immediate Guru & Engine Selection Responsiveness! */
    const roleSummaryEl = drawer.querySelector("#gkdActiveRoleSummary");
    const drawerGuruNameEl = drawer.querySelector("#gkdDrawerGuruName");
    const drawerGuruRoleEl = drawer.querySelector("#gkdDrawerGuruRole");
    const syncSummaryBar = () => {
      const ag = AGENTS.find((a) => a.id === agentSel.value) || AGENTS[0];
      if (drawerGuruNameEl) drawerGuruNameEl.innerHTML = quad(esc(ag.nameEn), esc(ag.nameTa), esc(ag.nameHi), esc(ag.nameTe));
      if (drawerGuruRoleEl) drawerGuruRoleEl.innerHTML = quad(esc(ag.roleEn), esc(ag.roleTa), esc(ag.roleHi), esc(ag.roleTe));
      if (roleSummaryEl) {
        roleSummaryEl.textContent = `${agentName(ag)} · ${agentRole(ag).split("·")[0].trim()}`;
      }
      const fabName = document.getElementById("gkdFabGuruName");
      if (fabName) fabName.innerHTML = quad(esc(ag.nameEn), esc(ag.nameTa), esc(ag.nameHi), esc(ag.nameTe));
      if (inputEl) {
        inputEl.dataset.placeholderEn = `Ask ${ag.nameEn}...`;
        inputEl.dataset.placeholderTa = `${ag.nameTa} அவர்களிடம் கேளுங்கள்...`;
        inputEl.placeholder = isTa() ? inputEl.dataset.placeholderTa : inputEl.dataset.placeholderEn;
      }
    };
    syncSummaryBar();

    agentSel.addEventListener("change", () => {
      const ag = AGENTS.find((a) => a.id === agentSel.value) || AGENTS[0];
      saveCfg({ agentId: ag.id });
      chatHistory = [];
      syncSummaryBar();
      addMsg(
        "a",
        `${agentName(ag)} · ${t("Joined", "இணைந்தார்")}`,
        t(
          `Namaskaram! I am **${ag.nameEn}** (*${ag.roleEn}*). Ask your question below and I will guide you with clarity and care.`,
          `வணக்கம்! நான் **${ag.nameTa}** (*${ag.roleTa}*). உங்கள் கேள்வியை இங்கே கேளுங்கள்.`
        )
      );
    });

    engineSel.addEventListener("change", () => {
      const val = engineSel.value;
      saveCfg({ engineSpec: val, model: val.startsWith("cloud:") ? val.slice(6) : val });
      syncSummaryBar();
      const engLabel = engineSel.options[engineSel.selectedIndex]?.textContent || val;
      addMsg(
        "a",
        t("Guidance Mode Updated", "வழிகாட்டு முறை மாற்றப்பட்டது"),
        t(
          `Active guidance engine set to **${engLabel}**.`,
          `செயலில் உள்ள வழிகாட்டு முறை: **${engLabel}**.`
        )
      );
    });

    backdrop.onclick = closeDrawer;
    drawer.querySelector("#gkdDrawerClose").onclick = closeDrawer;
    settingsBtn.onclick = () => settingsPanel.classList.toggle("open");

    drawer.querySelector("#gkdDrawerForm").addEventListener("submit", (e) => {
      e.preventDefault();
      ask();
    });
    drawer.querySelectorAll("#gkdDrawerQuick [data-q]").forEach((btn) => {
      btn.addEventListener("click", () => ask(btn.dataset.q, { fromVoice: false }));
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        srcModal.classList.remove("open");
        closeDrawer();
      }
    });

    // Keep placeholders synced with instant EN | தமிழ் language switcher
    const syncPlaceholders = () => {
      const ta = isTa();
      document.querySelectorAll("#gkdInlineInput, #gkdDrawerInput").forEach((el) => {
        if (el.dataset.placeholderEn) {
          el.placeholder = ta ? (el.dataset.placeholderTa || el.dataset.placeholderEn) : el.dataset.placeholderEn;
        }
      });
    };
    syncPlaceholders();
    window.addEventListener("vwa:lang-changed", syncPlaceholders);

    // Expose public native Guru Council API for all pages & docked classroom panels
    window.GKD_TEACHER = {
      AGENTS,
      open: openDrawer,
      close: closeDrawer,
      ask: (q, opts) => { openDrawer(); return ask(q, opts); },
      speak: speakText,
      stopSpeaking,
      startVoiceCapture,
      queryOpenWeight,
      formatStudentReply,
      renderMarkdown,
      ensureIndex,
    };
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mountNativeTeacher);
  } else {
    mountNativeTeacher();
  }
})();
