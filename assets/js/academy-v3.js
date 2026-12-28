/* Vedic Wisdom Academy by Guru Kula Desam — Interactive Academy v3.0 Module
 * Powers:
 *  - Academy Home & 7-Level 24.5-Year Progression Ladder (Brown -> Blue -> Green -> Gold -> Indigo -> Violet -> Pure White)
 *  - Interactive Parent/Student Custom Study Plan Builder (Mandatory Core + Parent-Chosen Electives)
 *  - Open Free-to-Browse Enrollment + Optional Voluntary Guru-Dakshina & Indian Dharmic Authority Declaration
 *  - Zero breaking changes to univ-portal.js (Web Book Reader, In-Page PDF Viewer, Quizzes, Student Profiles)
 */
(function () {
  "use strict";

  const PLAN_STORAGE_KEY = "vwa_custom_plans_v3";
  const ENROLL_STORAGE_KEY = "vwa_enrollments_v3";
  let ACADEMY = null;
  let selectedLevelNum = 1;
  let plannerLevelNum = 1;

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function loadPlans() {
    try { return JSON.parse(localStorage.getItem(PLAN_STORAGE_KEY) || "{}"); } catch { return {}; }
  }
  function savePlans(obj) {
    try { localStorage.setItem(PLAN_STORAGE_KEY, JSON.stringify(obj)); } catch {}
  }

  function getActiveStudentId() {
    const api = window.GKD_PORTAL_API;
    const stu = api && api.getActiveStudent ? api.getActiveStudent() : null;
    return (stu && stu.id) || "GKD-2026-1001";
  }

  function getStudentPlan(levelObj) {
    const plans = loadPlans();
    const sid = getActiveStudentId();
    const rec = plans[sid] || {};
    if (rec.level && rec.electives && rec.level === levelObj.level) {
      return rec;
    }
    return {
      level: levelObj.level,
      electives: [...(levelObj.elective_books || []).slice(0, 2)],
      language: rec.language || "Tamil + English",
      timezone: rec.timezone || "Americas (EST/PST)",
      updatedAt: rec.updatedAt || "",
    };
  }

  function findBook(key) {
    const api = window.GKD_PORTAL_API;
    const cat = api && api.getCatalog ? api.getCatalog() : null;
    if (!cat || !Array.isArray(cat.books)) return null;
    return cat.books.find((b) => String(b.key) === String(key)) || null;
  }

  function countBookCompletedLessons(bookKey) {
    const api = window.GKD_PORTAL_API;
    const stu = api && api.getActiveStudent ? api.getActiveStudent() : null;
    if (!stu || !stu.completed) return 0;
    const prefix = `b${bookKey}:`;
    return Object.keys(stu.completed).filter((k) => k.startsWith(prefix)).length;
  }

  async function fetchAcademyConfig() {
    const dataBase = (window.GKD_DATA_BASE || "https://shishyan.github.io/GuruKulaDesam-University/data").replace(/\/+$/, "");
    const localBase = `${window.GKD_PORTAL_BASE || "."}/data`;
    const urls = [`${localBase}/academy_levels.json?v=3.0`, `${dataBase}/academy_levels.json?v=3.0`];
    for (const u of urls) {
      try {
        const res = await fetch(u, { cache: "no-store" });
        if (res.ok) return await res.json();
      } catch {}
    }
    return null;
  }

  /* =====================================================================
     PANE 1: ACADEMY HOME & 7-LEVEL 24.5-YEAR LADDER
     ===================================================================== */
  function renderAcademyHome() {
    const root = document.getElementById("academyHomeBody");
    if (!root || !ACADEMY) return;

    const activeLvl = ACADEMY.levels.find((l) => l.level === selectedLevelNum) || ACADEMY.levels[0];
    const sample = ACADEMY.sample_classroom || {};

    const renderBookMiniRows = (keys, badgeLabel) =>
      keys.map((k) => {
        const b = findBook(k);
        if (!b) return "";
        const done = countBookCompletedLessons(k);
        const total = b.lessons || 0;
        return `
          <div class="vwa-book-row">
            <div>
              <b style="color:#fff;">${esc(b.title_ta)}</b>
              <span style="color:#94a3b8;font-size:0.78rem;display:block;">${esc(b.title_en || b.subtitle_en || "")} ${total ? `• ${done}/${total} lessons` : ""}</span>
            </div>
            <div class="vwa-mini-btns">
              <button class="vwa-mini-btn" data-open-book="${esc(k)}">📖 Read</button>
              <button class="vwa-mini-btn" data-open-pdf="${esc(k)}">📄 PDF</button>
            </div>
          </div>`;
      }).join("");

    root.innerHTML = `
      <!-- Open Gurukulam Pledge & Indian Authority Strip -->
      <div class="vwa-pledge-bar">
        <div class="vwa-pledge-item" style="border-left-color:#10b981;">
          <strong>Open Learning · Registration Optional</strong>
          <p>Browse and study every book, lesson, and course without restriction. Create an ID only if you wish to save your progress.</p>
        </div>
        <div class="vwa-pledge-item" style="border-left-color:#1D4ED8;">
          <strong>Duty · Dignity · Discipline</strong>
          <p>A calm learning space uniting traditional Gurukulam character, school subjects, and inner clarity.</p>
        </div>
      </div>

      <!-- 3 Core Certifications -->
      <div class="vwa-section-head">
        <h2>3 Core Certifications • வேத ஞான சான்றிதழ் பிரிவுகள்</h2>
        <span>Mandatory Core + Parent-Chosen Electives</span>
      </div>
      <div class="vwa-cert-grid">
        ${ACADEMY.certifications.map((c) => `
          <div class="vwa-cert-card">
            <div>
              <div class="vwa-cert-meta">${esc(c.duration_label)}</div>
              <h3>${esc(c.name_en)}</h3>
              <div class="vwa-cert-ta">${esc(c.name_ta)}</div>
              <p style="margin-top:8px;">${esc(c.summary_en)}</p>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <button class="vwa-btn-gold" data-jump-planner="${c.levels[0]}">✦ Customize Core + Electives</button>
            </div>
          </div>
        `).join("")}
      </div>

      <!-- 7-Level 24.5-Year Maturation Ladder (Brown -> Blue -> Green -> Gold -> Indigo -> Violet -> White) -->
      <div class="vwa-section-head">
        <h2>7-Level Vedic Wisdom Progression (24.5+ Years of True Maturation)</h2>
        <span>Click any level to inspect Mandatory Core &amp; Electives</span>
      </div>
      <div class="vwa-ladder">
        ${ACADEMY.levels.map((l) => {
          const isWhite = l.color_name === "White";
          const borderCol = l.level === selectedLevelNum ? "#fde68a" : (isWhite ? "rgba(255,255,255,0.55)" : l.color_hex);
          return `
            <button class="vwa-level-tile ${l.level === selectedLevelNum ? "active" : ""}" data-select-level="${l.level}" style="border-color:${borderCol};background:linear-gradient(160deg, ${l.color_soft}, rgba(14,8,26,0.92));">
              <div class="vwa-belt-bar" style="background:${l.color_hex};${isWhite ? "box-shadow:0 0 12px rgba(255,255,255,0.65);" : ""}"></div>
              <div class="vwa-level-num"><span>LEVEL ${l.level}</span><span>${esc(l.color_name)}</span></div>
              <div class="vwa-level-rank" style="color:${l.text_color};">${esc(l.rank_en)}</div>
              <div class="vwa-level-dur">⏱ ${esc(l.duration_en)} • ${esc(l.duration_ta)}</div>
              <div class="vwa-level-col">${esc(l.cert_name)}</div>
            </button>`;
        }).join("")}
      </div>

      <!-- Active Level Detail Panel -->
      <div class="vwa-level-detail" style="border-color:${activeLvl.color_hex};">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;">
          <div>
            <span class="vwa-eyebrow" style="background:${activeLvl.color_soft};border-color:${activeLvl.color_hex};color:${activeLvl.text_color};margin-bottom:6px;">
              Level ${activeLvl.level} • ${esc(activeLvl.color_name)} Crest (${esc(activeLvl.color_ta)}) • ${esc(activeLvl.duration_en)}
            </span>
            <h3 style="margin:4px 0 4px;font-size:1.25rem;color:#fff;">${esc(activeLvl.rank_en)} — <span style="color:#fde68a;">${esc(activeLvl.rank_ta)}</span></h3>
            <p style="margin:0;color:#cbd5e1;font-size:0.9rem;">${esc(activeLvl.meaning_en)}</p>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button class="vwa-btn-primary" data-jump-planner="${activeLvl.level}">🧭 Build Custom Plan for Level ${activeLvl.level}</button>
            <button class="vwa-btn-ghost" data-goto-tab="paneDakshina">🙏 Free Open Enrollment</button>
          </div>
        </div>
        <div class="vwa-detail-grid">
          <div class="vwa-book-list-box">
            <h4 style="color:#fde68a;"><span>★ Mandatory Core Books</span><span>Required</span></h4>
            ${renderBookMiniRows(activeLvl.mandatory_books, "Core")}
          </div>
          <div class="vwa-book-list-box">
            <h4 style="color:#c4b5fd;"><span>✦ Parent &amp; Student Electives</span><span>Choose Based on Interest</span></h4>
            ${renderBookMiniRows(activeLvl.elective_books, "Elective")}
          </div>
        </div>
      </div>

      <!-- Live-Style Animated Classroom Showcase -->
      <div class="vwa-section-head">
        <h2>Pre-Recorded Classes, Weekly Live Q&amp;A &amp; 1-on-1 Guidance</h2>
        <span>4 Languages Live: English · தமிழ் · हिन्दी · తెలుగు</span>
      </div>
      <div class="vwa-video-showcase">
        <div>
          <div class="vwa-video-frame" id="vwaSampleVideoBox">
            <button type="button" class="vwa-video-poster" id="vwaPlaySampleBtn" aria-label="Play Sample Animated Classroom Video">
              <img src="${esc((window.GKD_PORTAL_BASE || ".") + "/assets/img/sample-classroom-v4-poster.jpg")}" alt="Vedic Wisdom Academy Animated Classroom Preview — Teacher Lotus (ஆசிரியை தாமரை)" loading="lazy">
              <span class="vwa-video-badge">Teacher Lotus • ஆசிரியை தாமரை</span>
              <span class="vwa-play-pill">▶ Watch Sample Class (${esc(sample.duration || "6:35 • 1080p")})</span>
            </button>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-top:9px;flex-wrap:wrap;font-size:0.8rem;color:#cbd5e1;">
            <span>🎬 ${esc(sample.title_ta || "")} (${esc(sample.duration || "")})</span>
            <a href="${esc(sample.drive_view_url || "#")}" target="_blank" rel="noopener" style="color:#fde68a;font-weight:700;">Open Full Video ↗</a>
          </div>
        </div>
        <div class="vwa-modes-list">
          <div class="vwa-mode-pill">
            <b>1. Pre-Recorded Animated Classes (Self-Paced)</b>
            Study anytime worldwide with calm, distraction-free animated visuals led by Teacher Lotus (ஆசிரியை தாமரை) for foundational levels and Guru (குரு) for senior mastery.
          </div>
          <div class="vwa-mode-pill">
            <b>2. Weekly Live Interactive Q&amp;A Circles</b>
            After watching each week's session, families join live question-and-answer circles scheduled for Americas, Europe/UK, India/Gulf, and Asia-Pacific time zones.
          </div>
          <div class="vwa-mode-pill">
            <b>3. On-Demand 1-on-1 Mentor Guidance</b>
            Request personal 1-on-1 mentoring whenever a child or parent needs focused support on habits, focus, dharma questions, or scripture study.
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:4px;">
            <button class="vwa-btn-primary" data-open-book="${esc(sample.book_key || "6")}" data-open-ch="${(sample.chapter_num || 2) - 1}">📖 Read Matching Chapter</button>
            <button class="vwa-btn-ghost" data-goto-tab="paneShelf">📚 Browse All 31 Books</button>
          </div>
        </div>
      </div>
    `;

    // Wire level selection & actions
    root.querySelectorAll("[data-select-level]").forEach((btn) => {
      btn.addEventListener("click", () => {
        selectedLevelNum = Number(btn.dataset.selectLevel || 1);
        renderAcademyHome();
      });
    });
    const playBtn = document.getElementById("vwaPlaySampleBtn");
    const vidBox = document.getElementById("vwaSampleVideoBox");
    const sampleEmbed = sample.youtube_id
      ? `https://www.youtube.com/embed/${encodeURIComponent(sample.youtube_id)}?autoplay=1&rel=0`
      : sample.drive_embed_url;
    if (playBtn && vidBox && sampleEmbed) {
      playBtn.addEventListener("click", () => {
        vidBox.innerHTML = `<iframe src="${esc(sampleEmbed)}" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen title="Vedic Wisdom Academy Sample Classroom"></iframe>`;
      });
    }
    wireSharedButtons(root);
  }

  /* =====================================================================
     PANE 2: PARENT & STUDENT CUSTOM STUDY PLAN BUILDER (CORE + ELECTIVES)
     ===================================================================== */
  function renderStudyPlanner() {
    const root = document.getElementById("studyPlannerBody");
    if (!root || !ACADEMY) return;
    const api = window.GKD_PORTAL_API;
    const cat = api && api.getCatalog ? api.getCatalog() : null;
    const allBooks = (cat && cat.books) || [];

    const lvl = ACADEMY.levels.find((l) => l.level === plannerLevelNum) || ACADEMY.levels[0];
    const plan = getStudentPlan(lvl);
    const mandatorySet = new Set(lvl.mandatory_books.map(String));
    const chosenSet = new Set((plan.electives || []).map(String));

    const totalChosenBooks = lvl.mandatory_books.length + chosenSet.size;
    const totalLessons = [...mandatorySet, ...chosenSet].reduce((acc, k) => {
      const b = findBook(k);
      return acc + (b && b.lessons ? b.lessons : 0);
    }, 0);
    const doneLessons = [...mandatorySet, ...chosenSet].reduce((acc, k) => acc + countBookCompletedLessons(k), 0);
    const pct = totalLessons ? Math.round((doneLessons / totalLessons) * 100) : 0;

    root.innerHTML = `
      <div class="vwa-planner-wrap">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;margin-bottom:14px;">
          <div>
            <span class="vwa-eyebrow">Parent &amp; Student Co-Designed Curriculum</span>
            <h2 style="margin:4px 0 4px;font-size:1.25rem;color:#fff;">Custom Study Plan Builder — Mandatory Core + Your Electives</h2>
            <p style="margin:0;color:#cbd5e1;font-size:0.88rem;">Mandatory Core books build the essential foundation for your level. Select any additional Elective books below based on your family's interests and priorities.</p>
          </div>
          <div style="min-width:240px;">
            <label for="vwaPlannerLevelSelect" style="display:block;font-size:0.78rem;color:#fde68a;font-weight:700;margin-bottom:5px;">Target Progression Level</label>
            <select id="vwaPlannerLevelSelect" class="gkd-select" style="width:100%;">
              ${ACADEMY.levels.map((l) => `
                <option value="${l.level}" ${l.level === lvl.level ? "selected" : ""}>
                  Level ${l.level}: ${esc(l.rank_en)} (${esc(l.color_name)} • ${esc(l.duration_en)})
                </option>`).join("")}
            </select>
          </div>
        </div>

        <!-- Live Custom Plan Summary Strip -->
        <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:12px 16px;border-radius:14px;background:${lvl.color_soft};border:1.5px solid ${lvl.color_hex};margin-bottom:16px;">
          <div>
            <b style="color:${lvl.text_color};font-size:0.95rem;">Level ${lvl.level} • ${esc(lvl.rank_en)} (${esc(lvl.color_name)} • ${esc(lvl.duration_en)})</b>
            <div style="font-size:0.82rem;color:#e2e8f0;margin-top:2px;">
              Selected Plan: <b>${lvl.mandatory_books.length} Mandatory Core</b> + <b>${chosenSet.size} Parent-Chosen Electives</b> = <b>${totalChosenBooks} Books</b> (${doneLessons}/${totalLessons} lessons completed • ${pct}%)
            </div>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button id="vwaSavePlanBtn" class="vwa-btn-primary">💾 Save Custom Study Plan</button>
            <button class="vwa-btn-ghost" data-goto-tab="paneDakshina">🙏 Complete Free Enrollment</button>
          </div>
        </div>
        <div id="vwaPlanToast"></div>

        <!-- Step 1: Mandatory Core (Locked) -->
        <h3 style="margin:14px 0 6px;font-size:1rem;color:#fde68a;">1. Mandatory Core Books for Level ${lvl.level} (Included Automatically)</h3>
        <div class="vwa-elective-grid">
          ${lvl.mandatory_books.map((k) => {
            const b = findBook(k);
            if (!b) return "";
            return `
              <div class="vwa-elective-check mandatory">
                <input type="checkbox" checked disabled>
                <div style="flex:1;">
                  <div><b>${esc(b.title_ta)}</b> <span class="vwa-tag-core">MANDATORY</span></div>
                  <div style="font-size:0.77rem;color:#cbd5e1;margin-top:2px;">${esc(b.title_en || b.subtitle_en || "")}</div>
                  <div class="vwa-mini-btns" style="margin-top:7px;">
                    <button class="vwa-mini-btn" data-open-book="${esc(k)}">📖 Read Web</button>
                    <button class="vwa-mini-btn" data-open-pdf="${esc(k)}">📄 PDF</button>
                  </div>
                </div>
              </div>`;
          }).join("")}
        </div>

        <!-- Step 2: Parent-Chosen Electives from Full 31-Book Catalog -->
        <h3 style="margin:20px 0 6px;font-size:1rem;color:#c4b5fd;">2. Choose Your Electives (Recommended for Level ${lvl.level} listed first, plus full library)</h3>
        <div class="vwa-elective-grid">
          ${[
            ...lvl.elective_books.map((k) => ({ key: String(k), rec: true })),
            ...allBooks.map((b) => ({ key: String(b.key), rec: false })).filter((x) => !mandatorySet.has(x.key) && !lvl.elective_books.map(String).includes(x.key)),
          ].map((item) => {
            const b = findBook(item.key);
            if (!b || mandatorySet.has(item.key)) return "";
            const isChecked = chosenSet.has(item.key);
            return `
              <label class="vwa-elective-check ${isChecked ? "checked" : ""}">
                <input type="checkbox" class="vwa-elec-cb" value="${esc(item.key)}" ${isChecked ? "checked" : ""}>
                <div style="flex:1;">
                  <div><b>${esc(b.title_ta)}</b> ${item.rec ? `<span class="vwa-tag-elec">RECOMMENDED</span>` : ""}</div>
                  <div style="font-size:0.76rem;color:#cbd5e1;margin-top:2px;">${esc(b.title_en || b.subtitle_en || "")}</div>
                </div>
              </label>`;
          }).join("")}
        </div>
      </div>
    `;

    const sel = document.getElementById("vwaPlannerLevelSelect");
    if (sel) {
      sel.addEventListener("change", () => {
        plannerLevelNum = Number(sel.value || 1);
        renderStudyPlanner();
      });
    }
    root.querySelectorAll(".vwa-elec-cb").forEach((cb) => {
      cb.addEventListener("change", () => {
        cb.closest("label").classList.toggle("checked", cb.checked);
      });
    });
    const saveBtn = document.getElementById("vwaSavePlanBtn");
    if (saveBtn) {
      saveBtn.addEventListener("click", () => {
        const picked = Array.from(root.querySelectorAll(".vwa-elec-cb:checked")).map((c) => c.value);
        const plans = loadPlans();
        const sid = getActiveStudentId();
        plans[sid] = {
          level: lvl.level,
          rank: lvl.rank_en,
          color: lvl.color_name,
          mandatory: lvl.mandatory_books,
          electives: picked,
          updatedAt: new Date().toISOString(),
        };
        savePlans(plans);
        if (api && api.mutateActiveStudent) {
          api.mutateActiveStudent((stu) => {
            stu.grade = `Level ${lvl.level} — ${lvl.rank_en} (${lvl.color_name} • ${lvl.duration_en})`;
          });
        }
        renderStudyPlanner();
        const toast = document.getElementById("vwaPlanToast");
        if (toast) {
          toast.innerHTML = `<div class="vwa-toast">✓ Saved Custom Study Plan for Level ${lvl.level} (${esc(lvl.rank_en)}): ${lvl.mandatory_books.length} Mandatory Core + ${picked.length} Electives.</div>`;
        }
      });
    }
    wireSharedButtons(root);
  }

  /* =====================================================================
     PANE 8: FREE OPEN ENROLLMENT & VOLUNTARY GURU-DAKSHINA
     ===================================================================== */
  function renderDakshinaPane() {
    const root = document.getElementById("dakshinaBody");
    if (!root || !ACADEMY) return;
    const api = window.GKD_PORTAL_API;
    const stu = api && api.getActiveStudent ? api.getActiveStudent() : null;

    root.innerHTML = `
      <div class="vwa-dakshina-grid">
        <!-- Left: 100% Free Open Enrollment -->
        <div class="vwa-form-card">
          <span class="vwa-eyebrow" style="background:rgba(16,185,129,0.22);border-color:rgba(52,211,153,0.55);color:#d1fae5;">Zero Upfront Payment • Open to All</span>
          <h2 style="margin:6px 0 6px;font-size:1.22rem;color:#fff;">Open Student / Family Enrollment</h2>
          <p style="margin:0 0 14px;font-size:0.86rem;color:#cbd5e1;">Create your learner profile immediately—no credit card, no paywall. Browse all 31 books, watch pre-recorded animated classes, and join weekly Live Q&amp;A circles.</p>

          <form id="vwaEnrollForm">
            <div class="vwa-field">
              <label for="vwaStuName">Student Name (மாணவர் பெயர்)</label>
              <input id="vwaStuName" type="text" required value="${esc(stu && stu.name !== "குருகுல மாணவர்" ? stu.name : "")}" placeholder="e.g., Ananya Krishnan / ஆரவ்">
            </div>
            <div class="vwa-field">
              <label for="vwaParentEmail">Parent / Learner Email (for Weekly Live Q&amp;A &amp; 1-on-1 Invites)</label>
              <input id="vwaParentEmail" type="email" placeholder="family@example.com (optional)">
            </div>
            <div class="vwa-field">
              <label for="vwaEnrollLevel">Starting Level (7-Level Vedic Wisdom Ladder)</label>
              <select id="vwaEnrollLevel">
                ${ACADEMY.levels.map((l) => `<option value="${l.level}" ${l.level === selectedLevelNum ? "selected" : ""}>Level ${l.level}: ${esc(l.rank_en)} (${esc(l.color_name)} • ${esc(l.duration_en)})</option>`).join("")}
              </select>
            </div>
            <div class="vwa-field">
              <label for="vwaEnrollLang">Preferred Language Track</label>
              <select id="vwaEnrollLang">
                <option value="Tamil">Tamil (தமிழ் — Live Now)</option>
                <option value="English">English (Global Portal Live / Lectures Next)</option>
                <option value="Telugu">Telugu (தெலுங்கு — Upcoming 4-Language Release)</option>
                <option value="Hindi">Hindi (இந்தி — Upcoming 4-Language Release)</option>
              </select>
            </div>
            <div class="vwa-field">
              <label for="vwaEnrollTz">Live Q&amp;A &amp; On-Demand 1-on-1 Region</label>
              <select id="vwaEnrollTz">
                <option value="Americas">Americas (USA / Canada — EST / CST / PST)</option>
                <option value="Europe-UK">UK &amp; Europe (GMT / CET)</option>
                <option value="India-Gulf">India, Sri Lanka &amp; Gulf (IST / GST)</option>
                <option value="Asia-Pacific">Singapore, Malaysia, Australia &amp; NZ (SGT / AEST)</option>
              </select>
            </div>
            <button type="submit" class="vwa-btn-primary" style="width:100%;justify-content:center;">Create Optional Learner ID</button>
          </form>
          <div id="vwaEnrollToast"></div>
        </div>

        <!-- Right: Optional Registration Note -->
        <div class="vwa-dakshina-box">
          <div>
            <span class="vwa-eyebrow" style="background:rgba(37,99,235,0.22);border-color:rgba(147,197,253,0.58);color:#dbeafe;">Open Access • Registration Optional</span>
            <h2 style="margin:6px 0 6px;font-size:1.22rem;color:#fff;">Read &amp; Learn Freely Without Signing In</h2>
            <p style="margin:0;font-size:0.87rem;color:#f1f5f9;line-height:1.6;">
              Every book, audio lesson, video class, counseling course, and school board chapter is open to read without creating an account. Create a Learner ID only if you would like to save your progress and assessments.
            </p>
          </div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;">
            <a class="vwa-btn-gold" href="/books/">Open Library →</a>
            <a class="vwa-btn-ghost" href="/contact/">Contact Us</a>
          </div>
        </div>
      </div>
    `;

    const form = document.getElementById("vwaEnrollForm");
    if (form) {
      form.addEventListener("submit", (ev) => {
        ev.preventDefault();
        const name = (document.getElementById("vwaStuName").value || "").trim();
        const email = (document.getElementById("vwaParentEmail").value || "").trim();
        const lvlNum = Number(document.getElementById("vwaEnrollLevel").value || 1);
        const lang = document.getElementById("vwaEnrollLang").value;
        const tz = document.getElementById("vwaEnrollTz").value;
        const lvl = ACADEMY.levels.find((l) => l.level === lvlNum) || ACADEMY.levels[0];

        if (api && api.mutateActiveStudent) {
          api.mutateActiveStudent((st) => {
            if (name) st.name = name;
            st.grade = `Level ${lvl.level} — ${lvl.rank_en} (${lvl.color_name} • ${lvl.duration_en})`;
          });
        }
        try {
          const all = JSON.parse(localStorage.getItem(ENROLL_STORAGE_KEY) || "[]");
          all.push({ name, email, level: lvlNum, lang, tz, enrolledAt: new Date().toISOString() });
          localStorage.setItem(ENROLL_STORAGE_KEY, JSON.stringify(all));
        } catch {}

        plannerLevelNum = lvlNum;
        selectedLevelNum = lvlNum;
        const toast = document.getElementById("vwaEnrollToast");
        if (toast) {
          toast.innerHTML = `<div class="vwa-toast">🙏 Welcome, ${esc(name || "Seeker")}! Enrolled freely into Level ${lvl.level} (${esc(lvl.rank_en)} • ${esc(lvl.color_name)}). You can now customize your Core + Electives Study Plan or begin reading immediately!</div>`;
        }
      });
    }
  }

  function wireSharedButtons(container) {
    const api = window.GKD_PORTAL_API;
    container.querySelectorAll("[data-open-book]").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (api && api.openBookInReader) {
          const ch = btn.dataset.openCh != null ? Number(btn.dataset.openCh) : 0;
          api.openBookInReader(btn.dataset.openBook, ch, 0, "chapter");
        }
      });
    });
    container.querySelectorAll("[data-open-pdf]").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (api && api.openPdfViewer) api.openPdfViewer(btn.dataset.openPdf, "color");
      });
    });
    container.querySelectorAll("[data-jump-planner]").forEach((btn) => {
      btn.addEventListener("click", () => {
        plannerLevelNum = Number(btn.dataset.jumpPlanner || 1);
        if (api && api.switchMainTab) api.switchMainTab("panePlanner");
        renderStudyPlanner();
      });
    });
    container.querySelectorAll("[data-goto-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const t = btn.dataset.gotoTab;
        if (api && api.switchMainTab) api.switchMainTab(t);
        if (t === "panePlanner") renderStudyPlanner();
        if (t === "paneDakshina") renderDakshinaPane();
        if (t === "paneAcademy") renderAcademyHome();
      });
    });
  }

  async function bootAcademy() {
    ACADEMY = await fetchAcademyConfig();
    if (!ACADEMY) return;

    // Respect page default level (e.g., Foundation=1, Advanced=3, Mastery=5), overridden by URL ?level=1..7
    if (window.VWA_DEFAULT_LEVEL) {
      const dlv = Math.max(1, Math.min(7, Number(window.VWA_DEFAULT_LEVEL)));
      selectedLevelNum = dlv;
      plannerLevelNum = dlv;
    }
    const params = new URLSearchParams(window.location.search);
    if (params.get("level")) {
      const lv = Math.max(1, Math.min(7, Number(params.get("level"))));
      selectedLevelNum = lv;
      plannerLevelNum = lv;
    }

    renderAcademyHome();
    renderStudyPlanner();
    renderDakshinaPane();

    // Wire tab clicks for the 3 new Academy tabs
    document.querySelectorAll(".gkd-u-tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        if (tab.dataset.tab === "paneAcademy") renderAcademyHome();
        if (tab.dataset.tab === "panePlanner") renderStudyPlanner();
        if (tab.dataset.tab === "paneDakshina") renderDakshinaPane();
      });
    });
    document.querySelectorAll("[data-goto-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const t = btn.dataset.gotoTab;
        if (window.GKD_PORTAL_API && window.GKD_PORTAL_API.switchMainTab) {
          window.GKD_PORTAL_API.switchMainTab(t);
        }
        if (t === "panePlanner") renderStudyPlanner();
        if (t === "paneDakshina") renderDakshinaPane();
        if (t === "paneAcademy") renderAcademyHome();
      });
    });

    const tabParam = params.get("tab");
    if (tabParam && window.GKD_PORTAL_API && window.GKD_PORTAL_API.switchMainTab) {
      window.GKD_PORTAL_API.switchMainTab(tabParam);
    }
  }

  if (window.GKD_PORTAL_API) {
    bootAcademy();
  } else {
    window.addEventListener("gkd:portal-ready", bootAcademy, { once: true });
  }
})();
