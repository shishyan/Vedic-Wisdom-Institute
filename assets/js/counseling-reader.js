/* ==========================================================================
   Vedic Wisdom Institute — Emotional Recovery Sanctuary & AI Guru Counselor (v8.0)
   Powers all 40 1–3 Month Recovery & Life Counseling Mini-Books (/courses/<id>/)
   - Emotional 16:9 Recovery Hero Photography + Gleaming 3D Recovery Crest
   - Real Studio Neural Audio Player (/api/tts Deepgram Aura-2) with Play/Pause/Stop/Speed
   - Universal Whisper Mic (/api/stt) + Open-Weight 15-Skill AI Guru Counselor (Zero Frontier)
   - Calm 3-Step Session Flow: Hear/Read · Honest Practice + Grace Reset · Private Reflection
   ========================================================================== */
(function () {
  "use strict";

  const LMS_KEY = "gkd_univ_lms_v2";
  const COUNSEL_KEY = "vwa_counseling_v1";
  const BADGE_KEY = "vwa_badges_v1";
  const AI_CFG_KEY = "vwa_ai_config_v1";
  const AI_LOG_KEY = "vwa_ai_history_v1";

  let activeBook = null;
  let activeVideoMeta = null;
  let activeVideoTab = "full";
  let activeSessionIdx = 0;
  let aiMode = "text";
  let isListening = false;
  let hasUserInteracted = false;
  let cinemaHandle = null;

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function curLang() {
    const l = document.documentElement.dataset.lang || "en";
    return (l === "ta" || l === "hi" || l === "te") ? l : "en";
  }

  function isTa() {
    return curLang() === "ta";
  }

  function pickField(obj, base) {
    if (!obj) return "";
    const l = curLang();
    return obj[`${base}_${l}`] || obj[`${base}_en`] || obj[`${base}_ta`] || "";
  }

  function pickArr(obj, base) {
    if (!obj) return [];
    const l = curLang();
    const v = obj[`${base}_${l}`];
    if (Array.isArray(v) && v.length) return v;
    return obj[`${base}_en`] || obj[`${base}_ta`] || [];
  }

  function t(en, ta, hi, te) {
    const l = curLang();
    if (l === "ta") return ta || en;
    if (l === "hi") return hi || (window.VWA_TR ? window.VWA_TR(en, ta, hi, te) : en);
    if (l === "te") return te || (window.VWA_TR ? window.VWA_TR(en, ta, hi, te) : en);
    return en || ta;
  }

  function loadJson(key, fb) {
    try { return JSON.parse(localStorage.getItem(key) || "null") || fb; } catch { return fb; }
  }
  function saveJson(key, val) {
    try { localStorage.setItem(key, JSON.stringify(val)); } catch {}
  }

  function getActiveStudent() {
    const lms = loadJson(LMS_KEY, null);
    if (lms && Array.isArray(lms.students) && lms.students.length) {
      return lms.students.find((s) => s.id === lms.activeStudentId) || lms.students[0];
    }
    return { id: "VWA-2026-1001", name: isTa() ? "குருகுல மாணவர்" : "Seeker" };
  }

  function getCourseProgress(studentId, courseId) {
    const all = loadJson(COUNSEL_KEY, {});
    all[studentId] = all[studentId] || {};
    all[studentId][courseId] = Object.assign(
      { vowSigned: false, completedSessions: [], checkedSteps: {}, journals: {} },
      all[studentId][courseId] || {}
    );
    return { all, rec: all[studentId][courseId] };
  }

  function syncBadgeCompletion(studentId, courseId, completedSessions) {
    if (completedSessions.length >= 6) {
      const bAll = loadJson(BADGE_KEY, {});
      bAll[studentId] = bAll[studentId] || {};
      bAll[studentId][courseId] = [0, 1, 2, 3];
      saveJson(BADGE_KEY, bAll);
    }
  }

  function logParentCounselQA(question, answer, bookTitle, sessionTitle) {
    try {
      const stu = getActiveStudent();
      const logs = loadJson(AI_LOG_KEY, []);
      logs.unshift({
        student: stu.name,
        book: `Recovery: ${bookTitle}`,
        lesson: sessionTitle,
        question: question.slice(0, 220),
        answer: answer.slice(0, 320),
        mode: aiMode,
        at: new Date().toISOString(),
      });
      saveJson(AI_LOG_KEY, logs.slice(0, 60));
    } catch {}
  }

  /* =====================================================================
     SANCTUARY STYLES (Emotional, Calm, Uncluttered Recovery Aesthetics)
     ===================================================================== */
  function injectSanctuaryStyles() {
    if (document.getElementById("vwa-recovery-sanctuary-css")) return;
    const s = document.createElement("style");
    s.id = "vwa-recovery-sanctuary-css";
    s.textContent = `
      .vwa-rec-hero{
        position:relative;border-radius:20px;overflow:hidden;border:1px solid var(--border);
        background:#0B0D14;color:#FFFFFF;box-shadow:0 18px 44px rgba(11,13,18,.12);margin-bottom:22px;
      }
      .vwa-rec-hero-media{position:relative;height:310px;overflow:hidden;}
      @media(max-width:720px){.vwa-rec-hero-media{height:240px;}}
      .vwa-rec-hero-media img{width:100%;height:100%;object-fit:cover;display:block;filter:brightness(.82);}
      .vwa-rec-hero-scrim{
        position:absolute;inset:0;
        background:linear-gradient(180deg,rgba(11,13,20,.15) 0%,rgba(11,13,20,.45) 50%,rgba(11,13,20,.92) 100%);
      }
      .vwa-rec-hero-overlay{
        position:absolute;inset:0;display:flex;flex-direction:column;justify-content:space-between;
        padding:22px 26px;
      }
      .vwa-rec-top-pills{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;}
      .vwa-rec-glass-pill{
        display:inline-flex;align-items:center;gap:6px;padding:6px 12px;border-radius:999px;
        background:rgba(15,23,42,.58);backdrop-filter:blur(10px);border:1px solid rgba(255,255,255,.22);
        color:#FFFFFF;font:600 11.5px/1 var(--font-sans);letter-spacing:.04em;text-transform:uppercase;
      }
      .vwa-rec-hero-bottom{display:flex;align-items:flex-end;gap:20px;flex-wrap:wrap;}
      .vwa-rec-crest-wrap{
        width:94px;height:94px;border-radius:50%;padding:5px;flex-shrink:0;
        background:radial-gradient(circle,rgba(255,255,255,.28) 0%,rgba(255,255,255,.06) 100%);
        border:1.5px solid rgba(253,230,138,.55);box-shadow:0 12px 30px rgba(0,0,0,.35);
      }
      .vwa-rec-crest-wrap img{width:100%;height:100%;object-fit:contain;filter:drop-shadow(0 4px 12px rgba(0,0,0,.35));}
      .vwa-rec-crest-wrap.earned{border-color:#FBBF24;box-shadow:0 0 0 4px rgba(251,191,36,.28),0 14px 36px rgba(0,0,0,.45);}
      .vwa-rec-title{margin:0 0 6px;font-family:var(--font-display);font-size:clamp(1.38rem,2.3vw,1.9rem);font-weight:800;line-height:1.18;letter-spacing:-.025em;color:#FFFFFF;}
      .vwa-rec-sub{margin:0;color:rgba(241,245,249,.9);font-size:.94rem;max-width:66ch;line-height:1.5;}

      .vwa-rec-hero-foot{
        padding:14px 26px 18px;background:#0F172A;border-top:1px solid rgba(255,255,255,.1);
        display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;
      }
      .vwa-rec-prog-wrap{flex:1;min-width:220px;}
      .vwa-rec-prog-meta{display:flex;justify-content:space-between;font-size:12px;font-weight:600;color:#CBD5E1;margin-bottom:6px;}
      .vwa-rec-prog-track{height:7px;border-radius:999px;background:rgba(255,255,255,.14);overflow:hidden;}
      .vwa-rec-prog-fill{height:100%;border-radius:999px;transition:width .35s ease;}

      /* Dedicated Studio Neural Audio Player Bar */
      .vwa-audio-studio{
        display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;
        padding:14px 18px;border-radius:14px;background:linear-gradient(135deg,#0F172A 0%,#1E293B 100%);
        color:#FFFFFF;margin-bottom:20px;box-shadow:0 10px 28px rgba(15,23,42,.16);
      }
      .vwa-audio-left{display:flex;align-items:center;gap:13px;min-width:0;flex:1;}
      .vwa-audio-play-btn{
        width:46px;height:46px;border-radius:50%;border:none;background:#9F1239;color:#FFFFFF;
        display:inline-flex;align-items:center;justify-content:center;cursor:pointer;flex-shrink:0;
        box-shadow:0 6px 18px rgba(159,18,57,.42);transition:transform .14s,background .14s;
      }
      .vwa-audio-play-btn:hover{background:#BE123C;transform:scale(1.05);}
      .vwa-audio-meta-title{font-family:var(--font-display);font-weight:700;font-size:.94rem;color:#FFFFFF;}
      .vwa-audio-meta-sub{font-size:.78rem;color:#CBD5E1;margin-top:2px;display:flex;align-items:center;gap:8px;}
      .vwa-audio-controls{display:flex;align-items:center;gap:7px;flex-wrap:wrap;}
      .vwa-audio-chip{
        background:rgba(255,255,255,.1);color:#F8FAFC;border:1px solid rgba(255,255,255,.18);
        border-radius:8px;padding:6px 10px;font:600 12px/1 var(--font-sans);cursor:pointer;transition:all .14s;
      }

      /* Official @karmicgenie YouTube Counseling Film & Key-Moments Short Theater */
      .vwa-yt-theater{
        margin:0 0 20px;border-radius:16px;overflow:hidden;border:1px solid var(--border);
        background:#FFFFFF;box-shadow:0 12px 30px rgba(15,23,42,.07);
      }
      .vwa-yt-head{
        display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;
        padding:12px 18px;background:linear-gradient(135deg,#0B2E33 0%,#0F3D3E 100%);color:#FFFFFF;
      }
      .vwa-yt-title{font-family:var(--font-display);font-weight:700;font-size:.95rem;display:flex;align-items:center;gap:8px;}
      .vwa-yt-tabs{display:inline-flex;gap:6px;flex-wrap:wrap;}
      .vwa-yt-tab{
        border:1px solid rgba(255,255,255,.28);background:rgba(255,255,255,.08);color:#F8FAFC;
        border-radius:999px;padding:6px 13px;font:600 12px/1 var(--font-sans);cursor:pointer;transition:all .15s;
      }
      .vwa-yt-tab.active{background:#9F1239;border-color:#BE123C;color:#FFFFFF;box-shadow:0 4px 12px rgba(159,18,57,.35);}
      .vwa-yt-body{padding:16px 18px;background:#0B0F19;}
      .vwa-yt-frame-16x9{
        position:relative;width:100%;aspect-ratio:16/9;border-radius:12px;overflow:hidden;background:#000;
      }
      .vwa-yt-frame-9x16{
        position:relative;width:100%;max-width:340px;aspect-ratio:9/16;margin:0 auto;border-radius:14px;overflow:hidden;background:#000;
        box-shadow:0 16px 36px rgba(0,0,0,.45);
      }
      .vwa-yt-frame-16x9 iframe,.vwa-yt-frame-9x16 iframe{position:absolute;inset:0;width:100%;height:100%;border:0;}
      .vwa-yt-poster-btn{
        position:absolute;inset:0;width:100%;height:100%;border:0;padding:0;margin:0;cursor:pointer;
        background:#0B0F19;display:flex;align-items:center;justify-content:center;overflow:hidden;
      }
      .vwa-yt-poster-btn img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(.78);transition:transform .35s ease;}
      .vwa-yt-poster-btn:hover img{transform:scale(1.03);filter:brightness(.86);}
      .vwa-yt-play-circle{
        position:relative;z-index:2;width:68px;height:68px;border-radius:50%;
        background:rgba(159,18,57,.94);color:#FFFFFF;display:flex;align-items:center;justify-content:center;
        font-size:26px;box-shadow:0 12px 30px rgba(0,0,0,.45);transition:transform .18s ease,background .18s ease;
      }
      .vwa-yt-poster-btn:hover .vwa-yt-play-circle{transform:scale(1.08);background:#BE123C;}
      .vwa-yt-play-label{
        position:absolute;bottom:14px;left:16px;z-index:2;padding:6px 12px;border-radius:999px;
        background:rgba(11,15,25,.78);backdrop-filter:blur(8px);color:#F8FAFC;font:600 12px/1.2 var(--font-sans);
      }
      .vwa-yt-sched-box{
        padding:28px 20px;text-align:center;color:#E2E8F0;border-radius:12px;
        border:1px dashed rgba(255,255,255,.22);background:rgba(255,255,255,.04);
      }
      .vwa-yt-foot{
        display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;
        padding:10px 18px;background:#F8FAFC;border-top:1px solid var(--border);font-size:.82rem;color:var(--ink-2);
      }
      .vwa-yt-foot a{color:#0F3D3E;font-weight:600;text-decoration:none;}
      .vwa-yt-foot a:hover{text-decoration:underline;color:#9F1239;}
      .vwa-audio-chip:hover,.vwa-audio-chip.active{background:#FFFFFF;color:#0F172A;border-color:#FFFFFF;}
      .vwa-wave-bars{display:inline-flex;align-items:flex-end;gap:2px;height:14px;}
      .vwa-wave-bars i{display:block;width:3px;height:4px;border-radius:2px;background:#FBBF24;transition:height .2s;}
      .vwa-wave-bars.playing i{animation:vwaWave .75s infinite ease-in-out alternate;}
      .vwa-wave-bars.playing i:nth-child(2){animation-delay:.18s;}
      .vwa-wave-bars.playing i:nth-child(3){animation-delay:.36s;}
      .vwa-wave-bars.playing i:nth-child(4){animation-delay:.52s;}
      @keyframes vwaWave{from{height:4px;}to{height:14px;}}

      /* Clean Visual 6-Step Journey Strip */
      .vwa-rec-stepper{
        display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px;margin-bottom:20px;
      }
      @media(max-width:780px){.vwa-rec-stepper{grid-template-columns:repeat(3,minmax(0,1fr));}}
      .vwa-step-btn{
        display:flex;flex-direction:column;align-items:flex-start;gap:3px;
        padding:11px 12px;border-radius:12px;border:1px solid var(--border);background:#FFFFFF;
        cursor:pointer;text-align:left;transition:all .16s;
      }
      .vwa-step-btn:hover{border-color:#94A3B8;transform:translateY(-1px);}
      .vwa-step-btn .num{font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.06em;color:var(--ink-muted);}
      .vwa-step-btn .lbl{font-size:12px;font-weight:700;color:var(--ink);line-height:1.25;}
      .vwa-step-btn.done{background:#ECFDF5;border-color:#A7F3D0;}
      .vwa-step-btn.done .num{color:#047857;}
      .vwa-step-btn.active{color:#FFFFFF;box-shadow:0 8px 20px rgba(15,23,42,.12);}
      .vwa-step-btn.active .num,.vwa-step-btn.active .lbl{color:#FFFFFF;}

      /* Checkable Practice Protocol Items */
      .vwa-prac-item{
        display:flex;align-items:flex-start;gap:11px;padding:11px 13px;border-radius:10px;
        background:#FFFFFF;border:1px solid var(--border);cursor:pointer;transition:all .14s;
      }
      .vwa-prac-item:hover{border-color:#CBD5E1;}
      .vwa-prac-item.checked{background:#ECFDF5;border-color:#A7F3D0;}
      .vwa-prac-item input{margin-top:3px;width:16px;height:16px;flex-shrink:0;}

      /* Calm Emergency Grace Card */
      .vwa-grace-sanctuary{
        background:linear-gradient(135deg,#FFF1F2 0%,#FFFBEB 100%);
        border:1px solid #FECDD3;border-radius:14px;padding:18px 20px;margin:22px 0;
      }
    `;
    document.head.appendChild(s);
  }

  /* =====================================================================
     VISUAL COUNSELING MAP SVG (The Highway Home vs. Detour)
     ===================================================================== */
  function buildHighwayVisualSvg(book, session) {
    const c = book.color || "#4F46E5";
    const sNum = session ? session.session_num : 1;
    const phase = session ? t(session.phase_en, session.phase_ta) : t("Highway Home", "வாழ்வியல் நெடுஞ்சாலை");
    return `
      <div class="vwa-ai-visual-card">
        <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:${c};margin-bottom:8px;">
          ${t("Highway of Life · Recovery Map", "வாழ்வியல் நெடுஞ்சாலை · மீட்பு வரைபடம்")}
        </div>
        <svg viewBox="0 0 420 190" style="width:100%;height:auto;border-radius:10px;background:#FFFFFF;border:1px solid #E2E8F0;">
          <defs>
            <linearGradient id="hwGrad" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stop-color="#EEF2FF"/><stop offset="100%" stop-color="#ECFDF5"/>
            </linearGradient>
          </defs>
          <rect x="14" y="24" width="392" height="52" rx="12" fill="url(#hwGrad)" stroke="${c}" stroke-width="1.8"/>
          <line x1="28" y1="50" x2="392" y2="50" stroke="${c}" stroke-width="2" stroke-dasharray="7 6" opacity="0.55"/>
          <text x="34" y="42" font-size="9.5" font-weight="700" fill="#1E293B">BIRTH PURPOSE</text>
          <text x="34" y="64" font-size="8.5" fill="#475569">Unique Useful Work</text>
          <text x="388" y="42" text-anchor="end" font-size="9.5" font-weight="700" fill="#047857">HIGHER CONSCIOUSNESS</text>
          <text x="388" y="64" text-anchor="end" font-size="8.5" fill="#065F46">Way Home · Lighter Karma</text>
          <path d="M 110 76 Q 210 176 310 76" fill="none" stroke="#E11D48" stroke-width="2.2" stroke-dasharray="4 4"/>
          <rect x="134" y="128" width="152" height="44" rx="9" fill="#FFF1F2" stroke="#FB7185"/>
          <text x="210" y="146" text-anchor="middle" font-size="9.5" font-weight="700" fill="#BE123C">HABIT DETOUR (TEST)</text>
          <text x="210" y="161" text-anchor="middle" font-size="8.5" fill="#881337">No Shortcuts · Endure Honestly</text>
          <circle cx="210" cy="96" r="21" fill="${c}"/>
          <text x="210" y="94" text-anchor="middle" font-size="8.5" font-weight="700" fill="#FFFFFF">GRACE &amp;</text>
          <text x="210" y="105" text-anchor="middle" font-size="8.5" font-weight="700" fill="#FDE68A">GURU</text>
          <path d="M 210 126 L 210 119" stroke="${c}" stroke-width="2"/>
          <path d="M 210 74 L 210 66" stroke="${c}" stroke-width="2"/>
        </svg>
        <div style="margin-top:8px;font-size:0.79rem;color:#334155;background:#F8FAFC;padding:8px 10px;border-radius:8px;border-left:3px solid ${c};">
          <strong>${t(`Session ${sNum}/6`, `அமர்வு ${sNum}/6`)}:</strong> ${esc(phase)}
        </div>
      </div>`;
  }

  /* =====================================================================
     UNIVERSAL NEURAL AUDIO BRIDGE (Topic-Matched Male/Female + Free Google Tamil)
     ===================================================================== */
  function speakText(text, englishFallback, label) {
    const wave = document.getElementById("vwaCounselVoiceWave");
    const gender = (activeBook && (activeBook.gender || activeBook.voice_gender)) || "female";
    const speaker = (activeBook && (activeBook.speaker || activeBook.voice_speaker)) || (gender === "male" ? "orion" : "athena");
    const lang = isTa() ? "ta" : "en";
    if (window.GKD_VOICE && window.GKD_VOICE.speak) {
      if (wave) wave.classList.add("speaking");
      window.GKD_VOICE.speak(text, {
        lang,
        gender,
        speaker,
        englishFallback: englishFallback || "",
        label: label || "Counselor Voice",
        onDone: () => { if (wave) wave.classList.remove("speaking"); },
      });
      return;
    }
    const clean = String(text || "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim().slice(0, 750);
    if (!clean) return;
    fetch("https://ai.gurukuladesam.org/api/tts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: clean, lang, gender, speaker }),
    })
      .then((r) => (r.ok ? r.blob() : null))
      .then((blob) => {
        if (!blob) return;
        const url = URL.createObjectURL(blob);
        const a = new Audio(url);
        a.onended = () => URL.revokeObjectURL(url);
        a.play().catch(() => {});
      })
      .catch(() => {});
  }

  function stopSpeaking() {
    if (cinemaHandle && cinemaHandle.pause) { try { cinemaHandle.pause(); } catch {} }
    if (window.GKD_VOICE && window.GKD_VOICE.stop) window.GKD_VOICE.stop();
    if ("speechSynthesis" in window) { try { window.speechSynthesis.cancel(); } catch {} }
    const wave = document.getElementById("vwaCounselVoiceWave");
    if (wave) wave.classList.remove("speaking");
  }

  /* =====================================================================
     AI GURU COUNSELOR ENGINE (Open-Weight 15-Skill Engine + Multi-Turn Stateful Grounded Counselor)
     ===================================================================== */
  let counselHistory = [];
  let counselGuideStage = 0;
  let counselUsedKeys = new Set();

  function resetCounselState() {
    counselHistory = [];
    counselGuideStage = 0;
    counselUsedKeys = new Set();
  }

  function buildGroundedCounselorReply(question, book, ses, ta) {
    const q = String(question || "").trim();
    const qLow = q.toLowerCase();
    const sessions = (book && book.sessions) || [];
    const sNum = ses ? ses.session_num : 1;
    const sTitle = ses ? (ta ? ses.title_ta : ses.title_en) : (ta ? book.book_title_ta : book.book_title_en);
    const paras = ses ? ((ta ? ses.counseling_paragraphs_ta : ses.counseling_paragraphs_en) || []) : [];
    const steps = ses ? ((ta ? ses.practice_protocol_ta : ses.practice_protocol_en) || []) : [];
    const prompts = ses ? ((ta ? ses.reflection_prompts_ta : ses.reflection_prompts_en) || []) : [];
    const anchor = ses && ses.sacred_anchor ? (ta ? ses.sacred_anchor.meaning_ta : ses.sacred_anchor.meaning_en) : "";
    const anchorSrc = ses && ses.sacred_anchor ? (ta ? ses.sacred_anchor.source_ta : ses.sacred_anchor.source_en) : "";
    const grace = ses ? (ta ? ses.grace_reset_ta : ses.grace_reset_en) : "";
    const opening = ses ? (ta ? ses.opening_dialogue_ta : ses.opening_dialogue_en) : "";

    // 1. Immediate Crisis / Safety Triage (Level 4 Human Counselor)
    if (/(suicid|kill myself|end my life|self[- ]?harm|hurt myself|abuse|assault|overdose|withdrawal|தற்கொலை|உயிரை மாய்க்க)/i.test(qLow)) {
      return {
        text: ta
          ? `நீங்கள் இப்போது மிகுந்த வேதனையில் இருக்கிறீர்கள் — தயவுசெய்து தனியாக இருக்க வேண்டாம். உடனடியாக மனித ஆலோசகரிடம் பேசுங்கள்:\n\n• **Tele-MANAS (24/7 இலவசம்):** 14416 / 1-800-891-4416\n• **KIRAN உதவி எண்:** 1800-599-0019\n• **அவசர உதவி:** 112 (இந்தியா) / 988 (அமெரிக்கா)\n\nஉங்கள் அருகிலுள்ள நம்பிக்கையான பெரியவர் அல்லது மருத்துவரை இப்போதே அணுகுங்கள்.`
          : `You do not have to carry this alone — please reach out to a live human counselor right now:\n\n• **Tele-MANAS (24/7 Free):** 14416 / 1-800-891-4416\n• **KIRAN Mental Health Helpline:** 1800-599-0019\n• **Emergency / Crisis Line:** 112 (India) · 988 (US/Canada)\n\nPlease speak with a trusted family member, doctor, or helpline counselor immediately.`,
        visual: "",
      };
    }

    // 2. Capabilities / Greeting ("what can you help with", "hi", "hello", "help")
    if (/^(hi|hello|hey|namaste|namaskaram|vanakkam|வணக்கம்)\b/i.test(qLow) ||
        /(what can you (do|help)|how can you help|who are you|help me understand|என்ன உதவ|எப்படி உதவ)/i.test(qLow)) {
      counselUsedKeys.add("intro_help");
      return {
        text: ta
          ? `வணக்கம்! **"${book.book_title_ta}"** பயணத்தில் உங்களுக்கு 5 வழிகளில் உதவ முடியும்:\n\n1. **6 அமர்வுகளின் வழிகாட்டல்** — தற்போது அமர்வு ${sNum}: *${sTitle}*\n2. **உடனடி அமைதிப் பயிற்சி (60-விநாடி Grace Reset)** — கோபம், பதற்றம் அல்லது உந்துதல் அதிகரிக்கும்போது\n3. **இன்றைய நடைமுறைப் படிகள்** — அன்றாட வாழ்வில் உடனே செய்யக்கூடிய எளிய பயிற்சிகள்\n4. **சுய சிந்தனை & மறைமொழித் தெளிவு** — குறிப்பிட்ட சூழலைப் பகிர்ந்தால் வேதத் தெளிவுடன் வழிகாட்டுவேன்\n5. **சறுக்கலிலிருந்து மீளல்** — குற்ற உணர்வின்றி மீண்டும் நேர்வழியில் நிற்க\n\nஎதில் தொடங்கலாம்? *"இன்றைய பயிற்சி"*, *"எனக்கு நடந்த சூழல்..."*, அல்லது *"அடுத்து"* என எழுதுங்கள்.`
          : `I am here as your 1-on-1 guide through **"${book.book_title_en}"** (currently on Session ${sNum}: *${sTitle}*). Here is what I can help you with right now:\n\n1. **Walk you step-by-step** through this session's core teaching and all 6 sessions\n2. **Calm a heated moment or strong urge** with a 60-second Grace Reset\n3. **Give you today's exact Practice Protocol** (practical daily actions)\n4. **Work through a real situation** — tell me what happened and we'll apply this session's wisdom\n5. **Reset after a slip without shame** using your No-Shortcut Vow\n\nWould you like to **start Session ${sNum}'s key insight**, see **today's steps**, or share what you're facing right now?`,
        visual: "",
      };
    }

    // 3. Overwhelm / Strong Urge / Heated Emotion
    if (/(intolerable|overwhelm|urge|trigger|angry|furious|mad|anxious|panic|hard right now|give up|தாங்க|உந்துதல்|கோபம்|பதற்றம்)/i.test(qLow)) {
      return {
        text: ta
          ? `இப்போது உணர்ச்சி அலை அதிகமாக இருந்தால், 10 விநாடி நிறுத்தி மூச்சை ஆழமாக இழுத்து விடுங்கள்.\n\n**60-விநாடி அமைதிப் பயிற்சி (அமர்வு ${sNum}):**\n${grace || steps[0] || ""}\n\n*மறைமொழி (${anchorSrc}):* ${anchor}\n\nஇப்போது இதயத் துடிப்பு சற்று அமைதியானதும், *"இன்றைய பயிற்சி"* அல்லது *"அடுத்து"* என எழுதுங்கள்.`
          : `Pause right here — do not react while the wave is peaking. Take one slow breath and follow this **60-Second Grace Reset** from Session ${sNum}:\n\n${grace || steps[0] || ""}\n\n**Sacred Anchor (${anchorSrc}):** ${anchor}\n\nOnce you've taken that breath, tell me what triggered this moment — or type **"next"** for your practical action step.`,
        visual: buildHighwayVisualSvg(book, ses),
      };
    }

    // 4. Slip / Reset without shame
    if (/(shortcut|slip|relapse|messed up|failed|mistake|guilt|shame|சறுக்|தவறு)/i.test(qLow)) {
      return {
        text: ta
          ? `சறுக்கல் மனித இயல்பு; அதை மறைத்து வருந்துவதே நம்மைத் தடுக்கும். குற்ற உணர்வின்றி நேர்மையாக ஒப்புக்கொண்டு, அடுத்த 10 நிமிடத்தில் மீண்டும் பாதையில் நிற்பதே உண்மையான வெற்றி.\n\n**உங்கள் உறுதிமொழி:** ${book.no_shortcut_vow_ta}\n\nஇப்போது முதல் சிறு படியாக எதைச் செய்யலாம்? *"இன்றைய பயிற்சி"* எனக் கேளுங்கள்.`
          : `Slipping is human — hiding in shame is what keeps the old loop alive. Name what happened honestly, forgive the stumble, and reclaim the very next 10 minutes.\n\n**Your No-Shortcut Vow:** ${book.no_shortcut_vow_en}\n\nReady for one small reset action? Type **"today's steps"** or tell me what made you slip.`,
        visual: "",
      };
    }

    // 5. Today's Practice Steps
    if (/(practice|protocol|step[- ]by[- ]step|today'?s\s+(step|practice|plan)|what should i do|how do i start|daily action|பயிற்சி|இன்றைய\s+பயிற்சி|என்ன செய்ய)/i.test(qLow)) {
      counselUsedKeys.add(`steps_${sNum}`);
      const listTxt = steps.length
        ? steps.map((x, i) => `${i + 1}. ${x}`).join("\n")
        : (grace || anchor);
      return {
        text: ta
          ? `**அமர்வு ${sNum} — இன்றைய நடைமுறைப் பயிற்சி:**\n\n${listTxt}\n\nஇதில் **படி 1**-ஐ இன்று எப்போது நடைமுறைப்படுத்தலாம்? (*"அடுத்து"* என எழுதினால் சுய சிந்தனைக் கேள்வியைப் பார்க்கலாம்.)`
          : `**Session ${sNum} — Today's Step-by-Step Practice:**\n\n${listTxt}\n\nPick **just Step 1** to try today. When you're ready, type **"next"** for a personal reflection question or tell me which step feels hardest.`,
        visual: "",
      };
    }

    // 6. All Sessions / Overview / Specific Session number
    const sesMatch = qLow.match(/session\s*(\d)|அமர்வு\s*(\d)/i);
    if (sesMatch) {
      const wantNum = parseInt(sesMatch[1] || sesMatch[2], 10);
      const tgt = sessions.find((x) => x.session_num === wantNum);
      if (tgt) {
        const tTitle = ta ? tgt.title_ta : tgt.title_en;
        const tPhase = ta ? tgt.phase_ta : tgt.phase_en;
        const tOpen = ta ? tgt.opening_dialogue_ta : tgt.opening_dialogue_en;
        return {
          text: ta
            ? `**அமர்வு ${tgt.session_num}: ${tTitle}**\n*நிலை:* ${tPhase}\n\n${tOpen}\n\nஇதன் பயிற்சிப் படிகளை அறிய *"இன்றைய பயிற்சி"* அல்லது *"அடுத்து"* எனக் கேளுங்கள்.`
            : `**Session ${tgt.session_num}: ${tTitle}**\n*Phase:* ${tPhase}\n\n${tOpen}\n\nWould you like the **practice steps** or **reflection prompts** for this session?`,
          visual: "",
        };
      }
    }
    if (/(all sessions|overview|roadmap|sessions|outline|முழு திட்டம்|அனைத்து அமர்வு)/i.test(qLow)) {
      const list = sessions.map((x) => `${x.session_num}. **${ta ? x.title_ta : x.title_en}** — *${ta ? x.phase_ta : x.phase_en}*`).join("\n");
      return {
        text: ta
          ? `**"${book.book_title_ta}" — 6 அமர்வுகளின் முழுப் பயண வரைபடம்:**\n\n${list}\n\nஎந்த அமர்வை ஆழமாகப் பார்க்கலாம்? (எ.கா: *"அமர்வு 1"* அல்லது *"அடுத்து"*)`
          : `**"${book.book_title_en}" — Complete 6-Session Roadmap:**\n\n${list}\n\nAsk about any session (e.g. **"Session 1"**) or type **"next"** to continue Session ${sNum}.`,
        visual: buildHighwayVisualSvg(book, ses),
      };
    }

    // 7. Reflection / Thank you / Short acknowledgment or Continuation ("then", "next", "more", "ok", "continue", "and")
    const isContinue = /^(then|next|more|continue|go on|and\??|ok|okay|yes|sure|proceed|keep going|what next\??|tell me more|அடுத்து|மேலும்|சரி|தொடர்)$/i.test(qLow)
      || qLow.length <= 5;

    if (!isContinue) {
      // Semantic match against all paragraphs, steps, anchors, and reflection prompts across the entire book (excluding already shown!)
      const stop = new Set(["the", "and", "for", "with", "that", "this", "what", "when", "how", "why", "can", "you", "your", "from", "have", "about", "into", "will", "just", "they", "them", "their"]);
      const words = qLow.replace(/[^a-z0-9\u0B80-\u0BFF\s]/g, " ").split(/\s+/).filter((w) => w.length >= 3 && !stop.has(w));
      if (words.length) {
        const candidates = [];
        sessions.forEach((s) => {
          const sp = (ta ? s.counseling_paragraphs_ta : s.counseling_paragraphs_en) || [];
          sp.forEach((p, idx) => {
            const key = `s${s.session_num}_p${idx}`;
            if (counselUsedKeys.has(key)) return;
            const pLow = String(p).toLowerCase();
            let score = (s.session_num === sNum ? 1.5 : 0);
            words.forEach((w) => { if (pLow.includes(w)) score += 3; });
            if (score >= 3) candidates.push({ score, key, text: p, ses: s });
          });
        });
        candidates.sort((a, b) => b.score - a.score);
        if (candidates.length) {
          const best = candidates[0];
          counselUsedKeys.add(best.key);
          const bSteps = (ta ? best.ses.practice_protocol_ta : best.ses.practice_protocol_en) || [];
          const followQ = ((ta ? best.ses.reflection_prompts_ta : best.ses.reflection_prompts_en) || [])[0] || "";
          return {
            text: ta
              ? `**அமர்வு ${best.ses.session_num} (${best.ses.title_ta}) வழிகாட்டல்:**\n\n${best.text}${bSteps[0] ? `\n\n**உடனடி நடைமுறை:** ${bSteps[0]}` : ""}${followQ ? `\n\n*சிந்தனைக்கு:* ${followQ}` : ""}`
              : `**From Session ${best.ses.session_num} (${best.ses.title_en}):**\n\n${best.text}${bSteps[0] ? `\n\n**Practical step:** ${bSteps[0]}` : ""}${followQ ? `\n\n*Reflect on this:* ${followQ}` : ""}`,
            visual: "",
          };
        }
      }
    }

    // 8. Stateful Progressive Walkthrough (guarantees every "then" / "next" / follow-up delivers fresh, structured guidance!)
    const stages = [];
    if (opening) {
      stages.push({
        key: `s${sNum}_opening`,
        text: ta
          ? `**படி 1 — அமர்வு ${sNum} மையப் பார்வை (${sTitle}):**\n\n${opening}\n\nதொடர *"அடுத்து"* என எழுதுங்கள், அல்லது உங்கள் சூழலைப் பகிருங்கள்.`
          : `**Step 1 — Core Perspective (Session ${sNum}: ${sTitle}):**\n\n${opening}\n\nType **"next"** to go deeper into the guidance, or share how this shows up in your life.`,
      });
    }
    paras.forEach((p, idx) => {
      stages.push({
        key: `s${sNum}_p${idx}`,
        text: ta
          ? `**ஆழமான வழிகாட்டல் (${idx + 1}/${paras.length}):**\n\n${p}\n\nஅடுத்த பகுதியைப் பார்க்க *"அடுத்து"* என எழுதுங்கள்.`
          : `**Deep Guidance (${idx + 1}/${paras.length}):**\n\n${p}\n\nType **"next"** for the next step, or ask a question about what you just read.`,
      });
    });
    if (steps.length) {
      stages.push({
        key: `s${sNum}_steps`,
        text: ta
          ? `**நடைமுறைப் பயிற்சி (அமர்வு ${sNum}):**\n\n${steps.map((x, i) => `${i + 1}. ${x}`).join("\n")}\n\nஅடுத்து 60-விநாடி அமைதிப் பயிற்சியைப் பார்க்க *"அடுத்து"* என எழுதுங்கள்.`
          : `**Your Practical Protocol (Session ${sNum}):**\n\n${steps.map((x, i) => `${i + 1}. ${x}`).join("\n")}\n\nType **"next"** for your 60-second Grace Reset when pressure rises.`,
      });
    }
    if (grace) {
      stages.push({
        key: `s${sNum}_grace`,
        text: ta
          ? `**60-விநாடி அமைதிப் பயிற்சி (Grace Reset):**\n\n${grace}${anchor ? `\n\n**மறைமொழி (${anchorSrc}):** ${anchor}` : ""}\n\nசுய சிந்தனைக் கேள்விக்கு *"அடுத்து"* என எழுதுங்கள்.`
          : `**60-Second Grace Reset:**\n\n${grace}${anchor ? `\n\n**Sacred Anchor (${anchorSrc}):** ${anchor}` : ""}\n\nType **"next"** for a guided self-reflection question.`,
      });
    }
    if (prompts.length) {
      stages.push({
        key: `s${sNum}_reflect`,
        text: ta
          ? `**சுய சிந்தனைக் கேள்விகள் (அமர்வு ${sNum}):**\n\n${prompts.map((x, i) => `${i + 1}. ${x}`).join("\n")}\n\nஇவற்றில் ஒன்றிற்கு உங்கள் பதிலை இங்கே எழுதுங்கள் — சேர்ந்து ஆராய்வோம்.`
          : `**Guided Self-Reflection (Session ${sNum}):**\n\n${prompts.map((x, i) => `${i + 1}. ${x}`).join("\n")}\n\nReply with your honest answer to #1 above, and let's reflect on it together.`,
      });
    }
    const nextSes = sessions[activeSessionIdx + 1];
    if (nextSes) {
      stages.push({
        key: `s${sNum}_next_preview`,
        text: ta
          ? `அமர்வு ${sNum}-இன் முக்கியப் பகுதிகளைப் பார்த்துவிட்டோம்! அடுத்து **அமர்வு ${nextSes.session_num}: ${nextSes.title_ta}** (*${nextSes.phase_ta}*) காத்திருக்கிறது.\n\nஇடதுபுறம் உள்ள அமர்வு ${nextSes.session_num} பொத்தானை அழுத்தித் தொடரலாம், அல்லது இப்போது மனதில் உள்ள எந்தக் கேள்வியையும் கேளுங்கள்.`
          : `We've walked through all key pillars of Session ${sNum}! Next on your roadmap is **Session ${nextSes.session_num}: ${nextSes.title_en}** (*${nextSes.phase_en}*).\n\nSelect **Session ${nextSes.session_num}** on the left whenever you're ready, or ask me about any specific situation you want to practice right now.`,
      });
    }

    // Pick the first unshown stage (never repeating!)
    let chosen = stages.find((st) => !counselUsedKeys.has(st.key));
    if (!chosen) {
      // Completed full cycle — offer fresh personalized prompt instead of repeating verbatim
      counselUsedKeys.clear();
      chosen = {
        key: `s${sNum}_wrap_${counselGuideStage}`,
        text: ta
          ? `அமர்வு ${sNum} ("${sTitle}") வழிகாட்டலின் அனைத்துப் பகுதிகளையும் பார்த்துவிட்டோம். இப்போது உங்களுக்கு நடக்கும் **ஒரு குறிப்பிட்ட சூழலை** எழுதுங்கள், அல்லது *"அனைத்து அமர்வுகள்"* எனக் கேட்டு அடுத்த கட்டத்தைத் தேர்ந்தெடுங்கள்.`
          : `We've covered every pillar of Session ${sNum} (*${sTitle}*). Share **one real situation** from your day so we can apply it directly, or type **"all sessions"** to jump to another session.`,
      };
    }
    counselUsedKeys.add(chosen.key);
    counselGuideStage += 1;
    return { text: chosen.text, visual: "" };
  }

  async function generateCounselorReply(question) {
    const book = activeBook;
    const ses = (book && book.sessions && book.sessions[activeSessionIdx]) || null;
    const cfg = loadJson(AI_CFG_KEY, {});
    const qLow = question.toLowerCase();
    const ta = isTa();
    const wantsVisual = aiMode === "visual" || qLow.includes("map") || qLow.includes("visual") || qLow.includes("highway") || qLow.includes("வரைபடம்");
    const visualSvg = wantsVisual ? buildHighwayVisualSvg(book, ses) : "";

    const extraContext = [
      `Counseling Course: ${book.book_title_en} (${book.duration_label_en || ""})`,
      `Active Session ${ses ? ses.session_num : 1}: ${ses ? ses.title_en : ""}`,
      ses && ses.phase_en ? `Phase: ${ses.phase_en}` : "",
      ses && ses.sacred_anchor ? `Sacred Anchor: ${ses.sacred_anchor.source_en} — ${ses.sacred_anchor.meaning_en}` : "",
      ses && ses.grace_reset_en ? `Grace Reset: ${ses.grace_reset_en}` : "",
      book.no_shortcut_vow_en ? `No-Shortcut Vow: ${book.no_shortcut_vow_en}` : "",
    ].filter(Boolean).join("\n");

    try {
      const openModel = (!cfg.model || cfg.model.startsWith("gemini") || cfg.model === "gemma-sea-lion") ? "auto" : cfg.model;
      const isAddiction = /addiction|alcohol|smoking|vaping|gambling|pornography|gaming|social-media/i.test(book.id || book.book_title_en || "");
      const agentId = isAddiction ? "l3" : "l2";
      if (window.GKD_TEACHER && window.GKD_TEACHER.queryOpenWeight) {
        const res = await window.GKD_TEACHER.queryOpenWeight(question, {
          agentId,
          engine: openModel === "zero" ? "zero" : `cloud:${openModel}`,
          extraContext,
          history: counselHistory.slice(-8),
          maxTokens: 520,
        });
        if (res && res.text) {
          counselHistory.push({ role: "user", content: question }, { role: "assistant", content: res.text });
          return { text: res.text, visual: visualSvg };
        }
      } else {
        const resp = await fetch("https://ai.gurukuladesam.org/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            model: openModel === "zero" ? "gemma-sea-lion" : openModel,
            max_tokens: 460,
            messages: [
              { role: "system", content: `You are a compassionate Vedic Guru Counselor at Vedic Wisdom Institute. Answer warmly in ${ta ? "natural Tamil" : "clear English"} (max 150 words). Never repeat earlier answers verbatim; always build on the conversation. For crisis/self-harm/severe withdrawal/abuse, immediately provide Level 4 Human Counselor + Tele-MANAS 14416 / KIRAN 1800-599-0019 / Emergency 112.\n${extraContext}` },
              ...counselHistory.slice(-8),
              { role: "user", content: question }
            ],
          }),
        });
        if (resp.ok) {
          const data = await resp.json();
          if (data && data.content) {
            counselHistory.push({ role: "user", content: question }, { role: "assistant", content: data.content });
            return { text: data.content, visual: visualSvg };
          }
        }
      }
    } catch {}

    const grounded = buildGroundedCounselorReply(question, book, ses, ta);
    counselHistory.push({ role: "user", content: question }, { role: "assistant", content: grounded.text });
    return { text: grounded.text, visual: grounded.visual || visualSvg };
  }

  /* =====================================================================
     MOUNT SAPTA RISHI / MATHA COUNSELOR SIDEBAR (Hidden by default -> Bottom-Right Guru Icon)
     ===================================================================== */
  function pickCourseGuru(book) {
    const sig = String((book && (book.id || book.book_title_en)) || "").toLowerCase();
    if (/addiction|alcohol|smoking|vaping|gambling|pornography|gaming|social-media|binge|doomscroll|hustle|ai-dependency/.test(sig)) {
      return {
        en: "Annai Varahi",
        ta: "அன்னை வாராகி",
        hi: "अन्नै वारागि",
        te: "అన్నై వారాహి",
        roleEn: "Saptha Mathar Protector · Discipline & Recovery",
        roleTa: "சப்தமாதர் வழிகாட்டி · மனவலிமை & மீட்பு",
      };
    }
    if (/fear|panic|anxiety|trauma|grief|loneliness|betrayal|overthinking/.test(sig)) {
      return {
        en: "Annai Samundi",
        ta: "அன்னை சாமுண்டி",
        hi: "अन्नै सामुंडि",
        te: "అన్నై సాముండి",
        roleEn: "Saptha Mathar Protector · Courage & Inner Strength",
        roleTa: "சப்தமாதர் வழிகாட்டி · அஞ்சாமை & மன உறுதி",
      };
    }
    if (/exam|study|focus|peer|student|college|school|scattered|lateness/.test(sig)) {
      return {
        en: "Annai Kaumari",
        ta: "அன்னை கௌமாரி",
        hi: "अन्नै कौमारि",
        te: "అన్నై కౌమారి",
        roleEn: "Saptha Mathar Mentor · Student Focus & Study",
        roleTa: "சப்தமாதர் வழிகாட்டி · மாணவர் கவனம் & கல்வி",
      };
    }
    if (/entrepreneur|career|money|leadership|layoff|status|workaholism|retirement/.test(sig)) {
      return {
        en: "Annai Indhirani",
        ta: "அன்னை இந்திராணி",
        hi: "अन्नै इंदिराणि",
        te: "అన్నై ఇందిరాణి",
        roleEn: "Saptha Mathar Guide · Leadership & Civic Duty",
        roleTa: "சப்தமாதர் வழிகாட்டி · தலைமைத்துவம் & கடமை",
      };
    }
    return {
      en: "Annai Vaishnavi",
      ta: "அன்னை வைஷ்ணவி",
      hi: "अन्नै वैष्णवि",
      te: "అన్నై వైష్ణవి",
      roleEn: "Saptha Mathar Counselor · Family & Emotional Peace",
      roleTa: "சப்தமாதர் ஆலோசகர் · குடும்பம் & மன அமைதி",
    };
  }

  function mountCounselorPanel() {
    const host = document.getElementById("vwaAiCounselorPanel");
    if (!host || !activeBook) return;
    const base = window.VWA_ROOT || "../..";
    const guru = pickCourseGuru(activeBook);
    const studio = host.closest(".vwa-counsel-studio");

    // Hide chat side window by default until student clicks bottom-right Guru icon!
    if (studio) studio.classList.add("ai-collapsed");
    host.setAttribute("aria-label", `${guru.en} — Gurukulam Counselor`);

    host.innerHTML = `
      <div class="vwa-ai-head">
        <div style="display:flex;align-items:center;gap:10px;min-width:0;">
          <div class="vwa-ai-avatar" id="vwaCounselVoiceWave">
            <img src="${base}/assets/logo.png" alt="${esc(guru.en)}">
          </div>
          <div style="min-width:0;">
            <div style="font-family:var(--font-display);font-weight:800;font-size:0.94rem;color:var(--ink);">
              ${t(guru.en, guru.ta)}
            </div>
            <div style="font-size:0.73rem;color:var(--emerald);font-weight:600;">
              ${t(guru.roleEn, guru.roleTa)}
            </div>
          </div>
        </div>
        <button type="button" id="vwaCounselCloseBtn" class="vwa-ai-close-btn" title="Hide Counselor Panel" aria-label="Hide Counselor Panel">×</button>
      </div>

      <div class="vwa-ai-chips">
        <button type="button" class="vwa-ai-chip" data-cprompt="This urge feels overwhelming right now — guide me calmly">${t("Urge Is Strong", "உந்துதல் அதிகம்")}</button>
        <button type="button" class="vwa-ai-chip" data-cprompt="I slipped off track — how do I reset without shame?">${t("I Slipped", "சறுக்கிவிட்டேன்")}</button>
        <button type="button" class="vwa-ai-chip" data-cprompt="Give me today's gentle step-by-step practice">${t("Today's Steps", "இன்றைய பயிற்சி")}</button>
        <button type="button" class="vwa-ai-chip" data-cprompt="Show the Highway of Life recovery map">${t("Recovery Map", "மீட்பு வரைபடம்")}</button>
      </div>

      <div class="vwa-ai-messages" id="vwaCMessages" aria-live="polite">
        <div class="vwa-ai-msg bot">
          ${t(
            `Namaskaram. I am <strong>${esc(guru.en)}</strong>. You are safe here. As you walk through "${activeBook.book_title_en}", type anytime a thought or urge feels heavy — zero judgment, calm Vedic clarity, and practical next steps.`,
            `வணக்கம். நான் <strong>${esc(guru.ta)}</strong>. இங்கே நீங்கள் பாதுகாப்பாக உள்ளீர்கள். "${activeBook.book_title_ta}" பயணத்தில் மனம் சஞ்சலப்படும்போது எப்போது வேண்டுமானாலும் எழுதிக் கேட்கலாம்.`
          )}
        </div>
      </div>

      <form class="vwa-ai-form" id="vwaCForm">
        <input id="vwaCInput" type="text" placeholder="${t(`Ask ${guru.en} openly...`, `${guru.ta} அவர்களிடம் வெளிப்படையாகக் கேளுங்கள்...`)}">
        <button type="submit" class="vwa-btn vwa-btn-crimson vwa-btn-sm">${t("Ask", "கேள்")}</button>
      </form>
    `;

    // Mount dedicated Bottom-Right Floating Guru Icon to open/expand counselor side panel!
    let fab = document.getElementById("vwaGuruFab");
    if (!fab) {
      fab = document.createElement("button");
      fab.type = "button";
      fab.id = "vwaGuruFab";
      fab.className = "vwa-guru-fab no-print";
      document.body.appendChild(fab);
    }
    fab.setAttribute("aria-label", `Open ${guru.en} Chat`);
    fab.innerHTML = `
      <span class="vwa-guru-fab-avatar"><img src="${base}/assets/logo.png" alt="${esc(guru.en)}"></span>
      <span class="vwa-guru-fab-meta">
        <span class="vwa-guru-fab-kicker">${t("Ask Counselor", "குருவிடம் கேள்")}</span>
        <span class="vwa-guru-fab-name">${esc(t(guru.en, guru.ta))}</span>
      </span>
      <span class="vwa-guru-fab-dot" aria-hidden="true"></span>
    `;

    const setCounselOpen = (open) => {
      if (!studio) return;
      studio.classList.toggle("ai-collapsed", !open);
      fab.classList.toggle("is-open", open);
      const topGuruBtn = document.getElementById("vwaCourseGuruBtn");
      if (topGuruBtn) topGuruBtn.classList.toggle("active", open);
      if (open) {
        const inpEl = document.getElementById("vwaCInput");
        if (inpEl) setTimeout(() => { try { inpEl.focus({ preventScroll: true }); } catch {} }, 120);
      }
    };
    window.VWA_TOGGLE_GURU_PANEL = (forceOpen) => {
      if (!studio) return;
      const isOpen = !studio.classList.contains("ai-collapsed");
      const next = typeof forceOpen === "boolean" ? forceOpen : !isOpen;
      setCounselOpen(next);
    };
    fab.onclick = () => window.VWA_TOGGLE_GURU_PANEL();
    const cClose = document.getElementById("vwaCounselCloseBtn");
    if (cClose) cClose.onclick = () => setCounselOpen(false);

    const msgs = document.getElementById("vwaCMessages");
    const inp = document.getElementById("vwaCInput");

    const addMsg = (role, txt, vis) => {
      const d = document.createElement("div");
      d.className = `vwa-ai-msg ${role}`;
      const bodyHtml = (role === "bot" && window.GKD_TEACHER && window.GKD_TEACHER.renderMarkdown)
        ? window.GKD_TEACHER.renderMarkdown(txt)
        : `<div style="white-space:pre-line;">${esc(txt)}</div>`;
      d.innerHTML = `${bodyHtml}${vis || ""}`;
      msgs.appendChild(d);
      msgs.scrollTop = msgs.scrollHeight;
      return d;
    };

    const ask = async (q) => {
      const clean = String(q || "").trim();
      if (!clean) return;
      addMsg("user", clean, "");
      const thinking = addMsg("bot", t("Thinking with care…", "கவனமாகச் சிந்திக்கிறேன்…"), "");
      const res = await generateCounselorReply(clean);
      thinking.remove();
      addMsg("bot", res.text, res.visual);
      const ses = activeBook.sessions[activeSessionIdx];
      logParentCounselQA(clean, res.text, activeBook.book_title_en, ses ? `S${ses.session_num}: ${ses.title_en}` : "");
    };

    host.querySelectorAll("[data-cprompt]").forEach((b) => { b.onclick = () => ask(b.dataset.cprompt); });
    document.getElementById("vwaCForm").onsubmit = (e) => { e.preventDefault(); const q = inp.value; inp.value = ""; ask(q); };
  }

  /* =====================================================================
     RENDER THE HERO NARRATED ANIMATION SANCTUARY MINI-BOOK
     ===================================================================== */
  function renderMiniBook(autoPlayCinema) {
    const root = document.getElementById("vwaCounselingBook");
    if (!root || !activeBook) return;
    injectSanctuaryStyles();
    if (cinemaHandle && cinemaHandle.destroy) {
      try { cinemaHandle.destroy(); } catch {}
      cinemaHandle = null;
    }

    const base = window.VWA_ROOT || "../..";
    const stu = getActiveStudent();
    const { all, rec } = getCourseProgress(stu.id, activeBook.id);
    const doneSet = new Set(rec.completedSessions || []);
    const pct = Math.round((doneSet.size / activeBook.sessions.length) * 100);
    const unlocked = doneSet.size >= activeBook.sessions.length && rec.vowSigned;
    const ses = activeBook.sessions[activeSessionIdx] || activeBook.sessions[0];
    const c = activeBook.color || "#9F1239";
    const tint = activeBook.tint || "#FFF1F2";

    const prefParas = String(pickField(activeBook, "highway_preface")).split(/\n\n+/).filter(Boolean);
    const bodyParas = pickArr(ses, "counseling_paragraphs");
    const steps = pickArr(ses, "practice_protocol");
    const prompts = pickArr(ses, "reflection_prompts");
    const anchor = ses.sacred_anchor || {};
    const journalVal = (rec.journals && rec.journals[String(ses.session_num)]) || "";
    const checkedSteps = new Set((rec.checkedSteps && rec.checkedSteps[String(ses.session_num)]) || []);
    const isSesDone = doneSet.has(ses.session_num);
    const guru = pickCourseGuru(activeBook);
    const cel = window.GKD_CELEBRATE;
    const totalStars = cel ? cel.computeTotalStars() : doneSet.size * 5;
    const rankInfo = cel ? cel.getRank(totalStars) : { cur: { icon: "⭐", en: "Vidya Star", ta: "வித்யா நட்சத்திரம்" }, next: null, toNext: 0 };
    const muted = cel ? cel.isMuted() : false;
    const courseStars = doneSet.size * 5 + (rec.vowSigned ? 5 : 0) + (doneSet.size >= activeBook.sessions.length ? 15 : 0);

    // Mount cohesive Warm Red Top Bar at top of Course View (<main>)
    const mainEl = document.querySelector("main");
    if (mainEl) {
      let cBar = document.getElementById("vwaCourseTopBar");
      if (!cBar) {
        cBar = document.createElement("div");
        cBar.id = "vwaCourseTopBar";
        cBar.className = "vwa-slim-bar vwa-course-top-bar no-print";
        mainEl.prepend(cBar);
      }
      cBar.innerHTML = `
        <div class="vwa-slim-group">
          <a class="vwa-slim-btn" href="${base}/courses/">← ${t("Courses", "பாடங்கள்")}</a>
          <span class="vwa-slim-title">${esc(pickField(activeBook, "book_title"))}</span>
        </div>
        <div class="vwa-slim-group">
          <span class="vwa-slim-star-pill">${rankInfo.cur.icon} ★ ${totalStars} · ${doneSet.size}/${activeBook.sessions.length} ${t("Sessions", "அமர்வுகள்")}</span>
          <button type="button" id="vwaCourseSoundBtn" class="vwa-slim-btn" title="Toggle Celebration Sound">${muted ? "🔇" : "🔊"} ${muted ? t("Muted", "ஒலி இல்லை") : t("Sound On", "ஒலி")}</button>
          <button type="button" id="vwaCourseGuruBtn" class="vwa-slim-btn vwa-slim-btn-gold">${esc(t(guru.en, guru.ta))}</button>
        </div>
      `;
      const sBtn = document.getElementById("vwaCourseSoundBtn");
      if (sBtn && cel) sBtn.onclick = () => { cel.toggleMute(); renderMiniBook(false); };
      const gBtn = document.getElementById("vwaCourseGuruBtn");
      if (gBtn) gBtn.onclick = () => { if (window.VWA_TOGGLE_GURU_PANEL) window.VWA_TOGGLE_GURU_PANEL(); };
    }

    root.innerHTML = `
      <!-- 0. PROMINENT CHAPTER / SESSION ACHIEVEMENT & STAR TRACKER BANNER -->
      <section class="gkd-ch-tracker-banner" aria-label="Student Session Star Tracker">
        <div class="gkd-ch-tr-top">
          <div class="gkd-ch-tr-id">
            <span class="gkd-ch-tr-rank">${rankInfo.cur.icon} ${esc(t(rankInfo.cur.en, rankInfo.cur.ta))}</span>
            <span class="gkd-ch-tr-stars">★ ${totalStars} ${t("Vidya Stars", "வித்யா நட்சத்திரங்கள்")}</span>
            <span class="gkd-ch-tr-course-pts">${t(`+${courseStars} ★ in this course`, `இப்பாடத்தில் +${courseStars} ★`)}</span>
          </div>
          <div class="gkd-ch-tr-actions">
            <span class="gkd-ch-tr-pct">${doneSet.size} / ${activeBook.sessions.length} ${t("Sessions", "அமர்வுகள்")} (${pct}%)</span>
          </div>
        </div>
        <div class="gkd-ch-tr-bar-wrap">
          <div class="gkd-ch-tr-bar-fill" style="width:${Math.max(4, pct)}%;"></div>
        </div>
        <div class="gkd-ch-tr-constellation">
          ${activeBook.sessions.map((s, idx) => {
            const d = doneSet.has(s.session_num);
            const act = idx === activeSessionIdx;
            return `<button type="button" class="gkd-star-node ${d ? "earned" : ""} ${act ? "current" : ""}" data-sidx="${idx}" title="${esc(pickField(s, "title"))}">
              <span class="gkd-star-glyph">${d ? "★" : "☆"}</span>
              <span class="gkd-star-lbl">${t("S", "அ", "स", "సె")}${s.session_num}</span>
            </button>`;
          }).join("")}
        </div>
      </section>

      <!-- 1. HERO NARRATIVE VIDEO ANIMATION STAGE -->
      <section style="margin-bottom:18px;">
        <div id="vwaHeroCinemaStage" style="margin-bottom:12px;"></div>
        <div style="display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;padding:11px 16px;border-radius:12px;background:#0F172A;color:#F8FAFC;">
          <div style="flex:1;min-width:210px;">
            <div style="display:flex;justify-content:space-between;font-size:12px;font-weight:600;color:#CBD5E1;margin-bottom:5px;">
              <span>${t("Your Recovery Journey", "உங்கள் மீட்புப் பயணம்", "आपकी पुनर्प्राप्ति यात्रा", "మీ పునరుద్ధరణ ప్రయాణం")} · ${esc(stu.name)} · ${esc(pickField(activeBook, "voice_label") || t("Deep Narrative Voice", "தமிழ் குரல் வழிகாட்டல்"))}</span>
              <span style="color:#FDE68A;">★ ${doneSet.size} / ${activeBook.sessions.length} ${t("Sessions Completed", "அமர்வுகள் நிறைவு")} (${pct}%)</span>
            </div>
            <div class="vwa-rec-prog-track"><div class="vwa-rec-prog-fill" style="width:${pct}%;background:linear-gradient(90deg,#F59E0B,#10B981);"></div></div>
          </div>
          <a class="vwa-audio-chip" style="text-decoration:none;" href="${base}/courses/">← ${t("All Counseling Courses", "அனைத்து ஆலோசனைப் பாடங்களும்")}</a>
        </div>
      </section>

      <!-- 1B. OFFICIAL @KARMICGENIE YOUTUBE COUNSELING FILM & KEY-MOMENTS SHORT -->
      ${renderOfficialYouTubeTheater()}

      <!-- 2. INTUITIVE 6-STEP RECOVERY STEPPER -->
      <div class="vwa-rec-stepper" role="tablist" aria-label="6 Recovery Sessions">
        ${activeBook.sessions.map((s, idx) => {
          const isDone = doneSet.has(s.session_num);
          const active = idx === activeSessionIdx;
          return `<button type="button" class="vwa-step-btn ${active ? "active" : ""} ${isDone ? "done" : ""}" data-sidx="${idx}" style="${active ? `background:${c};border-color:${c};` : ""}">
            <span class="num">${isDone ? "★ " : ""}${t("Step", "படி", "चरण", "దశ")} ${s.session_num}</span>
            <span class="lbl">${esc(pickField(s, "timeline"))}</span>
          </button>`;
        }).join("")}
      </div>

      <!-- 3. ACTIVE RECOVERY SESSION STUDY COMPANION CARD -->
      <article class="vwa-session-card" style="border-top:4px solid ${c};border-radius:16px;">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:14px;flex-wrap:wrap;margin-bottom:16px;">
          <div>
            <div style="font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:${c};">
              ${t("Session", "அமர்வு", "सत्र", "సెషన్")} ${ses.session_num} / 6 · ${esc(pickField(ses, "phase"))}
            </div>
            <h2 class="vwa-h2" style="margin:4px 0 0;">${esc(pickField(ses, "title"))}</h2>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button type="button" id="vwaReplayCinemaBtn" class="vwa-slim-btn no-print">${t("▶ Play Narrated Film", "▶ ஒலி-காட்சி இயக்கு")}</button>
            <button type="button" onclick="window.print()" class="vwa-slim-btn no-print">${t("Print / Save PDF", "அச்சிடு")}</button>
          </div>
        </div>

        <!-- Step 1: Personal Guru Opening -->
        <div class="vwa-dialogue-box" style="background:${tint};border-left-color:${c};border-radius:12px;">
          <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:${c};margin-bottom:6px;">
            ${t("Step 1 · A Quiet Word From Your Guide", "படி 1 · உங்கள் வழிகாட்டியின் அன்பு வார்த்தை")}
          </div>
          <p style="margin:0;font-size:1.01rem;font-style:italic;color:var(--ink);line-height:1.7;">"${esc(pickField(ses, "opening_dialogue"))}"</p>
        </div>

        <!-- Sacred Anchor Verse -->
        ${anchor.verse_ta ? `
        <div class="gkd-verse-box" style="margin:18px 0;padding:16px 18px;border-radius:12px;background:#FFFBEB;border-left:4px solid #B45309;">
          <div style="font-size:0.74rem;font-weight:700;color:#92400E;margin-bottom:6px;">✦ ${esc(pickField(anchor, "source"))}</div>
          <div style="font-weight:700;font-size:1.02rem;color:#78350F;margin-bottom:4px;">${esc(isTa() ? anchor.verse_ta : (anchor.translit || anchor.verse_ta))}</div>
          <div style="font-size:0.9rem;color:#475569;margin-bottom:8px;">${esc(isTa() ? anchor.translit : anchor.verse_ta)}</div>
          <div style="font-size:0.92rem;color:#1E293B;"><strong>${t("Living Meaning:", "வாழ்வியல் பொருள்:")}</strong> ${esc(pickField(anchor, "meaning"))}</div>
        </div>` : ""}

        <!-- Deep Recovery Narrative -->
        <div style="font-size:0.99rem;line-height:1.82;color:var(--ink);margin:20px 0;">
          ${bodyParas.map((p) => `<p style="margin:0 0 14px;">${esc(p)}</p>`).join("")}
        </div>

        <!-- Step 2: Checkable Honest Practice Protocol -->
        <div style="background:#F8FAFC;border:1px solid var(--border);border-radius:14px;padding:18px 20px;margin:22px 0;">
          <div style="font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:${c};margin-bottom:10px;">
            ${t("Step 2 · Your Honest Practice Today (Check Each As You Live It)", "படி 2 · இன்றைய நேர்மையான பயிற்சி")}
          </div>
          <div style="display:grid;gap:8px;">
            ${steps.map((st, si) => {
              const isCk = checkedSteps.has(si);
              return `<label class="vwa-prac-item ${isCk ? "checked" : ""}">
                <input type="checkbox" class="vwa-prac-cb" data-pidx="${si}" ${isCk ? "checked" : ""} style="accent-color:${c};">
                <span style="font-size:0.93rem;line-height:1.58;color:var(--ink);">${esc(st)}</span>
              </label>`;
            }).join("")}
          </div>
        </div>

        <!-- Emergency 60-Second Grace & Breath Reset -->
        <div class="vwa-grace-sanctuary">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:8px;">
            <div style="font-size:0.75rem;font-weight:800;text-transform:uppercase;letter-spacing:0.08em;color:#9F1239;">
              ${t("When the Urge Feels Too Heavy · 60-Second Grace Reset", "உந்துதல் தாங்க முடியாதபோது · 60-விநாடி அமைதி மீட்பு")}
            </div>
            <button type="button" id="vwaSpeakGraceBtn" class="vwa-slim-btn" style="background:#FFFFFF;border-color:#FECDD3;color:#9F1239;">
              ${t("Hear Calm Audio Reset", "அமைதி வழிகாட்டலைக் கேள்")}
            </button>
          </div>
          <p style="margin:0;font-size:0.94rem;color:#4C0519;line-height:1.7;">${esc(pickField(ses, "grace_reset"))}</p>
        </div>

        <!-- Step 3: Private Reflection & Personal Vow -->
        <div class="vwa-journal-box" style="border-radius:14px;">
          <div style="font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:#047857;margin-bottom:8px;">
            ${t("Step 3 · Private Recovery Check-In (Saved Only On Your Device)", "படி 3 · தனிப்பட்ட சுய ஆய்வு & குறிப்பேடு")}
          </div>
          <ul style="margin:0 0 12px;padding-left:18px;font-size:0.91rem;color:var(--ink-2);line-height:1.65;">
            ${prompts.map((pr) => `<li style="margin-bottom:4px;">${esc(pr)}</li>`).join("")}
          </ul>
          <textarea id="vwaSessionJournal" rows="4" style="width:100%;padding:11px 13px;border:1px solid var(--border-strong);border-radius:10px;font-family:var(--font-sans);font-size:0.92rem;background:#FFFFFF;" placeholder="${t("Write freely and honestly here — no one else sees this unless you choose to share...", "உங்கள் மனதில் உள்ளதை நேர்மையாக இங்கே எழுதுங்கள்...")}">${esc(journalVal)}</textarea>

          <label style="display:flex;align-items:flex-start;gap:10px;cursor:pointer;margin-top:14px;padding:12px 14px;border-radius:10px;background:${rec.vowSigned ? "#ECFDF5" : "#FFFFFF"};border:1px solid ${rec.vowSigned ? "#A7F3D0" : "var(--border)"};">
            <input type="checkbox" id="vwaVowCheck" ${rec.vowSigned ? "checked" : ""} style="margin-top:3px;width:16px;height:16px;accent-color:${c};">
            <div>
              <div style="font-size:0.73rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:${rec.vowSigned ? "#047857" : "#9F1239"};">
                ${rec.vowSigned ? t("Honesty Vow Signed · Recovery Crest Eligible", "நேர்மை உறுதிமொழி ஏற்கப்பட்டது") : t("My Honest Recovery Vow (Required to Unlock Crest)", "எனது நேர்மையான மீட்பு உறுதிமொழி")}
              </div>
              <div style="font-size:0.88rem;color:var(--ink);margin-top:2px;">${esc(pickField(activeBook, "no_shortcut_vow"))}</div>
            </div>
          </label>

          <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-top:14px;">
            <span id="vwaJournalSavedMsg" style="font-size:0.8rem;color:#047857;font-weight:600;"></span>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <button type="button" id="vwaSaveJournalBtn" class="vwa-btn vwa-btn-outline vwa-btn-sm">${t("Save Reflection", "சேமி")}</button>
              <button type="button" id="vwaCompleteSessionBtn" class="vwa-btn ${isSesDone ? "vwa-btn-outline" : "vwa-btn-crimson"} vwa-btn-sm">
                ${isSesDone ? t("★★★ Session Completed (+5 ★)", "★★★ அமர்வு நிறைவு (+5 ★)") : t(`★ Complete Session ${ses.session_num} (+5 ★) →`, `★ அமர்வு ${ses.session_num} நிறைவு (+5 ★) →`)}
              </button>
            </div>
          </div>
        </div>

        <!-- Optional Deep Philosophy Preface (collapsed so the session stays immediately inviting) -->
        <details class="vwa-highway-card" style="margin-top:18px;">
          <summary style="cursor:pointer;font-family:var(--font-display);font-weight:700;font-size:0.95rem;color:var(--ink);">
            ${t("Why This Journey Works · The Highway of Life Philosophy", "இப்பயணம் ஏன் பலனளிக்கிறது · வாழ்வியல் நெடுஞ்சாலைத் தத்துவம்")}
          </summary>
          <div style="margin-top:12px;color:var(--ink-2);font-size:0.92rem;line-height:1.72;">
            ${prefParas.map((p) => `<p style="margin:0 0 10px;">${esc(p)}</p>`).join("")}
            <div style="padding:12px 14px;border-radius:10px;background:#FFFBEB;border-left:4px solid #D97706;color:#78350F;font-size:0.88rem;margin-top:8px;">
              <strong>${t("What Is Healing Within You:", "உங்களுக்குள் மலரும் மாற்றம்:")}</strong> ${esc(pickField(activeBook, "karmic_test_summary"))}
            </div>
          </div>
        </details>

        <!-- Session Footer Nav -->
        <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;margin-top:20px;padding-top:16px;border-top:1px solid var(--border);flex-wrap:wrap;">
          <button type="button" id="vwaPrevSesBtn" class="vwa-btn vwa-btn-outline vwa-btn-sm" ${activeSessionIdx === 0 ? "disabled" : ""}>← ${t("Previous Session", "முந்தைய அமர்வு")}</button>
          <button type="button" id="vwaNextSesBtn" class="vwa-btn vwa-btn-primary vwa-btn-sm" ${activeSessionIdx >= activeBook.sessions.length - 1 ? "disabled" : ""}>${t("Next Session", "அடுத்த அமர்வு")} →</button>
        </div>
      </article>
    `;

    // Bind interactive practice checkboxes (award +1 Star + gentle chime!)
    root.querySelectorAll(".vwa-prac-cb").forEach((cb) => {
      cb.onchange = () => {
        const idx = Number(cb.dataset.pidx);
        const sKey = String(ses.session_num);
        rec.checkedSteps = rec.checkedSteps || {};
        const set = new Set(rec.checkedSteps[sKey] || []);
        const added = cb.checked && !set.has(idx);
        if (cb.checked) set.add(idx); else set.delete(idx);
        rec.checkedSteps[sKey] = [...set];
        saveJson(COUNSEL_KEY, all);
        cb.closest("label").classList.toggle("checked", cb.checked);
        if (added && window.GKD_CELEBRATE) {
          window.GKD_CELEBRATE.chimeStep();
          window.GKD_CELEBRATE.showAwardToast({
            icon: "★",
            kicker: t("Daily Dharma Step", "அன்றாட அறப் பயிற்சி"),
            title: t("Practice Step Completed!", "பயிற்சிப் படி நிறைவு!"),
            starsText: "+1 ★",
            duration: 2400,
          });
        }
      };
    });

    // Bind Honesty Vow (+5 Stars!)
    const vowCb = document.getElementById("vwaVowCheck");
    if (vowCb) {
      vowCb.onchange = () => {
        const newlySigned = vowCb.checked && !rec.vowSigned;
        rec.vowSigned = vowCb.checked;
        saveJson(COUNSEL_KEY, all);
        syncBadgeCompletion(stu.id, activeBook.id, rec.completedSessions || []);
        if (newlySigned && window.GKD_CELEBRATE) {
          window.GKD_CELEBRATE.chimeLesson();
          window.GKD_CELEBRATE.showAwardToast({
            icon: "🪔",
            kicker: t("Noble Vow Sealed", "நேர்மை உறுதிமொழி"),
            title: t("Honesty Vow Signed!", "நேர்மை உறுதிமொழி ஏற்கப்பட்டது!"),
            starsText: "+5 ★",
          });
        }
        renderMiniBook();
      };
    }

    // Mount Hero Narrative Cinema Animation Stage!
    const cinemaHost = document.getElementById("vwaHeroCinemaStage");
    if (cinemaHost && window.GKD_RECOVERY_CINEMA && window.GKD_RECOVERY_CINEMA.mount) {
      cinemaHandle = window.GKD_RECOVERY_CINEMA.mount(cinemaHost, {
        base,
        book: activeBook,
        session: ses,
        isTa: isTa(),
        unlocked,
        completedCount: doneSet.size,
        totalSessions: activeBook.sessions.length,
        studentName: stu.name,
        autoPlay: Boolean(autoPlayCinema || hasUserInteracted),
        onCompleteSession: () => {
          const btn = document.getElementById("vwaCompleteSessionBtn");
          if (btn) btn.click();
        },
      });
    }

    // Bind Official @karmicgenie YouTube Theater tabs & click-to-play embeds
    bindOfficialYouTubeTheater(root);

    // Bind 6-Step Stepper
    root.querySelectorAll("[data-sidx]").forEach((b) => {
      b.onclick = () => {
        hasUserInteracted = true;
        stopSpeaking();
        activeSessionIdx = Number(b.dataset.sidx);
        renderMiniBook(true);
        window.scrollTo({ top: 90, behavior: "smooth" });
      };
    });

    // Bind Replay Cinema button
    const btnReplay = document.getElementById("vwaReplayCinemaBtn");
    if (btnReplay) {
      btnReplay.onclick = () => {
        hasUserInteracted = true;
        window.scrollTo({ top: 90, behavior: "smooth" });
        if (cinemaHandle && cinemaHandle.play) cinemaHandle.play();
      };
    }

    // Bind Journal & Completion
    const saveJournal = () => {
      const val = (document.getElementById("vwaSessionJournal") || {}).value || "";
      rec.journals = rec.journals || {};
      rec.journals[String(ses.session_num)] = val;
      saveJson(COUNSEL_KEY, all);
      const tag = document.getElementById("vwaJournalSavedMsg");
      if (tag) tag.textContent = t("Reflection saved privately ✓", "குறிப்பு சேமிக்கப்பட்டது ✓");
    };
    const btnSave = document.getElementById("vwaSaveJournalBtn");
    if (btnSave) btnSave.onclick = saveJournal;

    const btnPass = document.getElementById("vwaCompleteSessionBtn");
    if (btnPass) {
      btnPass.onclick = () => {
        hasUserInteracted = true;
        saveJournal();
        const set = new Set(rec.completedSessions || []);
        const newlyCompleted = !set.has(ses.session_num);
        if (set.has(ses.session_num)) set.delete(ses.session_num);
        else set.add(ses.session_num);
        rec.completedSessions = [...set].sort((a, b) => a - b);
        saveJson(COUNSEL_KEY, all);
        syncBadgeCompletion(stu.id, activeBook.id, rec.completedSessions);
        if (newlyCompleted && window.GKD_CELEBRATE) {
          const allDone = rec.completedSessions.length >= activeBook.sessions.length;
          if (allDone) {
            window.GKD_CELEBRATE.chimeChapter();
            window.GKD_CELEBRATE.showAwardToast({
              icon: "👑",
              kicker: t("Lotus Course Crown Unlocked!", "முழுப் பாட மகுடம் வென்றீர்கள்!"),
              title: t(`All 6 Sessions Completed!`, `அனைத்து 6 அமர்வுகளும் நிறைவு!`),
              subtitle: t(activeBook.book_title_en, activeBook.book_title_ta),
              starsText: "+20 ★",
              duration: 5000,
            });
          } else {
            window.GKD_CELEBRATE.chimeLesson();
            window.GKD_CELEBRATE.showAwardToast({
              icon: "★★★",
              kicker: t("Gurukulam Progress Star", "குருகுல சாதனை நட்சத்திரம்"),
              title: t(`Session ${ses.session_num} Completed!`, `அமர்வு ${ses.session_num} நிறைவு!`),
              subtitle: t(`${rec.completedSessions.length} of ${activeBook.sessions.length} sessions complete — keep going!`, `${rec.completedSessions.length}/${activeBook.sessions.length} அமர்வுகள் நிறைவு — அருமை!`),
              starsText: "+5 ★",
            });
          }
        }
        renderMiniBook(false);
      };
    }

    const btnGrace = document.getElementById("vwaSpeakGraceBtn");
    if (btnGrace) {
      btnGrace.onclick = () => {
        hasUserInteracted = true;
        if (cinemaHandle && cinemaHandle.jumpToScene) {
          window.scrollTo({ top: 90, behavior: "smooth" });
          cinemaHandle.jumpToScene(4);
          return;
        }
        speakText(
          isTa() ? (ses.grace_reset_ta || ses.grace_reset_en) : ses.grace_reset_en,
          `Take one slow, steady breath. ${ses.grace_reset_en}`,
          "60-Second Grace Reset"
        );
      };
    }

    const prevBtn = document.getElementById("vwaPrevSesBtn");
    const nextBtn = document.getElementById("vwaNextSesBtn");
    if (prevBtn) prevBtn.onclick = () => { if (activeSessionIdx > 0) { hasUserInteracted = true; stopSpeaking(); activeSessionIdx--; renderMiniBook(true); window.scrollTo({ top: 90, behavior: "smooth" }); } };
    if (nextBtn) nextBtn.onclick = () => { if (activeSessionIdx < activeBook.sessions.length - 1) { hasUserInteracted = true; stopSpeaking(); activeSessionIdx++; renderMiniBook(true); window.scrollTo({ top: 90, behavior: "smooth" }); } };
  }

  /* =====================================================================
     OFFICIAL @KARMICGENIE YOUTUBE COUNSELING FILM & KEY-MOMENTS SHORT
     ===================================================================== */
  function isShortLiveNow(meta) {
    if (!meta || !meta.short_youtube_id) return false;
    if (!meta.short_publish_at) return true;
    try {
      return Date.now() >= Date.parse(meta.short_publish_at);
    } catch {
      return true;
    }
  }

  function formatShortReleaseDate(iso) {
    if (!iso) return "";
    try {
      const d = new Date(iso);
      return d.toLocaleDateString(isTa() ? "ta-IN" : "en-US", { year: "numeric", month: "short", day: "numeric" });
    } catch {
      return iso.slice(0, 10);
    }
  }

  function renderOfficialYouTubeTheater() {
    if (!activeVideoMeta || (!activeVideoMeta.full_youtube_id && !activeVideoMeta.short_youtube_id)) return "";
    const fullId = activeVideoMeta.full_youtube_id;
    const shortId = activeVideoMeta.short_youtube_id;
    const shortLive = isShortLiveNow(activeVideoMeta);
    const tab = (activeVideoTab === "short" && (shortId || activeVideoMeta.short_publish_at)) ? "short" : "full";
    const plUrl = activeVideoMeta.full_playlist_url || "https://www.youtube.com/playlist?list=PLBGyWvX3-UmI";
    const fullUrl = activeVideoMeta.full_url || (fullId ? `https://youtu.be/${fullId}` : "");
    const shortUrl = activeVideoMeta.short_url || (shortId ? `https://youtube.com/shorts/${shortId}` : "");

    let stageHtml = "";
    if (tab === "full" && fullId) {
      stageHtml = `
        <div class="vwa-yt-frame-16x9" data-yt-slot="full">
          <button type="button" class="vwa-yt-poster-btn" data-yt-play="${esc(fullId)}" aria-label="${esc(t("Play Full Counseling Film", "முழு ஆலோசனைக் காணொளியை இயக்கு"))}">
            <img src="https://i.ytimg.com/vi/${esc(fullId)}/hqdefault.jpg" alt="${esc(t(activeBook.book_title_en, activeBook.book_title_ta))}" loading="lazy">
            <span class="vwa-yt-play-circle">▶</span>
            <span class="vwa-yt-play-label">${t("Watch Full 6-Session Counseling Film · @karmicgenie", "முழு 6-அமர்வு ஆலோசனைக் காணொளி · @karmicgenie")}</span>
          </button>
        </div>`;
    } else if (shortId && shortLive) {
      stageHtml = `
        <div class="vwa-yt-frame-9x16" data-yt-slot="short">
          <button type="button" class="vwa-yt-poster-btn" data-yt-play="${esc(shortId)}" aria-label="${esc(t("Play Key-Moments Short", "முக்கியத் தருணங்கள் Short இயக்கு"))}">
            <img src="https://i.ytimg.com/vi/${esc(shortId)}/hqdefault.jpg" alt="Key-Moments Short" loading="lazy">
            <span class="vwa-yt-play-circle">▶</span>
            <span class="vwa-yt-play-label">${t("55s Key-Moments Short · @karmicgenie", "55 விநாடி முக்கியத் தருணங்கள் Short")}</span>
          </button>
        </div>`;
    } else {
      const relDate = formatShortReleaseDate(activeVideoMeta.short_publish_at);
      stageHtml = `
        <div class="vwa-yt-sched-box">
          <div style="font-size:0.76rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:#FDE68A;margin-bottom:6px;">
            ${t("Scheduled Daily Shorts Series · 2 Releases / Day", "தினசரி Shorts வெளியீட்டு அட்டவணை · நாளொன்றுக்கு 2")}
          </div>
          <div style="font-family:var(--font-display);font-size:1.05rem;font-weight:700;color:#FFFFFF;margin-bottom:6px;">
            ${relDate ? t(`Key-Moments Short Premieres ${relDate}`, `முக்கியத் தருணங்கள் Short வெளியீடு: ${relDate}`) : t("Key-Moments Short Coming Soon", "முக்கியத் தருணங்கள் Short விரைவில்")}
          </div>
          <p style="margin:0 0 14px;font-size:0.86rem;color:#CBD5E1;">
            ${t("The full 25-minute narrated counseling film is live right now — watch it in the Full Film tab above!", "முழு 25 நிமிட ஆலோசனைக் காணொளி இப்போது தயாராக உள்ளது — மேலே உள்ள முழு காணொளி தாவலில் காண்க!")}
          </p>
          <button type="button" class="vwa-yt-tab active" data-yt-tab="full">${t("▶ Watch Full Counseling Film Now", "▶ முழு காணொளியை இப்போதே காண்க")}</button>
        </div>`;
    }

    return `
      <section class="vwa-yt-theater no-print" aria-label="${esc(t("Official Counseling Video Theater", "அதிகாரப்பூர்வ ஆலோசனைக் காணொளி அரங்கம்"))}">
        <div class="vwa-yt-head">
          <div class="vwa-yt-title">
            <span>🎬</span>
            <span>${t("Official Counseling Film & Key-Moments Short", "அதிகாரப்பூர்வ ஆலோசனைக் காணொளி & Short")}</span>
          </div>
          <div class="vwa-yt-tabs" role="tablist">
            <button type="button" class="vwa-yt-tab ${tab === "full" ? "active" : ""}" data-yt-tab="full">
              ${t("▶ Full Film (16:9)", "▶ முழு காணொளி (16:9)")}
            </button>
            <button type="button" class="vwa-yt-tab ${tab === "short" ? "active" : ""}" data-yt-tab="short">
              ${shortLive ? t("⚡ Key-Moments Short (9:16)", "⚡ முக்கியத் தருணங்கள் Short") : t("⚡ Key Short (Scheduled)", "⚡ Short (அட்டவணை)")}
            </button>
          </div>
        </div>
        <div class="vwa-yt-body">${stageHtml}</div>
        <div class="vwa-yt-foot">
          <span>${t("Produced by Guru Kula Desam · Published on @karmicgenie", "குரு குல தேசம் வழங்கும் · @karmicgenie வெளியீடு")}</span>
          <div style="display:flex;gap:14px;flex-wrap:wrap;">
            ${fullUrl ? `<a href="${esc(fullUrl)}" target="_blank" rel="noopener">${t("Watch Full Film on YouTube ↗", "YouTube-இல் முழு காணொளி ↗")}</a>` : ""}
            ${shortLive && shortUrl ? `<a href="${esc(shortUrl)}" target="_blank" rel="noopener">${t("Watch Short ↗", "Short காண்க ↗")}</a>` : ""}
            <a href="${esc(plUrl)}" target="_blank" rel="noopener">${t("All 108 Films Playlist ↗", "108 காணொளித் தொகுப்பு ↗")}</a>
          </div>
        </div>
      </section>
    `;
  }

  function bindOfficialYouTubeTheater(root) {
    root.querySelectorAll("[data-yt-tab]").forEach((btn) => {
      btn.onclick = () => {
        activeVideoTab = btn.dataset.ytTab;
        renderMiniBook(false);
      };
    });
    root.querySelectorAll("[data-yt-play]").forEach((btn) => {
      btn.onclick = () => {
        const vid = btn.dataset.ytPlay;
        const wrap = btn.parentElement;
        if (!vid || !wrap) return;
        if (cinemaHandle && cinemaHandle.stop) {
          try { cinemaHandle.stop(); } catch {}
        }
        wrap.innerHTML = `<iframe src="https://www.youtube-nocookie.com/embed/${encodeURIComponent(vid)}?autoplay=1&rel=0&modestbranding=1" title="Guru Kula Desam Counseling Video" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe>`;
      };
    });
  }

  /* =====================================================================
     INITIALIZE PAGE
     ===================================================================== */
  async function initCounselingReader() {
    const root = document.getElementById("vwaCounselingBook");
    if (!root) return;
    const cid = root.dataset.courseId;
    const base = window.VWA_ROOT || "../..";
    try {
      const [bookResp, vidResp] = await Promise.all([
        fetch(`${base}/data/counseling/${encodeURIComponent(cid)}.json?v=10.0`),
        fetch(`${base}/data/counseling_videos.json?v=16.1`).catch(() => null),
      ]);
      activeBook = await bookResp.json();
      if (vidResp && vidResp.ok) {
        const vCatalog = await vidResp.json();
        const entry = (vCatalog && vCatalog.videos && vCatalog.videos[cid]) || null;
        if (entry) {
          activeVideoMeta = Object.assign({}, entry, {
            full_playlist_url: vCatalog.full_playlist_url,
            shorts_playlist_url: vCatalog.shorts_playlist_url,
          });
        }
      }
    } catch {
      root.innerHTML = `<div class="vwa-card">Unable to load counseling sanctuary.</div>`;
      return;
    }

    // Attempt default narrated animation on page load (gracefully shows glass Play CTA if browser blocks unmuted autoplay)
    renderMiniBook(true);
    mountCounselorPanel();
    const refreshCounselLang = () => {
      renderMiniBook(false);
      mountCounselorPanel();
    };
    window.addEventListener("vwa:lang-changed", refreshCounselLang);
    window.addEventListener("vwa:i18n-ready", refreshCounselLang);
  }

  document.addEventListener("DOMContentLoaded", initCounselingReader);
})();
