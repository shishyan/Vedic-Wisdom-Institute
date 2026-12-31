/* Vedic Wisdom Academy — v11.0 4-Language (EN | தமிழ் | हिन्दी | తెలుగు) & Expanded-Hero Mega Menu Engine */
(function () {
  "use strict";

  const LANG_KEY = "vwa_lang_v5";
  const VALID_LANGS = ["en", "ta", "hi", "te"];
  const IS_EMBED = (() => {
    try {
      const sp = new URLSearchParams(location.search);
      return sp.get("embed") === "1" || window.self !== window.top;
    } catch {
      return false;
    }
  })();
  if (IS_EMBED) {
    document.documentElement.dataset.embed = "1";
  }
  const PLAN_KEY = "vwa_custom_plans_v4";
  const ENROLL_KEY = "vwa_enrollments_v4";
  const LMS_KEY = "gkd_univ_lms_v2";
  let RUNTIME_I18N = null;
  let RUNTIME_I18N_PROMISE = null;
  let I18N_OBSERVER_STARTED = false;

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function lookupRuntime(enStr, lang) {
    if (!RUNTIME_I18N || !enStr) return null;
    let entry = RUNTIME_I18N[enStr];
    if (!entry && typeof enStr === "string") {
      const unesc = enStr.replace(/&amp;/g, "&").trim();
      entry = RUNTIME_I18N[unesc] || RUNTIME_I18N[enStr.replace(/&/g, "&amp;")];
    }
    return entry && entry[lang] ? entry[lang] : null;
  }

  function bi(en, ta, hi, te) {
    const hiTxt = hi || lookupRuntime(en, "hi") || en;
    const teTxt = te || lookupRuntime(en, "te") || en;
    return `<span class="t-en">${en}</span><span class="t-ta">${ta}</span><span class="t-hi">${hiTxt}</span><span class="t-te">${teTxt}</span>`;
  }

  window.VWA_BI = bi;
  window.VWA_TR = function (en, ta, hi, te) {
    const cur = getLang();
    if (cur === "ta") return ta || en;
    if (cur === "hi") return hi || lookupRuntime(en, "hi") || en;
    if (cur === "te") return te || lookupRuntime(en, "te") || en;
    return en;
  };

  function getLang() {
    const l = document.documentElement.dataset.lang || "en";
    return VALID_LANGS.indexOf(l) >= 0 ? l : "en";
  }

  function hydrateDynamicLang(rootEl) {
    if (!RUNTIME_I18N) return;
    const scope = rootEl && rootEl.querySelectorAll ? rootEl : document;
    scope.querySelectorAll("span.t-en").forEach((enEl) => {
      const parent = enEl.parentNode;
      if (!parent) return;
      const next = enEl.nextElementSibling;
      // Only hydrate bi() pairs that have .t-ta right after .t-en and are missing .t-hi / .t-te
      if (!next || !next.classList || !next.classList.contains("t-ta")) return;
      const key = enEl.innerHTML;
      const plainKey = enEl.textContent.trim();
      const unescKey = key.replace(/&amp;/g, "&").trim();
      const entry = (RUNTIME_I18N && (RUNTIME_I18N[key] || RUNTIME_I18N[unescKey] || RUNTIME_I18N[plainKey])) || null;
      const afterTa = next.nextElementSibling;
      if (afterTa && afterTa.classList && afterTa.classList.contains("t-hi")) {
        if (entry) {
          if (entry.hi && (afterTa.innerHTML === key || afterTa.textContent.trim() === plainKey)) {
            afterTa.innerHTML = entry.hi;
          }
          const teEl = afterTa.nextElementSibling;
          if (teEl && teEl.classList && teEl.classList.contains("t-te") && entry.te && (teEl.innerHTML === key || teEl.textContent.trim() === plainKey)) {
            teEl.innerHTML = entry.te;
          }
        }
        return;
      }
      const hiSpan = document.createElement("span");
      hiSpan.className = "t-hi";
      hiSpan.innerHTML = (entry && entry.hi) || key;
      const teSpan = document.createElement("span");
      teSpan.className = "t-te";
      teSpan.innerHTML = (entry && entry.te) || key;
      next.after(hiSpan, teSpan);
    });
  }

  function ensureRuntimeI18n() {
    if (RUNTIME_I18N) return Promise.resolve(RUNTIME_I18N);
    if (RUNTIME_I18N_PROMISE) return RUNTIME_I18N_PROMISE;
    const root = (window.VWA_ROOT || ".").replace(/\/$/, "");
    RUNTIME_I18N_PROMISE = fetch(`${root}/data/i18n/ui_runtime.json?v=24.0`)
      .then((r) => (r.ok ? r.json() : {}))
      .then((data) => {
        RUNTIME_I18N = data || {};
        window.__GKD_I18N__ = RUNTIME_I18N;
        hydrateDynamicLang(document);
        if (!I18N_OBSERVER_STARTED && document.body && window.MutationObserver) {
          I18N_OBSERVER_STARTED = true;
          let rafId = 0;
          const obs = new MutationObserver(() => {
            const cur = getLang();
            if (cur !== "hi" && cur !== "te") return;
            if (rafId) return;
            rafId = requestAnimationFrame(() => {
              rafId = 0;
              hydrateDynamicLang(document.body);
            });
          });
          obs.observe(document.body, { childList: true, subtree: true });
        }
        return RUNTIME_I18N;
      })
      .catch(() => {
        RUNTIME_I18N = {};
        return RUNTIME_I18N;
      });
    return RUNTIME_I18N_PROMISE;
  }

  /* 0. Instant Global 4-Language Dropdown Switcher (English Default | தமிழ் | हिन्दी | తెలుగు) */
  const LANG_SHORT = { en: "EN", ta: "தமிழ்", hi: "हिन्दी", te: "తెలుగు" };

  function initLangSwitch() {
    const setLang = (lang) => {
      const clean = VALID_LANGS.indexOf(lang) >= 0 ? lang : "en";
      document.documentElement.dataset.lang = clean;
      document.documentElement.lang = clean;
      try { localStorage.setItem(LANG_KEY, clean); } catch {}
      document.querySelectorAll("[data-placeholder-en]").forEach((el) => {
        const key = "placeholder" + clean.charAt(0).toUpperCase() + clean.slice(1);
        el.placeholder = el.dataset[key] || el.dataset.placeholderEn;
      });
      document.querySelectorAll("option[data-label-en]").forEach((opt) => {
        const key = "label" + clean.charAt(0).toUpperCase() + clean.slice(1);
        opt.textContent = opt.dataset[key] || opt.dataset.labelEn;
      });
      const curLbl = document.getElementById("vwaLangCurrent");
      if (curLbl) curLbl.textContent = LANG_SHORT[clean] || "EN";
      document.querySelectorAll("[data-set-lang]").forEach((opt) => {
        const isCur = opt.dataset.setLang === clean;
        opt.classList.toggle("active", isCur);
        opt.setAttribute("aria-selected", String(isCur));
      });
      if (!document.documentElement.dataset.baseTitle) {
        document.documentElement.dataset.baseTitle = document.title;
      }
      const baseT = document.documentElement.dataset.baseTitle;
      const titleRe = /Guru Kula Desam — (?:Vedic Wisdom Institute|Duty\. Dignity\. Discipline\.)(\s*\|\s*குரு குல தேசம்)?/g;
      if (clean === "ta") {
        document.title = baseT.replace(titleRe, "குரு குல தேசம் — கடமை. கண்ணியம். கட்டுப்பாடு. காருண்யம்.");
      } else if (clean === "hi") {
        document.title = baseT.replace(titleRe, "गुरु कुल देशम — कर्तव्य. कीर्ति. कर्मनिष्ठा. करुणा.");
      } else if (clean === "te") {
        document.title = baseT.replace(titleRe, "గురు కుల దేశం — కర్తవ్యం. కీర్తి. క్రమశిక్షణ. కారుణ్యం.");
      } else {
        document.title = baseT;
      }
      if (clean === "hi" || clean === "te") {
        ensureRuntimeI18n().then(() => {
          hydrateDynamicLang(document);
          window.dispatchEvent(new CustomEvent("vwa:i18n-ready", { detail: { lang: clean } }));
        });
      }
      window.dispatchEvent(new CustomEvent("vwa:lang-changed", { detail: { lang: clean } }));
    };

    window.VWA_SET_LANG = setLang;

    const params = new URLSearchParams(window.location.search);
    const initial = params.get("lang") || localStorage.getItem(LANG_KEY) || "en";
    setLang(initial);

    const drop = document.getElementById("vwaLangDrop");
    const dropBtn = document.getElementById("vwaLangDropBtn");
    if (drop && dropBtn && !dropBtn.dataset.boundLangDrop) {
      dropBtn.dataset.boundLangDrop = "1";
      dropBtn.addEventListener("click", (ev) => {
        ev.preventDefault();
        ev.stopPropagation();
        const willOpen = !drop.classList.contains("open");
        drop.classList.toggle("open", willOpen);
        dropBtn.setAttribute("aria-expanded", String(willOpen));
      });
    }
    if (!window.__VWA_LANG_DOC_BOUND__) {
      window.__VWA_LANG_DOC_BOUND__ = true;
      document.addEventListener("click", (ev) => {
        const d = document.getElementById("vwaLangDrop");
        if (d && !ev.target.closest("#vwaLangDrop")) {
          d.classList.remove("open");
          document.getElementById("vwaLangDropBtn")?.setAttribute("aria-expanded", "false");
        }
      });
      document.addEventListener("keydown", (ev) => {
        if (ev.key === "Escape") {
          document.getElementById("vwaLangDrop")?.classList.remove("open");
        }
      });
    }

    document.querySelectorAll("[data-set-lang]").forEach((btn) => {
      if (btn.dataset.boundLang) return;
      btn.dataset.boundLang = "1";
      btn.addEventListener("click", () => {
        setLang(btn.dataset.setLang);
        document.getElementById("vwaLangDrop")?.classList.remove("open");
        document.getElementById("vwaLangDropBtn")?.setAttribute("aria-expanded", "false");
      });
    });
  }

  function loadPlanStore() {
    try {
      const raw = JSON.parse(localStorage.getItem(PLAN_KEY) || "{}");
      if (raw && typeof raw === "object" && !raw.byStudent) {
        const byStudent = {};
        if (raw.level) byStudent["default"] = { [String(raw.level)]: raw };
        return { byStudent };
      }
      return raw && raw.byStudent ? raw : { byStudent: {} };
    } catch { return { byStudent: {} }; }
  }
  function savePlanStore(store) {
    try { localStorage.setItem(PLAN_KEY, JSON.stringify(store)); } catch {}
  }

  function getLmsStudents() {
    try {
      const lms = JSON.parse(localStorage.getItem(LMS_KEY) || "{}");
      const list = Array.isArray(lms.students) ? lms.students : [];
      if (list.length) return { students: list, activeId: lms.activeStudentId || list[0].id };
    } catch {}
    return { students: [{ id: "default", name: "Primary Learner" }], activeId: "default" };
  }

  /* 1. Mobile Navigation Drawer */
  function initMobileNav() {
    const btn = document.getElementById("vwaMenuBtn");
    const drawer = document.getElementById("vwaMobileDrawer");
    if (!btn || !drawer) return;
    const close = () => { drawer.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); };
    btn.addEventListener("click", () => {
      const open = drawer.classList.toggle("open");
      btn.setAttribute("aria-expanded", String(open));
    });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") close(); });
    window.addEventListener("resize", () => { if (window.innerWidth > 900) close(); });
  }

  /* 2. Quick Placement Finder (/levels/) — Fully Bilingual */
  function initLevelFinder() {
    const box = document.getElementById("vwaLevelFinder");
    if (!box) return;
    const base = window.VWA_ROOT || "..";
    const out = document.getElementById("vwaFinderOut");
    const map = {
      "5-8": {
        lvl: 1, slug: "level-1-seeker",
        title_en: "Recommended: Level 1 — Vedic Wisdom Seeker (Brown · 6 Months · 1.5–2 hrs/wk)",
        title_ta: "பரிந்துரை: நிலை 1 — வேத ஞான ஆர்வலர் (பழுப்பு · 6 மாதங்கள் · வாரம் 1.5–2 மணி)",
        desc_en: "Starts with illustrated stories, daily gratitude habits, respect for parents, and gentle vocabulary—zero exam stress.",
        desc_ta: "வண்ணப் படக்கதைகள், நன்றிப் பண்பு, பெற்றோர் மரியாதை மற்றும் எளிய அறப் பயிற்சிகளுடன் இனிமையாகத் தொடங்குகிறது.",
      },
      "9-12": {
        lvl: 2, slug: "level-2-disciple",
        title_en: "Recommended: Level 2 — Vedic Wisdom Disciple (Blue · 1 Year · 2 hrs/wk)",
        title_ta: "பரிந்துரை: நிலை 2 — வேத ஞான மாணவர் (நீலம் · 1 ஆண்டு · வாரம் 2 மணி)",
        desc_en: "Ideal for pre-teens ready for Karma accountability, understanding natural temperament, and electives like Cosmology.",
        desc_ta: "இயல்பான குணங்கள் (குணவியல்), கன்மப் பொறுப்புணர்வு (கன்மவியல்) மற்றும் விருப்பப் பாடங்களைப் பயில ஏற்ற நிலை.",
      },
      "13-17": {
        lvl: 3, slug: "level-3-apprentice",
        title_en: "Recommended: Level 3 — Apprentice (Green · 2 Yrs) or Level 4 — Practitioner (Gold · 3 Yrs)",
        title_ta: "பரிந்துரை: நிலை 3 — பயிற்சியாளர் (பச்சை · 2 ஆண்டுகள்) அல்லது நிலை 4 — சாதகர் (பொன் · 3 ஆண்டுகள்)",
        desc_en: "Built for teens navigating digital distractions: Sanatana Dharma, Guru & Pathi Bhakti, ethical leadership, and clear discernment.",
        desc_ta: "திசைதிருப்பல்களை வென்று சனாதன தர்மம், குரு–பதி பக்தி, அறவழிப் பொருள் மற்றும் மெய் அறிவு பெற ஏற்ற நிலை.",
      },
      "adult": {
        lvl: 5, slug: "level-5-master",
        title_en: "Recommended: Level 5 — Master (Indigo · 4 Yrs) or Self-Paced Start at Level 3",
        title_ta: "பரிந்துரை: நிலை 5 — ஆசாரிய மாணவர் (கருநீலம் · 4 ஆண்டுகள்) அல்லது நிலை 3",
        desc_en: "Adults seeking scriptural rigor can enter Principal Upanishads, Patanjali Iyamam–Niyamam Yoga, complete Itihasas, and Shastras.",
        desc_ta: "உபநிடதங்கள், பதஞ்சலி இயமம்–நியமம் யோகம், முழு இதிகாசங்கள் மற்றும் சாத்திரங்களை ஆழமாகக் கற்கலாம்.",
      },
    };
    const show = (key) => {
      const rec = map[key] || map["5-8"];
      box.querySelectorAll("[data-age-pick]").forEach((b) => b.classList.toggle("active", b.dataset.agePick === key));
      if (out) {
        out.innerHTML = `
          <div style="flex:1;min-width:240px;">
            <strong style="display:block;color:var(--ink);margin-bottom:4px;">${bi(esc(rec.title_en), esc(rec.title_ta))}</strong>
            <span style="font-size:0.88rem;color:var(--ink-2);">${bi(esc(rec.desc_en), esc(rec.desc_ta))}</span>
          </div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;">
            <a class="vwa-btn vwa-btn-primary vwa-btn-sm" href="${base}/levels/${rec.slug}/">${bi(`Open Level ${rec.lvl} →`, `நிலை ${rec.lvl} திற →`)}</a>
            <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="${base}/study-plan/?level=${rec.lvl}">${bi("Customize Plan", "பாடத்திட்டம் அமை")}</a>
          </div>`;
      }
    };
    box.querySelectorAll("[data-age-pick]").forEach((btn) => btn.addEventListener("click", () => show(btn.dataset.agePick)));
    show("5-8");
  }

  /* 3. Click-to-Play Classroom Video Poster (native HTML5 MP4 + iframe fallback + works anywhere) */
  function initVideoPosters() {
    document.querySelectorAll("[data-vwa-mp4], [data-vwa-embed]").forEach((btn) => {
      if (btn.dataset.vwaBound === "1") return;
      btn.dataset.vwaBound = "1";
      btn.addEventListener("click", () => {
        const mp4 = btn.dataset.vwaMp4 || (/\.mp4(\?|$)/i.test(btn.dataset.vwaEmbed || "") ? btn.dataset.vwaEmbed : "");
        const url = btn.dataset.vwaEmbed || "";
        const poster = (btn.querySelector("img") && btn.querySelector("img").getAttribute("src")) || "";
        let box = btn.closest(".vwa-video-frame");
        if (!box) {
          // Button is outside a .vwa-video-frame (e.g., curriculum list) — toggle an inline 16:9 player below it
          const parent = btn.parentNode;
          let slot = parent.querySelector(":scope > .vwa-inline-video-slot");
          if (!slot) {
            slot = document.createElement("div");
            slot.className = "vwa-inline-video-slot";
            slot.style.cssText = "margin-top:10px;aspect-ratio:16/9;width:100%;max-width:720px;border-radius:12px;overflow:hidden;background:#000;border:1px solid rgba(255,255,255,0.16);";
            btn.insertAdjacentElement("afterend", slot);
          }
          box = slot;
        }
        if (mp4) {
          box.innerHTML = `<video src="${esc(mp4)}"${poster ? ` poster="${esc(poster)}"` : ""} controls autoplay playsinline preload="metadata" style="width:100%;height:100%;display:block;background:#000;border-radius:inherit;"></video>`;
        } else if (url) {
          box.innerHTML = `<iframe src="${esc(url)}" allow="autoplay; fullscreen" allowfullscreen title="Vedic Wisdom Academy Classroom" style="width:100%;height:100%;border:0;display:block;"></iframe>`;
        }
      });
    });
  }

  /* 4. Optimized On-Demand Books Directory (/books/) — Zero Hanging, Default Category/Level Filter, Paginated */
  function initBooksCatalog() {
    const grid = document.getElementById("vwaCatalogGrid");
    if (!grid) return;
    const pills = Array.from(document.querySelectorAll("[data-book-filter]"));
    const levelSel = document.getElementById("vwaCatalogLevel");
    const tierSel = document.getElementById("vwaCatalogTier");
    const search = document.getElementById("vwaCatalogSearch");
    const countEl = document.getElementById("vwaCatalogCount");
    const emptyEl = document.getElementById("vwaCatalogEmpty");
    const resetBtn = document.getElementById("vwaCatalogResetBtn");
    const pagerEl = document.getElementById("vwaCatalogPager");
    const moreBtn = document.getElementById("vwaCatalogMoreBtn");
    const root = (window.VWA_ROOT || ".").replace(/\/+$/, "");

    if (!grid.dataset.lazyLibrary) return;

    const PAGE_SIZE = 12;
    let allBooks = [];
    let filtered = [];
    let renderedCount = 0;
    let activeFilter = "foundation"; // Smart lightweight default (~10-12 books, zero hang!)
    let activeLevel = "all";
    let activeTier = "all";
    let query = "";

    const curLang = () => document.documentElement.dataset.lang || "en";

    function cardHtml(b) {
      const lang = curLang();
      const covRel = (b.cov && (b.cov[lang] || b.cov.en)) || "";
      const coverBlock = covRel
        ? `<span class="gkd-cover-dual"><img src="${root}/${esc(covRel)}" alt="${esc(b.title_en)}" loading="lazy" decoding="async"></span>`
        : `<div class="vwa-monograph-plate" style="background:linear-gradient(155deg,#1E1B4B 0%,#312E81 100%);"><div class="vwa-mono-tier">Book ${esc(b.key)}</div><div class="vwa-mono-center"><div class="vwa-mono-ta">${bi(esc(b.title_en), esc(b.title_ta))}</div></div></div>`;
      const titleDisplay = `<span class="t-en">${esc(b.title_en)}</span><span class="t-ta">${esc(b.title_ta)}</span><span class="t-hi">${esc(b.title_hi || b.title_en)}</span><span class="t-te">${esc(b.title_te || b.title_en)}</span>`;
      const rankDisplay = bi(`Level ${b.level} · ${esc(b.rank_en)}`, `நிலை ${b.level} · ${esc(b.rank_ta)}`);
      return `<a class="vwa-book-card" href="${root}/books/${esc(b.slug)}/" aria-label="${esc(b.title_en)}">
        <div class="vwa-book-cover-wrap">${coverBlock}</div>
        <div class="vwa-book-body">
          <div class="vwa-book-meta"><span class="vwa-level-dot" style="background:${esc(b.ribbon)};"></span><span>${rankDisplay}</span></div>
          <h3 class="vwa-book-title">${titleDisplay}</h3>
          ${b.desc_en ? `<p class="vwa-book-sub">${esc(b.desc_en)}</p>` : ""}
          <div class="vwa-book-foot"><span>${esc(b.tier)}</span><span>${b.chapters ? bi(`${b.chapters} Chapters`, `${b.chapters} இயல்கள்`) : ""}</span></div>
        </div>
      </a>`;
    }

    function renderSlice(reset) {
      if (reset) {
        grid.innerHTML = "";
        renderedCount = 0;
      }
      const nextBatch = filtered.slice(renderedCount, renderedCount + PAGE_SIZE);
      if (nextBatch.length) {
        const frag = document.createElement("div");
        frag.innerHTML = nextBatch.map(cardHtml).join("");
        while (frag.firstChild) grid.appendChild(frag.firstChild);
        renderedCount += nextBatch.length;
      }
      if (countEl) {
        countEl.innerHTML = bi(
          `Showing ${renderedCount} of ${filtered.length} books in this selection`,
          `இந்தப் பிரிவில் ${filtered.length} நூல்களில் ${renderedCount} காண்பிக்கப்படுகின்றன`
        );
      }
      if (emptyEl) emptyEl.style.display = filtered.length === 0 ? "block" : "none";
      if (pagerEl) pagerEl.style.display = renderedCount < filtered.length ? "flex" : "none";
    }

    function applyFilters() {
      filtered = allBooks.filter((b) => {
        const isComparative = typeof b.slug === "string" && b.slug.startsWith("comparative-metaphysics");
        const numKey = parseInt(b.key, 10);
        const isSacredLives = !isNaN(numKey) && numKey >= 99 && numKey <= 206;
        const matchPill =
          activeFilter === "all" ? true :
          activeFilter === "comparative" ? isComparative :
          activeFilter === "sacred-lives" ? isSacredLives :
          (b.cert === activeFilter || b.tier === activeFilter);
        const matchLevel = activeLevel === "all" || `level-${b.level}` === activeLevel;
        const matchTier = activeTier === "all" || b.tier === activeTier;
        const matchQuery = !query || (
          `${b.title_en} ${b.title_ta} ${b.title_hi} ${b.title_te} ${b.desc_en} ${b.series || ""} ${b.slug || ""} ${b.tier} ${b.rank_en} level ${b.level} book ${b.key}`
            .toLowerCase().includes(query)
        );
        return matchPill && matchLevel && matchTier && matchQuery;
      });
      renderSlice(true);
    }

    const params = new URLSearchParams(window.location.search);
    if (params.get("level")) {
      activeFilter = "all";
      activeLevel = `level-${params.get("level")}`;
      if (levelSel) levelSel.value = activeLevel;
      pills.forEach((p) => p.classList.toggle("active", p.dataset.bookFilter === "all"));
    } else if (params.get("filter")) {
      activeFilter = params.get("filter");
      pills.forEach((p) => p.classList.toggle("active", p.dataset.bookFilter === activeFilter));
    }
    if (params.get("tier") && tierSel) {
      activeTier = params.get("tier");
      activeFilter = "all";
      tierSel.value = activeTier;
      pills.forEach((p) => p.classList.toggle("active", p.dataset.bookFilter === "all"));
    }

    pills.forEach((p) => p.addEventListener("click", () => {
      activeFilter = p.dataset.bookFilter;
      if (activeFilter !== "all") {
        activeLevel = "all";
        if (levelSel) levelSel.value = "all";
      }
      if (activeFilter === "comparative") {
        activeTier = "all";
        if (tierSel) tierSel.value = "all";
      }
      pills.forEach((x) => x.classList.toggle("active", x === p));
      applyFilters();
    }));
    if (levelSel) levelSel.addEventListener("change", () => {
      activeLevel = levelSel.value || "all";
      if (activeLevel !== "all") {
        activeFilter = "all";
        pills.forEach((p) => p.classList.toggle("active", p.dataset.bookFilter === "all"));
      }
      applyFilters();
    });
    if (tierSel) tierSel.addEventListener("change", () => {
      activeTier = tierSel.value || "all";
      if (activeTier !== "all") {
        activeFilter = "all";
        pills.forEach((p) => p.classList.toggle("active", p.dataset.bookFilter === "all"));
      }
      applyFilters();
    });
    let searchTimer = null;
    if (search) search.addEventListener("input", () => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        query = search.value.trim().toLowerCase();
        if (query && activeFilter !== "all") {
          activeFilter = "all";
          pills.forEach((p) => p.classList.toggle("active", p.dataset.bookFilter === "all"));
        }
        applyFilters();
      }, 140);
    });
    if (moreBtn) moreBtn.addEventListener("click", () => renderSlice(false));
    if (resetBtn) resetBtn.addEventListener("click", () => {
      activeFilter = "foundation"; activeLevel = "all"; activeTier = "all"; query = "";
      pills.forEach((p) => p.classList.toggle("active", p.dataset.bookFilter === "foundation"));
      if (levelSel) levelSel.value = "all";
      if (tierSel) tierSel.value = "all";
      if (search) search.value = "";
      applyFilters();
    });

    // Update book cover images cleanly when language toggles
    new MutationObserver(() => {
      if (allBooks.length) renderSlice(true);
    }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-lang"] });

    grid.innerHTML = `<div style="grid-column:1/-1;padding:28px;text-align:center;color:var(--ink-muted);">${bi("Loading books...", "நூல்கள் திறக்கப்படுகின்றன...")}</div>`;
    fetch(`${root}/data/library_index.json?v=20.0`)
      .then((res) => res.json())
      .then((rows) => {
        allBooks = Array.isArray(rows) ? rows : [];
        applyFilters();
      })
      .catch(() => {
        grid.innerHTML = `<div style="grid-column:1/-1;padding:24px;color:var(--crimson);">${bi("Could not load library index.", "நூலகப் பட்டியலை ஏற்ற இயலவில்லை.")}</div>`;
      });
  }

  /* 5. Dedicated Book Page Controls */
  function initBookPageControls() {
    const toggleAllBtn = document.getElementById("vwaToggleSyllabusBtn");
    if (toggleAllBtn) {
      toggleAllBtn.addEventListener("click", () => {
        const items = Array.from(document.querySelectorAll(".vwa-syllabus details.vwa-ch-acc"));
        const anyClosed = items.some((d) => !d.open);
        items.forEach((d) => { d.open = anyClosed; });
        toggleAllBtn.innerHTML = anyClosed
          ? bi("Collapse All Chapters", "அனைத்து இயல்களையும் சுருக்கு")
          : bi("Expand All Chapters", "அனைத்து இயல்களையும் விரி");
      });
    }

    const addBtn = document.getElementById("vwaBookPlanBtn");
    if (addBtn) {
      const key = String(addBtn.dataset.planBook || "");
      const lvl = String(addBtn.dataset.planLevel || "1");
      const { activeId } = getLmsStudents();
      const isSaved = () => {
        const st = loadPlanStore();
        const rec = st.byStudent[activeId] && st.byStudent[activeId][lvl];
        return Boolean(rec && Array.isArray(rec.electives) && rec.electives.map(String).includes(key));
      };
      const syncBtn = () => {
        if (isSaved()) {
          addBtn.innerHTML = bi("Saved in Study Plan", "பாடத்திட்டத்தில் சேமிக்கப்பட்டது");
          addBtn.style.borderColor = "var(--emerald)";
          addBtn.style.color = "var(--emerald)";
        } else {
          addBtn.innerHTML = bi("Add to Study Plan", "பாடத்திட்டத்தில் சேர்");
          addBtn.style.borderColor = "";
          addBtn.style.color = "";
        }
      };
      addBtn.addEventListener("click", () => {
        const st = loadPlanStore();
        st.byStudent[activeId] = st.byStudent[activeId] || {};
        const rec = st.byStudent[activeId][lvl] || { level: Number(lvl), electives: [], updatedAt: "" };
        const set = new Set((rec.electives || []).map(String));
        if (set.has(key)) set.delete(key); else set.add(key);
        rec.electives = [...set];
        rec.updatedAt = new Date().toISOString();
        st.byStudent[activeId][lvl] = rec;
        savePlanStore(st);
        syncBtn();
      });
      syncBtn();
    }
  }

  /* 6. Multi-Child Study Plan Builder (/study-plan/) — Bilingual */
  async function initStudyPlanner() {
    const root = document.getElementById("vwaStudyPlanApp");
    if (!root) return;
    const base = window.VWA_ROOT || "..";
    let academy = null, catalog = null;
    try {
      const [aRes, cRes] = await Promise.all([
        fetch(`${base}/data/academy_levels.json?v=5.0`),
        fetch(`${base}/data/catalog.json?v=5.0`),
      ]);
      academy = await aRes.json();
      catalog = await cRes.json();
    } catch {
      root.innerHTML = `<div class="vwa-card">Unable to load curriculum data.</div>`;
      return;
    }

    const bookMap = {};
    (catalog.books || []).forEach((b) => { bookMap[String(b.key)] = b; });
    const lmsInfo = getLmsStudents();
    let currentStudentId = lmsInfo.activeId;
    const params = new URLSearchParams(window.location.search);
    let levelNum = Math.max(1, Math.min(7, Number(params.get("level") || 1)));
    const addBookParam = params.get("addBook");
    const sharedElecParam = params.get("elec");

    function getCurrentElectives(lvl) {
      const st = loadPlanStore();
      const rec = st.byStudent[currentStudentId] && st.byStudent[currentStudentId][String(lvl.level)];
      let list = rec && Array.isArray(rec.electives) ? rec.electives.map(String) : lvl.elective_books.slice(0, 2).map(String);
      if (sharedElecParam && Number(params.get("level") || 0) === lvl.level) {
        list = sharedElecParam.split(",").map((x) => x.trim()).filter(Boolean);
      }
      if (addBookParam && bookMap[String(addBookParam)] && !lvl.mandatory_books.map(String).includes(String(addBookParam))) {
        if (!list.includes(String(addBookParam))) list.push(String(addBookParam));
      }
      return list;
    }

    function render() {
      const lvl = academy.levels.find((l) => l.level === levelNum) || academy.levels[0];
      const mandatorySet = new Set(lvl.mandatory_books.map(String));
      const chosenSet = new Set(getCurrentElectives(lvl).filter((k) => !mandatorySet.has(k)));
      const recSet = new Set(lvl.elective_books.map(String));

      const countTotals = (pickedKeys) => {
        const allKeys = [...mandatorySet, ...pickedKeys];
        const lessons = allKeys.reduce((acc, k) => acc + ((bookMap[k] && bookMap[k].lessons) || 0), 0);
        const stretch = pickedKeys.filter((k) => bookMap[k] && (bookMap[k].primary_level || 1) > lvl.level + 1);
        return { books: allKeys.length, lessons, stretch };
      };
      const totals = countTotals([...chosenSet]);
      const studentOpts = lmsInfo.students.map((s) => `<option value="${esc(s.id)}" ${s.id === currentStudentId ? "selected" : ""}>${esc(s.name)}</option>`).join("");

      const renderElective = (k, isRec) => {
        const b = bookMap[String(k)];
        if (!b || mandatorySet.has(String(k))) return "";
        const checked = chosenSet.has(String(k));
        const bLvl = b.primary_level || 1;
        const isStretch = bLvl > lvl.level + 1;
        const shortEn = (b.title_en || "").split("—")[0].trim();
        return `
          <label class="vwa-plan-item ${checked ? "checked" : ""}">
            <input type="checkbox" class="vwa-elec-input" value="${esc(k)}" ${checked ? "checked" : ""}>
            <div style="flex:1;">
              <div style="font-weight:700;font-size:0.93rem;">
                ${bi(esc(shortEn), esc(b.title_ta))}
                <span class="vwa-tag" style="background:var(--bg-soft);color:var(--ink-2);">L${bLvl}</span>
                ${isRec ? `<span class="vwa-tag vwa-tag-rec">${bi("Recommended", "பரிந்துரை")}</span>` : ""}
                ${isStretch ? `<span class="vwa-tag vwa-tag-stretch">${bi("Advanced", "மேல்நிலை")}</span>` : ""}
              </div>
              <div style="font-size:0.81rem;color:var(--ink-2);margin-top:3px;">${bi(esc(b.title_ta), esc(shortEn))}</div>
              <div style="margin-top:6px;font-size:0.78rem;">
                <a href="${base}/books/${esc(b.slug || "")}/" style="color:var(--crimson);font-weight:600;text-decoration:none;">${bi("View Syllabus →", "பாடத்திட்டம் →")}</a>
              </div>
            </div>
          </label>`;
      };

      const otherBooks = (catalog.books || []).map((b) => String(b.key)).filter((k) => !mandatorySet.has(k) && !recSet.has(k));

      root.innerHTML = `
        <div class="vwa-card" style="margin-bottom:28px;">
          <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:18px;flex-wrap:wrap;">
            <div>
              <div class="vwa-eyebrow" style="margin-bottom:6px;">${bi("Step 1 · Select Learner & Level", "படி 1 · மாணவர் & நிலை தேர்வு")}</div>
              <h2 class="vwa-h3" style="margin:0;">${bi(`Level ${lvl.level}: ${esc(lvl.rank_en)} — ${esc(lvl.color_name)} (${esc(lvl.duration_en)})`, `நிலை ${lvl.level}: ${esc(lvl.rank_ta.split("(")[0].trim())} — ${esc(lvl.color_ta)} (${esc(lvl.duration_ta)})`)}</h2>
              <p style="margin:6px 0 0;color:var(--ink-2);font-size:0.9rem;">${esc(lvl.age_band || "")} · ${esc(lvl.weekly_hours || "")} · ${esc(lvl.kali_path || "")}</p>
            </div>
            <div style="display:flex;gap:12px;flex-wrap:wrap;" class="no-print">
              <div style="min-width:190px;">
                <label for="vwaPlanStudentSel" style="display:block;font-size:0.72rem;font-weight:700;color:var(--ink-muted);margin-bottom:5px;text-transform:uppercase;">${bi("Learner", "மாணவர்")}</label>
                <select id="vwaPlanStudentSel" class="vwa-filter-select" style="width:100%;">${studentOpts}</select>
              </div>
              <div style="min-width:260px;">
                <label for="vwaPlanLevelSel" style="display:block;font-size:0.72rem;font-weight:700;color:var(--ink-muted);margin-bottom:5px;text-transform:uppercase;">${bi("Target Level (1–7)", "நிலை (1–7)")}</label>
                <select id="vwaPlanLevelSel" class="vwa-filter-select" style="width:100%;">
                  ${academy.levels.map((l) => `<option value="${l.level}" ${l.level === lvl.level ? "selected" : ""}>Level ${l.level}: ${esc(l.rank_en)} (${esc(l.color_name)} · ${esc(l.duration_en)})</option>`).join("")}
                </select>
              </div>
            </div>
          </div>

          <div style="margin-top:20px;padding:16px 20px;border-radius:var(--radius-sm);background:var(--bg-soft);border:1px solid var(--border);display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;">
            <div style="font-size:0.92rem;">
              <strong>${bi("Selected Plan:", "தேர்வு செய்த திட்டம்:")}</strong> ${lvl.mandatory_books.length} ${bi("Mandatory Core", "கட்டாய நூல்கள்")} + <span id="vwaElecCount">${chosenSet.size}</span> ${bi("Electives", "விருப்ப நூல்கள்")} = <strong id="vwaTotalBooks">${totals.books}</strong> (<span id="vwaTotalLessons">${totals.lessons}</span> ${bi("lessons", "பாடங்கள்")})
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;" class="no-print">
              <button type="button" id="vwaSaveCustomPlan" class="vwa-btn vwa-btn-primary vwa-btn-sm">${bi("Save Plan", "சேமி")}</button>
              <button type="button" id="vwaCopyPlanLink" class="vwa-btn vwa-btn-outline vwa-btn-sm">${bi("Copy Link", "இணைப்பு நகல்")}</button>
              <button type="button" id="vwaPrintPlanBtn" class="vwa-btn vwa-btn-outline vwa-btn-sm">${bi("Print", "அச்சிடு")}</button>
            </div>
          </div>
          <div id="vwaAdhikaraWarn" style="${totals.stretch.length ? "" : "display:none;"}">
            <div class="vwa-adhikara-note">${bi("<strong>Adhikara Guidance:</strong> You selected a book from a higher progression tier. Focus on your Level Mandatory Core first, and explore upper volumes with parent or Guru guidance.", "<strong>அதிகார வழிகாட்டல்:</strong> மேல்நிலை நூல் ஒன்றைத் தேர்ந்தெடுத்துள்ளீர்கள். தற்போதைய கட்டாய நூல்களை முடித்த பின் பெற்றோர் / குரு வழிகாட்டலுடன் இதனைப் பயிலவும்.")}</div>
          </div>
          <div id="vwaPlanSavedToast" aria-live="polite"></div>
        </div>

        <div style="margin-bottom:32px;">
          <div class="vwa-eyebrow" style="margin-bottom:6px;">${bi("Step 2 · Mandatory Core (Included)", "படி 2 · கட்டாய அடிப்படை நூல்கள்")}</div>
          <h3 class="vwa-h3">${bi(`Required Core Books for Level ${lvl.level}`, `நிலை ${lvl.level} கட்டாய நூல்கள்`)}</h3>
          <div class="vwa-plan-grid">
            ${lvl.mandatory_books.map((k) => {
              const b = bookMap[String(k)];
              if (!b) return "";
              const shortEn = (b.title_en || "").split("—")[0].trim();
              return `
                <div class="vwa-plan-item mandatory">
                  <input type="checkbox" checked disabled>
                  <div>
                    <div style="font-weight:700;font-size:0.93rem;">${bi(esc(shortEn), esc(b.title_ta))} <span class="vwa-tag vwa-tag-core">${bi("Core", "கட்டாயம்")}</span></div>
                    <div style="font-size:0.81rem;color:var(--ink-2);margin-top:3px;">${bi(esc(b.title_ta), esc(shortEn))}</div>
                    <div style="margin-top:6px;font-size:0.78rem;"><a href="${base}/books/${esc(b.slug || "")}/" style="color:var(--crimson);font-weight:600;text-decoration:none;">${bi("View Syllabus →", "பாடத்திட்டம் →")}</a></div>
                  </div>
                </div>`;
            }).join("")}
          </div>
        </div>

        <div style="margin-bottom:24px;">
          <div class="vwa-eyebrow" style="margin-bottom:6px;">${bi("Step 3 · Parent-Chosen Electives", "படி 3 · பெற்றோர் தேர்ந்தெடுக்கும் விருப்ப நூல்கள்")}</div>
          <h3 class="vwa-h3">${bi(`Recommended Electives for Level ${lvl.level}`, `நிலை ${lvl.level} பரிந்துரைக்கப்படும் விருப்ப நூல்கள்`)}</h3>
          <div class="vwa-plan-grid">${lvl.elective_books.map((k) => renderElective(k, true)).join("")}</div>
        </div>

        <details class="vwa-ch-acc no-print">
          <summary>
            <div>
              <span class="vwa-ch-num">${bi(`Full Open Library (${otherBooks.length} Additional Books)`, `முழு நூலகம் (${otherBooks.length} கூடுதல் நூல்கள்)`)}</span>
              <div class="vwa-ch-title">${bi("Browse Additional Books from Other Levels", "பிற நிலைகளின் நூல்களை விருப்பமாகச் சேர்க்க")}</div>
            </div>
            <span style="font-size:0.8rem;color:var(--ink-muted);">▾</span>
          </summary>
          <div class="vwa-ch-body"><div class="vwa-plan-grid">${otherBooks.map((k) => renderElective(k, false)).join("")}</div></div>
        </details>
      `;

      const persistCurrent = () => {
        const picked = Array.from(root.querySelectorAll(".vwa-elec-input:checked")).map((i) => i.value);
        const st = loadPlanStore();
        st.byStudent[currentStudentId] = st.byStudent[currentStudentId] || {};
        st.byStudent[currentStudentId][String(lvl.level)] = {
          level: lvl.level, rank: lvl.rank_en, color: lvl.color_name,
          mandatory: lvl.mandatory_books, electives: picked, updatedAt: new Date().toISOString(),
        };
        savePlanStore(st);
        return picked;
      };

      document.getElementById("vwaPlanLevelSel").addEventListener("change", (e) => { persistCurrent(); levelNum = Number(e.target.value || 1); render(); });
      document.getElementById("vwaPlanStudentSel").addEventListener("change", (e) => { persistCurrent(); currentStudentId = e.target.value || "default"; render(); });
      root.querySelectorAll(".vwa-elec-input").forEach((inp) => inp.addEventListener("change", () => {
        inp.closest("label").classList.toggle("checked", inp.checked);
        const picked = Array.from(root.querySelectorAll(".vwa-elec-input:checked")).map((i) => i.value);
        const t = countTotals(picked);
        document.getElementById("vwaElecCount").textContent = picked.length;
        document.getElementById("vwaTotalBooks").textContent = t.books;
        document.getElementById("vwaTotalLessons").textContent = t.lessons;
        const w = document.getElementById("vwaAdhikaraWarn");
        if (w) w.style.display = t.stretch.length ? "" : "none";
      }));
      document.getElementById("vwaSaveCustomPlan").addEventListener("click", () => {
        const picked = persistCurrent();
        document.getElementById("vwaPlanSavedToast").innerHTML = `<div class="vwa-toast">${bi(`Saved Level ${lvl.level} Study Plan (${lvl.mandatory_books.length} Core + ${picked.length} Electives).`, `நிலை ${lvl.level} பாடத்திட்டம் சேமிக்கப்பட்டது (${lvl.mandatory_books.length} கட்டாய + ${picked.length} விருப்ப நூல்கள்).`)} <a href="${base}/my-learning/" style="color:var(--crimson);margin-left:8px;">${bi("Open My Learning →", "எனது கற்றல் →")}</a></div>`;
      });
      document.getElementById("vwaPrintPlanBtn").addEventListener("click", () => window.print());
      document.getElementById("vwaCopyPlanLink").addEventListener("click", () => {
        const picked = persistCurrent();
        const url = `${window.location.origin}${window.location.pathname}?level=${lvl.level}&elec=${encodeURIComponent(picked.join(","))}`;
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).catch(() => {});
        document.getElementById("vwaPlanSavedToast").innerHTML = `<div class="vwa-toast">${bi("Share link copied:", "பகிர்வு இணைப்பு நகலெடுக்கப்பட்டது:")} <code style="font-size:0.8em;word-break:break-all;">${esc(url)}</code></div>`;
      });
    }
    render();
  }

  /* 7. Enrollment & Mentor Forms */
  function initEnrollmentForm() {
    const form = document.getElementById("vwaFreeEnrollForm");
    if (!form) return;
    const base = window.VWA_ROOT || "..";
    const params = new URLSearchParams(window.location.search);
    const lvlSel = document.getElementById("vwaEnrLevel");
    if (lvlSel && params.get("level")) lvlSel.value = params.get("level");
    const levelSlugs = { "1": "level-1-seeker", "2": "level-2-disciple", "3": "level-3-apprentice", "4": "level-4-practitioner", "5": "level-5-master", "6": "level-6-scholar", "7": "level-7-fellow" };

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const name = (document.getElementById("vwaEnrName").value || "").trim();
      const email = (document.getElementById("vwaEnrEmail").value || "").trim();
      const level = (document.getElementById("vwaEnrLevel").value || "1");
      const lang = (document.getElementById("vwaEnrLang").value || "Tamil");
      const tz = (document.getElementById("vwaEnrTz").value || "Americas");
      const lvlText = lvlSel && lvlSel.options[lvlSel.selectedIndex] ? lvlSel.options[lvlSel.selectedIndex].text : `Level ${level}`;

      try {
        const list = JSON.parse(localStorage.getItem(ENROLL_KEY) || "[]");
        list.push({ name, email, level, lang, tz, enrolledAt: new Date().toISOString() });
        localStorage.setItem(ENROLL_KEY, JSON.stringify(list));
        const lms = JSON.parse(localStorage.getItem(LMS_KEY) || '{"students":[]}');
        if (!Array.isArray(lms.students)) lms.students = [];
        const newId = "VWA-" + new Date().getFullYear() + "-" + String(1001 + lms.students.length);
        lms.students.push({ id: newId, name: name || "Seeker", grade: lvlText, completed: {}, assessments: [], notes: {}, createdAt: new Date().toISOString().slice(0, 10) });
        lms.activeStudentId = newId;
        localStorage.setItem(LMS_KEY, JSON.stringify(lms));
      } catch {}

      const slug = levelSlugs[String(level)] || "level-1-seeker";
      const mailSubj = encodeURIComponent(`Vedic Wisdom Academy — Live Q&A Request (${name || "Family"})`);
      const mailBody = encodeURIComponent(`Namaskaram,\n\nStudent: ${name}\nLevel: ${lvlText}\nLanguage: ${lang}\nTimezone: ${tz}\nEmail: ${email}\n`);
      const toast = document.getElementById("vwaEnrollResult");
      if (toast) {
        toast.innerHTML = `<div class="vwa-toast" role="status">
          <div style="margin-bottom:10px;">${bi(`Welcome, <strong>${esc(name)}</strong>. Your profile is active at Level ${esc(level)}.`, `வரவேற்கிறோம், <strong>${esc(name)}</strong>. நிலை ${esc(level)} கணக்கு உருவாக்கப்பட்டது.`)}</div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <a class="vwa-btn vwa-btn-primary vwa-btn-sm" href="${base}/levels/${slug}/">${bi(`Open Level ${esc(level)} →`, `நிலை ${esc(level)} திற →`)}</a>
            <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="${base}/study-plan/?level=${esc(level)}">${bi("Customize Study Plan", "பாடத்திட்டம் அமை")}</a>
            <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="mailto:gurukuladesam@gmail.com?subject=${mailSubj}&body=${mailBody}">${bi("Email Live Q&A Request", "நேரலை Q&A மின்னஞ்சல்")}</a>
          </div></div>`;
      }
      document.getElementById("vwaEnrName").value = "";
    });
  }

  function initMentorRequestForm() {
    const form = document.getElementById("vwaMentorReqForm");
    if (!form) return;
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const name = (document.getElementById("vwaMName").value || "").trim();
      const guide = (document.getElementById("vwaMGuide").value || "Teacher Lotus");
      const tz = (document.getElementById("vwaMTz").value || "Americas");
      const topic = (document.getElementById("vwaMTopic").value || "").trim();
      const subj = encodeURIComponent(`1-on-1 Guidance Request — ${name} (${guide})`);
      const body = encodeURIComponent(`Namaskaram,\n\nStudent/Parent: ${name}\nGuide: ${guide}\nTimezone: ${tz}\nTopic: ${topic}\n`);
      const out = document.getElementById("vwaMentorResult");
      if (out) {
        out.innerHTML = `<div class="vwa-toast" role="status">${bi("Request ready.", "கோரிக்கை தயார்.")} <a class="vwa-btn vwa-btn-primary vwa-btn-sm" style="margin-left:8px;" href="mailto:gurukuladesam@gmail.com?subject=${subj}&body=${body}">${bi("Send Request Email", "மின்னஞ்சல் அனுப்பு")}</a></div>`;
      }
    });
  }

  /* 8. Slim Reader Utility Bar Wiring (/reader/) */
  function initReaderErgonomics() {
    if (!document.body.classList.contains("vwa-workspace")) return;
    const SCALE_KEY = "vwa_reader_scale";
    let scale = Number(localStorage.getItem(SCALE_KEY) || "1") || 1;
    const applyScale = () => {
      scale = Math.max(0.85, Math.min(1.45, Math.round(scale * 100) / 100));
      document.body.style.setProperty("--vwa-reader-scale", String(scale));
      try { localStorage.setItem(SCALE_KEY, String(scale)); } catch {}
    };
    applyScale();
    const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.addEventListener("click", fn); };
    bind("vwaFontDec", () => { if (window.GKD_BOOK_ZOOM && window.GKD_BOOK_ZOOM(-10)) return; scale -= 0.1; applyScale(); });
    bind("vwaFontInc", () => { if (window.GKD_BOOK_ZOOM && window.GKD_BOOK_ZOOM(10)) return; scale += 0.1; applyScale(); });
    bind("vwaZenToggle", () => {
      const on = document.body.classList.toggle("vwa-zen");
      const b = document.getElementById("vwaZenToggle");
      if (b) b.classList.toggle("active", on);
    });
    bind("vwaTocToggle", () => {
      const lay = document.getElementById("wbLayout");
      if (lay) lay.classList.toggle("toc-collapsed");
    });
    bind("vwaAiToggle", () => {
      if (window.VWA_TOGGLE_GURU_PANEL) {
        window.VWA_TOGGLE_GURU_PANEL();
        return;
      }
      const sh = document.getElementById("vwaStudioShell");
      const btn = document.getElementById("vwaAiToggle");
      if (sh) {
        const collapsed = sh.classList.toggle("ai-collapsed");
        if (btn) btn.classList.toggle("active", !collapsed);
      }
    });
  }

  /* =====================================================================
     8B. DIGNIFIED GURUKULAM CELEBRATION ENGINE (Stars, Ranks & Temple-Bell Chimes)
     ===================================================================== */
  (function initCelebrateEngine() {
    if (window.GKD_CELEBRATE) return;
    const SOUND_KEY = "gkd_sound_muted_v1";
    const LMS_KEY = "gkd_univ_lms_v2";
    const COUNSEL_KEY = "vwa_counseling_v1";
    let audioCtx = null;

    const RANKS = [
      { min: 0,   icon: "🌱", en: "Arumbu Seeker",   ta: "அரும்பு ஆர்வலர்",   hi: "अंकुर साधक",     te: "అంకుర సాధకుడు" },
      { min: 6,   icon: "🪔", en: "Deepa Spark",     ta: "தீப சுடர்",        hi: "दीप ज्योति",      te: "దీప జ్యోతి" },
      { min: 20,  icon: "⭐", en: "Vidya Star",      ta: "வித்யா நட்சத்திரம்", hi: "विद्या नक्षत्र",  te: "విద్యా నక్షత్రం" },
      { min: 50,  icon: "🏅", en: "Dharma Ratna",    ta: "தர்ம ரத்னம்",       hi: "धर्म रत्न",       te: "ధర్మ రత్నం" },
      { min: 100, icon: "☀️", en: "Surya Scholar",   ta: "சூர்ய அறிஞர்",     hi: "सूर्य विद्वान",   te: "సూర్య విద్వాంసుడు" },
      { min: 250, icon: "👑", en: "Gurukulam Crown", ta: "குருகுல மகுடம்",    hi: "गुरुकुल मुकुट",   te: "గురుకుల కిరీటం" },
    ];

    function isMuted() {
      try { return localStorage.getItem(SOUND_KEY) === "1"; } catch { return false; }
    }
    function setMuted(m) {
      try { localStorage.setItem(SOUND_KEY, m ? "1" : "0"); } catch {}
      window.dispatchEvent(new CustomEvent("gkd:sound-changed", { detail: { muted: Boolean(m) } }));
    }
    function toggleMute() {
      const next = !isMuted();
      setMuted(next);
      if (!next) playNotes([523.25, 659.25], 0.14, 0.08);
      return next;
    }

    function getCtx() {
      if (audioCtx) {
        if (audioCtx.state === "suspended") { try { audioCtx.resume(); } catch {} }
        return audioCtx;
      }
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return null;
      try { audioCtx = new AC(); } catch { return null; }
      return audioCtx;
    }

    function playNotes(freqs, stepSec, gainPeak) {
      if (isMuted()) return;
      const ctx = getCtx();
      if (!ctx) return;
      const now = ctx.currentTime + 0.01;
      freqs.forEach((f, idx) => {
        try {
          const osc = ctx.createOscillator();
          const over = ctx.createOscillator();
          const gain = ctx.createGain();
          const t0 = now + idx * (stepSec || 0.11);
          const dur = 0.55;
          osc.type = "sine";
          osc.frequency.setValueAtTime(f, t0);
          over.type = "triangle";
          over.frequency.setValueAtTime(f * 2, t0);
          const overGain = ctx.createGain();
          overGain.gain.setValueAtTime(0.18, t0);

          gain.gain.setValueAtTime(0.0001, t0);
          gain.gain.exponentialRampToValueAtTime(gainPeak || 0.11, t0 + 0.025);
          gain.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);

          osc.connect(gain);
          over.connect(overGain);
          overGain.connect(gain);
          gain.connect(ctx.destination);

          osc.start(t0);
          over.start(t0);
          osc.stop(t0 + dur + 0.05);
          over.stop(t0 + dur + 0.05);
        } catch {}
      });
    }

    function computeTotalStars(stuOpt) {
      let stu = stuOpt;
      if (!stu) {
        try {
          const lms = JSON.parse(localStorage.getItem(LMS_KEY) || "null");
          if (lms && Array.isArray(lms.students)) {
            stu = lms.students.find((s) => s.id === lms.activeStudentId) || lms.students[0];
          }
        } catch {}
      }
      if (!stu) return 0;
      const lessonKeys = Object.keys(stu.completed || {});
      let stars = lessonKeys.length * 3; // Generous: +3 stars per completed lesson
      // Curiosity bonus stars (+1 per lesson Q&A explored)
      stars += Object.keys(stu.curiosityStars || {}).length;
      // Chapter Crown bonus: group completed lessons by book+chapter (if >= 7 in a chapter, +10 bonus)
      const chCounts = {};
      lessonKeys.forEach((k) => {
        const m = String(k).match(/^(b[^:]+):(\d+)\./);
        if (m) {
          const ck = `${m[1]}:c${m[2]}`;
          chCounts[ck] = (chCounts[ck] || 0) + 1;
        }
      });
      Object.values(chCounts).forEach((cnt) => { if (cnt >= 7) stars += 10; });
      // Quiz stars (+5 to +15 per assessed chapter)
      const bestQuiz = {};
      (stu.assessments || []).forEach((a) => {
        const ck = `b${a.bookKey}:c${a.chapterIndex}`;
        if (!bestQuiz[ck] || a.percentage > bestQuiz[ck]) bestQuiz[ck] = a.percentage || 0;
      });
      Object.values(bestQuiz).forEach((pct) => {
        stars += pct >= 90 ? 15 : pct >= 75 ? 10 : 5;
      });
      // Counseling mini-book stars (+5 per session, +5 vow, +1 per checked step, +15 full course)
      try {
        const cAll = JSON.parse(localStorage.getItem(COUNSEL_KEY) || "{}");
        const myC = cAll[stu.id] || {};
        Object.values(myC).forEach((rec) => {
          if (!rec) return;
          const sCnt = (rec.completedSessions || []).length;
          stars += sCnt * 5;
          if (rec.vowSigned) stars += 5;
          if (sCnt >= 6) stars += 15;
          Object.values(rec.checkedSteps || {}).forEach((arr) => {
            if (Array.isArray(arr)) stars += arr.length;
          });
        });
      } catch {}
      return stars;
    }

    function getRank(stars) {
      let cur = RANKS[0];
      let next = RANKS[1] || null;
      for (let i = 0; i < RANKS.length; i++) {
        if (stars >= RANKS[i].min) {
          cur = RANKS[i];
          next = RANKS[i + 1] || null;
        }
      }
      return { cur, next, toNext: next ? Math.max(0, next.min - stars) : 0 };
    }

    let toastTimer = null;
    function showAwardToast(opts) {
      const o = opts || {};
      let host = document.getElementById("gkdAwardToast");
      if (!host) {
        host = document.createElement("div");
        host.id = "gkdAwardToast";
        host.className = "gkd-award-toast no-print";
        host.setAttribute("role", "status");
        host.setAttribute("aria-live", "polite");
        document.body.appendChild(host);
      }
      host.innerHTML = `
        <div class="gkd-award-toast-icon">${o.icon || "★"}</div>
        <div class="gkd-award-toast-body">
          <div class="gkd-award-toast-kicker">${o.kicker || "Gurukulam Vidya Award"}</div>
          <div class="gkd-award-toast-title">${o.title || "Well Done!"}</div>
          ${o.subtitle ? `<div class="gkd-award-toast-sub">${o.subtitle}</div>` : ""}
        </div>
        ${o.starsText ? `<div class="gkd-award-toast-pill">${o.starsText}</div>` : ""}
      `;
      host.classList.remove("show");
      void host.offsetWidth;
      host.classList.add("show");
      if (toastTimer) clearTimeout(toastTimer);
      toastTimer = setTimeout(() => host.classList.remove("show"), o.duration || 4200);
    }

    window.GKD_CELEBRATE = {
      RANKS,
      isMuted,
      setMuted,
      toggleMute,
      chimeStep: () => playNotes([587.33, 739.99], 0.09, 0.075),
      chimeLesson: () => playNotes([523.25, 659.25, 783.99, 1046.5], 0.095, 0.105),
      chimeChapter: () => playNotes([523.25, 659.25, 783.99, 987.77, 1046.5, 1318.5], 0.09, 0.12),
      computeTotalStars,
      getRank,
      showAwardToast,
    };
  })();

  /* =====================================================================
     8C. BOOK SYLLABUS WARM RED BAR + LIVE CHAPTER STAR TRACKER (/books/<slug>/)
     ===================================================================== */
  function initBookSyllabusChrome() {
    const planBtn = document.getElementById("vwaBookPlanBtn");
    const syllabus = document.querySelector(".vwa-syllabus");
    if (!planBtn || !syllabus) return;
    const bookKey = String(planBtn.dataset.planBook || "");
    if (!bookKey) return;

    const main = document.querySelector("main");
    const root = (window.VWA_ROOT || "../..").replace(/\/$/, "");
    const h1 = document.querySelector(".vwa-h1");
    const bookTitleHtml = h1 ? h1.innerHTML : `Book ${bookKey}`;

    let completedMap = {};
    let totalStars = 0;
    let rankInfo = null;
    try {
      const lms = JSON.parse(localStorage.getItem("gkd_univ_lms_v2") || "null");
      const stu = lms && Array.isArray(lms.students)
        ? (lms.students.find((s) => s.id === lms.activeStudentId) || lms.students[0])
        : null;
      completedMap = (stu && stu.completed) || {};
      if (window.GKD_CELEBRATE) {
        totalStars = window.GKD_CELEBRATE.computeTotalStars(stu);
        rankInfo = window.GKD_CELEBRATE.getRank(totalStars);
      }
    } catch {}

    // Enhance every chapter accordion on /books/<slug>/ with live golden star tracking!
    const accs = Array.from(syllabus.querySelectorAll("details.vwa-ch-acc"));
    let bookDone = 0;
    let bookTotal = 0;
    accs.forEach((acc) => {
      const links = Array.from(acc.querySelectorAll(".vwa-lesson-link"));
      let chDone = 0;
      links.forEach((lnk) => {
        const codeEl = lnk.querySelector(".vwa-lesson-code");
        const code = codeEl ? codeEl.textContent.trim() : "";
        const isDone = Boolean(code && completedMap[`b${bookKey}:${code}`]);
        if (isDone) {
          chDone++;
          lnk.classList.add("is-completed");
          if (!lnk.querySelector(".gkd-les-star-tag")) {
            const st = document.createElement("span");
            st.className = "gkd-les-star-tag";
            st.textContent = "★★★";
            lnk.appendChild(st);
          }
        }
      });
      bookDone += chDone;
      bookTotal += links.length;
      const sum = acc.querySelector("summary");
      if (sum && !sum.querySelector(".gkd-syl-ch-stars")) {
        const badge = document.createElement("span");
        const isCrown = links.length > 0 && chDone === links.length;
        badge.className = `gkd-syl-ch-stars ${isCrown ? "crown" : (chDone > 0 ? "active" : "")}`;
        badge.innerHTML = isCrown
          ? `👑 ${chDone}/${links.length} · ★ ${chDone * 3 + 10}`
          : `★ ${chDone}/${links.length}`;
        sum.insertBefore(badge, sum.lastElementChild);
      }
    });

    // Inject cohesive Sub-Navigation Bar with View-Mode Pills on Book View (/books/<slug>/)
    // Show Audio/Video Tutorials ONLY for student/academic books (A, B, C, 1..15)
    const academicKeys = new Set(["A", "B", "C", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15"]);
    const showTutorials = academicKeys.has(String(bookKey).trim().toUpperCase());
    if (main && !document.getElementById("vwaBookTopBar")) {
      const bar = document.createElement("div");
      bar.id = "vwaBookTopBar";
      bar.className = "vwa-slim-bar vwa-book-top-bar no-print";
      const pct = bookTotal > 0 ? Math.round((bookDone / bookTotal) * 100) : 0;
      const rIcon = rankInfo ? rankInfo.cur.icon : "⭐";
      const encK = encodeURIComponent(bookKey);
      bar.innerHTML = `
        <div class="vwa-slim-group">
          <a class="vwa-slim-btn" href="${root}/books/">← ${bi("Library", "நூலகம்")}</a>
          <span class="vwa-slim-title">${bookTitleHtml}</span>
          <span class="vwa-slim-star-pill">${rIcon} ★ ${totalStars} · ${bookDone}/${bookTotal} (${pct}%)</span>
        </div>
        <div class="vwa-mode-pills" role="navigation" aria-label="Book View Modes">
          <a class="vwa-mode-pill active" href="${root}/reader/?book=${encK}&ch=1&view=book">📚 ${bi("Book Reader", "புத்தக வாசிப்பு")}</a>
          <a class="vwa-mode-pill" href="${root}/reader/?book=${encK}&ch=1&view=web">📖 ${bi("Web Reader", "வலை வாசிப்பு")}</a>
          ${showTutorials ? `<a class="vwa-mode-pill" href="${root}/reader/?book=${encK}&ch=1&view=audio">🎧 ${bi("Audio Tutorial", "ஒலி வகுப்பு")}</a>
          <a class="vwa-mode-pill" href="${root}/reader/?book=${encK}&ch=1&view=video">▶ ${bi("Video Tutorial", "காணொளி வகுப்பு")}</a>` : ""}
        </div>
      `;
      main.prepend(bar);
    }
  }

  /* 9. Executive Child & Learner Diagnostic Assessment (/assessment/) */
  async function initChildAssessment() {
    const form = document.getElementById("vwaAssessForm");
    const out = document.getElementById("vwaAssessReport");
    if (!form || !out) return;
    const base = window.VWA_ROOT || "..";
    let academy = null, catalog = null, coursesData = null;
    try {
      const [aRes, cRes, chRes] = await Promise.all([
        fetch(`${base}/data/academy_levels.json?v=6.0`),
        fetch(`${base}/data/catalog.json?v=6.0`),
        fetch(`${base}/data/character_courses.json?v=6.0`),
      ]);
      academy = await aRes.json();
      catalog = await cRes.json();
      coursesData = await chRes.json();
    } catch { return; }

    const bookMap = {};
    (catalog.books || []).forEach((b) => { bookMap[String(b.key)] = b; });
    const courseMap = {};
    ((coursesData && coursesData.courses) || []).forEach((c) => { courseMap[c.id] = c; });

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const childName = (document.getElementById("vaName").value || "").trim() || (getLang() === "ta" ? "மாணவர்" : "Your Learner");
      const age = document.getElementById("vaAge").value;
      const understanding = Number(document.getElementById("vaUnderstanding").value || 1);
      const motivation = document.getElementById("vaMotivation").value;
      const longTerm = document.getElementById("vaLongTerm").value;
      const weeklyTime = document.getElementById("vaTime").value;
      const shortGoals = Array.from(form.querySelectorAll('input[name="vaShort"]:checked')).map((c) => c.value);

      // Compute tailored starting level (1..7)
      let baseLvl = 1;
      if (age === "5-7") baseLvl = 1;
      else if (age === "8-10") baseLvl = understanding >= 3 ? 2 : 1;
      else if (age === "11-13") baseLvl = understanding >= 3 ? 3 : 2;
      else if (age === "14-17") baseLvl = understanding >= 4 ? 4 : (understanding >= 2 ? 3 : 2);
      else if (age === "18+") baseLvl = understanding >= 4 ? 6 : (understanding >= 3 ? 5 : 4);

      if (motivation === "gentle" && baseLvl > 1 && age !== "18+") baseLvl = Math.max(1, baseLvl - 1);
      if (longTerm === "fellowship" && age === "18+" && understanding >= 4) baseLvl = Math.min(7, baseLvl + 1);

      const lvl = academy.levels.find((l) => l.level === baseLvl) || academy.levels[0];
      const coreKeys = lvl.mandatory_books.map(String);

      // Map goals to tailored Elective books
      const elecSet = new Set();
      const addIfNew = (k) => { if (bookMap[k] && !coreKeys.includes(k)) elecSet.add(k); };
      if (shortGoals.includes("focus")) { addIfNew("2"); addIfNew(baseLvl >= 4 ? "12" : "5"); }
      if (shortGoals.includes("respect")) { addIfNew("1"); addIfNew("4"); }
      if (shortGoals.includes("heroes")) { addIfNew(baseLvl >= 3 ? "15" : "2"); addIfNew(baseLvl >= 4 ? "16" : "3"); }
      if (shortGoals.includes("bhakti")) { addIfNew("6"); }
      if (shortGoals.includes("leadership")) { addIfNew("7"); addIfNew("8"); }
      if (shortGoals.includes("emotional")) { addIfNew("9"); addIfNew("10"); }
      if (longTerm === "yoga") { addIfNew("12"); addIfNew("11"); }
      if (longTerm === "bhakti") { addIfNew("6"); addIfNew("15"); }
      if (longTerm === "vedanta") { addIfNew("10"); addIfNew("11"); addIfNew("13"); }
      if (longTerm === "fellowship") { addIfNew("18"); addIfNew("21"); addIfNew("24"); }
      // Ensure at least 2 level-appropriate electives
      lvl.elective_books.map(String).forEach((k) => { if (elecSet.size < 3) addIfNew(k); });
      const recElecs = [...elecSet].slice(0, 4);

      // Map goals & age to 4 matching Badge-Driven Character Courses
      const recCourseIds = [];
      const pushCourse = (id) => { if (courseMap[id] && !recCourseIds.includes(id)) recCourseIds.push(id); };
      if (shortGoals.includes("focus")) { pushCourse("reduce-gaming-addiction"); pushCourse("deep-study-focus"); }
      if (shortGoals.includes("respect")) { pushCourse("learn-and-earn-respect"); pushCourse("learn-golden-virtues"); }
      if (shortGoals.includes("heroes")) { pushCourse("diaspora-cultural-pride"); pushCourse("peer-pressure-courage"); }
      if (shortGoals.includes("bhakti")) { pushCourse("learn-sacred-mantras"); pushCourse("cosmic-wonder"); }
      if (shortGoals.includes("leadership")) { pushCourse("karma-accountability"); pushCourse("mindful-money-habits"); }
      if (shortGoals.includes("emotional")) { pushCourse("anger-emotional-reset"); pushCourse("exam-anxiety-calm"); }
      if (age === "14-17" || age === "18+") pushCourse("teen-purpose-swadharma");
      ["reduce-gaming-addiction", "increase-physical-social-interest", "learn-and-earn-respect", "learn-sacred-mantras"].forEach((id) => {
        if (recCourseIds.length < 4) pushCourse(id);
      });
      const recCourses = recCourseIds.slice(0, 4).map((id) => courseMap[id]).filter(Boolean);

      // Tailored coaching strategy based on motivation + weekly time
      const strategyMap = {
        gentle: {
          en: "Start with zero homework pressure: 15-minute visual stories twice a week alongside a parent, celebrating one small real-life habit each Sunday.",
          ta: "தேர்வு அழுத்தமின்றி வாரம் இருமுறை 15 நிமிடப் படக்கதைகளாகப் பெற்றோருடன் இணைந்து கற்று, ஞாயிறு தோறும் ஒரு சிறிய நற்பழக்கத்தைப் பாராட்டுங்கள்.",
        },
        curious: {
          en: "Combine 2 animated lessons per week with the 7-question Self-Inquiry discussion at the dinner table and weekend Live Q&A circles.",
          ta: "வாரம் 2 அனிமேஷன் பாடங்களுடன் 7 சுய விசாரணைக் கேள்விகளைக் குடும்பமாக உரையாடி, வார இறுதி நேரலை Q&A வகுப்பில் பங்கேற்கவும்.",
        },
        driven: {
          en: "Follow a steady 3-session weekly rhythm: chapter reading, chapter reflection quiz, and monthly 1-on-1 mentor guidance to deepen clarity.",
          ta: "வாரம் 3 முறை இயல் வாசிப்பு, இயல் மதிப்பீட்டுத் தேர்வு மற்றும் மாதந்தோறும் 1-க்கு-1 வழிகாட்டலுடன் ஆழமாகப் பயிலலாம்.",
        },
      };
      const strat = strategyMap[motivation] || strategyMap.curious;
      const paceMap = {
        "light": { en: "1–1.5 hrs / week (1 lesson + family reflection)", ta: "வாரம் 1–1.5 மணி (1 பாடம் + குடும்ப உரையாடல்)" },
        "steady": { en: "2–3 hrs / week (2 lessons + Live Q&A circle)", ta: "வாரம் 2–3 மணி (2 பாடங்கள் + நேரலை Q&A)" },
        "deep": { en: "4+ hrs / week (3+ lessons + chapter quiz & mentorship)", ta: "வாரம் 4+ மணி (3+ பாடங்கள் + தேர்வு & வழிகாட்டல்)" },
      };
      const pace = paceMap[weeklyTime] || paceMap.steady;

      const renderRecRow = (k, badgeEn, badgeTa) => {
        const b = bookMap[k];
        if (!b) return "";
        const shortEn = (b.title_en || "").split("—")[0].trim();
        return `<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 14px;border:1px solid var(--border);border-radius:var(--radius-xs);background:#FFFFFF;flex-wrap:wrap;">
          <div>
            <div style="font-weight:700;font-size:0.93rem;">${bi(esc(shortEn), esc(b.title_ta))} <span class="vwa-tag vwa-tag-rec">${bi(badgeEn, badgeTa)}</span></div>
            <div style="font-size:0.8rem;color:var(--ink-2);">${bi(esc(b.title_ta), esc(shortEn))} · ${b.chapters || 7} ${bi("chapters", "இயல்கள்")} · ${b.lessons || 49} ${bi("lessons", "பாடங்கள்")}</div>
          </div>
          <div style="display:flex;gap:8px;">
            <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="${base}/books/${esc(b.slug || "")}/">${bi("Syllabus", "பாடத்திட்டம்")}</a>
            <a class="vwa-btn vwa-btn-primary vwa-btn-sm" href="${base}/reader/?book=${esc(k)}&ch=1">${bi("Read", "படி")}</a>
          </div>
        </div>`;
      };

      // Save recommendation immediately to Study Plan store
      try {
        const { activeId } = getLmsStudents();
        const st = loadPlanStore();
        st.byStudent[activeId] = st.byStudent[activeId] || {};
        st.byStudent[activeId][String(lvl.level)] = {
          level: lvl.level, rank: lvl.rank_en, color: lvl.color_name,
          mandatory: coreKeys, electives: recElecs, updatedAt: new Date().toISOString(),
        };
        savePlanStore(st);
      } catch {}

      out.style.display = "block";
      out.innerHTML = `
        <div class="vwa-card" style="border-color:var(--ink);border-width:1.5px;">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:16px;flex-wrap:wrap;padding-bottom:20px;border-bottom:1px solid var(--border);">
            <div>
              <div class="vwa-eyebrow" style="margin-bottom:6px;">${bi(`Personalized Curriculum Recommendation · ${esc(childName)}`, `தனிப்பயன் பாடப் பரிந்துரை · ${esc(childName)}`)}</div>
              <h2 class="vwa-h2" style="margin:0 0 6px;">${bi(`Level ${lvl.level}: ${esc(lvl.rank_en)} (${esc(lvl.color_name)} · ${esc(lvl.duration_en)})`, `நிலை ${lvl.level}: ${esc(lvl.rank_ta.split("(")[0].trim())} (${esc(lvl.color_ta)} · ${esc(lvl.duration_ta)})`)}</h2>
              <p style="margin:0;color:var(--ink-2);max-width:66ch;">${esc(lvl.meaning_en)}</p>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;" class="no-print">
              <a class="vwa-btn vwa-btn-crimson vwa-btn-sm" href="${base}/study-plan/?level=${lvl.level}&elec=${encodeURIComponent(recElecs.join(","))}">${bi("Open in Study Plan →", "பாடத்திட்டத்தில் திற →")}</a>
              <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" onclick="window.print()">${bi("Print Report", "அச்சிடு")}</button>
            </div>
          </div>

          <div class="vwa-pillars" style="margin:24px 0;">
            <div class="vwa-pillar" style="border-top-color:var(--border-strong);">
              <div class="vwa-pillar-num">${bi("Recommended Pace", "பரிந்துரைக்கப்படும் வேகம்")}</div>
              <h3>${bi(pace.en, pace.ta)}</h3>
              <p>${bi("Designed to fit comfortably alongside regular school with zero exam pressure.", "வழக்கமான பள்ளிப் படிப்போடு எவ்வித அழுத்தமுமின்றி இணைந்து பயில ஏற்றது.")}</p>
            </div>
            <div class="vwa-pillar" style="border-top-color:var(--border-strong);">
              <div class="vwa-pillar-num">${bi("Motivation Strategy", "ஆர்வ வளர்ப்பு முறை")}</div>
              <h3>${bi("Tailored Weekly Approach", "வாராந்திர அணுகுமுறை")}</h3>
              <p>${bi(strat.en, strat.ta)}</p>
            </div>
            <div class="vwa-pillar" style="border-top-color:var(--border-strong);">
              <div class="vwa-pillar-num">${bi("Primary Guide", "முதன்மை வழிகாட்டி")}</div>
              <h3>${lvl.level <= 4 ? bi("Teacher Lotus (Foundational & Advanced)", "ஆசிரியை தாமரை (அடிப்படை & மேம்பாடு)") : bi("Guru (Mastery & Research)", "குரு (நிறைவு & ஆய்வு)")}</h3>
              <p>${bi("Pre-recorded animated classes + Weekly Live Q&A + On-demand 1-on-1 mentoring.", "அனிமேஷன் வகுப்புகள் + வாராந்திர நேரலை Q&A + 1-க்கு-1 வழிகாட்டல்.")}</p>
            </div>
          </div>

          <div style="display:grid;grid-template-columns:1fr 1fr;gap:24px;" class="vwa-two-col">
            <div>
              <div class="vwa-eyebrow" style="margin-bottom:8px;">${bi(`Mandatory Core (${coreKeys.length} Books)`, `கட்டாய அடிப்படை நூல்கள் (${coreKeys.length})`)}</div>
              <div style="display:grid;gap:8px;">${coreKeys.map((k) => renderRecRow(k, "Core", "கட்டாயம்")).join("")}</div>
            </div>
            <div>
              <div class="vwa-eyebrow" style="margin-bottom:8px;">${bi(`Goal-Matched Electives (${recElecs.length} Books)`, `இலக்கு சார்ந்த விருப்ப நூல்கள் (${recElecs.length})`)}</div>
              <div style="display:grid;gap:8px;">${recElecs.map((k) => renderRecRow(k, "Goal Match", "பொருத்தம்")).join("")}</div>
            </div>
          </div>

          ${recCourses.length ? `
          <div style="margin-top:24px;padding-top:20px;border-top:1px solid var(--border);">
            <div class="vwa-eyebrow" style="margin-bottom:10px;">${bi(`Recommended Badge-Driven Character Courses (${recCourses.length})`, `பரிந்துரைக்கப்படும் நற்பண்புப் பதக்கப் பாடங்கள் (${recCourses.length})`)}</div>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;">
              ${recCourses.map((c) => `
                <a href="${base}/courses/${esc(c.id)}/" style="text-decoration:none;color:var(--ink);background:${c.tint};border:1px solid ${c.color};border-radius:10px;padding:14px;">
                  <div style="font-size:0.72rem;font-weight:700;color:${c.color};text-transform:uppercase;margin-bottom:4px;">${bi(esc(c.badge_en), esc(c.badge_ta))}</div>
                  <div style="font-weight:700;font-size:0.92rem;margin-bottom:4px;">${bi(esc(c.title_en), esc(c.title_ta))}</div>
                  <div style="font-size:0.8rem;color:var(--ink-2);">${esc(c.duration)}</div>
                </a>`).join("")}
            </div>
          </div>` : ""}

          <div style="margin-top:24px;padding-top:20px;border-top:1px solid var(--border);display:flex;gap:12px;flex-wrap:wrap;" class="no-print">
            <a class="vwa-btn vwa-btn-crimson" href="${base}/student/">${bi("Launch Student Mode →", "மாணவர் பகுதியைத் திற →")}</a>
            <a class="vwa-btn vwa-btn-primary" href="${base}/levels/${esc(lvl.slug || "level-1-seeker")}/">${bi(`Explore Level ${lvl.level} Page →`, `நிலை ${lvl.level} பக்கம் →`)}</a>
            <a class="vwa-btn vwa-btn-outline" href="${base}/courses/">${bi("All 20 Character Courses", "20 நற்பண்புப் பாடங்கள்")}</a>
          </div>
        </div>
      `;
      out.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  function closeAllMegaMenus() {
    document.querySelectorAll(".vwa-nav-drop.open, .vwa-mega-item.open").forEach((d) => {
      d.classList.remove("open");
      const t = d.querySelector(".vwa-nav-drop-btn, .vwa-mega-trigger");
      if (t) t.setAttribute("aria-expanded", "false");
    });
    document.body.classList.remove("vwa-mega-open");
  }

  function initNavDropdowns() {
    // Prime / Netflix direct-navigation model: clicking any top-nav pill goes straight
    // to its colorful visual hub page (no hover/click mega-menu popups).
    closeAllMegaMenus();
    document.querySelectorAll(".vwa-mega-panel, #vwaMegaBackdrop").forEach((el) => {
      el.setAttribute("aria-hidden", "true");
    });
  }

  function bootAll() {
    initLangSwitch();
    initMobileNav();
    initNavDropdowns();
    initLevelFinder();
    initVideoPosters();
    initBooksCatalog();
    initBookPageControls();
    initBookSyllabusChrome();
    initStudyPlanner();
    initEnrollmentForm();
    initMentorRequestForm();
    initReaderErgonomics();
    initChildAssessment();
    if (window.GkdAuth && window.GkdAuth.boot) window.GkdAuth.boot();
    if (window.GKD_MOUNT_PRIME_HUB) window.GKD_MOUNT_PRIME_HUB();
  }

  window.VWA_REINIT = bootAll;

  document.addEventListener("DOMContentLoaded", () => {
    bootAll();
    const root = (window.VWA_ROOT || ".").replace(/\/$/, "");

    // Auto-mount Unified Seamless Shell v37.0 (Combo B golden crest, uncut Chakra, South Asia map & tricolor hairline)
    const isReaderPage = document.body.classList.contains("vwa-reader-page") || /\/reader(\/|$)/i.test(location.pathname);
    if (!isReaderPage && !document.getElementById("gkdUnifiedShellCss")) {
      const uc = document.createElement("link");
      uc.id = "gkdUnifiedShellCss";
      uc.rel = "stylesheet";
      uc.href = `${root}/assets/css/gkd-unified-shell.css?v=54.0`;
      document.head.appendChild(uc);
    }
    if (!IS_EMBED && !isReaderPage && !window.__GKD_UNIFIED_SHELL_LOADER__) {
      window.__GKD_UNIFIED_SHELL_LOADER__ = true;
      const us = document.createElement("script");
      us.src = `${root}/assets/js/gkd-unified-shell.js?v=45.0`;
      us.defer = true;
      document.body.appendChild(us);
    }

    // Auto-mount Scalable Library Reading Progress & 7-Role Tracker Engine
    if (!window.__GKD_READING_TRACKER_LOADER__) {
      window.__GKD_READING_TRACKER_LOADER__ = true;
      const rt = document.createElement("script");
      rt.src = `${root}/assets/js/gkd-reading-tracker.js?v=27.0`;
      rt.defer = true;
      document.body.appendChild(rt);
    }

    // Auto-mount Universal Direct Book Download Engine (all 233+ books — PDF + Offline eBook)
    if (!window.__GKD_BOOK_DOWNLOAD_LOADER__) {
      window.__GKD_BOOK_DOWNLOAD_LOADER__ = true;
      const dl = document.createElement("script");
      dl.src = `${root}/assets/js/book-download.js?v=27.0`;
      dl.defer = true;
      document.body.appendChild(dl);
    }

    // Auto-mount Google Sign-In, 7-Role Experience, Settings & Search (v27.0 4-Language)
    if (!window.__GKD_AUTH_SETTINGS_LOADER__) {
      window.__GKD_AUTH_SETTINGS_LOADER__ = true;
      const au = document.createElement("script");
      au.src = `${root}/assets/js/gkd-auth-settings.js?v=33.0`;
      au.defer = true;
      document.body.appendChild(au);
    }

    // Auto-mount Persistent Cross-Page Music Player + PJAX Router (skip inside embedded popups)
    if (!IS_EMBED && !window.__GKD_PERSISTENT_MUSIC_LOADER__) {
      window.__GKD_PERSISTENT_MUSIC_LOADER__ = true;
      const pm = document.createElement("script");
      pm.src = `${root}/assets/js/persistent-music.js?v=27.0`;
      pm.defer = true;
      document.body.appendChild(pm);
    }

    // Auto-mount Prime/Netflix Colorful Visual Hub Shell for all 7 top-nav pill pages
    if (!IS_EMBED && !window.__GKD_PRIME_HUB_LOADER__) {
      window.__GKD_PRIME_HUB_LOADER__ = true;
      const ph = document.createElement("script");
      ph.src = `${root}/assets/js/prime-hub-shell.js?v=30.0`;
      ph.defer = true;
      document.body.appendChild(ph);
    }

    // Full book pages (/books/<slug>/) open directly in Web Reader mode (skip if ?embed=1 or ?syllabus=1)
    try {
      const spBook = new URLSearchParams(location.search);
      const isBookSubpage = /\/books\/[^/]+\/?$/.test(location.pathname);
      if (isBookSubpage && spBook.get("embed") !== "1" && spBook.get("syllabus") !== "1") {
        let bk = "";
        const planBtn = document.getElementById("vwaBookPlanBtn");
        if (planBtn && planBtn.dataset && planBtn.dataset.planBook) {
          bk = planBtn.dataset.planBook.trim();
        }
        if (!bk) {
          const atlasEl = document.querySelector("[data-atlas-spec^='book_']");
          if (atlasEl) bk = atlasEl.getAttribute("data-atlas-spec").replace(/^book_/, "").trim();
        }
        if (!bk) {
          const rLink = document.querySelector("a[href*='reader/?book=']");
          if (rLink) {
            const m = String(rLink.getAttribute("href") || "").match(/[?&]book=([^&]+)/);
            if (m) bk = decodeURIComponent(m[1]);
          }
        }
        if (bk) {
          const target = `${root}/reader/?book=${encodeURIComponent(bk)}&ch=1&view=web`;
          window.location.replace(target);
          return;
        }
      }
    } catch {}

    // Auto-mount context-sensitive AI Guru (bottom-left inside learning books, including fullscreen embedded reader)
    const isLearningBookPage = /\/(reader|books|boards|courses)\//.test(location.pathname);
    if ((!IS_EMBED || isLearningBookPage) && !window.__GKD_AI_ASSISTANT_LOADER__) {
      window.__GKD_AI_ASSISTANT_LOADER__ = true;
      const s = document.createElement("script");
      s.src = `${root}/assets/js/gkd-ai-assistant.js?v=37.0`;
      s.defer = true;
      document.body.appendChild(s);
    }
  });
})();
