/* ==========================================================================
   Guru Kula Desam — Google Sign-In, Role-Based Experience,
   Settings & Personalization Drawer, Global Search (Cmd/Ctrl+K),
   Bookmarks, Reading Progress & Back-to-Top (v9.1)
   ========================================================================== */
(function () {
  "use strict";

  const AUTH_KEY = "gkd_auth_session_v1";
  const USER_ROLES_KEY = "gkd_account_roles_v1";
  const PREFS_KEY = "gkd_user_prefs_v1";
  const BOOKMARKS_KEY = "gkd_bookmarks_v1";
  const OAUTH_OVERRIDE_KEY = "gkd_google_client_id_override_v1";
  const ROLE_KEY = "vwa_role_v6";

  const ROLE_META = {
    admin: {
      en: "Admin",
      ta: "நிர்வாகம்",
      workspaceEn: "Admin Control Console",
      workspaceTa: "நிர்வாகக் கட்டுப்பாட்டு மையம்",
      descEn: "Full institute configuration, Google Sign-In setup, AI engine & all workspaces.",
      descTa: "முழு நிறுவனக் கட்டுப்பாடு, Google உள்நுழைவு அமைப்பு & அனைத்துப் பிரிவுகளும்.",
      path: "/admin/",
      ctaEn: "Open Admin Console →",
      ctaTa: "நிர்வாக மையம் →",
      badge: "#E0AE38",
      icon: "☸",
    },
    student: {
      en: "Student",
      ta: "மாணவர்",
      workspaceEn: "Student Progress Hub",
      workspaceTa: "மாணவர் முன்னேற்ற மையம்",
      descEn: "Indian School Boards (Classes 1–12), K-12 Vedic foundation books, daily study streaks & quizzes.",
      descTa: "இந்தியப் பள்ளி வாரியப் பாடங்கள், அடிப்படை வேத நூல்கள் & தினசரி படிப்பு முன்னேற்றம்.",
      path: "/student/",
      ctaEn: "Enter Student Hub →",
      ctaTa: "மாணவர் பகுதிக்குள் செல்க →",
      badge: "#1D4ED8",
      icon: "🎓",
    },
    reader: {
      en: "Book Reader",
      ta: "நூல் வாசகர்",
      workspaceEn: "Book Reader Progress Hub",
      workspaceTa: "நூல் வாசகர் முன்னேற்ற மையம்",
      descEn: "Horizontal wooden library shelves, reading goals, Continue Reading, bookmarks & AI Guru clarity.",
      descTa: "நூலக அலமாரிகள், ஆண்டு வாசிப்பு இலக்கு, தொடர் வாசிப்பு & விருப்பப் பட்டியல்.",
      path: "/reader-hub/",
      ctaEn: "Open Reader Hub →",
      ctaTa: "வாசகர் பகுதி →",
      badge: "#0F766E",
      icon: "📖",
    },
    researcher: {
      en: "Researcher",
      ta: "ஆராய்ச்சியாளர்",
      workspaceEn: "Researcher Progress Hub",
      workspaceTa: "ஆராய்ச்சியாளர் முன்னேற்ற மையம்",
      descEn: "Primary manuscripts, Agamas, Bhashyas, comparative research dossiers & citation logs.",
      descTa: "ஆகமம், பாஷ்யம், சுவடியியல் & ஒப்பீட்டு ஆய்வுக் குறிப்புகள் & மேற்கோள்கள்.",
      path: "/researcher/",
      ctaEn: "Open Researcher Hub →",
      ctaTa: "ஆராய்ச்சியாளர் பகுதி →",
      badge: "#6D28D9",
      icon: "🔬",
    },
    seeker: {
      en: "Spiritual Seeker",
      ta: "ஆன்ம சாதகர்",
      workspaceEn: "Spiritual Seeker (Sadhaka) Hub",
      workspaceTa: "ஆன்ம சாதகர் மையம்",
      descEn: "Daily Parayana across 18 Mahapuranas, Ramayana, Mahabharata, Agamas & Inner Sanctuary.",
      descTa: "இராமாயணம், மகாபாரதம், 18 மகாபுராணங்கள், ஆகம பாராயணம் & அன்றாட சாதனா.",
      path: "/seeker/",
      ctaEn: "Open Seeker Hub →",
      ctaTa: "சாதகர் பகுதி →",
      badge: "#B83814",
      icon: "🪔",
    },
    teacher: {
      en: "Teacher / Acharya",
      ta: "ஆசிரியர் / ஆசாரியர்",
      workspaceEn: "Teacher Cohort Studio",
      workspaceTa: "ஆசிரியர் வகுப்பு மையம்",
      descEn: "Manage student cohorts, assign Board & Gurukulam readings, and host Live Q&A circles.",
      descTa: "மாணவர் வகுப்புகள், பாடப் பணிகள், நேரலை Q&A & வழிகாட்டல்.",
      path: "/teacher/",
      ctaEn: "Open Teacher Studio →",
      ctaTa: "ஆசிரியர் பகுதிக்குள் செல்க →",
      badge: "#0D9488",
      icon: "ॐ",
    },
    parent: {
      en: "Parent / Guardian",
      ta: "பெற்றோர்",
      workspaceEn: "Parent Family Console",
      workspaceTa: "பெற்றோர் குடும்ப மையம்",
      descEn: "Multi-child reading & school tracking, family bedtime story circles & calm parenting guides.",
      descTa: "குழந்தைகள் முன்னேற்றம், குடும்பக் கதை நேரங்கள் & பெற்றோர் வழிகாட்டல்.",
      path: "/parent/",
      ctaEn: "Open Family Console →",
      ctaTa: "பெற்றோர் பகுதிக்குள் செல்க →",
      badge: "#BE123C",
      icon: "🏡",
    },
    counselor: {
      en: "Counselor / Life Guide",
      ta: "வாழ்வியல் ஆலோசகர்",
      workspaceEn: "Counselor & Life Guide Hub",
      workspaceTa: "வாழ்வியல் ஆலோசகர் மையம்",
      descEn: "108 life-coaching & healing mini-books, seeker reading playlists & L1–L4 care notes.",
      descTa: "108 வாழ்வியல் & அக நல சிறுநூல்கள், பரிந்துரைப் பட்டியல்கள் & L1–L4 வழிகாட்டல்.",
      path: "/counselor/",
      ctaEn: "Open Counselor Hub →",
      ctaTa: "ஆலோசகர் பகுதி →",
      badge: "#047857",
      icon: "🌿",
    },
  };

  const DEFAULT_PREFS = {
    theme: "marble", // marble | dusk | night
    mandala: "subtle", // subtle | luminous | off
    fontScale: "100", // 92 | 100 | 110 | 120
    tamilFont: "historic", // historic | clean
    reducedMotion: false,
    dailyGoalMin: 30,
    aiDefaultMode: "text",
  };

  let authConfig = { google_client_id: "", default_role: "admin" };
  let searchCache = null;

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
    const hiTxt = hi || (rt && rt.hi) || en;
    const teTxt = te || (rt && rt.te) || en;
    return `<span class="t-en">${en}</span><span class="t-ta">${ta}</span><span class="t-hi">${hiTxt}</span><span class="t-te">${teTxt}</span>`;
  }

  function curLang() {
    return document.documentElement.dataset.lang || "en";
  }

  function isTa() {
    return curLang() === "ta";
  }

  function rootRel() {
    return (window.VWA_ROOT || ".").replace(/\/$/, "");
  }

  function loadJson(key, fallback) {
    try {
      const v = JSON.parse(localStorage.getItem(key) || "null");
      return v != null ? v : fallback;
    } catch {
      return fallback;
    }
  }

  function saveJson(key, val) {
    try {
      localStorage.setItem(key, JSON.stringify(val));
    } catch {}
  }

  function getSession() {
    return loadJson(AUTH_KEY, null);
  }

  function getActiveRole() {
    const sess = getSession();
    if (sess && sess.role && ROLE_META[sess.role]) return sess.role;
    // Default is Admin Mode until a user signs in with Google & chooses their role
    return authConfig.default_role || "admin";
  }

  function getPrefs() {
    return { ...DEFAULT_PREFS, ...loadJson(PREFS_KEY, {}) };
  }

  function getBookmarks() {
    const arr = loadJson(BOOKMARKS_KEY, []);
    return Array.isArray(arr) ? arr : [];
  }

  function getGoogleClientId() {
    const override = (localStorage.getItem(OAUTH_OVERRIDE_KEY) || "").trim();
    if (override) return override;
    return (authConfig.google_client_id || "").trim();
  }

  function toast(enMsg, taMsg) {
    let el = document.getElementById("gkdToast");
    if (!el) {
      el = document.createElement("div");
      el.id = "gkdToast";
      el.className = "gkd-toast no-print";
      document.body.appendChild(el);
    }
    el.innerHTML = `<span class="gkd-toast-ico">☸</span><span>${bi(esc(enMsg), esc(taMsg || enMsg))}</span>`;
    el.classList.add("show");
    clearTimeout(el._timer);
    el._timer = setTimeout(() => el.classList.remove("show"), 3200);
  }

  /* ------------------------------------------------------------------------
     1. APPLY PERSONALIZATION PREFERENCES & ACTIVE ROLE TO DOCUMENT
     ------------------------------------------------------------------------ */
  function applyPrefs() {
    const p = getPrefs();
    const html = document.documentElement;
    html.dataset.theme = p.theme || "marble";
    html.dataset.mandala = p.mandala || "subtle";
    html.dataset.tamilFont = p.tamilFont || "historic";
    html.dataset.reducedMotion = p.reducedMotion ? "1" : "0";
    html.style.fontSize = `${Number(p.fontScale) || 100}%`;
  }

  function applyRoleToSite() {
    const role = getActiveRole();
    const meta = ROLE_META[role] || ROLE_META.admin;
    const sess = getSession();
    const r = rootRel();

    document.documentElement.dataset.role = role;
    document.documentElement.dataset.signedIn = sess ? "1" : "0";
    try { localStorage.setItem(ROLE_KEY, role); } catch {}

    // 1. Update Header Account Chip & Dropdown
    renderHeaderAccountUI();

    // 2. Adapt Homepage Hero CTA & Role Workspace Strip dynamically
    const heroPrimary = document.getElementById("gkdRolePrimaryCta");
    if (heroPrimary) {
      heroPrimary.href = `${r}${meta.path}`;
      heroPrimary.innerHTML = bi(meta.ctaEn, meta.ctaTa);
    }

    const roleBanner = document.getElementById("gkdRoleWelcomeStrip");
    if (roleBanner) {
      const greetingEn = sess
        ? `Signed in as <strong>${esc(sess.name)}</strong> · Active Role: <strong>${meta.en}</strong>`
        : `Default Mode: <strong>Admin Mode</strong> · Sign in with Google to personalize your Student, Parent, Teacher, or Admin workspace`;
      const greetingTa = sess
        ? `<strong>${esc(sess.name)}</strong> · தற்போதைய நிலை: <strong>${meta.ta}</strong>`
        : `இயல்புநிலை: <strong>நிர்வாக நிலை</strong> · உங்கள் பங்கிற்கு ஏற்ப தளத்தைப் பயன்படுத்த Google மூலம் உள்நுழையவும்`;
      roleBanner.innerHTML = `
        <div class="gkd-role-strip-inner">
          <div class="gkd-role-strip-left">
            <span class="gkd-role-pill-badge" style="border-color:${meta.badge};color:${meta.badge};">${meta.icon} ${bi(meta.en, meta.ta)}</span>
            <span>${bi(greetingEn, greetingTa)}</span>
          </div>
          <div class="gkd-role-strip-actions">
            <a class="vwa-btn vwa-btn-primary vwa-btn-sm" href="${r}${meta.path}">${bi(meta.workspaceEn, meta.workspaceTa)} →</a>
            <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" data-open-auth="${sess ? "role" : "login"}">
              ${sess ? bi("Switch Role", "பங்கு மாற்று") : bi("Sign In with Google", "Google உள்நுழைவு")}
            </button>
          </div>
        </div>
      `;
    }

    // 3. Filter elements marked with data-visible-roles="admin,teacher" etc.
    document.querySelectorAll("[data-visible-roles]").forEach((el) => {
      const allowed = (el.dataset.visibleRoles || "")
        .split(",")
        .map((x) => x.trim())
        .filter(Boolean);
      const show = !allowed.length || allowed.includes(role);
      el.style.display = show ? "" : "none";
    });

    // 4. Adapt Role Cards Grid on Homepage: Admin sees all 4; Student/Parent/Teacher see ONLY their active workspace
    document.querySelectorAll(".vwa-role-cards-grid").forEach((grid) => {
      const cards = Array.from(grid.querySelectorAll(".vwa-role-card"));
      const isRolePortalGrid = cards.some((c) => /\/(student|parent|teacher|admin)\//.test(c.getAttribute("href") || ""));
      if (!isRolePortalGrid) return;
      cards.forEach((card) => {
        const href = card.getAttribute("href") || "";
        const cardRole = href.includes("/parent/")
          ? "parent"
          : href.includes("/teacher/")
          ? "teacher"
          : href.includes("/admin/")
          ? "admin"
          : "student";
        if (role === "admin") {
          card.style.display = "";
          card.classList.toggle("gkd-role-card-active", cardRole === "admin");
        } else {
          card.style.display = cardRole === role ? "" : "none";
          card.classList.toggle("gkd-role-card-active", cardRole === role);
        }
      });
      grid.style.gridTemplateColumns = role === "admin" ? "" : "minmax(0, 560px)";
    });

    // 5. Re-render settings page if currently on /settings/
    if (document.getElementById("gkdSettingsPageMount")) {
      renderSettingsContent(document.getElementById("gkdSettingsPageMount"), true);
    }
  }

  /* ------------------------------------------------------------------------
     2. HEADER ACCOUNT CHIP (NO PORTALS MENU — ROLE DETERMINED BY LOGIN)
     ------------------------------------------------------------------------ */
  function renderHeaderAccountUI() {
    const slot = document.getElementById("gkdAuthHeaderSlot");
    if (!slot) return;
    const sess = getSession();
    const role = getActiveRole();
    const meta = ROLE_META[role] || ROLE_META.admin;
    const r = rootRel();
    const bmCount = getBookmarks().length;

    const DEITY_AVATARS = [
      { id: "deity_saraswati", label: "Saraswati", file: `${r}/assets/avatars/deity_saraswati.jpg` },
      { id: "deity_shiva", label: "Shiva", file: `${r}/assets/avatars/deity_shiva.jpg` },
      { id: "deity_abirami", label: "Abirami", file: `${r}/assets/avatars/deity_abirami.jpg` },
      { id: "deity_murugan", label: "Murugan", file: `${r}/assets/avatars/deity_murugan.jpg` },
      { id: "deity_hayagreevar", label: "Hayagreevar", file: `${r}/assets/avatars/deity_hayagreevar.jpg` },
    ];
    let pickedDeityId = "deity_saraswati";
    try { pickedDeityId = localStorage.getItem("gkd_deity_avatar_v1") || "deity_saraswati"; } catch {}
    const activeDeity = DEITY_AVATARS.find((d) => d.id === pickedDeityId) || DEITY_AVATARS[0];

    const avatarHtml = sess && sess.picture
      ? `<img class="gkd-acct-pic" src="${esc(sess.picture)}" alt="" referrerpolicy="no-referrer">`
      : `<img class="gkd-acct-pic" src="${esc(activeDeity.file)}" alt="${esc(activeDeity.label)}">`;

    const deityPickerHtml = `
      <div style="padding:6px 4px 8px;">
        <div class="gkd-acct-sec-title" style="margin-bottom:6px;">${bi("Vedic Deity Avatar", "தெய்வத் திருவுருவ அவதார்")}</div>
        <div style="display:flex;gap:7px;align-items:center;">
          ${DEITY_AVATARS.map((d) => `
            <button type="button" data-pick-deity="${d.id}" title="${esc(d.label)}" style="width:34px;height:34px;border-radius:50%;padding:0;overflow:hidden;cursor:pointer;border:${d.id === activeDeity.id ? "2.5px solid #5EEAD4" : "1.5px solid rgba(255,255,255,0.28)"};background:transparent;">
              <img src="${esc(d.file)}" alt="${esc(d.label)}" style="width:100%;height:100%;object-fit:cover;display:block;">
            </button>`).join("")}
        </div>
      </div>`;

    const adminWorkspacesHtml = `
        <div class="gkd-acct-sec-title">${bi("7 Role Progress Hubs", "7 பங்கு முன்னேற்ற மையங்கள்")}</div>
        <div class="gkd-acct-role-grid">
          <a href="${r}/student/">🎓 ${bi("Student", "மாணவர்")}</a>
          <a href="${r}/reader-hub/">📖 ${bi("Book Reader", "வாசகர்")}</a>
          <a href="${r}/researcher/">🔬 ${bi("Researcher", "ஆராய்ச்சி")}</a>
          <a href="${r}/seeker/">🪔 ${bi("Seeker", "சாதகர்")}</a>
          <a href="${r}/teacher/">ॐ ${bi("Teacher", "ஆசிரியர்")}</a>
          <a href="${r}/parent/">🏡 ${bi("Parent", "பெற்றோர்")}</a>
          <a href="${r}/counselor/">🌿 ${bi("Counselor", "ஆலோசகர்")}</a>
          <a href="${r}/roles/">☸ ${bi("All 7 Roles", "அனைத்து 7")}</a>
        </div>
      `;

    slot.innerHTML = `
      <div class="gkd-acct-wrap" id="gkdAcctWrap">
        <button type="button" class="gkd-acct-chip gkd-acct-avatar-only" id="gkdAcctBtn" aria-expanded="false" aria-label="${sess ? esc(sess.name || "Account") : "Sign In"}" title="${sess ? esc(sess.email || sess.name) : "Sign In / Account"}">
          ${avatarHtml}
        </button>
        <div class="gkd-acct-menu" id="gkdAcctMenu">
          <div class="gkd-acct-head">
            ${avatarHtml}
            <div style="min-width:0;">
              <div class="gkd-acct-full">${sess ? esc(sess.name) : bi("Guru Kula Desam Account", "குரு குல தேசம் கணக்கு")}</div>
              <div class="gkd-acct-email">${sess ? esc(sess.email || "") : bi("Sign in to save reading & study progress", "வாசிப்பு & கற்றல் முன்னேற்றத்தைச் சேமிக்க உள்நுழையலாம்")}</div>
              <div style="margin-top:5px;"><span class="gkd-acct-role-detail">${meta.icon} ${bi("Active Role:", "பங்கு:")} ${bi(meta.en, meta.ta)}</span></div>
            </div>
          </div>
          ${deityPickerHtml}
          ${adminWorkspacesHtml}
          <div class="gkd-acct-divider"></div>
          <a class="gkd-acct-item" href="${r}/">
            <span>⌂ ${bi("Home Showcase", "முகப்பு")}</span>
          </a>
          <a class="gkd-acct-item" href="${r}/my-learning/">
            <span>📚 ${bi("My Learning & Quizzes", "எனது கற்றல் & தேர்வுகள்")}</span>
          </a>
          <a class="gkd-acct-item" href="${r}/enroll/">
            <span>✦ ${bi("Join Guru Kula Desam", "குரு குல தேசத்தில் இணைக")}</span>
          </a>
          <a class="gkd-acct-item" href="${r}/about/">
            <span>🏛 ${bi("About Guru Kula Desam", "குரு குல தேசம் அறிக")}</span>
          </a>
          <a class="gkd-acct-item" href="${r}/contact/">
            <span>✉ ${bi("Contact & Location", "தொடர்பு & முகவரி")}</span>
          </a>
          <button type="button" class="gkd-acct-item" data-bookmark-toggle>
            <span>${isCurrentPageBookmarked() ? "★" : "☆"} ${isCurrentPageBookmarked() ? bi("Bookmarked Page", "சேமிக்கப்பட்ட பக்கம்") : bi("Bookmark This Page", "இப்பக்கத்தைச் சேமி")}</span>
            <small>${bmCount} ${bi("saved", "சேமிப்பு")}</small>
          </button>
          <button type="button" class="gkd-acct-item" data-open-settings>
            <span>⚙ ${bi("Settings & Personalization", "அமைப்புகள் & தனிப்பயனாக்கம்")}</span>
            <small>${bi("Theme, Mandala, Fonts & Backup", "தீம், மண்டலம், எழுத்துரு & காப்பு")}</small>
          </button>
          <div class="gkd-acct-divider"></div>
          ${sess ? `
            <button type="button" class="gkd-acct-item" data-open-auth="role">
              <span>⇄ ${bi("Change Role", "பங்கை மாற்று")} (${bi(meta.en, meta.ta)})</span>
            </button>
            <button type="button" class="gkd-acct-item gkd-acct-danger" id="gkdSignOutBtn">
              <span>⎋ ${bi("Sign Out", "வெளியேறு")}</span>
            </button>
          ` : `
            <button type="button" class="gkd-acct-google-cta" data-open-auth="login">
              <svg width="16" height="16" viewBox="0 0 24 24"><path fill="#EA4335" d="M12 5c1.6 0 3 .6 4.1 1.6l3.1-3.1C17.3 1.7 14.8 1 12 1 7.4 1 3.5 3.6 1.6 7.4l3.7 2.8C6.2 7.2 8.9 5 12 5z"/><path fill="#4285F4" d="M23.5 12.3c0-.8-.1-1.6-.2-2.3H12v4.5h6.5c-.3 1.5-1.1 2.8-2.4 3.6l3.7 2.9c2.2-2 3.7-5 3.7-8.7z"/><path fill="#FBBC05" d="M5.3 14.8c-.2-.8-.4-1.8-.4-2.8s.2-2 .4-2.8L1.6 6.4C.6 8.1 0 10 0 12s.6 3.9 1.6 5.6l3.7-2.8z"/><path fill="#34A853" d="M12 23c3.2 0 6-1.1 8-2.9l-3.7-2.9c-1.1.7-2.5 1.2-4.3 1.2-3.1 0-5.8-2.1-6.7-5l-3.7 2.8C3.5 20.4 7.4 23 12 23z"/></svg>
              <span>${bi("Sign in with Google", "Google மூலம் உள்நுழைக")}</span>
            </button>
          `}
        </div>
      </div>
    `;

    const wrap = slot.querySelector("#gkdAcctWrap");
    const btn = slot.querySelector("#gkdAcctBtn");
    btn?.addEventListener("click", (ev) => {
      ev.stopPropagation();
      const willOpen = !wrap.classList.contains("open");
      wrap.classList.toggle("open", willOpen);
      btn.setAttribute("aria-expanded", String(willOpen));
    });

    slot.querySelector("#gkdSignOutBtn")?.addEventListener("click", () => {
      signOut();
      wrap.classList.remove("open");
    });

    slot.querySelectorAll("[data-pick-deity]").forEach((dBtn) => {
      dBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        try { localStorage.setItem("gkd_deity_avatar_v1", dBtn.dataset.pickDeity); } catch {}
        renderHeaderAccountUI();
      });
    });

    // Update mobile drawer role section too
    const mobileAuth = document.getElementById("gkdMobileAuthSlot");
    if (mobileAuth) {
      mobileAuth.innerHTML = `
        <a href="${r}${meta.path}">${meta.icon} ${bi(meta.workspaceEn, meta.workspaceTa)}</a>
        <a href="${r}/settings/">⚙ ${bi("Settings & Personalization", "அமைப்புகள் & தனிப்பயனாக்கம்")}</a>
        <button type="button" class="vwa-btn vwa-btn-primary" style="width:100%;margin-top:10px;" data-open-auth="${sess ? "role" : "login"}">
          ${sess ? `${esc(sess.name)} · ${bi("Switch Role", "பங்கு மாற்று")}` : bi("Sign in with Google", "Google உள்நுழைவு")}
        </button>
      `;
    }
  }

  /* ------------------------------------------------------------------------
     3. GOOGLE IDENTITY SERVICES (GIS) + ROLE SELECTION ONBOARDING MODAL
     ------------------------------------------------------------------------ */
  function decodeJwtPayload(token) {
    try {
      const part = token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
      const json = decodeURIComponent(
        atob(part)
          .split("")
          .map((c) => "%" + ("00" + c.charCodeAt(0).toString(16)).slice(-2))
          .join("")
      );
      return JSON.parse(json);
    } catch {
      return null;
    }
  }

  function handleSignedInIdentity(user) {
    const roleMap = loadJson(USER_ROLES_KEY, {});
    const acctKey = (user.sub || user.email || user.name || "member").toLowerCase();
    const savedRole = roleMap[acctKey];

    const session = {
      sub: user.sub || acctKey,
      name: user.name || "Seeker",
      email: user.email || "",
      picture: user.picture || "",
      provider: user.provider || "google",
      role: savedRole && ROLE_META[savedRole] ? savedRole : null,
      signedInAt: new Date().toISOString(),
    };
    saveJson(AUTH_KEY, session);

    if (session.role) {
      closeModal("gkdAuthModal");
      applyRoleToSite();
      const m = ROLE_META[session.role];
      toast(`Welcome back, ${session.name} (${m.en} Mode)`, `நல்வரவு, ${session.name} (${m.ta} நிலை)`);
    } else {
      // First-time sign-in: immediately ask the user for their role!
      openAuthModal("role", session);
    }
  }

  function selectUserRole(roleKey, redirectToWorkspace) {
    if (!ROLE_META[roleKey]) return;
    const sess = getSession() || {
      sub: "local-profile",
      name: "Guru Kula Member",
      email: "",
      picture: "",
      provider: "local",
    };
    sess.role = roleKey;
    saveJson(AUTH_KEY, sess);

    const roleMap = loadJson(USER_ROLES_KEY, {});
    const acctKey = (sess.sub || sess.email || sess.name || "member").toLowerCase();
    roleMap[acctKey] = roleKey;
    saveJson(USER_ROLES_KEY, roleMap);

    closeModal("gkdAuthModal");
    applyRoleToSite();
    const m = ROLE_META[roleKey];
    toast(`Switched to ${m.en} Mode`, `${m.ta} நிலைக்கு மாற்றப்பட்டது`);

    if (redirectToWorkspace) {
      const target = `${rootRel()}${m.path}`;
      if (!window.location.pathname.includes(m.path)) {
        window.location.href = target;
      }
    }
  }

  function signOut() {
    try { localStorage.removeItem(AUTH_KEY); } catch {}
    if (window.google && window.google.accounts && window.google.accounts.id) {
      try { window.google.accounts.id.disableAutoSelect(); } catch {}
    }
    applyRoleToSite();
    toast("Signed out · Returned to Default Admin Mode", "வெளியேறினீர்கள் · இயல்புநிலை நிர்வாக நிலை");
  }

  function loadGoogleGsi(cb) {
    if (window.google && window.google.accounts && window.google.accounts.id) {
      cb(true);
      return;
    }
    if (document.getElementById("gkdGsiScript")) {
      setTimeout(() => cb(Boolean(window.google && window.google.accounts)), 600);
      return;
    }
    const s = document.createElement("script");
    s.id = "gkdGsiScript";
    s.src = "https://accounts.google.com/gsi/client";
    s.async = true;
    s.defer = true;
    s.onload = () => cb(true);
    s.onerror = () => cb(false);
    document.head.appendChild(s);
  }

  function closeModal(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
  }

  function openAuthModal(step, pendingUser) {
    closeModal("gkdAuthModal");
    const sess = pendingUser || getSession();
    const mode = step === "role" ? "role" : "login";
    const clientId = getGoogleClientId();
    const currentRole = getActiveRole();

    const modal = document.createElement("div");
    modal.id = "gkdAuthModal";
    modal.className = "gkd-modal-backdrop no-print";

    if (mode === "role") {
      const cards = ["student", "parent", "teacher", "admin"]
        .map((rk) => {
          const m = ROLE_META[rk];
          const active = currentRole === rk ? " active" : "";
          return `
            <button type="button" class="gkd-role-pick-card${active}" data-pick-role="${rk}">
              <span class="gkd-role-pick-ico" style="color:${m.badge};border-color:${m.badge};">${m.icon}</span>
              <span class="gkd-role-pick-title">${bi(m.en, m.ta)}</span>
              <span class="gkd-role-pick-sub">${bi(m.descEn, m.descTa)}</span>
            </button>
          `;
        })
        .join("");

      modal.innerHTML = `
        <div class="gkd-modal-card gkd-modal-lg" role="dialog" aria-modal="true" aria-label="Choose Your Role">
          <button type="button" class="gkd-modal-close" data-close-modal="gkdAuthModal" aria-label="Close">✕</button>
          <div class="gkd-modal-eyebrow">☸ ${bi("Personalize Your Sanctuary", "உங்கள் பங்கைத் தேர்ந்தெடுக்கவும்")}</div>
          <h2 class="gkd-modal-title">
            ${sess && sess.name ? bi(`Welcome, ${esc(sess.name)}`, `நல்வரவு, ${esc(sess.name)}`) : bi("Select Your Role", "உங்கள் பங்கைத் தேர்வு செய்க")}
          </h2>
          <p class="gkd-modal-lead">
            ${bi("Choose how you are joining Guru Kula Desam. The website navigation, dashboard, and study tools will adapt immediately for your role.", "குரு குல தேசத்தில் நீங்கள் எவ்வாறு இணைகிறீர்கள் என்பதைத் தேர்ந்தெடுங்கள். அதற்கேற்ப முழு இணையதளமும் உங்களுக்காக வடிவமைக்கப்படும்.")}
          </p>
          <div class="gkd-role-pick-grid">${cards}</div>
          <div class="gkd-modal-foot-note">
            <label style="display:inline-flex;align-items:center;gap:8px;cursor:pointer;font-size:0.82rem;color:var(--ink-2);">
              <input type="checkbox" id="gkdRedirectAfterRole" checked>
              <span>${bi("Open my role workspace immediately after selecting", "தேர்ந்தெடுத்தவுடன் எனது பகுதிக்குச் செல்க")}</span>
            </label>
          </div>
        </div>
      `;

      modal.querySelectorAll("[data-pick-role]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const go = Boolean(modal.querySelector("#gkdRedirectAfterRole")?.checked);
          selectUserRole(btn.dataset.pickRole, go);
        });
      });
    } else {
      modal.innerHTML = `
        <div class="gkd-modal-card" role="dialog" aria-modal="true" aria-label="Sign in with Google">
          <button type="button" class="gkd-modal-close" data-close-modal="gkdAuthModal" aria-label="Close">✕</button>
          <div class="gkd-modal-eyebrow">☸ ${bi("Guru Kula Desam · Account", "குரு குல தேசம் · கணக்கு")}</div>
          <h2 class="gkd-modal-title">${bi("Sign in with Google", "Google மூலம் உள்நுழைக")}</h2>
          <p class="gkd-modal-lead">
            ${bi("Registration is completely optional — you can read, listen, and learn across the entire site without an account. Create an ID only if you would like to track your chapters, quizzes, and bookmarks.", "பதிவு செய்வது முழுமையாக விருப்பத்திற்குரியது — உள்நுழையாமலேயே தளத்தின் அனைத்துப் பாடங்களையும் படிக்கலாம். உங்கள் முன்னேற்றம் மற்றும் தேர்வுகளைச் சேமிக்க விரும்பினால் மட்டும் கணக்கு உருவாக்கலாம்.")}
          </p>

          <div id="gkdGsiBtnHost" class="gkd-gsi-host"></div>

          ${!clientId ? `
            <div class="gkd-oauth-notice">
              <strong>${bi("Google OAuth Client ID Ready to Connect", "Google OAuth Client ID இணைப்பு")}</strong>
              <p>${bi("To activate live one-click Google OAuth on gurukuladesam.org, paste your Google Web Client ID in Settings → Admin Google Sign-In Setup (Authorized JS Origin: https://gurukuladesam.org). Meanwhile, you can sign in below to test the full Role Onboarding experience immediately:", "நேரடி Google OAuth-ஐ இயக்க அமைப்புகள் → Google Client ID-ஐ உள்ளிடவும். இப்போதே கீழே உள்நுழைந்து பங்கு தேர்வைப் பயன்படுத்தலாம்:")}</p>
            </div>
          ` : `
            <div class="gkd-or-divider"><span>${bi("or continue with profile", "அல்லது சுயவிவரத்துடன் தொடரவும்")}</span></div>
          `}

          <form id="gkdProfileSignInForm" class="gkd-signin-form">
            <div class="vwa-field" style="margin-bottom:10px;">
              <label for="gkdLoginName">${bi("Full Name", "முழுப் பெயர்")}</label>
              <input id="gkdLoginName" type="text" required placeholder="${curLang() === "ta" ? "எ.கா. கார்த்திக் / அனன்யா" : curLang() === "hi" ? "उदा. कार्तिक / अनन्या" : curLang() === "te" ? "ఉదా. కార్తీక్ / అనన్య" : "e.g. Karthik / Ananya"}">
            </div>
            <div class="vwa-field" style="margin-bottom:14px;">
              <label for="gkdLoginEmail">${bi("Google Email", "Google மின்னஞ்சல்")}</label>
              <input id="gkdLoginEmail" type="email" required placeholder="name@gmail.com">
            </div>
            <button type="submit" class="vwa-btn vwa-btn-crimson" style="width:100%;">
              ${bi("Continue & Choose My Role →", "தொடர்ந்து எனது பங்கைத் தேர்ந்தெடு →")}
            </button>
          </form>

          <div class="gkd-modal-foot-note">
            <span>${bi("Sign in anytime to sync progress across devices.", "முன்னேற்றத்தைச் சேமிக்க எப்போது வேண்டுமானாலும் உள்நுழையலாம்.")}</span>
          </div>
        </div>
      `;

      if (clientId) {
        const host = modal.querySelector("#gkdGsiBtnHost");
        host.innerHTML = `<div style="font-size:0.8rem;color:var(--ink-muted);padding:6px 0;">${bi("Loading Google Sign-In…", "Google உள்நுழைவு ஏற்றப்படுகிறது…")}</div>`;
        loadGoogleGsi((ok) => {
          if (!ok || !window.google?.accounts?.id) {
            host.innerHTML = `<div class="gkd-oauth-notice">${bi("Google Identity script unavailable on this network. Use the profile sign-in below.", "Google சேவை இப்போது கிடைக்கவில்லை. கீழே உள்ள படிவத்தைப் பயன்படுத்தவும்.")}</div>`;
            return;
          }
          host.innerHTML = "";
          window.google.accounts.id.initialize({
            client_id: clientId,
            callback: (resp) => {
              const payload = decodeJwtPayload(resp && resp.credential);
              if (payload) {
                handleSignedInIdentity({
                  sub: payload.sub,
                  name: payload.name || payload.given_name || "Member",
                  email: payload.email || "",
                  picture: payload.picture || "",
                  provider: "google",
                });
              }
            },
          });
          window.google.accounts.id.renderButton(host, {
            type: "standard",
            theme: "filled_blue",
            size: "large",
            text: "signin_with",
            shape: "pill",
            width: 340,
          });
        });
      }

      modal.querySelector("#gkdProfileSignInForm")?.addEventListener("submit", (ev) => {
        ev.preventDefault();
        const name = (modal.querySelector("#gkdLoginName")?.value || "").trim();
        const email = (modal.querySelector("#gkdLoginEmail")?.value || "").trim();
        if (!name || !email) return;
        handleSignedInIdentity({
          sub: `google:${email.toLowerCase()}`,
          name,
          email,
          picture: "",
          provider: clientId ? "profile" : "google-preview",
        });
      });
    }

    modal.addEventListener("click", (ev) => {
      if (ev.target === modal || ev.target.closest("[data-close-modal='gkdAuthModal']")) {
        closeModal("gkdAuthModal");
      }
    });
    document.body.appendChild(modal);
  }

  /* ------------------------------------------------------------------------
     4. SETTINGS & PERSONALIZATION DRAWER + /settings/ PAGE
     ------------------------------------------------------------------------ */
  function renderSettingsContent(container, isFullPage) {
    if (!container) return;
    const p = getPrefs();
    const sess = getSession();
    const role = getActiveRole();
    const meta = ROLE_META[role] || ROLE_META.admin;
    const bookmarks = getBookmarks();
    const clientId = getGoogleClientId();
    const r = rootRel();

    const bmHtml = bookmarks.length
      ? bookmarks
          .map(
            (b, i) => `
          <div class="gkd-bm-row">
            <a href="${esc(b.url)}">${esc(b.title)}</a>
            <button type="button" class="gkd-bm-del" data-del-bm="${i}" title="Remove">✕</button>
          </div>`
          )
          .join("")
      : `<div style="font-size:0.82rem;color:var(--ink-muted);">${bi("No bookmarks saved yet. Click ☆ Bookmark on any book or page.", "இதுவரை பக்கங்கள் எதுவும் சேமிக்கப்படவில்லை.")}</div>`;

    container.innerHTML = `
      <div class="gkd-settings-sections ${isFullPage ? "is-page" : ""}">
        <!-- 1. Account & Role -->
        <section class="gkd-set-card">
          <h4>☸ ${bi("Account & Active Role", "கணக்கு & தற்போதைய பங்கு")}</h4>
          <div class="gkd-set-acct-row">
            <div>
              <strong>${sess ? esc(sess.name) : bi("Default Admin Mode", "இயல்புநிலை நிர்வாக நிலை")}</strong>
              <div style="font-size:0.8rem;color:var(--ink-muted);">
                ${sess ? esc(sess.email) : bi("Not signed in · Full Admin access active", "உள்நுழையவில்லை · நிர்வாக அணுகல்")} ·
                <span style="color:${meta.badge};font-weight:700;">${bi(meta.en, meta.ta)}</span>
              </div>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              ${sess
                ? `<button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" data-open-auth="role">${bi("Switch Role", "பங்கு மாற்று")}</button>
                   <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" id="gkdSetSignOut">${bi("Sign Out", "வெளியேறு")}</button>`
                : `<button type="button" class="vwa-btn vwa-btn-crimson vwa-btn-sm" data-open-auth="login">${bi("Sign in with Google", "Google உள்நுழைவு")}</button>`
              }
            </div>
          </div>
          ${role === "admin" ? `
            <div class="gkd-admin-oauth-box">
              <label for="gkdOauthClientIdInput"><strong>${bi("Google OAuth 2.0 Web Client ID (Admin)", "Google OAuth 2.0 Client ID (நிர்வாகம்)")}</strong></label>
              <div style="display:flex;gap:8px;margin-top:6px;">
                <input id="gkdOauthClientIdInput" type="text" value="${esc(clientId)}" placeholder="1234567890-xxxx.apps.googleusercontent.com" style="flex:1;padding:8px 10px;border:1px solid var(--border-strong);border-radius:8px;font-size:0.82rem;">
                <button type="button" class="vwa-btn vwa-btn-primary vwa-btn-sm" id="gkdSaveOauthId">${bi("Save", "சேமி")}</button>
              </div>
              <small style="display:block;margin-top:5px;color:var(--ink-muted);font-size:0.74rem;">
                ${bi("Add https://gurukuladesam.org under Authorized JavaScript origins in Google Cloud Console.", "Google Cloud Console-இல் https://gurukuladesam.org என்பதை Authorized JS Origin ஆகச் சேர்க்கவும்.")}
              </small>
            </div>
          ` : ""}
        </section>

        <!-- 2. Appearance & Sacred Mandala -->
        <section class="gkd-set-card">
          <h4>✦ ${bi("Appearance & Sacred Visuals", "தோற்றம் & புனித வடிவமைப்பு")}</h4>
          <div class="gkd-set-row">
            <label>${bi("Surface Theme", "வண்ணத் தீம்")}</label>
            <div class="gkd-seg-group">
              <button type="button" class="gkd-seg-btn ${p.theme === "marble" ? "active" : ""}" data-pref-key="theme" data-pref-val="marble">${bi("Sacred Marble", "பளிங்கு வெண்மை")}</button>
              <button type="button" class="gkd-seg-btn ${p.theme === "dusk" ? "active" : ""}" data-pref-key="theme" data-pref-val="dusk">${bi("Temple Dusk", "அந்தி ஒளி")}</button>
              <button type="button" class="gkd-seg-btn ${p.theme === "night" ? "active" : ""}" data-pref-key="theme" data-pref-val="night">${bi("Sanctum Night", "இரவுக் கருவறை")}</button>
            </div>
          </div>
          <div class="gkd-set-row">
            <label>${bi("Chakra Mandala Background", "சக்கர மண்டலப் பின்னணி")}</label>
            <div class="gkd-seg-group">
              <button type="button" class="gkd-seg-btn ${p.mandala === "subtle" ? "active" : ""}" data-pref-key="mandala" data-pref-val="subtle">${bi("Subtle", "மென்மை")}</button>
              <button type="button" class="gkd-seg-btn ${p.mandala === "luminous" ? "active" : ""}" data-pref-key="mandala" data-pref-val="luminous">${bi("Luminous", "ஒளிரும்")}</button>
              <button type="button" class="gkd-seg-btn ${p.mandala === "off" ? "active" : ""}" data-pref-key="mandala" data-pref-val="off">${bi("Off", "நிறுத்து")}</button>
            </div>
          </div>
          <div class="gkd-set-row">
            <label>${bi("Reduced Motion (Accessibility)", "குறைந்த அசைவு (எளிமை)")}</label>
            <button type="button" class="gkd-seg-btn ${p.reducedMotion ? "active" : ""}" id="gkdToggleMotion">
              ${p.reducedMotion ? bi("Enabled", "இயக்கத்தில்") : bi("Standard Animations", "வழக்கமான அசைவு")}
            </button>
          </div>
        </section>

        <!-- 3. Reading & Language Personalization -->
        <section class="gkd-set-card">
          <h4>ॐ ${bi("Language, Typography & Study Goal", "மொழி, எழுத்துரு & இலக்கு")}</h4>
          <div class="gkd-set-row">
            <label>${bi("Site Language (4 Languages)", "தள மொழி (4 மொழிகள்)")}</label>
            <div class="gkd-seg-group">
              ${[
                ["en", "English"],
                ["ta", "தமிழ்"],
                ["hi", "हिन्दी"],
                ["te", "తెలుగు"],
              ]
                .map(
                  ([code, lbl]) =>
                    `<button type="button" class="gkd-seg-btn ${(document.documentElement.dataset.lang || "en") === code ? "active" : ""}" data-settings-lang="${code}">${lbl}</button>`
                )
                .join("")}
            </div>
          </div>
          <div class="gkd-set-row">
            <label>${bi("Text Size", "எழுத்து அளவு")}</label>
            <div class="gkd-seg-group">
              ${["92", "100", "110", "120"]
                .map(
                  (sz) =>
                    `<button type="button" class="gkd-seg-btn ${String(p.fontScale) === sz ? "active" : ""}" data-pref-key="fontScale" data-pref-val="${sz}">${sz}%</button>`
                )
                .join("")}
            </div>
          </div>
          <div class="gkd-set-row">
            <label>${bi("Tamil Script Style", "தமிழ் எழுத்துரு பாணி")}</label>
            <div class="gkd-seg-group">
              <button type="button" class="gkd-seg-btn ${p.tamilFont === "historic" ? "active" : ""}" data-pref-key="tamilFont" data-pref-val="historic">${bi("Historic Engraved", "மரபுச் செதுக்கல்")}</button>
              <button type="button" class="gkd-seg-btn ${p.tamilFont === "clean" ? "active" : ""}" data-pref-key="tamilFont" data-pref-val="clean">${bi("Clean Sans", "நவீன எளிமை")}</button>
            </div>
          </div>
          <div class="gkd-set-row">
            <label>${bi("Daily Study Rhythm", "தினசரி படிப்பு இலக்கு")}</label>
            <div class="gkd-seg-group">
              ${[15, 30, 45, 60]
                .map(
                  (m) =>
                    `<button type="button" class="gkd-seg-btn ${Number(p.dailyGoalMin) === m ? "active" : ""}" data-pref-key="dailyGoalMin" data-pref-val="${m}">${m} ${bi("min", "நிமி")}</button>`
                )
                .join("")}
            </div>
          </div>
        </section>

        <!-- 4. Bookmarks & Personal Data Backup -->
        <section class="gkd-set-card">
          <h4>★ ${bi(`Saved Bookmarks (${bookmarks.length})`, `சேமித்த பக்கங்கள் (${bookmarks.length})`)}</h4>
          <div class="gkd-bm-list">${bmHtml}</div>
          <div class="gkd-set-backup-bar">
            <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" id="gkdExportDataBtn">↓ ${bi("Export Personal Backup", "தரவு காப்புப் பதிவிறக்கம்")}</button>
            <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" id="gkdResetPrefsBtn">↺ ${bi("Reset Appearance", "அமைப்புகளை மீட்டமை")}</button>
            ${!isFullPage ? `<a class="vwa-btn vwa-btn-primary vwa-btn-sm" href="${r}/settings/">${bi("Full Settings Page →", "முழு அமைப்புகள் பக்கம் →")}</a>` : ""}
          </div>
        </section>
      </div>
    `;

    container.querySelectorAll("[data-settings-lang]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const code = btn.dataset.settingsLang;
        if (window.VWA_SET_LANG) window.VWA_SET_LANG(code);
        else {
          document.documentElement.dataset.lang = code;
          document.documentElement.lang = code;
          try { localStorage.setItem("vwa_lang_v5", code); } catch {}
        }
        renderSettingsContent(container, isFullPage);
        toast("Language updated", "மொழி மாற்றப்பட்டது");
      });
    });

    container.querySelectorAll("[data-pref-key]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const next = getPrefs();
        const k = btn.dataset.prefKey;
        const v = k === "dailyGoalMin" ? Number(btn.dataset.prefVal) : btn.dataset.prefVal;
        next[k] = v;
        saveJson(PREFS_KEY, next);
        applyPrefs();
        renderSettingsContent(container, isFullPage);
        toast("Personalization updated", "தனிப்பயனாக்கம் சேமிக்கப்பட்டது");
      });
    });

    container.querySelector("#gkdToggleMotion")?.addEventListener("click", () => {
      const next = getPrefs();
      next.reducedMotion = !next.reducedMotion;
      saveJson(PREFS_KEY, next);
      applyPrefs();
      renderSettingsContent(container, isFullPage);
    });

    container.querySelector("#gkdSaveOauthId")?.addEventListener("click", () => {
      const val = (container.querySelector("#gkdOauthClientIdInput")?.value || "").trim();
      try {
        if (val) localStorage.setItem(OAUTH_OVERRIDE_KEY, val);
        else localStorage.removeItem(OAUTH_OVERRIDE_KEY);
      } catch {}
      toast("Google OAuth Client ID saved", "Google OAuth Client ID சேமிக்கப்பட்டது");
    });

    container.querySelector("#gkdSetSignOut")?.addEventListener("click", () => {
      signOut();
      renderSettingsContent(container, isFullPage);
    });

    container.querySelectorAll("[data-del-bm]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.dataset.delBm);
        const list = getBookmarks();
        list.splice(idx, 1);
        saveJson(BOOKMARKS_KEY, list);
        renderHeaderAccountUI();
        renderSettingsContent(container, isFullPage);
      });
    });

    container.querySelector("#gkdExportDataBtn")?.addEventListener("click", () => {
      const bundle = {
        exportedAt: new Date().toISOString(),
        site: "https://gurukuladesam.org",
        session: getSession(),
        preferences: getPrefs(),
        bookmarks: getBookmarks(),
        lms: loadJson("gkd_univ_lms_v2", {}),
        badges: loadJson("vwa_badges_v1", {}),
        studyPlans: loadJson("vwa_custom_plans_v4", {}),
      };
      const blob = new Blob([JSON.stringify(bundle, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `gurukuladesam-backup-${new Date().toISOString().slice(0, 10)}.json`;
      a.click();
      toast("Personal backup downloaded", "உங்கள் தரவு காப்புப் பதிவிறக்கம் செய்யப்பட்டது");
    });

    container.querySelector("#gkdResetPrefsBtn")?.addEventListener("click", () => {
      saveJson(PREFS_KEY, DEFAULT_PREFS);
      applyPrefs();
      renderSettingsContent(container, isFullPage);
      toast("Appearance reset to Sacred Marble defaults", "தோற்றம் இயல்புநிலைக்கு மீட்டமைக்கப்பட்டது");
    });
  }

  function openSettingsDrawer() {
    closeModal("gkdSettingsDrawer");
    const backdrop = document.createElement("div");
    backdrop.id = "gkdSettingsDrawer";
    backdrop.className = "gkd-drawer-backdrop no-print";
    backdrop.innerHTML = `
      <aside class="gkd-settings-drawer" role="dialog" aria-modal="true" aria-label="Settings and Personalization">
        <div class="gkd-drawer-head">
          <div>
            <div style="font-size:0.7rem;font-weight:700;letter-spacing:0.12em;text-transform:uppercase;color:#E8C266;">☸ ${bi("Personalize", "தனிப்பயனாக்கம்")}</div>
            <h3 style="margin:2px 0 0;font-family:var(--font-display);font-size:1.2rem;color:#FFF;">${bi("Settings & Preferences", "அமைப்புகள் & விருப்பங்கள்")}</h3>
          </div>
          <button type="button" class="gkd-modal-close" style="position:static;" data-close-drawer>✕</button>
        </div>
        <div class="gkd-drawer-body" id="gkdSettingsDrawerBody"></div>
      </aside>
    `;
    backdrop.addEventListener("click", (ev) => {
      if (ev.target === backdrop || ev.target.closest("[data-close-drawer]")) {
        closeModal("gkdSettingsDrawer");
      }
    });
    document.body.appendChild(backdrop);
    renderSettingsContent(backdrop.querySelector("#gkdSettingsDrawerBody"), false);
  }

  /* ------------------------------------------------------------------------
     5. BOOKMARKS HELPER
     ------------------------------------------------------------------------ */
  function isCurrentPageBookmarked() {
    const url = window.location.pathname + window.location.search;
    return getBookmarks().some((b) => b.url === url);
  }

  function toggleCurrentBookmark() {
    const url = window.location.pathname + window.location.search;
    const list = getBookmarks();
    const idx = list.findIndex((b) => b.url === url);
    if (idx >= 0) {
      list.splice(idx, 1);
      saveJson(BOOKMARKS_KEY, list);
      toast("Removed from Bookmarks", "சேமிப்பிலிருந்து நீக்கப்பட்டது");
    } else {
      const h1 = document.querySelector("h1");
      const title = (h1 ? h1.textContent.trim() : document.title).slice(0, 90);
      list.unshift({ url, title, savedAt: new Date().toISOString() });
      saveJson(BOOKMARKS_KEY, list.slice(0, 80));
      toast("Saved to Bookmarks", "பக்கம் சேமிக்கப்பட்டது");
    }
    renderHeaderAccountUI();
  }

  /* ------------------------------------------------------------------------
     6. GLOBAL SITE SEARCH MODAL (Cmd+K / Ctrl+K)
     ------------------------------------------------------------------------ */
  async function loadSearchIndex() {
    if (searchCache) return searchCache;
    const r = rootRel();
    const items = [
      { kind: "Page", title: "Academy — 7-Level Progression", ta: "கழகம் — 7-நிலை பயணம்", url: `${r}/levels/` },
      { kind: "Page", title: "School — All Indian Boards (CBSE, Samacheer, ICSE)", ta: "பள்ளி — அனைத்து இந்திய வாரியங்கள்", url: `${r}/boards/` },
      { kind: "Page", title: "Counseling — 40 Life & Recovery Mini-Books", ta: "ஆலோசனை — 40 வாழ்வியல் சிறுநூல்கள்", url: `${r}/courses/` },
      { kind: "Page", title: "Books — 82-Book Sacred Library", ta: "நூல்கள் — 82 வேத பாடநூல்கள்", url: `${r}/books/` },
      { kind: "Page", title: "Videos — Episode Series & Playlists", ta: "காணொளிகள் — தொடர்கள் & தொகுப்புகள்", url: `${r}/videos/` },
      { kind: "Page", title: "Music — Sacred Tamil Albums & Continuous Audio", ta: "இசை — பக்திப் பாடல் ஆல்பங்கள்", url: `${r}/audio/` },
      { kind: "Page", title: "Child & Learner Assessment", ta: "மாணவர் திறன் மதிப்பீடு", url: `${r}/assessment/` },
      { kind: "Page", title: "Classes & Live Q&A", ta: "வகுப்புகள் & நேரலை Q&A", url: `${r}/classroom/` },
      { kind: "Page", title: "Gurukulam Web Book Reader", ta: "குருகுல வலை வாசிப்பகம்", url: `${r}/reader/?book=1&ch=1` },
      { kind: "Page", title: "Settings & Personalization", ta: "அமைப்புகள் & தனிப்பயனாக்கம்", url: `${r}/settings/` },
    ];
    try {
      const res = await fetch(`${r}/data/catalog.json`);
      const cat = await res.json();
      (cat.books || []).forEach((b) => {
        items.push({
          kind: `Book ${b.key}`,
          title: b.title_en || b.title_ta,
          ta: b.title_ta || "",
          url: `${r}/books/${b.slug}/`,
        });
      });
    } catch {}
    try {
      const res2 = await fetch(`${r}/data/character_courses.json?v=10.0`);
      const cc = await res2.json();
      (cc.courses || []).forEach((c) => {
        items.push({
          kind: "Counseling",
          title: c.title_en || c.title || "",
          ta: c.title_ta || "",
          url: `${r}/courses/${c.slug || c.id}/`,
        });
      });
    } catch {}
    searchCache = items;
    return items;
  }

  function openSearchModal() {
    closeModal("gkdSearchModal");
    const modal = document.createElement("div");
    modal.id = "gkdSearchModal";
    modal.className = "gkd-modal-backdrop no-print";
    modal.innerHTML = `
      <div class="gkd-modal-card gkd-search-card" role="dialog" aria-modal="true" aria-label="Search Guru Kula Desam">
        <div class="gkd-search-input-row">
          <span style="color:#E0AE38;font-size:1.1rem;">⌕</span>
          <input id="gkdGlobalSearchInput" type="search" autocomplete="off" placeholder="${curLang() === "ta" ? "82 நூல்கள், 40 ஆலோசனைகள், பள்ளி, இசை தேடுங்கள்…" : curLang() === "hi" ? "82 पुस्तकें, 40 परामर्श पाठ्यक्रम, बोर्ड, वीडियो, संगीत खोजें…" : curLang() === "te" ? "82 పుస్తకాలు, 40 కౌన్సెలింగ్ కోర్సులు, బోర్డులు, సంగీతం వెతకండి…" : "Search 82 books, 40 counseling programs, boards, media, music…"}">
          <kbd>ESC</kbd>
        </div>
        <div id="gkdGlobalSearchResults" class="gkd-search-results">
          <div style="padding:18px;text-align:center;color:var(--ink-muted);font-size:0.85rem;">${bi("Loading library index…", "நூலக அட்டவணை ஏற்றப்படுகிறது…")}</div>
        </div>
      </div>
    `;
    modal.addEventListener("click", (ev) => {
      if (ev.target === modal) closeModal("gkdSearchModal");
    });
    document.body.appendChild(modal);

    const inp = modal.querySelector("#gkdGlobalSearchInput");
    const out = modal.querySelector("#gkdGlobalSearchResults");
    inp.focus();

    const renderList = (items, q) => {
      const query = (q || "").trim().toLowerCase();
      const hits = query
        ? items.filter((it) => `${it.kind} ${it.title} ${it.ta}`.toLowerCase().includes(query)).slice(0, 14)
        : items.slice(0, 10);
      if (!hits.length) {
        out.innerHTML = `<div style="padding:20px;text-align:center;color:var(--ink-muted);font-size:0.86rem;">${bi("No matching books or pages found.", "பொருந்தும் நூல்கள் அல்லது பக்கங்கள் இல்லை.")}</div>`;
        return;
      }
      out.innerHTML = hits
        .map(
          (it) => `
          <a class="gkd-search-hit" href="${esc(it.url)}">
            <span class="gkd-search-kind">${esc(it.kind)}</span>
            <span class="gkd-search-main">
              <strong>${esc(isTa() && it.ta ? it.ta : it.title)}</strong>
              ${it.ta && !isTa() ? `<small>${esc(it.ta)}</small>` : it.title && isTa() ? `<small>${esc(it.title)}</small>` : ""}
            </span>
            <span style="color:#B91C1C;font-weight:700;">→</span>
          </a>`
        )
        .join("");
    };

    loadSearchIndex().then((items) => {
      renderList(items, inp.value);
      inp.addEventListener("input", () => renderList(items, inp.value));
    });
  }

  /* ------------------------------------------------------------------------
     7. STANDARD UX: READING PROGRESS BAR + BACK-TO-TOP BUTTON
     ------------------------------------------------------------------------ */
  function initStandardUX() {
    if (!document.getElementById("gkdReadProgress")) {
      const bar = document.createElement("div");
      bar.id = "gkdReadProgress";
      bar.className = "gkd-read-progress no-print";
      document.body.appendChild(bar);
    }
    if (!document.getElementById("gkdBackToTop")) {
      const btn = document.createElement("button");
      btn.id = "gkdBackToTop";
      btn.type = "button";
      btn.className = "gkd-back-top no-print";
      btn.setAttribute("aria-label", "Back to top");
      btn.innerHTML = "↑";
      btn.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
      document.body.appendChild(btn);
    }
    if (!window.__GKD_SCROLL_UX_BOUND__) {
      window.__GKD_SCROLL_UX_BOUND__ = true;
      window.addEventListener(
        "scroll",
        () => {
          const docH = document.documentElement.scrollHeight - window.innerHeight;
          const pct = docH > 0 ? Math.min(100, Math.max(0, (window.scrollY / docH) * 100)) : 0;
          const bar = document.getElementById("gkdReadProgress");
          if (bar) bar.style.width = `${pct}%`;
          const topBtn = document.getElementById("gkdBackToTop");
          if (topBtn) topBtn.classList.toggle("visible", window.scrollY > 420);
        },
        { passive: true }
      );
    }
  }

  /* ------------------------------------------------------------------------
     8. GLOBAL DELEGATED EVENTS & BOOTSTRAP
     ------------------------------------------------------------------------ */
  function bindGlobalEvents() {
    if (window.__GKD_AUTH_EVENTS_BOUND__) return;
    window.__GKD_AUTH_EVENTS_BOUND__ = true;

    document.addEventListener("click", (ev) => {
      const authBtn = ev.target.closest("[data-open-auth]");
      if (authBtn) {
        ev.preventDefault();
        openAuthModal(authBtn.dataset.openAuth);
        return;
      }
      if (ev.target.closest("[data-open-settings]")) {
        ev.preventDefault();
        openSettingsDrawer();
        return;
      }
      if (ev.target.closest("[data-open-search]")) {
        ev.preventDefault();
        openSearchModal();
        return;
      }
      if (ev.target.closest("[data-bookmark-toggle]")) {
        ev.preventDefault();
        toggleCurrentBookmark();
        return;
      }
      // Close account menu when clicking outside
      const acctWrap = document.getElementById("gkdAcctWrap");
      if (acctWrap && !ev.target.closest("#gkdAcctWrap")) {
        acctWrap.classList.remove("open");
      }
    });

    document.addEventListener("keydown", (ev) => {
      if ((ev.metaKey || ev.ctrlKey) && ev.key.toLowerCase() === "k") {
        ev.preventDefault();
        openSearchModal();
      } else if (ev.key === "Escape") {
        closeModal("gkdAuthModal");
        closeModal("gkdSettingsDrawer");
        closeModal("gkdSearchModal");
        document.getElementById("gkdAcctWrap")?.classList.remove("open");
      }
    });

    const refreshAuthUI = () => {
      renderHeaderAccountUI();
      if (document.getElementById("gkdSettingsPageMount")) {
        renderSettingsContent(document.getElementById("gkdSettingsPageMount"), true);
      }
    };
    window.addEventListener("vwa:lang-changed", refreshAuthUI);
    window.addEventListener("vwa:i18n-ready", refreshAuthUI);
  }

  async function boot() {
    applyPrefs();
    bindGlobalEvents();
    initStandardUX();

    try {
      const res = await fetch(`${rootRel()}/data/auth_config.json?v=9.1`);
      if (res.ok) authConfig = { ...authConfig, ...(await res.json()) };
    } catch {}

    applyRoleToSite();
  }

  window.GkdAuth = {
    boot,
    openLogin: () => openAuthModal("login"),
    openRolePicker: () => openAuthModal("role"),
    openSettings: openSettingsDrawer,
    openSearch: openSearchModal,
    signOut,
    getRole: getActiveRole,
    getSession,
    toggleBookmark: toggleCurrentBookmark,
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
