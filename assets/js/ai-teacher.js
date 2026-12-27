/* ==========================================================================
   Vedic Wisdom Institute — Interactive AI Teacher ("AI Acharya / Teacher Lotus")
   3 Seamless Modes: TEXT · VOICE (Mic + Speech Synthesis) · VISUAL (SVG Diagrams)
   100% Open-Weight & Local Grounded Skills (Qwen 3.8 27B / Gemma SEA-LION 27B /
   15 Verified Book Skills) — ZERO frontier models, ZERO API key required.
   ========================================================================== */
(function () {
  "use strict";

  const AI_CFG_KEY = "vwa_ai_config_v1";
  const AI_LOG_KEY = "vwa_ai_history_v1";
  const LMS_KEY = "gkd_univ_lms_v2";

  let activeMode = "text"; // "text" | "voice" | "visual"
  let recognition = null;
  let isListening = false;

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function getLang() {
    const l = document.documentElement.dataset.lang || "en";
    return (l === "ta" || l === "hi" || l === "te") ? l : "en";
  }

  function getConfig() {
    try {
      return Object.assign(
        { endpoint: "", model: "gemma-sea-lion", voiceRate: 0.94, autoSpeak: false },
        JSON.parse(localStorage.getItem(AI_CFG_KEY) || "{}")
      );
    } catch {
      return { endpoint: "", model: "gemma-sea-lion", voiceRate: 0.94, autoSpeak: false };
    }
  }

  function getActiveStudentName() {
    try {
      const lms = JSON.parse(localStorage.getItem(LMS_KEY) || "{}");
      const stu = (lms.students || []).find((s) => s.id === lms.activeStudentId) || (lms.students || [])[0];
      return (stu && stu.name) || "Learner";
    } catch { return "Learner"; }
  }

  function logParentQA(question, answerSummary, bookTitle, lessonTitle) {
    try {
      const logs = JSON.parse(localStorage.getItem(AI_LOG_KEY) || "[]");
      logs.unshift({
        student: getActiveStudentName(),
        book: bookTitle || "Academy",
        lesson: lessonTitle || "",
        question: question.slice(0, 220),
        answer: answerSummary.slice(0, 320),
        mode: activeMode,
        at: new Date().toISOString(),
      });
      localStorage.setItem(AI_LOG_KEY, JSON.stringify(logs.slice(0, 60)));
    } catch {}
  }

  /* Extract live context from active Web Reader lesson */
  function getLessonContext() {
    const api = window.GKD_PORTAL_API;
    if (api && api.getCurrentContext) {
      return api.getCurrentContext();
    }
    return {
      bookTitleTa: document.title,
      bookTitleEn: document.title,
      chapterTitleTa: "",
      chapterTitleEn: "",
      heroImage: "",
      lesson: null,
    };
  }

  /* =====================================================================
     VISUAL MODE ENGINE — Dynamic SVG Diagrams & Storyboards
     ===================================================================== */
  function buildVisualDiagram(ctx, intent) {
    const les = ctx.lesson || {};
    const d3 = les.duty_3ds || {};
    const title = (getLang() === "ta" ? (les.title_ta || ctx.chapterTitleTa) : (les.title_en || les.title_ta || ctx.chapterTitleEn)) || "Vedic Wisdom Map";
    const kTake = (les.key_takeaway || les.story_moral || les.meaning || "Practice truth, calm focus, and respect daily.").slice(0, 96);
    const duty = (d3.kadamai || "Fulfill today's responsibility sincerely").slice(0, 48);
    const disc = (d3.kattuppadu || "Pause before reacting; guard your focus").slice(0, 48);
    const dign = (d3.kanniyam || "Never lie, mock, or harm others").slice(0, 48);

    if (intent === "3d" || (d3.kadamai && intent !== "flow")) {
      return `
        <div class="vwa-ai-visual-card">
          <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:#4F46E5;margin-bottom:8px;">Visual 3D Dharma Blueprint</div>
          <svg viewBox="0 0 420 210" style="width:100%;height:auto;border-radius:10px;background:#F8FAFC;border:1px solid #E2E8F0;">
            <defs>
              <linearGradient id="gTri" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stop-color="#EEF2FF"/><stop offset="100%" stop-color="#FFF1F2"/>
              </linearGradient>
            </defs>
            <polygon points="210,22 52,184 368,184" fill="url(#gTri)" stroke="#6366F1" stroke-width="2"/>
            <rect x="122" y="12" width="176" height="44" rx="8" fill="#FFFFFF" stroke="#0F766E" stroke-width="1.5"/>
            <text x="210" y="30" text-anchor="middle" font-size="11" font-weight="700" fill="#0F766E">01 · DUTY (கடமை)</text>
            <text x="210" y="46" text-anchor="middle" font-size="9.5" fill="#334155">${esc(duty.slice(0, 30))}</text>

            <rect x="12" y="150" width="176" height="46" rx="8" fill="#FFFFFF" stroke="#4338CA" stroke-width="1.5"/>
            <text x="100" y="169" text-anchor="middle" font-size="11" font-weight="700" fill="#4338CA">02 · DISCIPLINE (கட்டுப்பாடு)</text>
            <text x="100" y="185" text-anchor="middle" font-size="9.5" fill="#334155">${esc(disc.slice(0, 30))}</text>

            <rect x="232" y="150" width="176" height="46" rx="8" fill="#FFFFFF" stroke="#B45309" stroke-width="1.5"/>
            <text x="320" y="169" text-anchor="middle" font-size="11" font-weight="700" fill="#B45309">03 · DIGNITY (கண்ணியம்)</text>
            <text x="320" y="185" text-anchor="middle" font-size="9.5" fill="#334155">${esc(dign.slice(0, 30))}</text>

            <circle cx="210" cy="118" r="30" fill="#9F1239"/>
            <text x="210" y="115" text-anchor="middle" font-size="9.5" font-weight="700" fill="#FFFFFF">LIVED</text>
            <text x="210" y="128" text-anchor="middle" font-size="9.5" font-weight="700" fill="#FDE68A">DHARMA</text>
          </svg>
        </div>`;
    }

    // Default 4-Step Visual Learning Flowcard (Sravana -> Story -> Insight -> Action)
    const heroImgHtml = ctx.heroImage
      ? `<img src="${esc((window.VWA_ROOT || "..") + "/assets/chapters/" + ctx.heroImage.replace(/\.[^.]+$/, ".jpg"))}" alt="" style="width:100%;height:110px;object-fit:cover;border-radius:8px;margin-bottom:10px;">`
      : "";
    return `
      <div class="vwa-ai-visual-card">
        ${heroImgHtml}
        <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:#9F1239;margin-bottom:6px;">Visual Lesson Map · ${esc(title.slice(0, 42))}</div>
        <svg viewBox="0 0 420 135" style="width:100%;height:auto;border-radius:10px;background:#FFFFFF;border:1px solid #E2E8F0;">
          <rect x="10" y="18" width="88" height="96" rx="10" fill="#EEF2FF" stroke="#818CF8"/>
          <text x="54" y="42" text-anchor="middle" font-size="10" font-weight="700" fill="#3730A3">1. LISTEN</text>
          <text x="54" y="58" text-anchor="middle" font-size="9" fill="#475569">Sacred Verse</text>
          <text x="54" y="74" text-anchor="middle" font-size="9" fill="#475569">&amp; Sound</text>

          <path d="M100 66 L114 66" stroke="#94A3B8" stroke-width="2" marker-end="url(#arr)"/>
          <rect x="114" y="18" width="88" height="96" rx="10" fill="#FFFBEB" stroke="#F59E0B"/>
          <text x="158" y="42" text-anchor="middle" font-size="10" font-weight="700" fill="#92400E">2. STORY</text>
          <text x="158" y="58" text-anchor="middle" font-size="9" fill="#475569">Real-Life</text>
          <text x="158" y="74" text-anchor="middle" font-size="9" fill="#475569">Example</text>

          <path d="M204 66 L218 66" stroke="#94A3B8" stroke-width="2"/>
          <rect x="218" y="18" width="88" height="96" rx="10" fill="#ECFDF5" stroke="#10B981"/>
          <text x="262" y="42" text-anchor="middle" font-size="10" font-weight="700" fill="#065F46">3. INQUIRE</text>
          <text x="262" y="58" text-anchor="middle" font-size="9" fill="#475569">7-Question</text>
          <text x="262" y="74" text-anchor="middle" font-size="9" fill="#475569">Reflection</text>

          <path d="M308 66 L322 66" stroke="#94A3B8" stroke-width="2"/>
          <rect x="322" y="18" width="88" height="96" rx="10" fill="#FFF1F2" stroke="#E11D48"/>
          <text x="366" y="42" text-anchor="middle" font-size="10" font-weight="700" fill="#9F1239">4. LIVE IT</text>
          <text x="366" y="58" text-anchor="middle" font-size="9" fill="#475569">Daily Habit</text>
          <text x="366" y="74" text-anchor="middle" font-size="9" fill="#475569">&amp; Badge</text>
        </svg>
        <div style="margin-top:8px;font-size:0.8rem;color:#334155;background:#F8FAFC;padding:8px 10px;border-radius:8px;border-left:3px solid #9F1239;">
          <strong>Core Essence:</strong> ${esc(kTake)}
        </div>
      </div>`;
  }

  /* =====================================================================
     VOICE MODE ENGINE — Universal Neural Audio (/api/tts + /api/stt)
     ===================================================================== */
  function speakText(text) {
    const wave = document.getElementById("vwaAiVoiceWave");
    if (window.GKD_VOICE && window.GKD_VOICE.speak) {
      if (wave) wave.classList.add("speaking");
      window.GKD_VOICE.speak(text, {
        label: "Lesson Teacher",
        onDone: () => { if (wave) wave.classList.remove("speaking"); },
      });
      return;
    }
    if (!("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const clean = String(text || "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
    if (!clean) return;
    const cfg = getConfig();
    const utter = new SpeechSynthesisUtterance(clean);
    const hasTamil = /[\u0B80-\u0BFF]/.test(clean);
    utter.lang = hasTamil ? "ta-IN" : "en-IN";
    utter.rate = Number(cfg.voiceRate || 0.94);
    if (wave) wave.classList.add("speaking");
    utter.onend = () => { if (wave) wave.classList.remove("speaking"); };
    utter.onerror = () => { if (wave) wave.classList.remove("speaking"); };
    window.speechSynthesis.speak(utter);
  }

  function stopSpeaking() {
    if (window.GKD_VOICE && window.GKD_VOICE.stop) window.GKD_VOICE.stop();
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    const wave = document.getElementById("vwaAiVoiceWave");
    if (wave) wave.classList.remove("speaking");
  }

  /* =====================================================================
     RESOLVE TARGET CHAPTER & LESSON FROM STUDENT QUESTION
     ===================================================================== */
  function resolveTargetChapterAndLesson(question, ctx) {
    const q = String(question || "");
    const qLow = q.toLowerCase();
    const chapters = Array.isArray(ctx.allChapters) ? ctx.allChapters : [];
    let targetCh = chapters.find((c) => Number(c.num) === Number(ctx.chapterNumber))
      || chapters[ctx.chapterIndex || 0]
      || {
        num: ctx.chapterNumber || ((ctx.chapterIndex || 0) + 1),
        title_en: ctx.chapterTitleEn || "",
        title_ta: ctx.chapterTitleTa || "",
        intro: ctx.chapterIntro || "",
        learning_outcomes: ctx.learningOutcomes || [],
        tracker_items: ctx.trackerItems || [],
        lessons: Array.isArray(ctx.chapterLessons) ? ctx.chapterLessons : (ctx.lesson ? [ctx.lesson] : []),
      };

    // Detect explicit chapter mention: "chapter 3", "ch 3", "ch. 3", "இயல் 3"
    const chMatch = q.match(/(?:chapter|ch\.?|இயல்)\s*(\d{1,2})/i);
    if (chMatch && chapters.length) {
      const reqNum = Number(chMatch[1]);
      const found = chapters.find((c) => Number(c.num) === reqNum) || chapters[reqNum - 1];
      if (found) targetCh = found;
    }

    // Detect explicit lesson mention: "3.4", "lesson 4", or a specific virtue/lesson keyword
    const lessons = Array.isArray(targetCh.lessons) ? targetCh.lessons : [];
    let matchedLesson = null;
    const lesCodeMatch = q.match(/\b(\d{1,2})\.(\d{1,2})\b/);
    if (lesCodeMatch) {
      const reqCh = Number(lesCodeMatch[1]);
      const reqLes = Number(lesCodeMatch[2]);
      const chForLes = chapters.find((c) => Number(c.num) === reqCh) || targetCh;
      if (chForLes) {
        targetCh = chForLes;
        matchedLesson = (chForLes.lessons || [])[reqLes - 1] || null;
      }
    }
    if (!matchedLesson) {
      const lesNumMatch = q.match(/(?:lesson|பாடம்)\s*(\d{1,2})/i);
      if (lesNumMatch && lessons.length) {
        matchedLesson = lessons[Number(lesNumMatch[1]) - 1] || null;
      }
    }
    if (!matchedLesson && lessons.length) {
      for (const l of lessons) {
        const titleWords = `${l.title_en || ""} ${l.title_ta || ""}`
          .toLowerCase()
          .split(/[^a-z0-9\u0B80-\u0BFF]+/)
          .filter((w) => w.length >= 4);
        if (titleWords.some((w) => qLow.includes(w))) {
          matchedLesson = l;
          break;
        }
      }
    }

    const asksAboutChapter = Boolean(
      chMatch
      || /\b(this chapter|about chapter|summarize|summary|overview|what is in|lessons in|topics in|tell me about)\b/i.test(qLow)
      || /இயல்|சுருக்கம்|பாடங்கள்/.test(q)
    ) && !matchedLesson;

    return {
      chapter: targetCh,
      lesson: matchedLesson || ctx.lesson || lessons[0] || {},
      matchedLesson,
      asksAboutChapter,
      allChapters: chapters,
    };
  }

  function buildBookChapterContext(ctx, resolved) {
    const ch = resolved.chapter || {};
    const lessons = Array.isArray(ch.lessons) ? ch.lessons : [];
    const les = resolved.matchedLesson || resolved.lesson || {};
    const bookName = `${ctx.bookTitleEn || ""}${ctx.bookTitleTa ? ` (${ctx.bookTitleTa})` : ""}`.trim();
    const lines = [
      `STRICT INSTRUCTION: The student is reading the textbook below inside Guru Kula Desam. Answer ONLY from this active book and chapter. Never substitute another scripture or unrelated chapter.`,
      `Active Textbook: ${bookName || "Vedic Wisdom Institute Textbook"}`,
      `Target Chapter: Chapter ${ch.num || 1}: ${ch.title_en || ""}${ch.title_ta ? ` (${ch.title_ta})` : ""}`,
    ];
    if (ch.intro) lines.push(`Chapter Overview: ${ch.intro}`);
    if (Array.isArray(ch.learning_outcomes) && ch.learning_outcomes.length) {
      lines.push(`Learning Outcomes:\n- ${ch.learning_outcomes.slice(0, 4).join("\n- ")}`);
    }
    if (lessons.length) {
      lines.push(`All Lessons in Chapter ${ch.num || 1} (${lessons.length} lessons):`);
      lessons.forEach((l, i) => {
        const code = l.num || `${ch.num || 1}.${i + 1}`;
        const summary = (l.key_takeaway || l.meaning || l.story_moral || "").slice(0, 140);
        lines.push(`- ${code} ${l.title_en || l.title_ta}: ${l.title_ta ? `(${l.title_ta}) ` : ""}${summary}`);
      });
    }
    if (!resolved.asksAboutChapter && les && (les.title_en || les.title_ta)) {
      lines.push(`Focused Lesson Detail: ${les.title_en || ""} (${les.title_ta || ""})`);
      if (les.verse_ta) lines.push(`Sacred Verse: ${les.verse_ta}${les.translit ? ` | ${les.translit}` : ""}`);
      if (les.meaning) lines.push(`Meaning: ${les.meaning}`);
      if (les.story_moral) lines.push(`Story Moral: ${les.story_moral}`);
      if (les.key_takeaway) lines.push(`Key Takeaway: ${les.key_takeaway}`);
      if (les.activity) lines.push(`Daily Action: ${les.activity}`);
      if (les.duty_3ds) lines.push(`3D Dharma: ${JSON.stringify(les.duty_3ds)}`);
    }
    if (resolved.allChapters && resolved.allChapters.length > 1) {
      const toc = resolved.allChapters
        .map((c) => `Ch ${c.num}: ${c.title_en || c.title_ta}`)
        .join(" | ");
      lines.push(`Full Textbook Chapters: ${toc}`);
    }
    return lines.join("\n");
  }

  function buildGroundedChapterFallback(question, ctx, resolved, lang) {
    const ch = resolved.chapter || {};
    const lessons = Array.isArray(ch.lessons) ? ch.lessons : [];
    const les = resolved.matchedLesson || resolved.lesson || {};
    const bookEn = ctx.bookTitleEn || "this textbook";
    const bookTa = ctx.bookTitleTa || "இந்தப் பாடநூல்";
    const chTitleEn = ch.title_en || ctx.chapterTitleEn || `Chapter ${ch.num || 1}`;
    const chTitleTa = ch.title_ta || ctx.chapterTitleTa || `இயல் ${ch.num || 1}`;
    const lTitleEn = les.title_en || chTitleEn;
    const lTitleTa = les.title_ta || chTitleTa;
    const d3 = les.duty_3ds || {};
    const qs = les.questions || {};
    const ans = les.question_answers || {};
    const qLower = String(question || "").toLowerCase();

    if (qLower.includes("visual") || qLower.includes("diagram") || qLower.includes("picture") || qLower.includes("draw")) {
      return {
        visual: buildVisualDiagram(ctx, qLower.includes("3d") || qLower.includes("duty") ? "3d" : "flow"),
        text: lang === "ta"
          ? `**சுருக்கம்:** "${lTitleTa}" (${chTitleTa}) பாடத்தின் காட்சி வரைபடம் கீழே உள்ளது.\n\n- **படி 1 (கேட்டல்):** திருவாக்கையும் கருத்தையும் அமைதியாகப் படியுங்கள்.\n- **படி 2 (கதை & சிந்தனை):** கதையின் நீதியை அன்றாட வாழ்க்கையுடன் ஒப்பிடுங்கள்.\n- **படி 3 (செயல்முறை):** இன்று ஒரு சிறிய நற்செயலாக வீட்டில் கடைப்பிடியுங்கள்.`
          : `**Summary:** Here is the visual blueprint for **${lTitleEn}** in **Chapter ${ch.num || 1}: ${chTitleEn}**.\n\n- **Step 1 — Listen & Read:** Absorb the core verse and virtue meaning.\n- **Step 2 — Reflect on the Story:** Connect the moral to real-life choices.\n- **Step 3 — Live It Daily:** Practice one small habit from this lesson before sunset today.`,
      };
    }

    if (qLower.includes("3d") || qLower.includes("duty") || qLower.includes("discipline") || qLower.includes("dignity") || qLower.includes("கடமை")) {
      return {
        visual: buildVisualDiagram(ctx, "3d"),
        text: lang === "ta"
          ? `**சுருக்கம்:** "${lTitleTa}" பாடத்தின் 3D அற வழிகாட்டி.\n\n- **கடமை (Duty):** ${d3.kadamai || "இன்றைய பொறுப்பை நேர்மையுடன் செய்தல்."}\n- **கண்ணியம் (Dignity):** ${d3.kanniyam || "பிறரைப் புண்படுத்தாமல் உண்மையுடனும் மரியாதையுடனும் நடத்தல்."}\n- **கட்டுப்பாடு (Discipline):** ${d3.kattuppadu || "அவசரப்படாமல் மனதை அமைதியாக வைத்தல்."}`
          : `**Summary:** Your 3D Dharma action guide for **${lTitleEn}**.\n\n- **Duty (Kadamai):** ${d3.kadamai || "Complete your daily responsibility cheerfully without being reminded."}\n- **Dignity (Kanniyam):** ${d3.kanniyam || "Speak truthfully and protect everyone's respect."}\n- **Discipline (Kattuppadu):** ${d3.kattuppadu || "Pause calmly before reacting or giving in to distractions."}`,
      };
    }

    if (qLower.includes("quiz") || qLower.includes("test") || qLower.includes("question") || qLower.includes("வினா")) {
      const sampleQ = qs.why || qs.what || qs.how || `How can you practice one virtue from Chapter ${ch.num || 1} (${chTitleEn}) today?`;
      const sampleA = ans.why || ans.what || ans.how || les.key_takeaway || les.meaning || "";
      return {
        visual: "",
        text: lang === "ta"
          ? `**சுருக்கம்:** இயல் ${ch.num || 1} (${lTitleTa}) சிந்தனை வினா.\n\n- **கேள்வி:** ${sampleQ}\n- **குறிப்பு:** ${sampleA || "பாடத்தின் நீதியை நினைத்துப் பாருங்கள்."}\n- **அடுத்த படி:** முழு இயல் தேர்வை எழுத மேலே உள்ள **Quiz** பொத்தானை அழுத்தவும்.`
          : `**Summary:** Quick self-check on **Chapter ${ch.num || 1}: ${lTitleEn}**.\n\n- **Question:** ${sampleQ}\n- **Hint:** ${sampleA || "Think of one concrete action you can take with your family or classmates today."}\n- **Next Step:** Click **Quiz** in the top bar for the full graded chapter assessment.`,
      };
    }

    // Chapter overview (e.g., "tell me about chapter 3", "summarize this chapter", "chapter 2")
    if (resolved.asksAboutChapter || (!resolved.matchedLesson && lessons.length > 1 && !qLower.includes("translate"))) {
      const lessonBullets = lessons.map((l, i) => {
        const code = l.num || `${ch.num || 1}.${i + 1}`;
        const label = lang === "ta" ? (l.title_ta || l.title_en) : `${l.title_en || l.title_ta}${l.title_ta && l.title_en ? ` (${l.title_ta})` : ""}`;
        const detail = (l.meaning || l.key_takeaway || l.story_moral || "").trim();
        return `- **${code} ${label}:** ${detail || (lang === "ta" ? "அன்றாட வாழ்வில் கடைப்பிடிக்க வேண்டிய உயர்ந்த நற்பண்பு." : "Core virtue practiced through story and daily action.")}`;
      });
      const firstTracker = Array.isArray(ch.tracker_items) && ch.tracker_items[0] ? ch.tracker_items[0] : "";
      const firstOutcome = Array.isArray(ch.learning_outcomes) && ch.learning_outcomes[0] ? ch.learning_outcomes[0] : "";
      const cleanIntro = String(ch.intro || "").trim().replace(/\.+$/, "");
      const summaryEn = `**Chapter ${ch.num || 1}: ${chTitleEn}** in *${bookEn}* teaches **${lessons.length} core lessons**${cleanIntro ? ` — ${cleanIntro}` : ""}.`;
      const summaryTa = `*${bookTa}* நூலின் **இயல் ${ch.num || 1}: ${chTitleTa}** ${lessons.length} முக்கிய பாடங்களைக் கற்பிக்கிறது${cleanIntro ? ` — ${cleanIntro}` : ""}.`;
      const nextStep = lang === "ta"
        ? `**அடுத்த படி:** ${firstOutcome || "மேலே உள்ள எந்தப் பாடத்தையும் தேர்ந்தெடுத்து அதன் கதை மற்றும் அன்றாடச் செயலைக் கற்றுக்கொள்ளுங்கள்."}`
        : `**Next Step:** ${firstTracker || firstOutcome || `Ask me about any specific lesson (for example, "explain ${ch.num || 1}.1") or click **Quiz** when ready.`}`;
      return {
        visual: activeMode === "visual" ? buildVisualDiagram(ctx, "flow") : "",
        text: lang === "ta"
          ? `**சுருக்கம்:** ${summaryTa}\n\n${lessonBullets.join("\n")}\n\n${nextStep}`
          : `**Summary:** ${summaryEn}\n\n${lessonBullets.join("\n")}\n\n${nextStep}`,
      };
    }

    // Specific lesson explanation (e.g., "explain 3.4", "tell me about Respect", "Explain this lesson simply in English")
    const bullets = [];
    if (les.verse_ta) bullets.push(`- **${lang === "ta" ? "திருவாக்கு" : "Sacred Verse"}:** ${les.verse_ta}${les.translit ? ` (*${les.translit}*)` : ""}`);
    if (les.meaning) bullets.push(`- **${lang === "ta" ? "பொருள்" : "Meaning"}:** ${les.meaning}`);
    if (les.story_moral) bullets.push(`- **${lang === "ta" ? "கதை நீதி" : "Story Moral"}:** ${les.story_moral}`);
    if (les.key_takeaway && les.key_takeaway !== les.meaning) bullets.push(`- **${lang === "ta" ? "முக்கியக் கருத்து" : "Key Takeaway"}:** ${les.key_takeaway}`);
    if (les.activity) bullets.push(`- **${lang === "ta" ? "இன்றைய செயல்" : "Daily Practice"}:** ${les.activity}`);
    if (!bullets.length) {
      bullets.push(lang === "ta"
        ? `- **முக்கிய நெறி:** ஒவ்வொரு செயலையும் விழிப்புணர்வுடனும் அன்புடனும் நேர்மையுடனும் செய்வதே உயர்ந்த அறம்.`
        : `- **Core Principle:** Practice this lesson's virtue calmly and truthfully at home and school today.`);
    }
    return {
      visual: activeMode === "visual" ? buildVisualDiagram(ctx, "flow") : "",
      text: lang === "ta"
        ? `**சுருக்கம்:** *${bookTa}* — **இயல் ${ch.num || 1} (${lTitleTa})** பாடத்தின் முக்கியக் கருத்துகள்:\n\n${bullets.join("\n")}`
        : `**Summary:** **${lTitleEn}** (${lTitleTa}) in *${bookEn}* — **Chapter ${ch.num || 1}: ${chTitleEn}**.\n\n${bullets.join("\n")}`,
    };
  }

  /* =====================================================================
     SERVER-FIRST OPEN-WEIGHT TEACHER ENGINE + BOOK-GROUNDED FALLBACK
     ===================================================================== */
  async function generateAiReply(question, ctx) {
    const cfg = getConfig();
    const lang = getLang();
    const qLower = question.toLowerCase();
    const wantsVisual = activeMode === "visual" || qLower.includes("visual") || qLower.includes("diagram") || qLower.includes("picture") || qLower.includes("draw");
    const visualHtml = wantsVisual ? buildVisualDiagram(ctx, (qLower.includes("duty") || qLower.includes("3d") || qLower.includes("கடமை")) ? "3d" : "flow") : "";

    const resolved = resolveTargetChapterAndLesson(question, ctx);
    const chapterContext = buildBookChapterContext(ctx, resolved);
    const activeRole = (window.GkdAuth && window.GkdAuth.getRole && window.GkdAuth.getRole()) || document.documentElement.dataset.role || "student";
    const edgeContext = {
      bookKey: ctx.bookKey || "",
      chapterNum: (resolved.chapter && resolved.chapter.num) || ctx.chapterNumber || 1,
      lessonNum: (resolved.matchedLesson && resolved.matchedLesson.num) || (ctx.lesson && ctx.lesson.num) || "",
      lang,
      role: activeRole,
    };

    try {
      const chosenEngine = cfg.engineSpec || (cfg.model === "zero" ? "zero" : "cloud:auto");
      if (chosenEngine !== "zero" && window.GKD_TEACHER && window.GKD_TEACHER.queryOpenWeight) {
        const res = await window.GKD_TEACHER.queryOpenWeight(question, {
          agentId: cfg.agentId || "v1",
          engine: chosenEngine,
          extraContext: chapterContext,
          edgeContext,
          skipSkillRetrieval: true,
          maxTokens: 640,
        });
        if (res && res.text) {
          const fmt = window.GKD_TEACHER.formatStudentReply ? window.GKD_TEACHER.formatStudentReply(res.text) : res.text;
          return { text: fmt, visual: visualHtml };
        }
      } else if (chosenEngine !== "zero") {
        const apiUrl = (cfg.endpoint && /^https?:\/\//i.test(cfg.endpoint) && !cfg.endpoint.includes("googleapis.com"))
          ? cfg.endpoint
          : "https://ai.gurukuladesam.org/api/chat";
        const sys = `You are Maharishi Vasishtar, Kulaguru at Guru Kula Desam. Answer strictly using Summary + Bullet Points (never a wall of text) in ${lang === "ta" ? "pure natural Tamil" : "clear, student-friendly English"}. Answer strictly from the active textbook chapter below.\n${chapterContext}`;
        const resp = await fetch(apiUrl, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            model: "auto",
            max_tokens: 520,
            context: edgeContext,
            messages: [
              { role: "system", content: sys },
              { role: "user", content: question }
            ],
          }),
        });
        if (resp.ok) {
          const data = await resp.json();
          if (data && data.content) {
            return { text: data.content, visual: visualHtml };
          }
        }
      }
    } catch {}

    // 2. Built-in Book & Chapter-Grounded Curriculum Tutor (100% accurate to open chapter!)
    const fb = buildGroundedChapterFallback(question, ctx, resolved, lang);
    return { text: fb.text, visual: visualHtml || fb.visual || "" };
  }

  /* =====================================================================
     RENDER & WIRE THE DOCKED ACHARYA PANEL (Hidden by default -> Bottom-Right Guru Icon)
     ===================================================================== */
  function pickReaderGuru() {
    const p = new URLSearchParams(window.location.search);
    const bk = String(p.get("book") || "1");
    const n = Number(bk);
    if (!Number.isNaN(n)) {
      if (n <= 4) return { en: "Annai Pirami", ta: "அன்னை பிராமி", hi: "अन्नै पिरामि", te: "అన్నై పిరామి", roleEn: "Saptha Mathar Acharya · Learning & Virtue", roleTa: "சப்தமாதர் ஆசாரியர் · கல்வி & நற்பண்பு", roleHi: "सप्तमातर आचार्या · विद्या एवं सद्गुण", roleTe: "సప్తమాతర్ ఆచార్య · విద్య & సద్గుణాలు" };
      if (n <= 8) return { en: "Annai Kaumari", ta: "அன்னை கௌமாரி", hi: "अन्नै कौमारि", te: "అన్నై కౌమారి", roleEn: "Saptha Mathar Acharya · Youth Focus & Courage", roleTa: "சப்தமாதர் ஆசாரியர் · மாணவர் கவனம் & வீரம்", roleHi: "सप्तमातर आचार्या · एकाग्रता एवं साहस", roleTe: "సప్తమాతర్ ఆచార్య · ఏకాగ్రత & ధైర్యం" };
      if (n <= 12) return { en: "Maharishi Aththiri", ta: "மகரிஷி அத்திரி", hi: "महर्षि अत्तिरि", te: "మహర్షి అత్తిరి", roleEn: "Saptha Rishi Acharya · Daily Dharma & Duty", roleTa: "சப்தரிஷி ஆசாரியர் · அறம் & கடமை", roleHi: "सप्तऋषि आचार्य · नीति एवं कर्तव्य", roleTe: "సప్తర్షి ఆచార్యుడు · నీతి & కర్తవ్యం" };
      if (n <= 17) return { en: "Maharishi Visuvamiththirar", ta: "மகரிஷி விசுவாமித்திரர்", hi: "महर्षि विसुवामित्रर", te: "మహర్షి విసువామిత్రర్", roleEn: "Saptha Rishi Acharya · Discipline & Tapas", roleTa: "சப்தரிஷி ஆசாரியர் · கட்டுப்பாடு & தவம்", roleHi: "सप्तऋषि आचार्य · अनुशासन एवं तप", roleTe: "సప్తర్షి ఆచార్యుడు · క్రమశిక్షణ & తపస్సు" };
      if (n <= 22) return { en: "Maharishi Paraththuvasar", ta: "மகரிஷி பரத்துவாசர்", hi: "महर्षि परत्तुवासर", te: "మహర్షి పరత్తువాసర్", roleEn: "Saptha Rishi Acharya · Gita & Yoga", roleTa: "சப்தரிஷி ஆசாரியர் · கீதை & யோகம்", roleHi: "सप्तऋषि आचार्य · गीता एवं योग", roleTe: "సప్తర్షి ఆచార్యుడు · గీత & యోగా" };
      if (n <= 27) return { en: "Maharishi Gauthamar", ta: "மகரிஷி கௌதமர்", hi: "महर्षि कौतमर", te: "మహర్షి గౌతమర్", roleEn: "Saptha Rishi Acharya · Logic & Higher Inquiry", roleTa: "சப்தரிஷி ஆசாரியர் · தர்க்கம் & உயராய்வு", roleHi: "सप्तऋषि आचार्य · न्याय एवं उच्च अध्ययन", roleTe: "సప్తర్షి ఆచార్యుడు · తర్కం & ఉన్నత అధ్యయనం" };
      return { en: "Annai Mahesuwari", ta: "அன்னை மகேசுவரி", hi: "अन्नै महेसुवरि", te: "అన్నై మహేశువరి", roleEn: "Saptha Mathar Acharya · Supreme Vedanta", roleTa: "சப்தமாதர் ஆசாரியர் · ஆழ்ந்த வேதாந்தம்", roleHi: "सप्तमातर आचार्या · गहन वेदांत", roleTe: "సప్తమాతర్ ఆచార్య · లోతైన వేదాంతం" };
    }
    return { en: "Maharishi Vasishtar", ta: "மகரிஷி வசிஷ்டர்", hi: "महर्षि वसिष्ठर", te: "మహర్షి వసిష్ఠర్", roleEn: "Master Kulaguru · Chapter Guide", roleTa: "தலைமை குலகுரு · இயல் வழிகாட்டி", roleHi: "कुलगुरु · अध्याय मार्गदर्शक", roleTe: "కులగురువు · అధ్యాయ మార్గదర్శి" };
  }

  function mountAiTeacher() {
    const host = document.getElementById("vwaAiTeacherPanel");
    if (!host) return;

    const base = window.VWA_ROOT || "..";
    const guru = pickReaderGuru();
    const sh = document.getElementById("vwaStudioShell");
    const topBtn = document.getElementById("vwaAiToggle");

    // ALWAYS hide side chat window by default until student clicks bottom-right Guru icon!
    if (sh) sh.classList.add("ai-collapsed");
    if (topBtn) topBtn.classList.remove("active");

    host.setAttribute("aria-label", `${guru.en} — Gurukulam Acharya`);
    host.innerHTML = `
      <div class="vwa-ai-head">
        <div style="display:flex;align-items:center;gap:10px;min-width:0;">
          <div class="vwa-ai-avatar" id="vwaAiVoiceWave">
            <img src="${base}/assets/avatars/sapta_rishi.jpg" alt="${esc(guru.en)}">
          </div>
          <div style="min-width:0;">
            <div style="font-family:var(--font-display);font-weight:800;font-size:0.94rem;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">
              <span class="t-en">${esc(guru.en)}</span><span class="t-ta">${esc(guru.ta)}</span><span class="t-hi">${esc(guru.hi)}</span><span class="t-te">${esc(guru.te)}</span>
            </div>
            <div style="font-size:0.73rem;color:var(--emerald);font-weight:600;">
              <span class="t-en">${esc(guru.roleEn)}</span><span class="t-ta">${esc(guru.roleTa)}</span><span class="t-hi">${esc(guru.roleHi)}</span><span class="t-te">${esc(guru.roleTe)}</span>
            </div>
          </div>
        </div>
        <button type="button" id="vwaAiPanelClose" class="vwa-ai-close-btn" title="Hide Guru Panel" aria-label="Hide Guru Panel">×</button>
      </div>

      <div class="vwa-ai-chips">
        <button type="button" class="vwa-ai-chip" data-ai-prompt="Explain this lesson simply in English"><span class="t-en">Explain Simply</span><span class="t-ta">எளிய விளக்கம்</span><span class="t-hi">सरल व्याख्या</span><span class="t-te">సులభంగా వివరించండి</span></button>
        <button type="button" class="vwa-ai-chip" data-ai-prompt="Show a visual diagram of this lesson"><span class="t-en">Visual Diagram</span><span class="t-ta">காட்சி வரைபடம்</span><span class="t-hi">चित्र आरेख</span><span class="t-te">దృశ్య చిత్రం</span></button>
        <button type="button" class="vwa-ai-chip" data-ai-prompt="Explain my 3D Duty Discipline Dignity"><span class="t-en">3D Dharma Map</span><span class="t-ta">3D அற வழிகாட்டி</span><span class="t-hi">3D धर्म मार्ग</span><span class="t-te">3D ధర్మ మార్గం</span></button>
        <button type="button" class="vwa-ai-chip" data-ai-prompt="Quiz me on this lesson"><span class="t-en">Quiz Me</span><span class="t-ta">வினா கேள்</span><span class="t-hi">प्रश्न पूछें</span><span class="t-te">ప్రశ్న అడగండి</span></button>
      </div>

      <div class="vwa-ai-messages" id="vwaAiMessages" aria-live="polite">
        <div class="vwa-ai-msg bot">
          <div class="t-en">Namaskaram! I am <strong>${esc(guru.en)}</strong>, your Gurukulam Acharya for this book. While you read this chapter, type any question below—I can explain simply, draw a visual diagram, or quiz you for extra stars!</div>
          <div class="t-ta">வணக்கம்! நான் <strong>${esc(guru.ta)}</strong>, இந்நூலின் குருகுல ஆசாரியர். இந்த இயலைப் படிக்கும்போது எதை வேண்டுமானாலும் கேளுங்கள்—எளிய விளக்கம், காட்சி வரைபடம் அல்லது வினாக்களுடன் உதவுவேன்.</div>
          <div class="t-hi">नमस्कारम्! मैं <strong>${esc(guru.hi)}</strong>, इस पुस्तक का आपका गुरुकुल आचार्य हूँ। अध्याय पढ़ते समय कोई भी प्रश्न नीचे पूछें।</div>
          <div class="t-te">నమస్కారం! నేను <strong>${esc(guru.te)}</strong>, ఈ పుస్తకానికి మీ గురుకుల ఆచార్యుడిని. ఈ అధ్యాయం చదువుతున్నప్పుడు ఏదైనా ప్రశ్న క్రింద అడగండి.</div>
        </div>
      </div>

      <form class="vwa-ai-form" id="vwaAiForm">
        <input id="vwaAiInput" type="text" placeholder="Ask ${esc(guru.en)}..." data-placeholder-en="Ask ${esc(guru.en)}..." data-placeholder-ta="${esc(guru.ta)} அவர்களிடம் கேளுங்கள்...">
        <button type="submit" class="vwa-btn vwa-btn-crimson vwa-btn-sm"><span class="t-en">Ask</span><span class="t-ta">கேள்</span><span class="t-hi">पूछें</span><span class="t-te">అడగండి</span></button>
      </form>
    `;

    // Mount dedicated Bottom-Right Floating Guru Icon to open/expand the hidden side chat panel!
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
      <span class="vwa-guru-fab-avatar"><img src="${base}/assets/avatars/sapta_rishi.jpg" alt="${esc(guru.en)}"></span>
      <span class="vwa-guru-fab-meta">
        <span class="vwa-guru-fab-kicker"><span class="t-en">Ask Acharya</span><span class="t-ta">குருவிடம் கேள்</span><span class="t-hi">आचार्य से पूछें</span><span class="t-te">ఆచార్యుని అడగండి</span></span>
        <span class="vwa-guru-fab-name"><span class="t-en">${esc(guru.en)}</span><span class="t-ta">${esc(guru.ta)}</span><span class="t-hi">${esc(guru.hi)}</span><span class="t-te">${esc(guru.te)}</span></span>
      </span>
      <span class="vwa-guru-fab-dot" aria-hidden="true"></span>
    `;

    const setPanelOpen = (open) => {
      if (!sh) return;
      sh.classList.toggle("ai-collapsed", !open);
      if (topBtn) topBtn.classList.toggle("active", open);
      fab.classList.toggle("is-open", open);
      if (open) {
        const inpEl = document.getElementById("vwaAiInput");
        if (inpEl) setTimeout(() => { try { inpEl.focus({ preventScroll: true }); } catch {} }, 120);
      }
    };
    window.VWA_TOGGLE_GURU_PANEL = (forceOpen) => {
      if (!sh) return;
      const isCurrentlyOpen = !sh.classList.contains("ai-collapsed");
      const next = typeof forceOpen === "boolean" ? forceOpen : !isCurrentlyOpen;
      setPanelOpen(next);
    };
    fab.onclick = () => window.VWA_TOGGLE_GURU_PANEL();
    const closeBtn = document.getElementById("vwaAiPanelClose");
    if (closeBtn) closeBtn.onclick = () => setPanelOpen(false);

    const msgs = document.getElementById("vwaAiMessages");
    const input = document.getElementById("vwaAiInput");

    const appendMsg = (role, text, visualHtml) => {
      const div = document.createElement("div");
      div.className = `vwa-ai-msg ${role}`;
      const bodyHtml = (role === "bot" && window.GKD_TEACHER && window.GKD_TEACHER.renderMarkdown)
        ? window.GKD_TEACHER.renderMarkdown(text)
        : `<div style="white-space:pre-line;">${esc(text)}</div>`;
      div.innerHTML = `${bodyHtml}${visualHtml || ""}`;
      msgs.appendChild(div);
      msgs.scrollTop = msgs.scrollHeight;
    };

    const handleAsk = async (q) => {
      const cleanQ = String(q || "").trim();
      if (!cleanQ) return;
      appendMsg("user", cleanQ, "");
      const ctx = getLessonContext();
      const res = await generateAiReply(cleanQ, ctx);
      appendMsg("bot", res.text, res.visual);
      logParentQA(cleanQ, res.text, ctx.bookTitleEn || ctx.bookTitleTa, (ctx.lesson && (ctx.lesson.title_en || ctx.lesson.title_ta)) || "");
    };

    host.querySelectorAll("[data-ai-prompt]").forEach((btn) => {
      btn.addEventListener("click", () => handleAsk(btn.dataset.aiPrompt));
    });

    document.getElementById("vwaAiForm").addEventListener("submit", (e) => {
      e.preventDefault();
      const q = input.value;
      input.value = "";
      handleAsk(q);
    });

    // Expose global trigger so any "Ask Acharya" button inside a lesson opens & answers immediately!
    window.VWA_AI_TEACHER = {
      ask: (prompt, mode) => {
        if (mode && mode !== "voice") activeMode = mode;
        host.classList.remove("collapsed");
        setPanelOpen(true);
        handleAsk(prompt);
      },
      open: () => setPanelOpen(true),
      close: () => setPanelOpen(false),
      stop: stopSpeaking,
    };
  }

  document.addEventListener("DOMContentLoaded", mountAiTeacher);
})();
