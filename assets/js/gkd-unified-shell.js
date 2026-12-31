/* ==========================================================================
   Guru Kula Desam — Unified Seamless Shell JS (v35.0)
   - Hamburger Menu (☰) immediately LEFT of the clean Logo
   - Logo click ALWAYS returns to Home (breaks out of iframe popups cleanly)
   - Top-Right tools: [⌂ Home] [← Back] [→ Next] [☀️/🌙 Dark/Light Theme]
   - Default theme: DARK (persists across all pages via gkd_user_prefs_v1)
   - Full 4-language live drawer & meta tag sync (EN | தமிழ் | हिन्दी | తెలుగు)
   ========================================================================== */
(function () {
  "use strict";
  if (window.__GKD_UNIFIED_SHELL_BOOTED__) return;
  window.__GKD_UNIFIED_SHELL_BOOTED__ = true;

  const PREFS_KEY = "gkd_user_prefs_v1";
  const LANG_KEY = "vwa_lang_v5";
  const IS_EMBED = document.documentElement.dataset.embed === "1" || new URLSearchParams(location.search).get("embed") === "1";

  const LOCALES = { en: "en_US", ta: "ta_IN", hi: "hi_IN", te: "te_IN" };

  const DRAWER_GROUPS = [
    {
      h: { en: "Explore", ta: "பயணம்", hi: "भ्रमण", te: "అన్వేషణ" },
      items: [
        { path: "/", icon: "⌂", en: "Home Showcase", ta: "முகப்பு காட்சியகம்", hi: "होम प्रदर्शनी", te: "హోమ్ ప్రదర్శన" },
        { path: "/reader/", icon: "📖", en: "Book Reader", ta: "புத்தக வாசிப்பான்", hi: "पुस्तक पाठक", te: "పుస్తక రీడర్" },
        { path: "/books/", icon: "📚", en: "All Books Library", ta: "அனைத்து நூல்கள்", hi: "सभी पुस्तकें", te: "అన్ని పుస్తకాలు" },
        { path: "/courses/", icon: "🪷", en: "Counseling & Life Courses", ta: "வழித்துணைப் பாடங்கள்", hi: "जीवन एवं मार्गदर्शन कोर्स", te: "జీవన మార్గదర్శక కోర్సులు" },
      ],
    },
    {
      h: { en: "Sacred Collections", ta: "புனித நூலகங்கள்", hi: "पवित्र ग्रंथालय", te: "పవిత్ర గ్రంథాలయాలు" },
      items: [
        { path: "/upanishads/", icon: "🕉", en: "200 Upanishads", ta: "200 உபநிடதங்கள்", hi: "200 उपनिषद", te: "200 ఉపనిషత్తులు" },
        { path: "/hymns/", icon: "🪔", en: "48 Sacred Hymns", ta: "48 திருமுறை & தோத்திரங்கள்", hi: "48 पवित्र स्तोत्र", te: "48 పవిత్ర స్తోత్రాలు" },
        { path: "/sacred-lives/", icon: "👑", en: "108 Sacred Lives", ta: "108 மகான்கள் வரலாறு", hi: "108 महापुरुष जीवनियाँ", te: "108 మహనీయుల చరిత్రలు" },
        { path: "/puranas/", icon: "📜", en: "18 Mahapuranas & Epics", ta: "18 மகாபுராணங்கள்", hi: "18 महापुराण व महाकाव्य", te: "18 మహాపురాణాలు" },
        { path: "/thirukkural-classes/", icon: "✦", en: "Thirukkural 133 Classes", ta: "திருக்குறள் 133 வகுப்புகள்", hi: "तिरुक्कुरल 133 कक्षाएँ", te: "తిరుక్కురళ్ 133 తరగతులు" },
      ],
    },
    {
      h: { en: "Academy & Media", ta: "கல்வி & ஊடகம்", hi: "अकादमी व मीडिया", te: "అకాడమీ & మీడియా" },
      items: [
        { path: "/boards/", icon: "🎓", en: "School Boards (Classes 1–12)", ta: "பள்ளி வாரியங்கள் (1–12)", hi: "स्कूल बोर्ड (कक्षा 1–12)", te: "స్కూల్ బోర్డులు (1–12)" },
        { path: "/levels/", icon: "☸", en: "Academy Levels", ta: "கல்வி நிலைகள்", hi: "अकादमी स्तर", te: "అకాడమీ స్థాయిలు" },
        { path: "/gurus/", icon: "🧘", en: "18 AI Subject Gurus", ta: "18 AI பாட குருக்கள்", hi: "18 AI विषय गुरु", te: "18 AI గురువులు" },
        { path: "/videos/", icon: "▶", en: "Video Theater", ta: "காணொளி அரங்கம்", hi: "वीडियो थियेटर", te: "వీడియో థియేటర్" },
        { path: "/audio/", icon: "🎧", en: "Sacred Audio Sanctuary", ta: "பக்தி இசை ஆலயம்", hi: "भक्ति संगीत शाला", te: "భక్తి సంగీత నిలయం" },
      ],
    },
    {
      h: { en: "Institute & Roles", ta: "நிறுவனம் & பங்குகள்", hi: "संस्थान व भूमिकाएँ", te: "సంస్థ & పాత్రలు" },
      items: [
        { path: "/roles/", icon: "◎", en: "7 Role Progress Hubs", ta: "7 பங்கு முன்னேற்ற மையங்கள்", hi: "7 भूमिका प्रगति केंद्र", te: "7 పాత్ర ప్రగతి కేంద్రాలు" },
        { path: "/my-learning/", icon: "★", en: "My Learning & Progress", ta: "எனது கற்றல்", hi: "मेरा अध्ययन", te: "నా అభ్యాసం" },
        { path: "/enroll/", icon: "✧", en: "Join / Free Enrollment", ta: "இலவச சேர்க்கை", hi: "निःशुल्क पंजीकरण", te: "ఉచిత నమోదు" },
        { path: "/about/", icon: "🏛", en: "About Guru Kula Desam", ta: "குரு குல தேசம் அறிக", hi: "परिचय", te: "పరిచయం" },
        { path: "/contact/", icon: "✉", en: "Contact & Location", ta: "தொடர்பு & முகவரி", hi: "संपर्क एवं स्थान", te: "సంప్రదింపు & చిరునామా" },
        { path: "/support/", icon: "🙏", en: "Voluntary Support", ta: "தன்னார்வ ஆதரவு", hi: "स्वैच्छिक सहयोग", te: "స్వచ్ఛంద సహకారం" },
      ],
    },
  ];

  const UI_TXT = {
    quickNav: { en: "Quick Access", ta: "விரைவு வழிசெலுத்தல்", hi: "त्वरित नेविगेशन", te: "త్వరిత నావిగేషన్" },
    menu: { en: "Open menu", ta: "பட்டியைத் திற", hi: "मेनू खोलें", te: "మెనూ తెరవండి" },
    home: { en: "Home", ta: "முகப்பு", hi: "होम", te: "హోమ్" },
    back: { en: "Back", ta: "பின்", hi: "पीछे", te: "వెనుకకు" },
    next: { en: "Next", ta: "முன்", hi: "आगे", te: "ముందుకు" },
    toLight: { en: "Switch to Light Prism Theme", ta: "ஒளி தீம் (வண்ணப் பிரிசம்)", hi: "लाइट प्रिज्म थीम", te: "లైట్ ప్రిజమ్ థీమ్" },
    toDark: { en: "Switch to Dark Theme", ta: "இருள் தீம்", hi: "डार्क थीम", te: "డార్క్ థీమ్" },
    darkLbl: { en: "🌙 Dark", ta: "🌙 இருள்", hi: "🌙 डार्क", te: "🌙 డార్క్" },
    lightLbl: { en: "☀️ Light Prism", ta: "☀️ ஒளி பிரிசம்", hi: "☀️ लाइट प्रिज्म", te: "☀️ లైట్ ప్రిజమ్" },
  };

  const getRoot = () => (window.VWA_ROOT || ".").replace(/\/+$/, "");
  const getLang = () => {
    const l = document.documentElement.dataset.lang || localStorage.getItem(LANG_KEY) || "en";
    return ["en", "ta", "hi", "te"].includes(l) ? l : "en";
  };
  const tx = (obj) => obj[getLang()] || obj.en;

  function loadPrefs() {
    try { return JSON.parse(localStorage.getItem(PREFS_KEY) || "{}"); } catch { return {}; }
  }
  function savePrefs(p) {
    try { localStorage.setItem(PREFS_KEY, JSON.stringify(p)); } catch {}
  }

  function getTheme() {
    const raw = (loadPrefs().theme || document.documentElement.dataset.theme || "dark").toLowerCase();
    return raw === "light" || raw === "marble" ? "light" : "dark";
  }

  function applyTheme(next) {
    const norm = next === "light" || next === "marble" ? "light" : "dark";
    document.documentElement.dataset.theme = norm;
    const p = loadPrefs();
    p.theme = norm;
    savePrefs(p);
    syncThemeButtons();
    window.dispatchEvent(new CustomEvent("gkd:theme-changed", { detail: { theme: norm } }));
  }

  function toggleTheme() {
    applyTheme(getTheme() === "dark" ? "light" : "dark");
  }

  function goHome(ev) {
    if (ev) ev.preventDefault();
    if (IS_EMBED) {
      try {
        window.parent.postMessage({ type: "gkd-close-stage" }, "*");
        return;
      } catch {}
    }
    const target = getRoot() === "." && location.protocol === "file:" ? "./index.html" : `${getRoot()}/`;
    if (location.pathname === "/" || /\/index\.html$/.test(location.pathname) && getRoot() === ".") {
      window.scrollTo({ top: 0, behavior: "smooth" });
      return;
    }
    window.location.href = target;
  }

  function goBack() {
    if (window.history.length > 1 && document.referrer && document.referrer.startsWith(location.origin)) {
      window.history.back();
    } else if (window.history.length > 1) {
      window.history.back();
    } else {
      goHome();
    }
  }

  function goNext() {
    window.history.forward();
  }

  function syncMetaLang(lang) {
    const clean = ["en", "ta", "hi", "te"].includes(lang) ? lang : "en";
    document.documentElement.lang = clean;
    document.documentElement.dataset.lang = clean;
    let og = document.querySelector('meta[property="og:locale"]');
    if (!og) {
      og = document.createElement("meta");
      og.setAttribute("property", "og:locale");
      document.head.appendChild(og);
    }
    og.setAttribute("content", LOCALES[clean]);
    let ml = document.querySelector('meta[name="language"]');
    if (!ml) {
      ml = document.createElement("meta");
      ml.setAttribute("name", "language");
      document.head.appendChild(ml);
    }
    ml.setAttribute("content", clean);
    try {
      const u = new URL(location.href);
      if (u.searchParams.get("lang") !== clean && (u.protocol === "http:" || u.protocol === "https:")) {
        u.searchParams.set("lang", clean);
        window.history.replaceState(window.history.state, "", u.toString());
      }
    } catch {}
  }

  function ensureHeaderExists() {
    let hdr = document.querySelector("header.vwa-header");
    if (hdr) return hdr;
    // Standalone pages (/upanishads/, /hymns/, /epics-unabridged/) get the exact same unified header
    document.body.classList.add("gkd-standalone-page");
    hdr = document.createElement("header");
    hdr.className = "vwa-header no-print";
    const r = getRoot();
    hdr.innerHTML = `
      <div class="vwa-header-inner">
        <a class="vwa-brand" href="${r}/">
          <img src="https://media.gurukuladesam.org/assets/img/logo-golden-2027-transparent-512.png" alt="Guru Kula Desam">
          <div>
            <div class="vwa-brand-name">
              <span class="t-en">GURU KULA DESAM</span>
              <span class="t-ta">குரு குல தேசம்</span>
              <span class="t-hi">गुरु कुल देशम</span>
              <span class="t-te">గురు కుల దేశం</span>
            </div>
            <div class="vwa-brand-sub">
              <span class="t-en">Duty. Dignity. Discipline. Divinity.</span>
              <span class="t-ta">கடமை. கண்ணியம். கட்டுப்பாடு. காருண்யம்.</span>
              <span class="t-hi">कर्तव्य. कीर्ति. कर्मनिष्ठा. करुणा.</span>
              <span class="t-te">కర్తవ్యం. కీర్తి. క్రమశిక్షణ. కారుణ్యం.</span>
            </div>
          </div>
        </a>
        <div class="vwa-header-actions"><div id="gkdAuthHeaderSlot"></div></div>
      </div>`;
    document.body.insertBefore(hdr, document.body.firstChild);
    return hdr;
  }

  function ensureDrawer() {
    if (document.getElementById("gkdUDrawer")) return;
    const scrim = document.createElement("div");
    scrim.id = "gkdUScrim";
    scrim.className = "gkd-u-scrim no-print";
    const drawer = document.createElement("aside");
    drawer.id = "gkdUDrawer";
    drawer.className = "gkd-u-drawer no-print";
    drawer.setAttribute("aria-label", "Quick Navigation");
    document.body.appendChild(scrim);
    document.body.appendChild(drawer);
    scrim.addEventListener("click", closeDrawer);
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeDrawer();
      if (e.altKey && e.key === "ArrowLeft") goBack();
      if (e.altKey && e.key === "ArrowRight") goNext();
    });
    renderDrawer();
  }

  function renderDrawer() {
    const drawer = document.getElementById("gkdUDrawer");
    if (!drawer) return;
    const r = getRoot();
    const l = getLang();
    const curPath = location.pathname.replace(/index\.html$/, "");
    const tTheme = getTheme() === "dark" ? tx(UI_TXT.darkLbl) : tx(UI_TXT.lightLbl);

    drawer.innerHTML = `
      <div class="gkd-u-dhead">
        <div class="gkd-u-dbrand">
          <img src="${r}/assets/logo.png" alt="GKD">
          <span>${tx(UI_TXT.quickNav)}</span>
        </div>
        <button type="button" class="gkd-shell-ico" id="gkdUDClose" aria-label="Close">✕</button>
      </div>
      <div class="gkd-u-dbody">
        ${DRAWER_GROUPS.map((g) => `
          <div>
            <div class="gkd-u-dgrp-h">${tx(g.h)}</div>
            ${g.items.map((it) => {
              const href = it.path === "/" ? `${r}/` : `${r}${it.path}`;
              const active = curPath === it.path || (it.path !== "/" && curPath.startsWith(it.path));
              return `<a class="gkd-u-dlink${active ? " active" : ""}" href="${href}">
                <span>${it.icon} &nbsp;${tx(it)}</span>
                <span style="opacity:0.45;">›</span>
              </a>`;
            }).join("")}
          </div>
        `).join("")}
      </div>
      <div class="gkd-u-dfoot">
        <div class="gkd-u-dlang" role="group" aria-label="Language">
          ${[["en", "EN"], ["ta", "தமிழ்"], ["hi", "हिन्दी"], ["te", "తెలుగు"]].map(([c, lbl]) =>
            `<button type="button" data-dlang="${c}" class="${l === c ? "active" : ""}">${lbl}</button>`
          ).join("")}
        </div>
        <button type="button" class="gkd-u-dlink" id="gkdUDThemeBtn" style="justify-content:center;border-color:var(--gkd-u-pill-border);background:var(--gkd-u-pill-bg);cursor:pointer;">
          ${tTheme}
        </button>
      </div>`;

    drawer.querySelector("#gkdUDClose")?.addEventListener("click", closeDrawer);
    drawer.querySelector("#gkdUDThemeBtn")?.addEventListener("click", toggleTheme);
    drawer.querySelectorAll("[data-dlang]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const nextL = btn.dataset.dlang;
        if (window.VWA_SET_LANG) {
          window.VWA_SET_LANG(nextL);
        } else {
          try { localStorage.setItem(LANG_KEY, nextL); } catch {}
          syncMetaLang(nextL);
          window.dispatchEvent(new CustomEvent("vwa:lang-changed", { detail: { lang: nextL } }));
        }
        renderDrawer();
      });
    });
  }

  function openDrawer() {
    ensureDrawer();
    renderDrawer();
    document.getElementById("gkdUDrawer")?.classList.add("open");
    document.getElementById("gkdUScrim")?.classList.add("open");
  }
  function closeDrawer() {
    document.getElementById("gkdUDrawer")?.classList.remove("open");
    document.getElementById("gkdUScrim")?.classList.remove("open");
  }

  function syncThemeButtons() {
    const isDark = getTheme() === "dark";
    const tBtn = document.getElementById("gkdThemeToggleBtn");
    if (tBtn) {
      tBtn.innerHTML = isDark
        ? `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg>`
        : `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>`;
      tBtn.title = isDark ? tx(UI_TXT.toLight) : tx(UI_TXT.toDark);
      tBtn.setAttribute("aria-label", tBtn.title);
    }
    const dBtn = document.getElementById("gkdUDThemeBtn");
    if (dBtn) dBtn.textContent = isDark ? tx(UI_TXT.darkLbl) : tx(UI_TXT.lightLbl);
  }

  function decorateHeader() {
    const hdr = ensureHeaderExists();
    const inner = hdr.querySelector(".vwa-header-inner");
    const brand = hdr.querySelector(".vwa-brand");
    if (!inner || !brand) return;

    // 1. Clean left cluster: [☰] immediately to the LEFT of the Logo
    let left = inner.querySelector(".gkd-shell-left");
    if (!left) {
      left = document.createElement("div");
      left.className = "gkd-shell-left";
      const hBtn = document.createElement("button");
      hBtn.type = "button";
      hBtn.id = "gkdNavDrawerBtn";
      hBtn.className = "gkd-shell-ico";
      hBtn.title = tx(UI_TXT.menu);
      hBtn.setAttribute("aria-label", tx(UI_TXT.menu));
      hBtn.innerHTML = `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke-linecap="round" aria-hidden="true"><defs><linearGradient id="gkdHamGrad" gradientUnits="userSpaceOnUse" x1="3" y1="6" x2="21" y2="18"><stop offset="0%" stop-color="#A855F7"/><stop offset="52%" stop-color="#7C3AED"/><stop offset="100%" stop-color="#C026D3"/></linearGradient></defs><line x1="3" y1="6" x2="21" y2="6" stroke="url(#gkdHamGrad)" stroke-width="2.4"/><line x1="3" y1="12" x2="21" y2="12" stroke="url(#gkdHamGrad)" stroke-width="2.4"/><line x1="3" y1="18" x2="21" y2="18" stroke="url(#gkdHamGrad)" stroke-width="2.4"/></svg>`;
      hBtn.addEventListener("click", openDrawer);
      brand.parentNode.insertBefore(left, brand);
      left.appendChild(hBtn);
      left.appendChild(brand);
    }

    // 2. Upgrade logo to golden transparent crest + wrap brand text with uncut 24-spoke Ashoka Chakra
    const logoImg = brand.querySelector("img");
    if (logoImg) {
      const targetSrc = "https://media.gurukuladesam.org/assets/img/logo-golden-2027-transparent-512.png";
      if (!logoImg.getAttribute("src")?.includes("logo-golden-2027-transparent-512.png")) {
        logoImg.setAttribute("src", targetSrc);
      }
    }

    // 2b. Apply Bharat tricolor spans (Saffron / White / Green) across all 4 language titles
    brand.querySelectorAll(".vwa-brand-name > .t-en, .vwa-brand-name > .t-ta, .vwa-brand-name > .t-hi, .vwa-brand-name > .t-te").forEach((sp) => {
      if (sp.dataset.gkdTri === "1") return;
      const parts = (sp.textContent || "").trim().split(/\s+/);
      if (parts.length >= 3) {
        sp.innerHTML = `<span class="gkd-tri-1">${parts[0]}</span> <span class="gkd-tri-2">${parts[1]}</span> <span class="gkd-tri-3">${parts.slice(2).join(" ")}</span>`;
        sp.dataset.gkdTri = "1";
      }
    });

    const textWrap = brand.querySelector("div");
    if (textWrap) {
      textWrap.classList.add("gkd-brand-text-wrap");
      const oldChakra = textWrap.querySelector(".gkd-brand-chakra");
      if (oldChakra) oldChakra.remove();
    }

    // 3. Logo click always returns cleanly to Home
    if (!brand.dataset.gkdHomeBound) {
      brand.dataset.gkdHomeBound = "1";
      brand.setAttribute("href", `${getRoot()}/`);
      brand.setAttribute("title", "Guru Kula Desam — Home");
      brand.addEventListener("click", goHome);
    }

    // 2b. Centered S1 Frosted Glass Capsule Search Bar (opens existing global search modal!)
    if (!inner.querySelector("#gkdCenterSearchBar")) {
      const sPhMap = {
        en: "Search books, scriptures, lessons, puranas…",
        ta: "நூல்கள், பாடல்கள், புராணங்கள் தேடவும்…",
        hi: "पुस्तकें, ग्रंथ, पाठ, पुराण खोजें…",
        te: "పుస్తకాలు, గ్రంథాలు, పాఠాలు, పురాణాలు వెతకండి…",
      };
      const sWrap = document.createElement("button");
      sWrap.type = "button";
      sWrap.id = "gkdCenterSearchBar";
      sWrap.className = "gkd-center-search no-print";
      sWrap.setAttribute("data-open-search", "1");
      sWrap.setAttribute("aria-label", "Search (Ctrl+K)");
      sWrap.innerHTML = `
        <svg class="gkd-cs-ico" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <circle cx="11" cy="11" r="7.5"></circle>
          <line x1="20.5" y1="20.5" x2="16.4" y2="16.4"></line>
        </svg>
        <span class="gkd-cs-ph" id="gkdCenterSearchPh">${sPhMap[getLang()] || sPhMap.en}</span>
        <span class="gkd-cs-kbd">Ctrl K</span>
      `;
      sWrap.addEventListener("click", (ev) => {
        // Trigger existing global search modal even if delegated listener lives on another node
        if (typeof window.GKD_OPEN_SEARCH === "function") {
          ev.preventDefault();
          ev.stopPropagation();
          window.GKD_OPEN_SEARCH();
        } else {
          const origBtn = document.querySelector("#gkdVertDock [data-open-search]");
          if (origBtn && origBtn !== sWrap) {
            ev.preventDefault();
            origBtn.click();
          }
        }
      });
      const actionsOrTools = inner.querySelector("#gkdHeaderNavTools") || inner.querySelector(".vwa-header-actions");
      if (actionsOrTools) inner.insertBefore(sWrap, actionsOrTools);
      else inner.appendChild(sWrap);
      window.addEventListener("vwa:lang-changed", (e) => {
        const l = String((e && e.detail && e.detail.lang) || getLang()).toLowerCase();
        const phEl = document.getElementById("gkdCenterSearchPh");
        if (phEl) phEl.textContent = sPhMap[l] || sPhMap.en;
      });
    }

    // 3. Modern Industry-Standard Navigation Placement:
    //    Center cluster: [< Back] [> Forward] [⌂ Home] + [Search Bar] (Chrome / Slack / Spotify pattern!)
    //    Right cluster:  [☀️/🌙 Theme] [EN] [⚙] [👤] (pure utility & account!)
    let centerCluster = inner.querySelector("#gkdHeaderCenterCluster");
    const existingSearch = inner.querySelector("#gkdCenterSearchBar");
    if (!centerCluster) {
      centerCluster = document.createElement("div");
      centerCluster.id = "gkdHeaderCenterCluster";
      centerCluster.className = "gkd-header-center-cluster no-print";
      if (existingSearch) {
        inner.insertBefore(centerCluster, existingSearch);
        centerCluster.appendChild(existingSearch);
      } else {
        inner.appendChild(centerCluster);
      }
    }
    let navGroup = inner.querySelector("#gkdHeaderBackFwd");
    if (!navGroup) {
      navGroup = document.createElement("div");
      navGroup.id = "gkdHeaderBackFwd";
      navGroup.className = "gkd-shell-nav-bf no-print";
      navGroup.innerHTML = `
        <button type="button" class="gkd-shell-ico" id="gkdTopBackBtn" title="${tx(UI_TXT.back)}" aria-label="${tx(UI_TXT.back)}">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 18l-6-6 6-6"/></svg>
        </button>
        <button type="button" class="gkd-shell-ico" id="gkdTopNextBtn" title="${tx(UI_TXT.next)}" aria-label="${tx(UI_TXT.next)}">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18l6-6-6-6"/></svg>
        </button>
        <button type="button" class="gkd-shell-ico" id="gkdTopHomeBtn" title="${tx(UI_TXT.home)}" aria-label="${tx(UI_TXT.home)}">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5L12 3l9 7.5"/><path d="M5 9.5V20a1 1 0 0 0 1 1h4.5v-6h3v6H18a1 1 0 0 0 1-1V9.5"/></svg>
        </button>
      `;
      centerCluster.insertBefore(navGroup, centerCluster.firstChild);
      navGroup.querySelector("#gkdTopBackBtn")?.addEventListener("click", goBack);
      navGroup.querySelector("#gkdTopNextBtn")?.addEventListener("click", goNext);
      navGroup.querySelector("#gkdTopHomeBtn")?.addEventListener("click", goHome);
    }

    let tools = inner.querySelector("#gkdHeaderNavTools");
    if (!tools) {
      tools = document.createElement("div");
      tools.id = "gkdHeaderNavTools";
      tools.className = "gkd-shell-tools no-print";
      tools.innerHTML = `
        <button type="button" class="gkd-shell-ico" id="gkdThemeToggleBtn" title="Toggle Theme" aria-label="Toggle Theme"></button>
      `;
      let rpack = inner.querySelector("#gkdHeaderRightPack");
      if (!rpack) { rpack = document.createElement("div"); rpack.id = "gkdHeaderRightPack"; rpack.className = "gkd-header-right-pack"; inner.appendChild(rpack); }
      rpack.insertBefore(tools, rpack.firstChild);
      tools.querySelector("#gkdThemeToggleBtn")?.addEventListener("click", toggleTheme);
    }

    // 4. Seamless scroll watcher (transparent over showcase, frosted only after scroll)
    if (!hdr.dataset.gkdScrollBound) {
      hdr.dataset.gkdScrollBound = "1";
      const syncScroll = () => hdr.classList.toggle("is-scrolled", window.scrollY > 18);
      syncScroll();
      window.addEventListener("scroll", syncScroll, { passive: true });
    }

    syncThemeButtons();
  }

  function boot() {
    // Excluded on /reader/ while the new Book Reader design is in progress
    if (document.body.classList.contains("vwa-reader-page") || /\/reader(\/|$)/i.test(location.pathname)) return;
    applyTheme(getTheme());
    syncMetaLang(getLang());
    decorateHeader();
    ensureDrawer();
  }

  window.GKD_SET_THEME = applyTheme;
  window.GKD_TOGGLE_THEME = toggleTheme;
  window.GKD_OPEN_NAV_DRAWER = openDrawer;
  window.GKD_REINIT_SHELL = () => {
    if (document.body.classList.contains("vwa-reader-page") || /\/reader(\/|$)/i.test(location.pathname)) return;
    decorateHeader();
  };

  window.addEventListener("vwa:lang-changed", (e) => {
    if (document.body.classList.contains("vwa-reader-page") || /\/reader(\/|$)/i.test(location.pathname)) return;
    const l = (e && e.detail && e.detail.lang) || getLang();
    syncMetaLang(l);
    renderDrawer();
    syncThemeButtons();
    const hBtn = document.getElementById("gkdNavDrawerBtn");
    if (hBtn) { hBtn.title = tx(UI_TXT.menu); hBtn.setAttribute("aria-label", tx(UI_TXT.menu)); }
    const hb = document.getElementById("gkdTopHomeBtn");
    if (hb) { hb.title = tx(UI_TXT.home); hb.setAttribute("aria-label", tx(UI_TXT.home)); }
    const bb = document.getElementById("gkdTopBackBtn");
    if (bb) { bb.title = tx(UI_TXT.back); bb.setAttribute("aria-label", tx(UI_TXT.back)); }
    const nb = document.getElementById("gkdTopNextBtn");
    if (nb) { nb.title = tx(UI_TXT.next); nb.setAttribute("aria-label", tx(UI_TXT.next)); }
  });
  window.addEventListener("vwa:page-swapped", decorateHeader);

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
