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

    const initials = sess && sess.name
      ? sess.name.trim().split(/\s+/).slice(0, 2).map((w) => w[0]).join("").toUpperCase()
      : "";

    const vectorAvatarSvg = `
      <span class="gkd-acct-svg-avatar" aria-hidden="true">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="8.2" r="3.6"></circle>
          <path d="M5.2 19.4c1.3-3.1 3.7-4.8 6.8-4.8s5.5 1.7 6.8 4.8"></path>
        </svg>
        ${initials ? `<span class="gkd-acct-initials-badge">${esc(initials)}</span>` : ""}
      </span>`;

    const avatarHtml = vectorAvatarSvg;
    const deityPickerHtml = "";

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
        4-Language + Bidirectional Indic↔English Transliteration +
        Min-3-Char Guessing + Phonetic & Damerau-Levenshtein Fuzzy Recovery
     ------------------------------------------------------------------------ */
  const TA_VOWELS = {
    "அ": "a", "ஆ": "aa", "இ": "i", "ஈ": "ii", "உ": "u", "ஊ": "uu",
    "எ": "e", "ஏ": "ee", "ஐ": "ai", "ஒ": "o", "ஓ": "oo", "ஔ": "au", "ஃ": "h",
  };
  const TA_MATRAS = {
    "ா": "aa", "ி": "i", "ீ": "ii", "ு": "u", "ூ": "uu",
    "ெ": "e", "ே": "ee", "ை": "ai", "ொ": "o", "ோ": "oo", "ௌ": "au",
  };
  const TA_CONS = {
    "க": "k", "ங": "ng", "ச": "ch", "ஜ": "j", "ஞ": "ny", "ட": "t", "ண": "n",
    "த": "th", "ந": "n", "ன": "n", "ப": "p", "ம": "m", "ய": "y", "ர": "r",
    "ற": "r", "ல": "l", "ள": "l", "ழ": "zh", "வ": "v", "ஶ": "sh", "ஷ": "sh",
    "ஸ": "s", "ஹ": "h",
  };
  const HI_VOWELS = {
    "अ": "a", "आ": "aa", "इ": "i", "ई": "ii", "उ": "u", "ऊ": "uu",
    "ऋ": "ri", "ॠ": "ri", "ऌ": "li", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au",
    "ऑ": "o", "ॲ": "a", "ऍ": "e",
  };
  const HI_MATRAS = {
    "ा": "aa", "ि": "i", "ी": "ii", "ु": "u", "ू": "uu",
    "ृ": "ri", "ॄ": "ri", "े": "e", "ै": "ai", "ो": "o", "ौ": "au",
    "ॉ": "o", "ॅ": "a",
  };
  const HI_CONS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "ng",
    "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "ny",
    "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n",
    "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m",
    "य": "y", "र": "r", "ल": "l", "ळ": "l", "व": "v",
    "श": "sh", "ष": "sh", "स": "s", "ह": "h",
    "क़": "q", "ख़": "kh", "ग़": "gh", "ज़": "z", "ड़": "r", "ढ़": "rh", "फ़": "f",
  };
  const TE_VOWELS = {
    "అ": "a", "ఆ": "aa", "ఇ": "i", "ఈ": "ii", "ఉ": "u", "ఊ": "uu",
    "ఋ": "ri", "ౠ": "ri", "ఎ": "e", "ఏ": "ee", "ఐ": "ai", "ఒ": "o", "ఓ": "oo", "ఔ": "au",
  };
  const TE_MATRAS = {
    "ా": "aa", "ి": "i", "ీ": "ii", "ు": "u", "ూ": "uu",
    "ృ": "ri", "ౄ": "ri", "ె": "e", "ే": "ee", "ై": "ai", "ొ": "o", "ో": "oo", "ౌ": "au",
  };
  const TE_CONS = {
    "క": "k", "ఖ": "kh", "గ": "g", "ఘ": "gh", "ఙ": "ng",
    "చ": "ch", "ఛ": "chh", "జ": "j", "ఝ": "jh", "ఞ": "ny",
    "ట": "t", "ఠ": "th", "డ": "d", "ఢ": "dh", "ణ": "n",
    "త": "t", "థ": "th", "ద": "d", "ధ": "dh", "న": "n",
    "ప": "p", "ఫ": "ph", "బ": "b", "భ": "bh", "మ": "m",
    "య": "y", "ర": "r", "ఱ": "r", "ల": "l", "ళ": "l", "వ": "v",
    "శ": "sh", "ష": "sh", "స": "s", "హ": "h",
  };
  const INDIC_RE = /[\u0900-\u097F\u0B80-\u0BFF\u0C00-\u0C7F]/;

  function indicToLatin(input) {
    if (!input) return "";
    const s = String(input);
    if (!INDIC_RE.test(s)) return s;
    const out = [];
    for (let i = 0; i < s.length; i++) {
      const ch = s[i];
      const next = s[i + 1] || "";
      const next2 = s[i + 2] || "";
      // Tamil
      if (TA_CONS[ch]) {
        if (ch === "க" && next === "்" && next2 === "ஷ") {
          out.push("ksh");
          i += 1;
          continue;
        }
        const base = TA_CONS[ch];
        if (next === "்") {
          out.push(base);
          i += 1;
        } else if (TA_MATRAS[next]) {
          out.push(base + TA_MATRAS[next]);
          i += 1;
        } else {
          out.push(base + "a");
        }
        continue;
      }
      if (TA_VOWELS[ch]) { out.push(TA_VOWELS[ch]); continue; }
      if (TA_MATRAS[ch]) { out.push(TA_MATRAS[ch]); continue; }
      if (ch === "்") continue;
      // Devanagari (Hindi / Sanskrit)
      if (HI_CONS[ch]) {
        let base = HI_CONS[ch];
        let step = 0;
        if (next === "़") {
          const combo = ch + next;
          if (HI_CONS[combo]) base = HI_CONS[combo];
          step = 1;
        }
        const nx = s[i + 1 + step] || "";
        if (nx === "्") {
          out.push(base);
          i += 1 + step;
        } else if (HI_MATRAS[nx]) {
          out.push(base + HI_MATRAS[nx]);
          i += 1 + step;
        } else {
          out.push(base + "a");
          i += step;
        }
        continue;
      }
      if (HI_VOWELS[ch]) { out.push(HI_VOWELS[ch]); continue; }
      if (HI_MATRAS[ch]) { out.push(HI_MATRAS[ch]); continue; }
      if (ch === "ं" || ch === "ँ") {
        out.push(/[पफबभम]/.test(next) ? "m" : "n");
        continue;
      }
      if (ch === "ः") { out.push("h"); continue; }
      if (ch === "्" || ch === "़") continue;
      // Telugu
      if (TE_CONS[ch]) {
        const base = TE_CONS[ch];
        if (next === "్") {
          out.push(base);
          i += 1;
        } else if (TE_MATRAS[next]) {
          out.push(base + TE_MATRAS[next]);
          i += 1;
        } else {
          out.push(base + "a");
        }
        continue;
      }
      if (TE_VOWELS[ch]) { out.push(TE_VOWELS[ch]); continue; }
      if (TE_MATRAS[ch]) { out.push(TE_MATRAS[ch]); continue; }
      if (ch === "ం") {
        out.push(/[పఫబభమ]/.test(next) ? "m" : "n");
        continue;
      }
      if (ch === "ః") { out.push("h"); continue; }
      if (ch === "్") continue;
      out.push(ch);
    }
    return out.join("");
  }

  function stripToLatinClean(str) {
    return indicToLatin(String(str || ""))
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, " ")
      .replace(/\s+/g, " ")
      .trim();
  }

  function phoneticWord(w) {
    if (!w) return "";
    let p = w
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .replace(/[^a-z0-9]/g, "");
    if (!p) return "";
    p = p
      .replace(/ksh/g, "ks")
      .replace(/chh/g, "c")
      .replace(/ch/g, "c")
      .replace(/sh/g, "s")
      .replace(/zh/g, "l")
      .replace(/ph/g, "p")
      .replace(/f/g, "p")
      .replace(/bh/g, "p")
      .replace(/gh/g, "k")
      .replace(/kh/g, "k")
      .replace(/dh/g, "t")
      .replace(/th/g, "t")
      .replace(/jh/g, "j")
      .replace(/rh/g, "r")
      .replace(/lh/g, "l")
      .replace(/nh/g, "n")
      .replace(/ng/g, "n")
      .replace(/ny/g, "n")
      .replace(/gn/g, "n")
      .replace(/g/g, "k")
      .replace(/d/g, "t")
      .replace(/b/g, "p")
      .replace(/w/g, "v")
      .replace(/z/g, "s")
      .replace(/q/g, "k")
      .replace(/x/g, "ks")
      .replace(/c/g, "s")
      .replace(/aa/g, "a")
      .replace(/ee/g, "i")
      .replace(/ii/g, "i")
      .replace(/oo/g, "u")
      .replace(/uu/g, "u")
      .replace(/ai/g, "e")
      .replace(/au/g, "o")
      .replace(/ou/g, "o")
      .replace(/y/g, "i")
      .replace(/ri/g, "r")
      .replace(/(.)\1+/g, "$1");
    // Mild trailing schwa / Tamil-Sanskrit -am/-an normalization (purana <-> puranam, mahabharata <-> mahabharatam)
    if (p.length >= 6 && p.endsWith("am")) p = p.slice(0, -2);
    else if (p.length >= 5 && p.endsWith("a")) p = p.slice(0, -1);
    return p;
  }

  function phoneticText(str) {
    const clean = stripToLatinClean(str);
    if (!clean) return "";
    return clean.split(" ").map(phoneticWord).filter(Boolean).join(" ");
  }

  function consonantSkel(pw) {
    if (!pw) return "";
    // Keep initial vowel marker lightly so "upanishad" vs "araneri" vs "kaivalya" stay sharper
    const s = pw.replace(/[aeiou]/g, "").replace(/(.)\1+/g, "$1");
    return s || pw;
  }

  // Reusable flat buffers for zero-GC bounded Damerau-Levenshtein
  let _dlPrev2 = new Int32Array(64);
  let _dlPrev1 = new Int32Array(64);
  let _dlCurr = new Int32Array(64);

  function damerau(a, b, maxD) {
    const la = a.length;
    const lb = b.length;
    if (Math.abs(la - lb) > maxD) return maxD + 1;
    if (la === 0) return lb;
    if (lb === 0) return la;
    if (lb + 2 > _dlCurr.length) {
      const sz = Math.max(lb + 16, _dlCurr.length * 2);
      _dlPrev2 = new Int32Array(sz);
      _dlPrev1 = new Int32Array(sz);
      _dlCurr = new Int32Array(sz);
    }
    let prev2 = _dlPrev2;
    let prev1 = _dlPrev1;
    let curr = _dlCurr;
    for (let j = 0; j <= lb; j++) prev1[j] = j;
    for (let i = 1; i <= la; i++) {
      curr[0] = i;
      let rowMin = i;
      const ai = a.charCodeAt(i - 1);
      const ai2 = i > 1 ? a.charCodeAt(i - 2) : -1;
      for (let j = 1; j <= lb; j++) {
        const bj = b.charCodeAt(j - 1);
        const cost = ai === bj ? 0 : 1;
        let v = prev1[j] + 1;
        const ins = curr[j - 1] + 1;
        if (ins < v) v = ins;
        const sub = prev1[j - 1] + cost;
        if (sub < v) v = sub;
        if (i > 1 && j > 1 && ai === b.charCodeAt(j - 2) && ai2 === bj) {
          const tr = prev2[j - 2] + 1;
          if (tr < v) v = tr;
        }
        curr[j] = v;
        if (v < rowMin) rowMin = v;
      }
      if (rowMin > maxD) return maxD + 1;
      const tmp = prev2;
      prev2 = prev1;
      prev1 = curr;
      curr = tmp;
    }
    return prev1[lb];
  }

  function indexSearchItem(raw) {
    const texts = [
      raw.kind, raw.key, raw.slug, raw.title_en, raw.short_en,
      raw.title_ta, raw.title_hi, raw.short_hi, raw.title_te, raw.short_te,
      raw.tier, raw.tier_ta, raw.series, raw.extra,
    ].filter(Boolean);
    const titleTexts = [
      raw.title_en, raw.short_en, raw.title_ta,
      raw.title_hi, raw.short_hi, raw.title_te, raw.short_te,
      raw.slug ? String(raw.slug).replace(/-/g, " ") : "",
    ].filter(Boolean);

    const rawLower = texts.join(" ").toLowerCase();
    const latinTitle = titleTexts.map(stripToLatinClean).filter(Boolean).join(" ");
    const latinAll = texts.map(stripToLatinClean).filter(Boolean).join(" ");
    const phTitle = titleTexts.map(phoneticText).filter(Boolean).join(" ");
    const phAll = texts.map(phoneticText).filter(Boolean).join(" ");

    const seenTok = new Set();
    const titleTokens = [];
    const pushTok = (tok) => {
      if (!tok || tok.length < 3 || tok.length > 26 || seenTok.has(tok)) return;
      seenTok.add(tok);
      const ph = phoneticWord(tok);
      if (ph.length >= 3) {
        titleTokens.push({ raw: tok, ph, sk: consonantSkel(ph), ch0: ph.charCodeAt(0) });
      }
    };
    latinTitle.split(" ").forEach(pushTok);

    return Object.assign({}, raw, {
      _rawLower: rawLower,
      _latinTitle: latinTitle,
      _latinAll: latinAll,
      _phTitle: phTitle,
      _phAll: phAll,
      _phCompact: phTitle.replace(/\s+/g, ""),
      _tokens: titleTokens,
    });
  }

  function runSmartSearch(items, rawQuery) {
    const qRaw = String(rawQuery || "").trim();
    if (qRaw.length < 3) {
      return { state: "too_short", needed: 3 - qRaw.length, exact: [], fuzzy: [] };
    }
    const qLower = qRaw.toLowerCase();
    const qHasIndic = INDIC_RE.test(qRaw);
    const qLatin = stripToLatinClean(qRaw);
    const qPh = phoneticText(qRaw);
    const qWords = qLatin.split(" ").filter((w) => w.length >= 2);
    const qPhWords = qPh.split(" ").filter((w) => w.length >= 2);
    const qPhCompact = qPh.replace(/\s+/g, "");

    const exact = [];
    const fuzzy = [];

    for (let i = 0; i < items.length; i++) {
      const it = items[i];
      let score = 0;
      let matchType = "";

      const rawTitleStr = `${it.title_en || ""} ${it.title_ta || ""} ${it.title_hi || ""} ${it.title_te || ""} ${it.short_en || ""}`.toLowerCase();

      // 1. Direct script / English substring match
      if (rawTitleStr.includes(qLower)) {
        score = 1200 + (rawTitleStr.startsWith(qLower) ? 120 : 0);
        matchType = "direct";
      } else if (it._rawLower.includes(qLower)) {
        score = 1000;
        matchType = "direct";
      }
      // 2. Transliterated Indic <-> English substring match
      else if (qLatin.length >= 3 && it._latinTitle.includes(qLatin)) {
        score = 900;
        matchType = qHasIndic ? "cross_script" : "translit";
      } else if (qLatin.length >= 3 && it._latinAll.includes(qLatin)) {
        score = 780;
        matchType = qHasIndic ? "cross_script" : "translit";
      }
      // 3. Phonetic phrase / compact match (handles tirukural -> thirukkural, bagavadgita -> bhagavad gita, vishnu mahapuranam -> sri vishnu mahapurana)
      else if (qPh.length >= 3 && (it._phTitle.includes(qPh) || (qPhCompact.length >= 4 && it._phCompact.includes(qPhCompact)))) {
        score = 720;
        matchType = "phonetic";
      } else if (qPh.length >= 3 && it._phAll.includes(qPh)) {
        score = 640;
        matchType = "phonetic";
      }
      // 4. Multi-word phonetic AND match (all query words hit somewhere in item)
      else if (qPhWords.length >= 2 && qPhWords.every((pw) => it._phAll.includes(pw))) {
        score = 610 + (qPhWords.every((pw) => it._phTitle.includes(pw)) ? 60 : 0);
        matchType = "phonetic";
      }

      if (score > 0) {
        if (it.kind && it.kind.startsWith("Book ")) score += 25;
        if (it.key && String(it.key) === qLower) score += 200;
        exact.push({ item: it, score, matchType });
        continue;
      }

      // 5. Fuzzy / Misspelling / Closest-Sounding Recovery
      if (!qPhWords.length) continue;
      let wordScoreSum = 0;
      let matchedWords = 0;
      let bestSingleSim = 0;
      let sameInitialHit = false;
      for (let wi = 0; wi < qPhWords.length; wi++) {
        const qpw = qPhWords[wi];
        const qrw = qWords[wi] || qpw;
        const qsk = consonantSkel(qpw);
        const qCh0 = qpw.charCodeAt(0);
        const maxDist = qpw.length <= 4 ? 1 : qpw.length <= 8 ? 2 : 3;
        let best = 0;
        let bestInit = false;

        for (let ti = 0; ti < it._tokens.length; ti++) {
          const tok = it._tokens[ti];
          const initMatch = tok.ch0 === qCh0 || tok.raw.charCodeAt(0) === qrw.charCodeAt(0);
          // Prefix phonetic bonus
          if (qpw.length >= 4 && tok.ph.startsWith(qpw)) {
            const pSim = Math.min(0.95, 0.85 + 0.1 * (qpw.length / tok.ph.length));
            if (pSim > best) { best = pSim; bestInit = true; }
            continue;
          }
          // Damerau-Levenshtein on phonetic word (strongest true spelling+sound signal!)
          if (Math.abs(tok.ph.length - qpw.length) <= maxDist) {
            const dPh = damerau(qpw, tok.ph, maxDist);
            if (dPh <= maxDist) {
              const sim = 1 - dPh / Math.max(qpw.length, tok.ph.length) + (initMatch ? 0.04 : 0);
              if (sim > best) { best = sim; bestInit = initMatch; }
            }
          }
          // Damerau-Levenshtein on raw Latin word
          if (Math.abs(tok.raw.length - qrw.length) <= maxDist) {
            const dRaw = damerau(qrw, tok.raw, maxDist);
            if (dRaw <= maxDist) {
              const simR = 1 - dRaw / Math.max(qrw.length, tok.raw.length) + (initMatch ? 0.04 : 0);
              if (simR > best) { best = simR; bestInit = initMatch; }
            }
          }
          // Consonant skeleton fallback (capped below direct Damerau so "kaivlya" -> "kaivalya" always beats "yogaviyal")
          if (qsk.length >= 3 && tok.sk.length >= 3 && Math.abs(tok.ph.length - qpw.length) <= 3 && initMatch) {
            if (tok.sk === qsk) {
              const sSim = 0.78;
              if (sSim > best) { best = sSim; bestInit = true; }
            } else {
              const skMax = qsk.length <= 5 ? 1 : 2;
              const skd = damerau(qsk, tok.sk, skMax);
              if (skd <= skMax) {
                const sSim = (1 - skd / Math.max(qsk.length, tok.sk.length)) * 0.74;
                if (sSim >= 0.56 && sSim > best) { best = sSim; bestInit = true; }
              }
            }
          }
        }
        if (best >= 0.62) {
          matchedWords++;
          wordScoreSum += Math.min(1, best);
          if (best > bestSingleSim) bestSingleSim = Math.min(1, best);
          if (bestInit) sameInitialHit = true;
        }
      }

      if (matchedWords > 0) {
        const coverage = matchedWords / qPhWords.length;
        const avgSim = wordScoreSum / qPhWords.length;
        const finalScore = avgSim * 420 + coverage * 140 + bestSingleSim * 70 + (sameInitialHit ? 25 : 0) + (it.kind && it.kind.startsWith("Book ") ? 15 : 0);
        if (finalScore >= 415 && bestSingleSim >= 0.66) {
          fuzzy.push({ item: it, score: Math.round(finalScore), matchType: "fuzzy", sameInit: sameInitialHit, sim: bestSingleSim });
        }
      }
    }

    exact.sort((a, b) => b.score - a.score);
    fuzzy.sort((a, b) => b.score - a.score);
    const filteredFuzzy = exact.length === 0
      ? fuzzy.slice(0, 12)
      : exact.length < 4
      ? fuzzy.filter((f) => f.sameInit && f.sim >= 0.80 && f.score >= 530).slice(0, 4)
      : [];

    return {
      state: "results",
      needed: 0,
      exact: exact.slice(0, 14),
      fuzzy: filteredFuzzy,
    };
  }

  function injectSearchStyles() {
    if (document.getElementById("gkdSearchV53Styles")) return;
    const st = document.createElement("style");
    st.id = "gkdSearchV53Styles";
    st.textContent = `
      .gkd-search-card { width: min(680px, 96vw) !important; border-radius: 16px !important; }
      .gkd-search-input-row input { font-size: 0.96rem; }
      .gkd-search-meta-bar {
        display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 6px;
        padding: 7px 14px; font-size: 0.72rem; letter-spacing: 0.01em;
        border-bottom: 1px solid rgba(148,163,184,0.22);
        background: rgba(15,23,42,0.03); color: #55647F;
      }
      html[data-theme="dark"] .gkd-search-meta-bar { background: rgba(255,255,255,0.03); color: #9FB1CF; border-bottom-color: rgba(148,163,184,0.16); }
      .gkd-search-section-hdr {
        padding: 8px 12px 4px; font-size: 0.7rem; font-weight: 800;
        text-transform: uppercase; letter-spacing: 0.07em; color: #7C3AED;
      }
      html[data-theme="dark"] .gkd-search-section-hdr { color: #C084FC; }
      .gkd-search-section-hdr.is-fuzzy { color: #B45309; }
      html[data-theme="dark"] .gkd-search-section-hdr.is-fuzzy { color: #FBBF24; }
      .gkd-search-empty {
        padding: 22px 18px; text-align: center; color: #55647F; font-size: 0.87rem; line-height: 1.5;
      }
      html[data-theme="dark"] .gkd-search-empty { color: #CBD5E1; }
      .gkd-search-chips {
        display: flex; flex-wrap: wrap; justify-content: center; gap: 7px; margin-top: 12px;
      }
      .gkd-search-chip {
        border: 1px solid rgba(124,58,237,0.32); background: rgba(124,58,237,0.07);
        color: #5B21B6; border-radius: 999px; padding: 4px 11px; font-size: 0.76rem;
        font-weight: 600; cursor: pointer; transition: all 0.14s ease;
      }
      .gkd-search-chip:hover { background: rgba(124,58,237,0.16); border-color: #7C3AED; }
      html[data-theme="dark"] .gkd-search-chip {
        background: rgba(168,85,247,0.14); border-color: rgba(192,132,252,0.38); color: #E9D5FF;
      }
      html[data-theme="dark"] .gkd-search-chip:hover { background: rgba(168,85,247,0.28); }
      .gkd-search-match-pill {
        font-size: 0.62rem; font-weight: 700; padding: 2px 7px; border-radius: 999px;
        text-transform: uppercase; letter-spacing: 0.04em; flex-shrink: 0; white-space: nowrap;
      }
      .gkd-search-match-pill.translit, .gkd-search-match-pill.cross_script { background: #EDE9FE; color: #6D28D9; }
      .gkd-search-match-pill.phonetic { background: #E0F2FE; color: #0369A1; }
      .gkd-search-match-pill.fuzzy { background: #FEF3C7; color: #B45309; }
      html[data-theme="dark"] .gkd-search-match-pill.translit,
      html[data-theme="dark"] .gkd-search-match-pill.cross_script { background: rgba(124,58,237,0.28); color: #DDD6FE; }
      html[data-theme="dark"] .gkd-search-match-pill.phonetic { background: rgba(2,132,199,0.26); color: #BAE6FD; }
      html[data-theme="dark"] .gkd-search-match-pill.fuzzy { background: rgba(217,119,6,0.28); color: #FDE68A; }
      .gkd-search-hit.is-active { background: rgba(124,58,237,0.10) !important; outline: 1px solid rgba(124,58,237,0.35); }
      html[data-theme="dark"] .gkd-search-hit { color: #F1F5F9; }
      html[data-theme="dark"] .gkd-search-hit:hover { background: rgba(255,255,255,0.08); }
      html[data-theme="dark"] .gkd-search-hit.is-active { background: rgba(168,85,247,0.20) !important; }
      html[data-theme="dark"] .gkd-search-kind { background: rgba(59,130,246,0.22); color: #BFDBFE; }
      html[data-theme="dark"] .gkd-search-main small { color: #94A3B8; }
      .gkd-search-main small { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
      .gkd-search-langs { font-size: 0.68rem; color: #7C8CA6; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
      html[data-theme="dark"] .gkd-search-langs { color: #7C90B0; }
      html[data-theme="dark"] .gkd-search-card { background: #0B1224 !important; border-color: rgba(148,163,184,0.22) !important; }
    `;
    document.head.appendChild(st);
  }

  let searchCounts = { books: 414, courses: 108 };

  async function loadSearchIndex() {
    if (searchCache) return searchCache;
    const r = rootRel();
    const rawItems = [
      { kind: "Page", title_en: "Academy — 7-Level Progression", title_ta: "கழகம் — 7-நிலை பயணம்", title_hi: "अकादमी — 7-स्तरीय यात्रा", title_te: "అకాడమీ — 7-స్థాయి ప్రయాణం", url: `${r}/levels/` },
      { kind: "Page", title_en: "School — All Indian Boards (CBSE, Samacheer, ICSE)", title_ta: "பள்ளி — அனைத்து இந்திய வாரியங்கள்", title_hi: "विद्यालय — सभी भारतीय बोर्ड", title_te: "పాఠశాల — అన్ని భారతీయ బోర్డులు", url: `${r}/boards/` },
      { kind: "Page", title_en: "Counseling — 108 Life & Recovery Mini-Books", title_ta: "ஆலோசனை — 108 வாழ்வியல் சிறுநூல்கள்", title_hi: "परामर्श — 108 जीवन एवं साधना लघु-पुस्तकें", title_te: "కౌన్సెలింగ్ — 108 జీవన & సాధన చిన్న పుస్తకాలు", url: `${r}/courses/` },
      { kind: "Page", title_en: "Books — Sacred Library & Textbooks", title_ta: "நூல்கள் — வேத பாடநூல்கள் & நூலகம்", title_hi: "पुस्तकें — वैदिक पुस्तकालय एवं पाठ्यपुस्तकें", title_te: "పుస్తకాలు — వేద గ్రంథాలయం & పాఠ్యపుస్తకాలు", url: `${r}/books/` },
      { kind: "Page", title_en: "Videos — Episode Series & Playlists", title_ta: "காணொளிகள் — தொடர்கள் & தொகுப்புகள்", title_hi: "वीडियो — श्रृंखला एवं प्लेलिस्ट", title_te: "వీడియోలు — ధారావాహికలు & ప్లేలిస్టులు", url: `${r}/videos/` },
      { kind: "Page", title_en: "Music — Sacred Tamil Albums & Continuous Audio", title_ta: "இசை — பக்திப் பாடல் ஆல்பங்கள்", title_hi: "संगीत — भक्ति एल्बम एवं निरंतर ऑडियो", title_te: "సంగీతం — భక్తి ఆల్బమ్‌లు & నిరంతర ఆడియో", url: `${r}/audio/` },
      { kind: "Page", title_en: "Child & Learner Assessment", title_ta: "மாணவர் திறன் மதிப்பீடு", title_hi: "छात्र एवं शिक्षार्थी मूल्यांकन", title_te: "విద్యార్థి సామర్థ్య మూల్యాంకనం", url: `${r}/assessment/` },
      { kind: "Page", title_en: "Classes & Live Q&A", title_ta: "வகுப்புகள் & நேரலை Q&A", title_hi: "कक्षाएँ एवं लाइव प्रश्नोत्तर", title_te: "తరగతులు & ప్రత్యక్ష ప్రశ్నోత్తరాలు", url: `${r}/classroom/` },
      { kind: "Page", title_en: "Gurukulam Web Book Reader", title_ta: "குருகுல வலை வாசிப்பகம்", title_hi: "गुरुकुलम वेब पुस्तक पाठक", title_te: "గురుకుల వెబ్ పుస్తక పఠనశాల", url: `${r}/reader/?book=1&ch=1` },
      { kind: "Page", title_en: "Settings & Personalization", title_ta: "அமைப்புகள் & தனிப்பயனாக்கம்", title_hi: "सेटिंग्स एवं वैयक्तिकरण", title_te: "సెట్టింగ్‌లు & వ్యక్తిగతీకరణ", url: `${r}/settings/` },
    ];
    let bookCount = 0;
    let courseCount = 0;
    try {
      const res = await fetch(`${r}/data/catalog.json`);
      const cat = await res.json();
      const books = cat.books || [];
      bookCount = books.length;
      books.forEach((b) => {
        rawItems.push({
          kind: `Book ${b.key}`,
          key: b.key,
          slug: b.slug || "",
          title_en: b.title_en || b.short_en || b.title_ta || "",
          short_en: b.short_en || "",
          title_ta: b.title_ta || "",
          title_hi: b.title_hi || b.short_hi || "",
          short_hi: b.short_hi || "",
          title_te: b.title_te || b.short_te || "",
          short_te: b.short_te || "",
          tier: b.tier || "",
          tier_ta: b.tier_ta || "",
          series: b.series || "",
          extra: b.sources_line || "",
          url: `${r}/books/${b.slug}/`,
        });
      });
    } catch {}
    try {
      const res2 = await fetch(`${r}/data/character_courses.json?v=10.0`);
      const cc = await res2.json();
      const courses = cc.courses || [];
      courseCount = courses.length;
      courses.forEach((c) => {
        rawItems.push({
          kind: "Course",
          key: String(c.num || c.id || ""),
          slug: c.slug || c.id || "",
          title_en: c.title_en || c.title || "",
          title_ta: c.title_ta || "",
          title_hi: c.title_hi || "",
          title_te: c.title_te || "",
          tier: c.category || "",
          tier_ta: c.category_ta || "",
          extra: [c.badge_en, c.badge_ta, c.badge_hi, c.badge_te, c.category_hi, c.category_te].filter(Boolean).join(" "),
          url: `${r}/courses/${c.slug || c.id}/`,
        });
      });
    } catch {}
    if (bookCount || courseCount) {
      searchCounts = { books: bookCount || searchCounts.books, courses: courseCount || searchCounts.courses };
    }
    searchCache = rawItems.map(indexSearchItem);
    return searchCache;
  }

  function localizedTitlePair(it) {
    const lang = curLang();
    const order = lang === "ta" ? ["ta", "en", "hi", "te"]
      : lang === "hi" ? ["hi", "en", "ta", "te"]
      : lang === "te" ? ["te", "en", "ta", "hi"]
      : ["en", "ta", "hi", "te"];
    const map = {
      en: it.title_en || "",
      ta: it.title_ta || "",
      hi: it.title_hi || "",
      te: it.title_te || "",
    };
    const primary = order.map((k) => map[k]).find(Boolean) || it.slug || "";
    const others = [];
    for (const k of order) {
      const v = map[k];
      if (v && v !== primary) others.push({ lang: k, text: v });
    }
    return { primary, secondary: others[0] ? others[0].text : "", extras: others.slice(1, 3).map((o) => o.text).join(" · ") };
  }

  function matchPillHtml(mt) {
    if (!mt || mt === "direct") return "";
    const labels = {
      translit: { en: "Transliteration", ta: "ஒலிபெயர்ப்பு", hi: "लिप्यंतरण", te: "లిప్యంతరీకరణ" },
      cross_script: { en: "Cross-script", ta: "மொழிமாற்றம்", hi: "अन्य लिपि", te: "అన్య లిపి" },
      phonetic: { en: "Phonetic", ta: "ஒலியியல்", hi: "ध्वनि मिलान", te: "ధ్వని సరిపోలిక" },
      fuzzy: { en: "Closest sound", ta: "நெருங்கிய ஒலி", hi: "समान उच्चारण", te: "సమీప ధ్వని" },
    };
    const lang = curLang();
    const txt = (labels[mt] && (labels[mt][lang] || labels[mt].en)) || "";
    return txt ? `<span class="gkd-search-match-pill ${esc(mt)}">${esc(txt)}</span>` : "";
  }

  function openSearchModal() {
    injectSearchStyles();
    closeModal("gkdSearchModal");
    const lang = curLang();
    const phByLang = (bCnt, cCnt) =>
      lang === "ta"
        ? `${bCnt}+ நூல்கள், ${cCnt} வகுப்புகள் — தமிழ் / English ஒலிபெயர்ப்பு…`
        : lang === "hi"
        ? `${bCnt}+ पुस्तकें, ${cCnt} पाठ्यक्रम — हिन्दी / English लिप्यंतरण…`
        : lang === "te"
        ? `${bCnt}+ పుస్తకాలు, ${cCnt} కోర్సులు — తెలుగు / English లిప్యంతరీకరణ…`
        : `Search ${bCnt}+ books, ${cCnt} courses (EN, தமிழ், हिन्दी, తెలుగు or transliteration)…`;

    const modal = document.createElement("div");
    modal.id = "gkdSearchModal";
    modal.className = "gkd-modal-backdrop no-print";
    modal.innerHTML = `
      <div class="gkd-modal-card gkd-search-card" role="dialog" aria-modal="true" aria-label="Search Guru Kula Desam">
        <div class="gkd-search-input-row">
          <span style="color:#E0AE38;font-size:1.1rem;">⌕</span>
          <input id="gkdGlobalSearchInput" type="search" autocomplete="off" spellcheck="false" placeholder="${esc(phByLang(searchCounts.books, searchCounts.courses))}">
          <kbd>ESC</kbd>
        </div>
        <div class="gkd-search-meta-bar">
          <span>${bi("4-Language & Transliteration Search · Min 3 letters · Fuzzy sound matching", "4 மொழி & ஒலிபெயர்ப்புத் தேடல் · குறைந்தது 3 எழுத்துகள் · ஒலி அடிப்படையில் திருத்தம்", "4-भाषा एवं लिप्यंतरण खोज · कम से कम 3 अक्षर · समान ध्वनि सुझाव", "4-భాషల & లిప్యంతరీకరణ శోధన · కనీసం 3 అక్షరాలు · సమీప ధ్వని సూచనలు")}</span>
        </div>
        <div id="gkdGlobalSearchResults" class="gkd-search-results">
          <div class="gkd-search-empty">${bi("Loading 4-language library index…", "4 மொழி நூலக அட்டவணை ஏற்றப்படுகிறது…", "4-भाषा पुस्तकालय सूची लोड हो रही है…", "4-భాషల గ్రంథాలయ సూచిక లోడ్ అవుతోంది…")}</div>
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

    let activeIdx = -1;
    const chips = ["Thirukkural", "Aranerichuvadi", "Pambatti", "Kaivalya", "Bhagavad Gita", "Vishnu Puranam"];

    const renderHitRow = (hit) => {
      const it = hit.item;
      const { primary, secondary, extras } = localizedTitlePair(it);
      return `
        <a class="gkd-search-hit" href="${esc(it.url)}">
          <span class="gkd-search-kind">${esc(it.kind)}</span>
          <span class="gkd-search-main">
            <strong>${esc(primary)}</strong>
            ${secondary ? `<small>${esc(secondary)}</small>` : ""}
            ${extras ? `<span class="gkd-search-langs">${esc(extras)}</span>` : ""}
          </span>
          ${matchPillHtml(hit.matchType)}
          <span style="color:#B91C1C;font-weight:700;flex-shrink:0;">→</span>
        </a>`;
    };

    const renderList = (items, q) => {
      activeIdx = -1;
      const res = runSmartSearch(items, q);
      if (res.state === "too_short") {
        const trimmed = String(q || "").trim();
        const msg = trimmed.length === 0
          ? bi(
              `Type at least <strong>3 letters</strong> to search ${searchCounts.books}+ books &amp; ${searchCounts.courses} courses in English, தமிழ், हिन्दी, తెలుగు — or type any native title in English transliteration.`,
              `குறைந்தது <strong>3 எழுத்துகள்</strong> தட்டச்சு செய்யுங்கள் (${searchCounts.books}+ நூல்கள் &amp; ${searchCounts.courses} பாடங்கள்). ஆங்கில ஒலிபெயர்ப்பிலும் தேடலாம்.`,
              `कम से कम <strong>3 अक्षर</strong> लिखें (${searchCounts.books}+ पुस्तकें एवं ${searchCounts.courses} पाठ्यक्रम)। आप अंग्रेज़ी लिप्यंतरण में भी खोज सकते हैं।`,
              `కనీసం <strong>3 అక్షరాలు</strong> టైప్ చేయండి (${searchCounts.books}+ పుస్తకాలు &amp; ${searchCounts.courses} కోర్సులు). ఆంగ్ల లిప్యంతరీకరణలో కూడా వెతకవచ్చు.`
            )
          : bi(
              `Type <strong>${res.needed}</strong> more letter${res.needed === 1 ? "" : "s"} to start guessing book names…`,
              `நூல்களைத் தேட மேலும் <strong>${res.needed}</strong> எழுத்து தட்டச்சு செய்யுங்கள்…`,
              `पुस्तक खोज शुरू करने के लिए <strong>${res.needed}</strong> और अक्षर लिखें…`,
              `పుస్తక శోధన ప్రారంభించడానికి మరో <strong>${res.needed}</strong> అక్షరాలు టైప్ చేయండి…`
            );
        out.innerHTML = `
          <div class="gkd-search-empty">
            <div>${msg}</div>
            <div class="gkd-search-chips">
              ${chips.map((c) => `<button type="button" class="gkd-search-chip" data-search-chip="${esc(c)}">${esc(c)}</button>`).join("")}
            </div>
          </div>`;
        out.querySelectorAll("[data-search-chip]").forEach((btn) => {
          btn.addEventListener("click", () => {
            inp.value = btn.getAttribute("data-search-chip") || "";
            renderList(items, inp.value);
            inp.focus();
          });
        });
        return;
      }

      if (!res.exact.length && !res.fuzzy.length) {
        out.innerHTML = `<div class="gkd-search-empty">${bi("No matching or similar-sounding books found. Try another spelling or English transliteration.", "பொருந்தும் அல்லது ஒத்த ஒலியுடைய நூல்கள் கிடைக்கவில்லை. வேறு எழுத்துக்கூட்டலை முயற்சிக்கவும்.", "कोई मिलती या समान उच्चारण वाली पुस्तक नहीं मिली। कृपया दूसरी वर्तनी आज़माएँ।", "సరిపోయే లేదా సమీప ధ్వని గల పుస్తకాలు కనుగొనబడలేదు. వేరే స్పెల్లింగ్ ప్రయత్నించండి.")}</div>`;
        return;
      }

      const parts = [];
      if (res.exact.length) {
        parts.push(`<div class="gkd-search-section-hdr">${bi(`Matches (${res.exact.length})`, `பொருத்தங்கள் (${res.exact.length})`, `परिणाम (${res.exact.length})`, `ఫలితాలు (${res.exact.length})`)}</div>`);
        parts.push(res.exact.map(renderHitRow).join(""));
      }
      if (res.fuzzy.length) {
        const fuzzyHdr = res.exact.length === 0
          ? bi("No exact match — closest-sounding suggestions", "சரியான பொருத்தம் இல்லை — நெருங்கிய ஒலியுடைய நூல்கள்", "सटीक मिलान नहीं मिला — समान उच्चारण वाले सुझाव", "ఖచ్చితమైన సరిపోలిక లేదు — సమీప ధ్వని సూచనలు")
          : bi("Closest-sounding suggestions", "நெருங்கிய ஒலியுடைய பரிந்துரைகள்", "समान उच्चारण वाले सुझाव", "సమీప ధ్వని సూచనలు");
        parts.push(`<div class="gkd-search-section-hdr is-fuzzy">${fuzzyHdr}</div>`);
        parts.push(res.fuzzy.map(renderHitRow).join(""));
      }
      out.innerHTML = parts.join("");
    };

    inp.addEventListener("keydown", (ev) => {
      const rows = Array.from(out.querySelectorAll(".gkd-search-hit"));
      if (!rows.length) return;
      if (ev.key === "ArrowDown") {
        ev.preventDefault();
        activeIdx = (activeIdx + 1) % rows.length;
        rows.forEach((el, i) => el.classList.toggle("is-active", i === activeIdx));
        rows[activeIdx].scrollIntoView({ block: "nearest" });
      } else if (ev.key === "ArrowUp") {
        ev.preventDefault();
        activeIdx = activeIdx <= 0 ? rows.length - 1 : activeIdx - 1;
        rows.forEach((el, i) => el.classList.toggle("is-active", i === activeIdx));
        rows[activeIdx].scrollIntoView({ block: "nearest" });
      } else if (ev.key === "Enter" && activeIdx >= 0 && rows[activeIdx]) {
        ev.preventDefault();
        rows[activeIdx].click();
      }
    });

    loadSearchIndex().then((items) => {
      inp.placeholder = phByLang(searchCounts.books, searchCounts.courses);
      renderList(items, inp.value);
      let debT = null;
      inp.addEventListener("input", () => {
        clearTimeout(debT);
        debT = setTimeout(() => renderList(items, inp.value), 70);
      });
    });
  }

  // Expose pure helpers for automated testing & diagnostics
  window.__GKD_SEARCH_ENGINE__ = {
    indicToLatin,
    stripToLatinClean,
    phoneticWord,
    phoneticText,
    damerau,
    indexSearchItem,
    runSmartSearch,
  };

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
