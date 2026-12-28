/* ==========================================================================
   Vedic Wisdom Academy — 4-Role Online School OS (v6.0)
   Powers:
     - /courses/  : 20 Global Parent/Child Badge-Driven Character Courses
     - /student/  : Student-First Learning Hub (Streak, XP, Badges, Continue, Quests)
     - /parent/   : Parent Family Console (Multi-Child, AI Q&A Log, Reports)
     - /teacher/  : Teacher Cohort & Assignment Studio (Roster, Assign, Grade Reflections)
     - /admin/    : Admin Academy Console (AI Engine Config, PDF/Asset Health, LMS Backup)
   ========================================================================== */
(function () {
  "use strict";

  const LMS_KEY = "gkd_univ_lms_v2";
  const PLAN_KEY = "vwa_custom_plans_v4";
  const BADGE_KEY = "vwa_badges_v1";
  const COUNSEL_KEY = "vwa_counseling_v1";
  const ASSIGN_KEY = "vwa_assignments_v1";
  const AI_CFG_KEY = "vwa_ai_config_v1";
  const AI_LOG_KEY = "vwa_ai_history_v1";
  const ROLE_KEY = "vwa_role_v6";

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function bi(en, ta, hi, te) {
    if (window.VWA_BI) return window.VWA_BI(en, ta, hi, te);
    const rt = window.__GKD_I18N__ && window.__GKD_I18N__[en];
    return `<span class="t-en">${en}</span><span class="t-ta">${ta}</span><span class="t-hi">${hi || (rt && rt.hi) || en}</span><span class="t-te">${te || (rt && rt.te) || en}</span>`;
  }

  function loadJson(key, fallback) {
    try { return JSON.parse(localStorage.getItem(key) || "null") || fallback; } catch { return fallback; }
  }
  function saveJson(key, val) {
    try { localStorage.setItem(key, JSON.stringify(val)); } catch {}
  }

  function getLms() {
    const lms = loadJson(LMS_KEY, null);
    if (lms && Array.isArray(lms.students) && lms.students.length) return lms;
    const def = {
      activeStudentId: "VWA-2026-1001",
      students: [{
        id: "VWA-2026-1001",
        name: "Ananya (Sample Learner)",
        grade: "Level 1 — Vedic Wisdom Seeker (Brown · 6 Months)",
        completed: {},
        assessments: [],
        notes: {},
        createdAt: new Date().toISOString().slice(0, 10),
      }],
    };
    saveJson(LMS_KEY, def);
    return def;
  }

  function getActiveStudent(lms) {
    const s = lms || getLms();
    return s.students.find((x) => x.id === s.activeStudentId) || s.students[0];
  }

  function getBadgeState() {
    return loadJson(BADGE_KEY, {});
  }

  /* 0. Role Switcher Highlight */
  function initRoleSwitcher() {
    const path = window.location.pathname;
    let role = "student";
    if (path.includes("/parent/")) role = "parent";
    else if (path.includes("/teacher/")) role = "teacher";
    else if (path.includes("/admin/")) role = "admin";
    try { localStorage.setItem(ROLE_KEY, role); } catch {}
    document.querySelectorAll("[data-role-nav]").forEach((el) => {
      el.classList.toggle("active", el.dataset.roleNav === role);
    });
  }

  /* =====================================================================
     1. 40 EMOTIONAL RECOVERY & LIFE COUNSELING SANCTUARIES (/courses/)
     ===================================================================== */
  async function initCharacterCourses() {
    const root = document.getElementById("vwaCoursesApp");
    if (!root) return;
    const base = window.VWA_ROOT || "..";
    let data = null;
    try {
      const cRes = await fetch(`${base}/data/character_courses.json?v=24.0`);
      data = await cRes.json();
    } catch {
      root.innerHTML = `<div class="vwa-card">Unable to load counseling programs.</div>`;
      return;
    }

    if (!document.getElementById("vwa-recovery-gallery-css")) {
      const st = document.createElement("style");
      st.id = "vwa-recovery-gallery-css";
      st.textContent = `
        .vwa-rg-banner{
          position:relative;border-radius:18px;overflow:hidden;border:1px solid var(--border);
          background:#0B0D14;color:#FFFFFF;margin-bottom:26px;min-height:190px;display:flex;align-items:flex-end;
        }
        .vwa-rg-banner img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:brightness(.55);}
        .vwa-rg-banner-body{position:relative;z-index:2;padding:26px 28px;max-width:860px;}
        .vwa-rg-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px;}
        @media(max-width:1120px){.vwa-rg-grid{grid-template-columns:repeat(2,minmax(0,1fr));}}
        @media(max-width:680px){.vwa-rg-grid{grid-template-columns:1fr;}}
        .vwa-rg-card{
          display:flex;flex-direction:column;background:#FFFFFF;border:1px solid var(--border);
          border-radius:16px;overflow:hidden;text-decoration:none;color:var(--ink);
          box-shadow:0 4px 18px rgba(11,13,18,.04);transition:transform .18s ease,box-shadow .18s ease,border-color .18s ease;
        }
        .vwa-rg-card:hover{transform:translateY(-4px);box-shadow:0 16px 38px rgba(11,13,18,.11);border-color:#CBD5E1;}
        .vwa-rg-media{position:relative;height:186px;background:#0F172A;overflow:hidden;}
        .vwa-rg-media img.vwa-rg-photo{width:100%;height:100%;object-fit:cover;transition:transform .35s ease;}
        .vwa-rg-card:hover .vwa-rg-photo{transform:scale(1.04);}
        .vwa-rg-scrim{position:absolute;inset:0;background:linear-gradient(180deg,rgba(11,13,20,.1) 0%,rgba(11,13,20,.72) 100%);}
        .vwa-rg-dur{
          position:absolute;top:12px;right:12px;padding:5px 10px;border-radius:999px;
          background:rgba(15,23,42,.68);backdrop-filter:blur(8px);color:#F8FAFC;
          border:1px solid rgba(255,255,255,.2);font:600 11px/1 var(--font-sans);
        }
        .vwa-rg-medallion-badge{
          position:absolute;left:14px;bottom:12px;display:flex;align-items:center;gap:10px;z-index:2;
        }
        .vwa-rg-medallion-badge img{
          width:58px;height:58px;object-fit:contain;border-radius:50%;
          background:rgba(15,23,42,.55);padding:3px;border:1.5px solid rgba(253,230,138,.65);
          filter:drop-shadow(0 6px 14px rgba(0,0,0,.45));
        }
        .vwa-rg-crest-lbl{
          font:700 11.5px/1.2 var(--font-display);color:#FEF3C7;text-shadow:0 2px 6px rgba(0,0,0,.6);
        }
        .vwa-rg-body{padding:18px 18px 20px;display:flex;flex-direction:column;flex:1;}
        .vwa-rg-cat{font:700 11px/1 var(--font-sans);text-transform:uppercase;letter-spacing:.07em;margin-bottom:6px;}
        .vwa-rg-title{margin:0 0 8px;font:700 1.06rem/1.3 var(--font-display);color:var(--ink);letter-spacing:-.015em;}
        .vwa-rg-feel{margin:0 0 14px;font-size:.86rem;line-height:1.55;color:var(--ink-2);}
        .vwa-rg-foot{margin-top:auto;padding-top:12px;border-top:1px solid var(--border);display:flex;align-items:center;justify-content:space-between;gap:10px;}
        .vwa-rg-cta{font:700 .84rem/1 var(--font-display);display:inline-flex;align-items:center;gap:5px;}
      `;
      document.head.appendChild(st);
    }

    const lms = getLms();
    const stu = getActiveStudent(lms);
    const COUNSEL_KEY = "vwa_counseling_v1";

    const GROUP_DEFS = [
      { id: "all", en: `All ${data.courses.length} Counseling`, ta: `அனைத்து ${data.courses.length} ஆலோசனைகள்` },
      { id: "addiction", en: "Addictions & Habits", ta: "அடிமைத்தன மீட்பு", match: (c) => /addiction|digital|focus|substance|alcohol|vaping|gambling|pornography|junk-food|fomo|lying|binge|caffeine|cannabis|shopping|crypto|news|eating|bedtime/i.test(`${c.id} ${c.category}`) },
      { id: "emotional", en: "Emotional Healing", ta: "மனநல & உணர்வு மீட்பு", match: (c) => /emotional|anger|loneliness|overthinking|imposter|people-pleasing|grudge|jealous|guilt|panic|numb|trauma|abandon|indecision|betrayal|heartbreak|anxiety|body-image|criticism|complaining|physique|friendships/i.test(`${c.id} ${c.category}`) },
      { id: "family", en: "Marriage & Family", ta: "குடும்ப & இல்லறம்", match: (c) => /family|marital|inlaws|parent|sibling|elderly|respect|grief|bridge|premarital|infidelity|divorce|blended|empty-nest|estrangement|spouse|caregiver|immigrant|intercultural|rituals/i.test(`${c.id} ${c.category}`) },
      { id: "youth", en: "Students & Focus", ta: "மாணவர் & கவனம்", match: (c) => /student|exam|study|peer|teen|physical|sleep|character|gratitude|guru|karma|virtue|cosmos|diaspora|procrastination|perfectionism|bullying|scattered|ai-dependency|homesick|career-confusion|competition|daydream/i.test(`${c.id} ${c.category}`) },
      { id: "founders", en: "Founders & Career", ta: "தொழில் & தலைமை", match: (c) => /entrepreneur|workaholism|debt|leadership|money|midlife|workplace|layoff|career-boredom|micromanage|hustle|business-partner|retirement|wealth-guilt|remote-work|ethical-ai|sudden-success|starting-over/i.test(`${c.id} ${c.category}`) },
      { id: "peace", en: "Inner Peace & Dharma", ta: "உள்ளமைதி & தர்மம்", match: (c) => /mantra|cosmos|midlife|aging|clutter|lateness|gossip|swadharma|compassionate|inner peace/i.test(`${c.id} ${c.category}`) },
    ];

    let activeGroup = "all";
    let searchQ = "";

    function render() {
      const cState = (loadJson(COUNSEL_KEY, {})[stu.id]) || {};
      const badges = getBadgeState();
      const stuBadges = badges[stu.id] || {};

      const getDoneSessions = (c) => {
        const rec = cState[c.id];
        if (rec && Array.isArray(rec.completedSessions) && rec.completedSessions.length) return rec.completedSessions.length;
        const legacy = stuBadges[c.id] || [];
        return Math.min(6, legacy.length);
      };

      const earnedCount = data.courses.filter((c) => getDoneSessions(c) >= 6).length;
      const gDef = GROUP_DEFS.find((g) => g.id === activeGroup) || GROUP_DEFS[0];

      const filtered = data.courses.filter((c) => {
        const okGrp = activeGroup === "all" || (gDef.match && gDef.match(c));
        const blob = `${c.title_en} ${c.title_ta} ${c.title_hi || ""} ${c.title_te || ""} ${c.pain_en} ${c.wish_en} ${c.wish_hi || ""} ${c.wish_te || ""} ${c.badge_en} ${c.category}`.toLowerCase();
        return okGrp && (!searchQ || blob.includes(searchQ));
      });

      root.innerHTML = `
        <div class="vwa-rg-banner">
          <img src="${base}/assets/recovery/recovery_calm_waters.jpg" alt="Calm sunrise recovery sanctuary">
          <div class="vwa-rg-banner-body">
            <div style="font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.1em;color:#FDE68A;margin-bottom:6px;">
              ${bi("Private · Zero Judgment · Studio Audio + Annai Vaishnavi & Annai Varahi", "தனிப்பட்டது · தீர்ப்பற்ற அன்பு · ஒலிப் பாடம் + அன்னை வைஷ்ணவி & அன்னை வாராகி வழிகாட்டல்")}
            </div>
            <h2 style="margin:0 0 8px;font-family:var(--font-display);font-size:clamp(1.35rem,2.4vw,1.9rem);font-weight:800;color:#FFFFFF;letter-spacing:-.02em;">
              ${bi("You are not broken — you are finding your way home.", "நீங்கள் தோற்றுப்போகவில்லை — அமைதியான பாதைக்குத் திரும்புகிறீர்கள்.")}
            </h2>
            <p style="margin:0;color:rgba(241,245,249,.9);font-size:.94rem;line-height:1.6;">
              ${bi(
                "Choose the exact struggle weighing on your heart today. Each 6-session sanctuary pairs calm neural audio narration, timeless Vedic wisdom, honest daily steps, and private 24/7 guidance from Annai Vaishnavi, Annai Kaumari, Annai Varahi, Annai Indhirani & Annai Samundi.",
                "இன்று உங்கள் மனதை அழுத்தும் சவாலைத் தேர்ந்தெடுங்கள். ஒவ்வொரு 6-அமர்வு பயணத்திலும் தெளிவான ஒலிப் பாடம், வேத ஞானம், எளிய அன்றாடப் பயிற்சிகள் மற்றும் 24/7 AI குரு ஆலோசகர் உள்ளனர்."
              )}
            </p>
          </div>
        </div>

        <div class="vwa-filter-bar" style="margin-bottom:26px;">
          <div class="vwa-pills">
            ${GROUP_DEFS.map((g) => `<button type="button" class="vwa-pill ${g.id === activeGroup ? "active" : ""}" data-cgroup="${esc(g.id)}">${bi(esc(g.en), esc(g.ta))}</button>`).join("")}
          </div>
          <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">
            <span style="font-size:.8rem;font-weight:700;color:var(--emerald);">${earnedCount}/${data.courses.length} ${bi("Completed", "நிறைவு")}</span>
            <input id="vwaCourseSearch" class="vwa-search" type="search" value="${esc(searchQ)}" placeholder="${document.documentElement.dataset.lang === "ta" ? "108 தலைப்புகளைத் தேடுங்கள்: கவனம், கோபம், குடும்பம், பணி..." : document.documentElement.dataset.lang === "hi" ? "108 विषय खोजें: एकाग्रता, क्रोध, परिवार, करियर..." : document.documentElement.dataset.lang === "te" ? "108 అంశాలను వెతకండి: ఏకాగ్రత, కోపం, కుటుంబం, వృత్తి..." : "Search 108 topics: gaming, overthinking, burnout, marriage, layoff..."}">
          </div>
        </div>

        <div class="vwa-rg-grid">
          ${filtered.map((c) => {
            const doneSess = getDoneSessions(c);
            const pct = Math.round((doneSess / 6) * 100);
            const earned = doneSess >= 6;
            const photo = `${base}/assets/recovery/${esc(c.recovery_image || "recovery_calm_waters.jpg")}`;
            return `
              <a class="vwa-rg-card" href="${base}/courses/${esc(c.id)}/">
                <div class="vwa-rg-media">
                  <img class="vwa-rg-photo" src="${photo}" alt="${esc(c.title_en)}" loading="lazy">
                  <div class="vwa-rg-scrim"></div>
                  <span class="vwa-rg-dur">▶ ${bi("Narrated Film", "ஒலி-காட்சி")} · ${esc(c.duration)}</span>
                  <div class="vwa-rg-medallion-badge">
                    <img src="${base}/assets/badges/${esc(c.id)}.png?v=10.0" alt="${esc(c.badge_en)}" loading="lazy">
                    <div class="vwa-rg-crest-lbl">${earned ? "★ " : ""}${bi(esc(c.badge_en), esc(c.badge_ta), c.badge_hi ? esc(c.badge_hi) : undefined, c.badge_te ? esc(c.badge_te) : undefined)}</div>
                  </div>
                </div>
                <div class="vwa-rg-body">
                  <div class="vwa-rg-cat" style="color:${c.color};">${bi(esc(c.category), esc(c.category_ta), c.category_hi ? esc(c.category_hi) : undefined, c.category_te ? esc(c.category_te) : undefined)} · ${esc(c.ages)}</div>
                  <h3 class="vwa-rg-title">${bi(esc(c.title_en), esc(c.title_ta), c.title_hi ? esc(c.title_hi) : undefined, c.title_te ? esc(c.title_te) : undefined)}</h3>
                  <p class="vwa-rg-feel">${bi(esc(c.wish_en || c.pain_en), esc(c.wish_ta || c.wish_en || c.pain_en), c.wish_hi ? esc(c.wish_hi) : undefined, c.wish_te ? esc(c.wish_te) : undefined)}</p>
                  <div style="margin-bottom:12px;">
                    <div class="vwa-prog-track"><div class="vwa-prog-fill" style="width:${pct}%;background:${c.color};"></div></div>
                  </div>
                  <div class="vwa-rg-foot">
                    <span style="font-size:.74rem;font-weight:600;color:var(--ink-muted);">${bi(esc(c.voice_label_en || "Deep Narrative Voice"), esc(c.voice_label_ta || "தமிழ் குரல்"), c.voice_label_hi ? esc(c.voice_label_hi) : undefined, c.voice_label_te ? esc(c.voice_label_te) : undefined)} · ${doneSess}/6</span>
                    <span class="vwa-rg-cta" style="color:${c.color};">${doneSess > 0 ? bi("Continue Film →", "தொடர்ந்து காண்க →") : bi("Watch & Begin →", "காண்க & தொடங்கு →")}</span>
                  </div>
                </div>
              </a>`;
          }).join("")}
        </div>
      `;

      root.querySelectorAll("[data-cgroup]").forEach((b) => b.addEventListener("click", () => { activeGroup = b.dataset.cgroup; render(); }));
      const sInp = document.getElementById("vwaCourseSearch");
      if (sInp) {
        sInp.addEventListener("input", () => { searchQ = sInp.value.trim().toLowerCase(); render(); });
      }
    }
    render();
    window.addEventListener("vwa:lang-changed", render);
    window.addEventListener("vwa:i18n-ready", render);
  }

  /* =====================================================================
     2. STUDENT MODE DASHBOARD (/student/) — Student-First Online School Hub
     ===================================================================== */
  async function initStudentMode() {
    const root = document.getElementById("vwaStudentDashboard");
    if (!root) return;
    const base = window.VWA_ROOT || "..";
    const [catRes, cRes] = await Promise.all([
      fetch(`${base}/data/catalog.json?v=6.0`),
      fetch(`${base}/data/character_courses.json?v=6.0`),
    ]);
    const catalog = await catRes.json();
    const coursesData = await cRes.json();
    const bookMap = {};
    catalog.books.forEach((b) => { bookMap[String(b.key)] = b; });

    const lms = getLms();
    const stu = getActiveStudent(lms);
    const completedCount = Object.keys(stu.completed || {}).length;
    const quizzesCount = Array.isArray(stu.assessments) ? stu.assessments.length : 0;
    const badges = (getBadgeState()[stu.id]) || {};
    const earnedBadges = coursesData.courses.filter((c) => (badges[c.id] || []).length >= c.missions_en.length);
    const missionsDone = Object.values(badges).reduce((acc, a) => acc + (Array.isArray(a) ? a.length : 0), 0);
    const xp = completedCount * 25 + quizzesCount * 40 + missionsDone * 30;
    const streak = Math.max(1, Math.min(30, completedCount + missionsDone + 1));

    // Active saved study plan books (fallback to Level 1 Core)
    const plansRaw = loadJson(PLAN_KEY, { byStudent: {} });
    const byStu = plansRaw.byStudent || {};
    const stuPlans = byStu[stu.id] || byStu["default"] || {};
    const latestPlan = Object.values(stuPlans)[0] || { level: 1, rank: "Vedic Wisdom Seeker", color: "Brown", mandatory: ["1", "A", "B", "C"], electives: ["2", "6"] };
    const planBookKeys = [...new Set([...(latestPlan.mandatory || ["1"]), ...(latestPlan.electives || [])].map(String))];
    const heroBook = bookMap[planBookKeys[0]] || catalog.books[3];
    const assignments = loadJson(ASSIGN_KEY, []).filter((a) => !a.studentId || a.studentId === stu.id);

    root.innerHTML = `
      <!-- Mildly Colorful Student Hero Banner -->
      <div class="vwa-student-hero">
        <div>
          <div style="font-size:0.78rem;font-weight:700;letter-spacing:0.08em;text-transform:uppercase;color:#4338CA;margin-bottom:6px;">
            ${bi("Student Learning Workspace · 100% Self-Study with Saptha Rishi & Annai Saptha Mathar Acharyas", "மாணவர் கற்றல் மையம் · சப்தரிஷி & அன்னை சப்தமாதர் ஆசாரியர்களுடன் சுய கற்றல்")}
          </div>
          <h1 class="vwa-h2" style="margin:0 0 6px;">${bi(`Welcome back, ${esc(stu.name)}`, `வருக, ${esc(stu.name)}`)}</h1>
          <p style="margin:0;color:var(--ink-2);font-size:0.95rem;">${esc(stu.grade || "Level 1 — Vedic Wisdom Seeker")}</p>
          <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:18px;">
            <a class="vwa-btn vwa-btn-crimson" href="${base}/reader/?book=${esc(heroBook.key)}&ch=1">${bi("Continue Reading + Acharya Guide →", "பாடத்தைப் படி + குரு வழிகாட்டல் →")}</a>
            <a class="vwa-btn vwa-btn-primary" href="${base}/courses/">${bi(`Life & Healing Courses`, `வாழ்வியல் & அக நலப் பாடங்கள்`)}</a>
            <a class="vwa-btn vwa-btn-outline" href="${base}/reader/?book=${esc(heroBook.key)}&ch=1&view=book">${bi("Book Reader", "புத்தக வாசிப்பு")}</a>
          </div>
        </div>
        <div class="vwa-student-stats">
          <div class="vwa-stat-tile" style="background:#FFFBEB;border-color:#FDE68A;">
            <strong style="color:#B45309;">${xp} XP</strong>
            <span>${bi("Wisdom Points", "ஞானப் புள்ளிகள்")}</span>
          </div>
          <div class="vwa-stat-tile" style="background:#ECFDF5;border-color:#A7F3D0;">
            <strong style="color:#047857;">${streak} ${bi("Days", "நாட்கள்")}</strong>
            <span>${bi("Focus Streak", "தொடர் பழக்கம்")}</span>
          </div>
          <div class="vwa-stat-tile" style="background:#EEF2FF;border-color:#C7D2FE;">
            <strong style="color:#4338CA;">${completedCount}</strong>
            <span>${bi("Lessons Done", "முடித்த பாடங்கள்")}</span>
          </div>
          <div class="vwa-stat-tile" style="background:#FFF1F2;border-color:#FECDD3;">
            <strong style="color:#BE123C;">${earnedBadges.length} / ${coursesData.courses.length}</strong>
            <span>${bi("Healing Badges", "அக நலப் பதக்கங்கள்")}</span>
          </div>
        </div>
      </div>

      <!-- Today's 3-Step Self-Study Quest + Teacher Assignments -->
      <div class="vwa-two-col-wide" style="margin-top:28px;">
        <div class="vwa-card" style="background:#F8FAFC;">
          <div class="vwa-eyebrow" style="margin-bottom:6px;">${bi("Your Active Books & Progress", "உங்கள் பாடநூல்கள் & முன்னேற்றம்")}</div>
          <h2 class="vwa-h3" style="margin-bottom:14px;">${bi(`Level ${latestPlan.level} Study Shelf (${planBookKeys.length} Books)`, `நிலை ${latestPlan.level} பாடநூல்கள் (${planBookKeys.length})`)}</h2>
          <div style="display:grid;gap:10px;">
            ${planBookKeys.map((k) => {
              const b = bookMap[k];
              if (!b) return "";
              const done = Object.keys(stu.completed || {}).filter((ck) => ck.startsWith(`b${k}:`)).length;
              const tot = b.lessons || 49;
              const pct = Math.round((done / tot) * 100);
              const shortEn = (b.title_en || "").split("—")[0].trim();
              return `
                <div style="background:#FFFFFF;border:1px solid var(--border);border-radius:10px;padding:14px 16px;display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;">
                  <div style="flex:1;min-width:200px;">
                    <div style="font-weight:700;font-size:0.95rem;">${bi(esc(shortEn), esc(b.title_ta))} <span style="font-weight:500;color:var(--ink-muted);font-size:0.8rem;">(${done}/${tot})</span></div>
                    <div class="vwa-prog-track" style="margin-top:6px;"><div class="vwa-prog-fill" style="width:${pct}%;background:#4F46E5;"></div></div>
                  </div>
                  <div style="display:flex;gap:8px;">
                    <a class="vwa-btn vwa-btn-primary vwa-btn-sm" href="${base}/reader/?book=${esc(k)}&ch=1">${bi("Study", "படி")}</a>
                    <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="${base}/my-learning/?quiz=${esc(k)}&ch=1">${bi("Quiz", "தேர்வு")}</a>
                  </div>
                </div>`;
            }).join("")}
          </div>
        </div>

        <div style="display:flex;flex-direction:column;gap:20px;">
          <div class="vwa-card" style="background:#FFFBEB;border-color:#FDE68A;">
            <div class="vwa-eyebrow" style="color:#B45309;margin-bottom:6px;">${bi("Today's Self-Study Quest", "இன்றைய சுய கற்றல் இலக்கு")}</div>
            <h3 class="vwa-h3">${bi("3 Simple Steps (20 Mins)", "3 எளிய படிகள் (20 நிமிடங்கள்)")}</h3>
            <ol style="margin:10px 0 0;padding-left:18px;color:var(--ink-2);font-size:0.9rem;line-height:1.8;">
              <li>${bi("Read 1 illustrated lesson & listen with Voice Mode.", "1 படக்கதைப் பாடத்தைப் படித்துக் குரல் முறையில் கேளுங்கள்.")}</li>
              <li>${bi("Ask Annai Kaumari or Maharishi Vasishtar 1 'Why?' question or view a Visual Diagram.", "அன்னை கௌமாரி அல்லது மகரிஷி வசிஷ்டரிடம் 1 கேள்வி கேட்டு வரைபடம் பாருங்கள்.")}</li>
              <li>${bi("Complete one sincere reflection step in your Counseling Courses.", "ஆலோசனைப் பாடங்களில் ஒரு நேர்மையான பயிற்சியை நிறைவு செய்யுங்கள்.")}</li>
            </ol>
            ${assignments.length ? `<div style="margin-top:14px;padding-top:12px;border-top:1px solid #FDE68A;"><strong>${bi("Assigned by Teacher:", "ஆசிரியர் வழங்கிய பணி:")}</strong><ul style="margin:6px 0 0;padding-left:18px;font-size:0.86rem;">${assignments.map((a) => `<li>${esc(a.title)} (${esc(a.due || "This week")})</li>`).join("")}</ul></div>` : ""}
          </div>

          <div class="vwa-card" style="background:#ECFDF5;border-color:#A7F3D0;">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
              <div>
                <div class="vwa-eyebrow" style="color:#047857;margin-bottom:4px;">${bi("Collectible Healing Crests", "வண்ண அக நலப் பதக்கப் பேழை")}</div>
                <h3 class="vwa-h3" style="margin:0;">${bi("Your Healing Badge Gallery", "உங்கள் அக நலப் பதக்கங்கள்")}</h3>
              </div>
              <a class="vwa-slim-btn" href="${base}/courses/">${bi("All Courses →", "அனைத்துப் பாடங்களும் →")}</a>
            </div>
            <div class="vwa-badge-trophy-grid">
              ${coursesData.courses.slice(0, 6).map((c) => {
                const isDone = (badges[c.id] || []).length >= c.missions_en.length;
                return `<a href="${base}/courses/${esc(c.id)}/" class="vwa-badge-trophy-item" title="${esc(c.badge_en)}">
                  <img class="vwa-badge-medallion ${isDone ? "earned" : ""}" style="width:78px;height:78px;" src="${base}/assets/badges/${esc(c.id)}.png?v=7.0" alt="${esc(c.badge_en)}">
                </a>`;
              }).join("")}
            </div>
          </div>
        </div>
      </div>
    `;
  }

  /* =====================================================================
     3. PARENT MODE CONSOLE (/parent/)
     ===================================================================== */
  async function initParentMode() {
    const root = document.getElementById("vwaParentDashboard");
    if (!root) return;
    const base = window.VWA_ROOT || "..";
    const cRes = await fetch(`${base}/data/character_courses.json?v=6.0`);
    const coursesData = await cRes.json();

    function render() {
      const lms = getLms();
      const stu = getActiveStudent(lms);
      const aiLogs = loadJson(AI_LOG_KEY, []);
      const badges = (getBadgeState()[stu.id]) || {};
      const doneLessons = Object.keys(stu.completed || {}).length;
      const quizzes = Array.isArray(stu.assessments) ? stu.assessments : [];
      const avgScore = quizzes.length ? Math.round(quizzes.reduce((a, q) => a + (q.percentage || 0), 0) / quizzes.length) : null;
      const earned = coursesData.courses.filter((c) => (badges[c.id] || []).length >= c.missions_en.length);

      root.innerHTML = `
        <div class="vwa-card" style="background:#FFF1F2;border-color:#FECDD3;margin-bottom:24px;display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;">
          <div>
            <div class="vwa-eyebrow" style="margin-bottom:4px;">${bi("Parent Mode · Family Control Center", "பெற்றோர் பிரிவு · குடும்பக் கண்காணிப்பு")}</div>
            <h1 class="vwa-h2" style="margin:0;">${bi("Monitor, Guide & Customize Your Children's Growth", "குழந்தைகளின் கற்றல், நற்பண்பு & முன்னேற்றம்")}</h1>
          </div>
          <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;">
            <select id="vwaParentChildSel" class="vwa-filter-select">
              ${lms.students.map((s) => `<option value="${esc(s.id)}" ${s.id === stu.id ? "selected" : ""}>${esc(s.name)}</option>`).join("")}
            </select>
            <a class="vwa-btn vwa-btn-crimson vwa-btn-sm" href="${base}/assessment/">${bi("New Child Assessment", "புதிய மாணவர் மதிப்பீடு")}</a>
            <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="${base}/enroll/">${bi("+ Add Sibling", "+ குழந்தை சேர்")}</a>
            <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" onclick="window.print()">${bi("Print Report", "அச்சிடு")}</button>
          </div>
        </div>

        <div class="vwa-school-kpi-row" style="margin-bottom:24px;">
          <div class="vwa-kpi-pill" style="background:#EEF2FF;border-color:#C7D2FE;"><span class="vwa-kpi-lbl">${bi("Current Track", "தற்போதைய நிலை")}</span><strong>${esc(stu.grade)}</strong></div>
          <div class="vwa-kpi-pill" style="background:#ECFDF5;border-color:#A7F3D0;"><span class="vwa-kpi-lbl">${bi("Lessons Completed", "முடித்த பாடங்கள்")}</span><strong>${doneLessons}</strong></div>
          <div class="vwa-kpi-pill" style="background:#FFFBEB;border-color:#FDE68A;"><span class="vwa-kpi-lbl">${bi("Quiz Average", "தேர்வு சராசரி")}</span><strong>${avgScore != null ? avgScore + "%" : "—"}</strong></div>
          <div class="vwa-kpi-pill" style="background:#F5F3FF;border-color:#DDD6FE;"><span class="vwa-kpi-lbl">${bi("Healing Badges", "அக நலப் பதக்கங்கள்")}</span><strong>${earned.length} / ${coursesData.courses.length}</strong></div>
        </div>

        <div class="vwa-two-col">
          <div class="vwa-card">
            <div class="vwa-eyebrow" style="margin-bottom:6px;">${bi("Child Curiosity Transparency", "குழந்தையின் கேள்விகள்")}</div>
            <h2 class="vwa-h3" style="margin-bottom:12px;">${bi("Recent Acharya Q&A Activity Log", "குருவிடம் குழந்தை கேட்ட கேள்விகள்")}</h2>
            ${aiLogs.length ? `<div style="display:grid;gap:10px;">${aiLogs.slice(0, 8).map((l) => `
              <div style="padding:12px;border:1px solid var(--border);border-radius:8px;background:var(--bg-soft);font-size:0.86rem;">
                <div style="font-size:0.74rem;color:var(--ink-muted);margin-bottom:4px;"><strong>${esc(l.student)}</strong> · ${esc(l.book)} · ${esc(l.mode.toUpperCase())}</div>
                <div style="font-weight:700;color:var(--ink);">Q: ${esc(l.question)}</div>
                <div style="color:var(--ink-2);margin-top:4px;">Acharya: ${esc(l.answer)}</div>
              </div>`).join("")}</div>` : `<p style="color:var(--ink-muted);font-size:0.9rem;">${bi("No Acharya questions logged yet. When your child asks Maharishi Vasishtar or Annai Kaumari inside the Web Reader, they appear here so you can spark dinner-table conversations.", "இன்னும் கேள்விகள் பதிவாகவில்லை. வாசிப்பகத்தில் குருவிடம் கேட்கும் கேள்விகள் இங்கே தோன்றும்.")}</p>`}
          </div>

          <div style="display:flex;flex-direction:column;gap:20px;">
            <div class="vwa-card">
              <div class="vwa-eyebrow" style="margin-bottom:6px;">${bi("Quick Family Actions", "பெற்றோர் விரைவுச் செயல்கள்")}</div>
              <h3 class="vwa-h3" style="margin-bottom:12px;">${bi("Shape Your Child's Habit Roadmap", "பழக்கவழக்கப் பாதையை வடிவமைக்க")}</h3>
              <div style="display:grid;gap:10px;">
                <a class="vwa-btn vwa-btn-primary" href="${base}/study-plan/">${bi("Customize Mandatory Core + Electives", "கட்டாய & விருப்ப நூல்கள் தேர்வு")}</a>
                <a class="vwa-btn vwa-btn-outline" href="${base}/courses/">${bi("Assign Character Improvement Badges (20)", "நற்பண்புப் பதக்கப் பாடங்கள் (20)")}</a>
                <a class="vwa-btn vwa-btn-outline" href="${base}/classroom/">${bi("Book Weekly Live Q&A / 1-on-1 Mentor", "நேரலை Q&A / 1-க்கு-1 வழிகாட்டல்")}</a>
                <a class="vwa-btn vwa-btn-outline" href="${base}/my-learning/">${bi("View Full Academic Report Card", "முழு மதிப்பெண் அறிக்கை")}</a>
              </div>
            </div>
          </div>
        </div>
      `;

      const sel = document.getElementById("vwaParentChildSel");
      if (sel) {
        sel.addEventListener("change", () => {
          lms.activeStudentId = sel.value;
          saveJson(LMS_KEY, lms);
          render();
        });
      }
    }
    render();
  }

  /* =====================================================================
     4. TEACHER MODE STUDIO (/teacher/)
     ===================================================================== */
  async function initTeacherMode() {
    const root = document.getElementById("vwaTeacherDashboard");
    if (!root) return;
    const base = window.VWA_ROOT || "..";

    function render() {
      const lms = getLms();
      const assignments = loadJson(ASSIGN_KEY, []);

      root.innerHTML = `
        <div class="vwa-card" style="background:#ECFDF5;border-color:#A7F3D0;margin-bottom:24px;">
          <div class="vwa-eyebrow" style="color:#047857;margin-bottom:4px;">${bi("Teacher Mode · Acharya & Educator Studio", "ஆசிரியர் பிரிவு · வகுப்பு & மாணவர் மேலாண்மை")}</div>
          <h1 class="vwa-h2" style="margin:0 0 6px;">${bi("Cohort Roster, Weekly Assignments & Reflection Review", "வகுப்புப் பட்டியல், வாராந்திரப் பணிகள் & மதிப்பாய்வு")}</h1>
          <p style="margin:0;color:var(--ink-2);">${bi("Assign chapters or Character Badges directly into students' Today Quest and monitor mastery across your class.", "மாணவர்களுக்கான இயல்கள் மற்றும் நற்பண்புப் பதக்கப் பணிகளை நேரடியாக வழங்கி முன்னேற்றத்தைக் கண்காணிக்கலாம்.")}</p>
        </div>

        <div class="vwa-two-col">
          <div class="vwa-card">
            <div class="vwa-eyebrow" style="margin-bottom:6px;">${bi("Assign Homework / Habit Quest", "வாராந்திரப் பணி வழங்குக")}</div>
            <h2 class="vwa-h3" style="margin-bottom:14px;">${bi("Send Assignment to Student Dashboard", "மாணவர் பகுதிக்குப் பணி அனுப்புக")}</h2>
            <form id="vwaTeacherAssignForm">
              <div class="vwa-field">
                <label for="vtStu">${bi("Target Student", "மாணவர்")}</label>
                <select id="vtStu">
                  <option value="">All Students in Cohort</option>
                  ${lms.students.map((s) => `<option value="${esc(s.id)}">${esc(s.name)} (${esc(s.id)})</option>`).join("")}
                </select>
              </div>
              <div class="vwa-field">
                <label for="vtTitle">${bi("Assignment / Chapter / Badge Goal", "பணி / இயல் / பதக்க இலக்கு")}</label>
                <input id="vtTitle" type="text" required placeholder="e.g., Read Character & Virtue Ch. 3 + Complete Deep Focus Mission 1">
              </div>
              <div class="vwa-field">
                <label for="vtDue">${bi("Target Date / Rhythm", "இலக்கு நாள்")}</label>
                <input id="vtDue" type="text" value="This Sunday">
              </div>
              <button type="submit" class="vwa-btn vwa-btn-primary" style="width:100%;">${bi("Assign to Student Quest", "மாணவர் இலக்கில் சேர்")}</button>
            </form>
            <div style="margin-top:18px;">
              <div style="font-size:0.78rem;font-weight:700;color:var(--ink-muted);margin-bottom:8px;">${bi(`Active Assignments (${assignments.length})`, `நடப்புப் பணிகள் (${assignments.length})`)}</div>
              ${assignments.map((a, i) => `
                <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;padding:9px 12px;border:1px solid var(--border);border-radius:8px;margin-bottom:6px;font-size:0.86rem;">
                  <span><strong>${esc(a.title)}</strong> <span style="color:var(--ink-muted);">(${esc(a.due)})</span></span>
                  <button type="button" class="vwa-slim-btn" data-del-assign="${i}">Remove</button>
                </div>`).join("") || `<p style="font-size:0.86rem;color:var(--ink-muted);">No active assignments yet.</p>`}
            </div>
          </div>

          <div class="vwa-card">
            <div class="vwa-eyebrow" style="margin-bottom:6px;">${bi("Active Cohort Roster", "வகுப்பு மாணவர் பட்டியல்")}</div>
            <h2 class="vwa-h3" style="margin-bottom:14px;">${bi(`Enrolled Learners (${lms.students.length})`, `பதிவு செய்த மாணவர்கள் (${lms.students.length})`)}</h2>
            <div style="display:grid;gap:10px;">
              ${lms.students.map((s) => {
                const done = Object.keys(s.completed || {}).length;
                const qz = Array.isArray(s.assessments) ? s.assessments.length : 0;
                return `<div style="padding:12px 14px;border:1px solid var(--border);border-radius:8px;background:var(--bg-soft);display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;">
                  <div>
                    <div style="font-weight:700;">${esc(s.name)} <span style="font-size:0.75rem;color:var(--ink-muted);">(${esc(s.id)})</span></div>
                    <div style="font-size:0.8rem;color:var(--ink-2);">${esc(s.grade)} · ${done} lessons · ${qz} quizzes</div>
                  </div>
                  <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="${base}/my-learning/">${bi("Open Report", "அறிக்கை")}</a>
                </div>`;
              }).join("")}
            </div>
          </div>
        </div>
      `;

      document.getElementById("vwaTeacherAssignForm").addEventListener("submit", (e) => {
        e.preventDefault();
        const list = loadJson(ASSIGN_KEY, []);
        list.unshift({
          studentId: document.getElementById("vtStu").value || "",
          title: document.getElementById("vtTitle").value.trim(),
          due: document.getElementById("vtDue").value.trim() || "This week",
          createdAt: new Date().toISOString(),
        });
        saveJson(ASSIGN_KEY, list);
        render();
      });
      root.querySelectorAll("[data-del-assign]").forEach((b) => {
        b.addEventListener("click", () => {
          const list = loadJson(ASSIGN_KEY, []);
          list.splice(Number(b.dataset.delAssign), 1);
          saveJson(ASSIGN_KEY, list);
          render();
        });
      });
    }
    render();
  }

  /* =====================================================================
     5. ADMIN MODE OPERATIONS CONSOLE (/admin/)
     ===================================================================== */
  async function initAdminMode() {
    const root = document.getElementById("vwaAdminDashboard");
    if (!root) return;
    const base = window.VWA_ROOT || "..";
    let catalog = { books: [] }, chPdfs = {};
    try { catalog = await (await fetch(`${base}/data/catalog.json?v=6.0`)).json(); } catch {}
    try { chPdfs = await (await fetch(`${base}/data/chapter_pdfs.json?v=6.0`)).json(); } catch {}

    const cfg = Object.assign(
      { endpoint: "", model: "gemma-sea-lion", voiceRate: 0.94, autoSpeak: false },
      loadJson(AI_CFG_KEY, {})
    );
    if (!cfg.model || cfg.model.startsWith("gemini")) cfg.model = "gemma-sea-lion";
    const totalChPdfs = Object.values(chPdfs).reduce((acc, m) => acc + Object.keys(m || {}).length, 0);

    root.innerHTML = `
      <div class="vwa-card" style="background:#EEF2FF;border-color:#C7D2FE;margin-bottom:24px;">
        <div class="vwa-eyebrow" style="color:#3730A3;margin-bottom:4px;">${bi("Admin Mode · Academy Operations & Acharya Council", "நிர்வாகப் பிரிவு · அமைப்பு & குரு மன்றக் கட்டுப்பாடு")}</div>
        <h1 class="vwa-h2" style="margin:0 0 6px;">${bi("Platform Configuration, Saptha Rishi & Annai Council & Data Governance", "தள அமைப்புகள், சப்தரிஷி & அன்னை சப்தமாதர் குரு மன்றம் & தரவு மேலாண்மை")}</h1>
        <p style="margin:0;color:var(--ink-2);">${bi("Manage the 15-skill Saptha Rishi & Annai Saptha Mathar Acharya Council, voice cadence, split Chapter PDFs, and LMS backups.", "15-திறன் சப்தரிஷி & அன்னை சப்தமாதர் குரு மன்றம், குரல் வேகம், PDF நிலை மற்றும் தரவுப் பாதுகாப்பு நகல்களை நிர்வகிக்கலாம்.")}</p>
      </div>

      <div class="vwa-school-kpi-row" style="margin-bottom:24px;">
        <div class="vwa-kpi-pill" style="background:#FFFFFF;"><span class="vwa-kpi-lbl">Core Textbooks</span><strong>${catalog.books.length} Books (1,488+ Lessons)</strong></div>
        <div class="vwa-kpi-pill" style="background:#FFFFFF;"><span class="vwa-kpi-lbl">Counseling</span><strong>Guided Life Courses</strong></div>
        <div class="vwa-kpi-pill" style="background:#ECFDF5;border-color:#A7F3D0;"><span class="vwa-kpi-lbl">Chapter-Split PDFs Indexed</span><strong>${totalChPdfs} Fast PDFs</strong></div>
        <div class="vwa-kpi-pill" style="background:#ECFDF5;border-color:#A7F3D0;"><span class="vwa-kpi-lbl">Saptha Rishi &amp; Annai Council</span><strong>8 Acharyas · 15 Skills Active</strong></div>
      </div>

      <div class="vwa-two-col">
        <div class="vwa-card">
          <div class="vwa-eyebrow" style="margin-bottom:6px;">${bi("Acharya Council Settings", "குரு மன்ற அமைப்புகள்")}</div>
          <h2 class="vwa-h3" style="margin-bottom:14px;">${bi("Guidance Engine & Voice Configuration", "வழிகாட்டு இயந்திரம் & குரல் அமைப்பு")}</h2>
          <form id="vwaAdminAiForm">
            <div class="vwa-field">
              <label for="vaModel">Default Open-Weight Model (Sovereign Edge AI)</label>
              <select id="vaModel">
                <option value="qwen3.8-27b" ${cfg.model === "qwen3.8-27b" ? "selected" : ""}>Qwen 3.8 27B (Recommended — Fast &amp; Clear)</option>
                <option value="gemma-sea-lion" ${cfg.model === "gemma-sea-lion" ? "selected" : ""}>Gemma SEA-LION v4 27B (Tamil &amp; Indic Specialist)</option>
                <option value="gemma4-26b" ${cfg.model === "gemma4-26b" ? "selected" : ""}>Gemma 4 26B (Deep Scriptural Reasoning)</option>
                <option value="zero" ${cfg.model === "zero" ? "selected" : ""}>Zero-Model Local Skills Only (Instant · Offline · No LLM)</option>
              </select>
            </div>
            <div class="vwa-field">
              <label for="vaEndpoint">Optional Custom Open-Weight Endpoint (leave blank for default Institute Edge AI)</label>
              <input id="vaEndpoint" type="url" value="${esc(cfg.endpoint)}" placeholder="https://ai.gurukuladesam.org/api/chat">
            </div>
            <div class="vwa-field">
              <label for="vaRate">Teacher Voice Speed (${cfg.voiceRate}x)</label>
              <input id="vaRate" type="number" step="0.02" min="0.75" max="1.20" value="${esc(cfg.voiceRate)}">
            </div>
            <label style="display:flex;gap:8px;align-items:center;font-size:0.88rem;margin-bottom:16px;">
              <input id="vaAutoSpeak" type="checkbox" ${cfg.autoSpeak ? "checked" : ""}> Auto-read every Acharya answer aloud (Voice Mode)
            </label>
            <button type="submit" class="vwa-btn vwa-btn-primary" style="width:100%;">Save Acharya Council Configuration</button>
          </form>
          <div id="vwaAdminAiToast" aria-live="polite"></div>
        </div>

        <div class="vwa-card">
          <div class="vwa-eyebrow" style="margin-bottom:6px;">${bi("School Data & Domain Governance", "தரவு & இணையதள நிர்வாகம்")}</div>
          <h2 class="vwa-h3" style="margin-bottom:14px;">${bi("LMS Backup Export / Import", "பள்ளித் தரவு ஏற்றுமதி / இறக்குமதி")}</h2>
          <p style="font-size:0.88rem;color:var(--ink-2);margin:0 0 16px;">Export all student rosters, progress, badges, custom study plans, assignments, and AI logs as a single portable JSON snapshot.</p>
          <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:20px;">
            <button type="button" id="vwaExportLmsBtn" class="vwa-btn vwa-btn-primary vwa-btn-sm">Download School Backup JSON</button>
            <label class="vwa-btn vwa-btn-outline vwa-btn-sm" style="cursor:pointer;">Import Backup JSON<input id="vwaImportLmsInp" type="file" accept=".json" style="display:none;"></label>
          </div>
          <div id="vwaAdminBackupToast" aria-live="polite"></div>
          <div style="margin-top:20px;padding-top:16px;border-top:1px solid var(--border);font-size:0.85rem;color:var(--ink-2);">
            <strong>Domain Readiness:</strong> <code>gurukuladesam.org</code> (Live HTTPS · 15 Skills · Zero Frontier Models)<br>
            <strong>Authority Policy:</strong> Sovereign Indian Dharmic &amp; Vedic Traditional Authorities Only<br>
            <strong>Access Policy:</strong> Open Access · Optional Registration for Progress Tracking
          </div>
        </div>
      </div>
    `;

    document.getElementById("vwaAdminAiForm").addEventListener("submit", (e) => {
      e.preventDefault();
      const next = {
        endpoint: document.getElementById("vaEndpoint").value.trim(),
        model: document.getElementById("vaModel").value,
        voiceRate: Number(document.getElementById("vaRate").value || 0.94),
        autoSpeak: document.getElementById("vaAutoSpeak").checked,
      };
      saveJson(AI_CFG_KEY, next);
      document.getElementById("vwaAdminAiToast").innerHTML = `<div class="vwa-toast">Acharya Council settings saved! Reload any page or open Ask Guru to begin.</div>`;
    });

    document.getElementById("vwaExportLmsBtn").addEventListener("click", () => {
      const payload = {
        exportedAt: new Date().toISOString(),
        lms: loadJson(LMS_KEY, {}),
        plans: loadJson(PLAN_KEY, {}),
        badges: loadJson(BADGE_KEY, {}),
        assignments: loadJson(ASSIGN_KEY, []),
        aiHistory: loadJson(AI_LOG_KEY, []),
      };
      const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `vedic-wisdom-academy-backup-${new Date().toISOString().slice(0, 10)}.json`;
      a.click();
    });

    document.getElementById("vwaImportLmsInp").addEventListener("change", (ev) => {
      const file = ev.target.files && ev.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        try {
          const obj = JSON.parse(reader.result);
          if (obj.lms) saveJson(LMS_KEY, obj.lms);
          if (obj.plans) saveJson(PLAN_KEY, obj.plans);
          if (obj.badges) saveJson(BADGE_KEY, obj.badges);
          if (obj.assignments) saveJson(ASSIGN_KEY, obj.assignments);
          if (obj.aiHistory) saveJson(AI_LOG_KEY, obj.aiHistory);
          document.getElementById("vwaAdminBackupToast").innerHTML = `<div class="vwa-toast">School backup imported cleanly! Reloading dashboards will show updated records.</div>`;
        } catch {
          document.getElementById("vwaAdminBackupToast").innerHTML = `<div class="vwa-adhikara-note">Invalid backup JSON file.</div>`;
        }
      };
      reader.readAsText(file);
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initRoleSwitcher();
    initCharacterCourses();
    initStudentMode();
    initParentMode();
    initTeacherMode();
    initAdminMode();
  });
})();
