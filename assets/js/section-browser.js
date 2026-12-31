/* Pure Modality Browser — Guru Kula Desam
 * Separates Reading (Books), Guidance (Courses), Student Academics (Lessons),
 * Watching (Videos), and Listening (Audios) into isolated lazy-loaded tabs
 * with sub-categories strictly on the left sidebar.
 */
(() => {
  "use strict";

  const R2_COV = "https://media.gurukuladesam.org/assets/covers";
  const R2_CH = "https://media.gurukuladesam.org/assets/chapters";
  const STYLE_ID = "gkd-sb-style";
  const PAGE_SIZE = 30;

  const PURANA_KEYS = new Set(["211","212","213","214","215","216","217","218","219","220","221","222","223","224","225","226","227","228"]);
  const ITIHASA_KEYS = new Set(["229","230","231","232","233","234","46","47"]);
  const LESSON_TIERS = new Set(["Pre-School", "School", "UG", "PG", "PhD"]);

  const TABS = [
    { id: "books", roman: "I", en: "Books", ta: "நூல்கள்", hi: "पुस्तकें", te: "పుస్తకాలు" },
    { id: "courses", roman: "II", en: "Courses", ta: "வழிகாட்டிப் பாடங்கள்", hi: "कोर्स", te: "కోర్సులు" },
    { id: "lessons", roman: "III", en: "Lessons", ta: "மாணவர் பாடங்கள்", hi: "छात्र पाठ", te: "విద్యార్థి పాఠాలు" },
    { id: "videos", roman: "IV", en: "Videos", ta: "காணொளிகள்", hi: "वीडियो", te: "వీడియోలు" },
    { id: "audios", roman: "V", en: "Audios", ta: "ஒலித்தொகுப்புகள்", hi: "ऑडियो", te: "ఆడియోలు" },
  ];
  const MAX_SUB_PILLS = 8;

  const getLang = () => document.documentElement.dataset.lang || "en";
  const L = (obj, enKey, taKey) => {
    const l = getLang();
    if (typeof obj === "string") return obj;
    return obj[l] || obj[`${enKey}_${l}`] || obj[enKey] || obj[`${enKey}_en`] || obj[taKey] || "";
  };
  const esc = (s) => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

  function injectStyles() {
    if (document.getElementById(STYLE_ID)) return;
    const st = document.createElement("style");
    st.id = STYLE_ID;
    st.textContent = `
      /* Hide legacy mixed Netflix row mount & old 7-pill bar cleanly */
      body.gkl-netflix-home .gkl-hero-cats-bar,
      body.gkl-netflix-home #gklNfRowsMount,
      body.gkl-netflix-home #gklNfSentinel { display: none !important; }

      /* Shared left/right page rail so header, hero billboard, and book catalog share one spacious left X-axis */
      body.gkl-netflix-home {
        --gkd-home-pad-l: clamp(48px, 5.6%, 96px);
        --gkd-home-pad-r: clamp(82px, 5.6%, 96px);
      }
      @media (max-width: 768px) {
        body.gkl-netflix-home {
          --gkd-home-pad-l: 16px;
          --gkd-home-pad-r: 16px;
        }
      }
      body.vwa-site.gkl-netflix-home:not(.vwa-reader-page) .vwa-header-inner {
        max-width: 100% !important;
        padding-left: var(--gkd-home-pad-l) !important;
        padding-right: var(--gkd-home-pad-r) !important;
      }
      body.gkl-netflix-home .gkl-nf-billboard-content {
        max-width: 100% !important;
        width: 100% !important;
        margin: 0 !important;
        padding: 20px var(--gkd-home-pad-r) 26px var(--gkd-home-pad-l) !important;
      }
      body.gkl-netflix-home #gklNetflixPane > .vwa-container {
        max-width: 100% !important;
        width: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
      }
      body.gkl-netflix-home .gkl-bottom-inner {
        max-width: 100% !important;
        padding-left: var(--gkd-home-pad-l) !important;
        padding-right: var(--gkd-home-pad-r) !important;
      }

      .gkd-sb-shell {
        width: 100%; max-width: 100%; margin: 0;
        padding: 12px var(--gkd-home-pad-r) 64px var(--gkd-home-pad-l);
        box-sizing: border-box;
      }

      /* Primary Section Navigation — Monumental Editorial Archival Index Tabs (NOT pills) */
      .gkd-sb-tabs {
        display: flex; align-items: stretch; gap: clamp(18px, 3vw, 38px); flex-wrap: nowrap;
        overflow-x: auto; scrollbar-width: none;
        border-bottom: 1px solid rgba(255, 255, 255, 0.12);
        margin-bottom: 14px;
      }
      .gkd-sb-tabs::-webkit-scrollbar { display: none; }
      .gkd-sb-tab {
        position: relative;
        display: inline-flex; align-items: baseline; gap: 8px; flex-shrink: 0;
        padding: 12px 2px 14px;
        border: none; border-radius: 0;
        background: transparent;
        color: #8E9BAE;
        font-family: "Cinzel", "Noto Serif Tamil", "Noto Serif Devanagari", "Noto Serif Telugu", Georgia, serif;
        font-size: 0.96rem; font-weight: 600; letter-spacing: 0.09em; text-transform: uppercase;
        cursor: pointer; white-space: nowrap;
        transition: color 0.18s ease, background 0.18s ease;
      }
      .gkd-sb-tab .gkd-sb-roman {
        font-size: 0.70rem; letter-spacing: 0.10em;
        color: rgba(232, 184, 68, 0.48);
        font-weight: 700;
      }
      .gkd-sb-tab::after {
        content: ""; position: absolute; left: 0; right: 0; bottom: -1px; height: 2px;
        background: transparent;
        transform: scaleX(0); transform-origin: left center;
        transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), background-color 0.22s ease;
      }
      .gkd-sb-tab:hover { color: #E2E8F0; }
      .gkd-sb-tab:hover::after { background: rgba(232, 184, 68, 0.42); transform: scaleX(1); }
      .gkd-sb-tab.active {
        color: #F6DE9C;
        font-weight: 700;
        background: linear-gradient(180deg, transparent 42%, rgba(232, 184, 68, 0.09) 100%);
      }
      .gkd-sb-tab.active .gkd-sb-roman { color: #E8B844; }
      .gkd-sb-tab.active::after {
        background: linear-gradient(90deg, #E8B844 0%, #FDE68A 60%, #C68A19 100%);
        transform: scaleX(1);
      }

      /* Secondary Sub-Category Filter Row — Mild Horizontal Ghost Chips (Top 7) + Right Dropdown */
      .gkd-sb-subbar {
        display: flex; align-items: center; justify-content: space-between; gap: 14px;
        flex-wrap: nowrap;
        margin-bottom: 22px;
      }
      .gkd-sb-subpills {
        display: flex; align-items: center; gap: 6px; flex-wrap: nowrap;
        overflow-x: auto; scrollbar-width: none;
        flex: 1 1 auto; min-width: 0;
        padding-right: 14px;
        -webkit-mask-image: linear-gradient(90deg, #000 94%, transparent 100%);
        mask-image: linear-gradient(90deg, #000 94%, transparent 100%);
      }
      .gkd-sb-subpills::-webkit-scrollbar { display: none; }
      .gkd-sb-sub {
        display: inline-flex; align-items: center; gap: 6px;
        padding: 5px 11px; border-radius: 6px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        background: rgba(255, 255, 255, 0.02);
        color: #94A3B8; font: inherit; font-size: 0.79rem; font-weight: 500;
        cursor: pointer; white-space: nowrap;
        transition: background 0.14s ease, color 0.14s ease, border-color 0.14s ease;
      }
      .gkd-sb-sub:hover {
        background: rgba(255, 255, 255, 0.06);
        border-color: rgba(255, 255, 255, 0.16);
        color: #E2E8F0;
      }
      .gkd-sb-sub.active {
        background: rgba(232, 184, 68, 0.10);
        border-color: rgba(232, 184, 68, 0.34);
        color: #F2DFAC; font-weight: 600;
      }
      .gkd-sb-cnt {
        font-size: 0.69rem; opacity: 0.62; font-variant-numeric: tabular-nums;
      }
      .gkd-sb-subbar-right {
        display: flex; align-items: center; gap: 12px; flex-shrink: 0;
      }
      .gkd-sb-more-select {
        appearance: none; -webkit-appearance: none;
        padding: 5px 28px 5px 11px; border-radius: 6px;
        border: 1px solid rgba(255, 255, 255, 0.13);
        background-color: rgba(15, 23, 42, 0.72);
        background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 24 24' fill='none' stroke='%2394A3B8' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpolyline points='6 9 12 15 18 9'%3E%3C/polyline%3E%3C/svg%3E");
        background-repeat: no-repeat;
        background-position: right 9px center;
        color: #CBD5E1; font: inherit; font-size: 0.79rem; font-weight: 500;
        cursor: pointer; width: 132px; max-width: 160px;
      }
      .gkd-sb-more-select:hover, .gkd-sb-more-select:focus {
        outline: none; border-color: rgba(232, 184, 68, 0.42); color: #F8FAFC;
      }
      .gkd-sb-more-select.has-selection {
        border-color: rgba(232, 184, 68, 0.45);
        background-color: rgba(232, 184, 68, 0.10);
        color: #F2DFAC;
      }
      .gkd-sb-more-select option {
        background: #0F172A; color: #F1F5F9;
      }
      .gkd-sb-main { width: 100%; min-width: 0; }
      .gkd-sb-head {
        display: flex; align-items: baseline; justify-content: space-between; gap: 12px; flex-wrap: wrap;
        margin-bottom: 14px;
      }
      .gkd-sb-h { margin: 0; font-size: 1.24rem; font-weight: 700; color: #F8FAFC; }
      .gkd-sb-meta { font-size: 0.80rem; color: #8E9BAE; font-variant-numeric: tabular-nums; }

      /* Full-width book grid: 5 at 1280px, 6 at 1440-1699px, 7 at >=1700px */
      .gkd-sb-grid {
        display: grid;
        grid-template-columns: repeat(5, minmax(0, 1fr));
        gap: 16px;
      }
      @media (min-width: 1380px) {
        .gkd-sb-grid { grid-template-columns: repeat(6, minmax(0, 1fr)); }
      }
      @media (min-width: 1760px) {
        .gkd-sb-grid { grid-template-columns: repeat(7, minmax(0, 1fr)); }
      }
      .gkd-sb-grid.wide {
        grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
      }
      .gkd-sb-card {
        display: flex; flex-direction: column;
        border-radius: 12px; overflow: hidden;
        background: #131B2E; border: 1px solid rgba(255, 255, 255, 0.09);
        color: #F1F5F9; text-decoration: none; text-align: left;
        cursor: pointer; padding: 0; font: inherit;
        transition: border-color 0.16s ease, transform 0.16s ease;
      }
      .gkd-sb-card:hover { border-color: rgba(232, 184, 68, 0.55); transform: translateY(-2px); }
      .gkd-sb-card img.poster {
        width: 100%; aspect-ratio: 2/3; object-fit: cover; display: block; background: #0B1220;
      }
      .gkd-sb-card img.thumb {
        width: 100%; aspect-ratio: 16/9; object-fit: cover; display: block; background: #0B1220;
      }
      .gkd-sb-card img.sq {
        width: 100%; aspect-ratio: 1/1; object-fit: cover; display: block; background: #0B1220;
      }
      .gkd-sb-course-top {
        aspect-ratio: 16/9; width: 100%;
        display: flex; align-items: center; justify-content: center;
        background: radial-gradient(circle at 50% 35%, rgba(232,184,68,0.22), #0F172A 78%);
        font-size: 2.2rem;
      }
      .gkd-sb-body { padding: 11px 12px 13px; display: flex; flex-direction: column; gap: 4px; }
      .gkd-sb-title {
        font-size: 0.88rem; font-weight: 700; color: #F8FAFC; line-height: 1.32;
        display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
      }
      .gkd-sb-subtxt {
        font-size: 0.74rem; color: #94A3B8; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
      }
      .gkd-sb-ess-badge {
        display: inline-block; align-self: flex-start;
        font-size: 0.64rem; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase;
        padding: 2px 7px; border-radius: 999px; margin-bottom: 2px;
        background: rgba(107, 29, 42, 0.55); border: 1px solid rgba(244, 114, 182, 0.42); color: #FCE7F3;
      }
      .gkd-sb-unabridged-bar {
        display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap;
        margin: 0 0 18px; padding: 14px 18px; border-radius: 14px;
        background: linear-gradient(135deg, rgba(107,29,42,0.42), rgba(232,184,68,0.16));
        border: 1px solid rgba(232, 184, 68, 0.42);
        color: #FEF3C7;
      }
      .gkd-sb-unabridged-bar strong { color: #FFF8E7; font-size: 0.96rem; }
      .gkd-sb-unabridged-bar .ub-sub { font-size: 0.79rem; color: #E2E8F0; margin-top: 2px; }
      .gkd-sb-unabridged-bar a {
        padding: 9px 16px; border-radius: 999px; text-decoration: none; white-space: nowrap;
        background: linear-gradient(135deg, #8B1E34, #C98A1C); color: #FFF;
        font-size: 0.80rem; font-weight: 800; letter-spacing: 0.04em;
      }
      .gkd-sb-more {
        display: block; margin: 28px auto 0; padding: 10px 26px; border-radius: 999px;
        border: 1px solid rgba(232, 184, 68, 0.5); background: rgba(232, 184, 68, 0.12);
        color: #FDE68A; font: inherit; font-size: 0.88rem; font-weight: 700; cursor: pointer;
      }
      .gkd-sb-more:hover { background: rgba(232, 184, 68, 0.24); }
      .gkd-sb-status { padding: 36px 0; text-align: center; color: #94A3B8; font-size: 0.92rem; }
      .gkd-sb-voice-tag {
        display: inline-block; align-self: flex-start;
        font-size: 0.62rem; font-weight: 700; letter-spacing: 0.05em; text-transform: uppercase;
        padding: 2px 7px; border-radius: 999px; margin-bottom: 2px;
        background: rgba(16, 185, 129, 0.16); border: 1px solid rgba(52, 211, 153, 0.35); color: #A7F3D0;
      }
      .gkd-sb-voice-tag.lotus {
        background: rgba(244, 114, 182, 0.16); border-color: rgba(244, 114, 182, 0.38); color: #FBCFE8;
      }
      /* Clean Audio Book Player Modal (Streams straight from Google Drive — zero R2 MP3s) */
      #gkdAbPlayerOv {
        position: fixed; inset: 0; z-index: 26000;
        display: none; align-items: center; justify-content: center;
        background: rgba(3, 6, 14, 0.88); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px);
        padding: 18px;
      }
      #gkdAbPlayerOv.open { display: flex; }
      .gkd-ab-shell {
        width: min(960px, 96vw); max-height: 90vh;
        display: flex; flex-direction: column; overflow: hidden;
        border-radius: 16px; background: #0E1525;
        border: 1px solid rgba(232, 184, 68, 0.32);
        box-shadow: 0 28px 80px rgba(0, 0, 0, 0.82);
        color: #F1F5F9;
      }
      .gkd-ab-head {
        display: flex; align-items: center; justify-content: space-between; gap: 14px;
        padding: 14px 18px; border-bottom: 1px solid rgba(255,255,255,0.10);
      }
      .gkd-ab-head-left { display: flex; align-items: center; gap: 12px; min-width: 0; }
      .gkd-ab-cov { width: 42px; height: 62px; object-fit: cover; border-radius: 6px; flex-shrink: 0; }
      .gkd-ab-title { font-weight: 700; font-size: 1rem; color: #F8FAFC; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
      .gkd-ab-meta { font-size: 0.76rem; color: #94A3B8; margin-top: 2px; }
      .gkd-ab-head-acts { display: flex; align-items: center; gap: 8px; flex-shrink: 0; }
      .gkd-ab-btn {
        padding: 6px 12px; border-radius: 999px; font: inherit; font-size: 0.75rem; font-weight: 700;
        border: 1px solid rgba(255,255,255,0.18); background: rgba(255,255,255,0.08);
        color: #F8FAFC; text-decoration: none; cursor: pointer;
      }
      .gkd-ab-btn:hover { background: rgba(232, 184, 68, 0.22); border-color: rgba(232, 184, 68, 0.5); }
      .gkd-ab-player-box {
        padding: 12px 18px; background: #070B14; border-bottom: 1px solid rgba(255,255,255,0.08);
      }
      .gkd-ab-now { font-size: 0.80rem; color: #FDE68A; font-weight: 600; margin-bottom: 8px; display: flex; justify-content: space-between; gap: 10px; }
      .gkd-ab-iframe { width: 100%; height: 92px; border: 0; border-radius: 10px; background: #0B1220; }
      .gkd-ab-audio { width: 100%; height: 42px; }
      .gkd-ab-list {
        flex: 1 1 auto; overflow-y: auto; padding: 10px 14px 16px;
        display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 7px;
      }
      .gkd-ab-row {
        display: flex; align-items: center; justify-content: space-between; gap: 10px;
        padding: 9px 12px; border-radius: 10px; text-align: left; font: inherit;
        background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08);
        color: #E2E8F0; cursor: pointer;
      }
      .gkd-ab-row:hover { background: rgba(255,255,255,0.09); }
      .gkd-ab-row.active { background: rgba(232, 184, 68, 0.16); border-color: rgba(232, 184, 68, 0.5); color: #FEF3C7; }
      .gkd-ab-row-t { font-size: 0.80rem; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
      .gkd-ab-row-d { font-size: 0.70rem; color: #94A3B8; flex-shrink: 0; font-variant-numeric: tabular-nums; }

      @media (max-width: 1024px) {
        .gkd-sb-grid { grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 12px; }
      }
      @media (max-width: 900px) {
        body.gkl-netflix-home {
          --gkd-home-pad-l: 14px;
          --gkd-home-pad-r: 14px;
        }
        body.vwa-site.gkl-netflix-home:not(.vwa-reader-page) .vwa-header-inner {
          padding-left: 14px !important;
          padding-right: 14px !important;
        }
        .gkd-sb-tabs { gap: 18px; }
        .gkd-sb-tab { font-size: 0.84rem; padding: 10px 0 12px; }
        .gkd-sb-subpills {
          flex-wrap: nowrap; overflow-x: auto; scrollbar-width: none; padding-bottom: 2px;
        }
        .gkd-sb-subpills::-webkit-scrollbar { display: none; }
        .gkd-sb-sub { flex-shrink: 0; }
      }
    `;
    document.head.appendChild(st);
  }

  const cache = { catalog: null, courses: null, media: null, bookAudio: null, voiceMap: null };
  let activeTab = "books";
  let activeSub = "all";
  let shownCount = PAGE_SIZE;

  const rootPath = () => (window.VWA_ROOT || ".").replace(/\/+$/, "");

  async function loadCatalog() {
    if (cache.catalog) return cache.catalog;
    const r = await fetch(`${rootPath()}/data/catalog.json`);
    const d = await r.json();
    cache.catalog = Array.isArray(d.books) ? d.books : [];
    return cache.catalog;
  }

  async function loadBookAudio() {
    if (cache.bookAudio) return cache.bookAudio;
    const r = await fetch(`${rootPath()}/data/book_audio.json?v=${Date.now()}`);
    const d = await r.json();
    cache.bookAudio = (d && d.books) ? d.books : {};
    return cache.bookAudio;
  }

  async function loadVoiceMap() {
    if (cache.voiceMap) return cache.voiceMap;
    try {
      const r = await fetch(`${rootPath()}/data/audiobook_voice_map.json`);
      const d = await r.json();
      cache.voiceMap = (d && d.books) ? d.books : {};
    } catch { cache.voiceMap = {}; }
    return cache.voiceMap;
  }

  function sortLessonCodes(codes) {
    return [...codes].sort((a, b) => {
      const pa = String(a).split(".").map((n) => parseInt(n, 10) || 0);
      const pb = String(b).split(".").map((n) => parseInt(n, 10) || 0);
      for (let i = 0; i < Math.max(pa.length, pb.length); i++) {
        if ((pa[i] || 0) !== (pb[i] || 0)) return (pa[i] || 0) - (pb[i] || 0);
      }
      return 0;
    });
  }

  async function openAudiobookPlayer(bookKey) {
    injectStyles();
    const key = String(bookKey);
    const [ba, catalog, vmap] = await Promise.all([loadBookAudio(), loadCatalog(), loadVoiceMap()]);
    const entry = ba[key];
    if (!entry || !entry.lessons || !Object.keys(entry.lessons).length) {
      alert(`Audio Book for Book ${key} is queued for generation on Colab GPUs.`);
      return;
    }
    const bMeta = catalog.find((x) => String(x.key) === key) || { key, title_en: `Book ${key}`, title_ta: `நூல் ${key}` };
    const title = cleanBookTitle(bMeta);
    const im = bookImg(bMeta);
    const codes = sortLessonCodes(Object.keys(entry.lessons));
    const codesFirst = sortLessonCodes(Object.keys(entry.lessons));
    const recVoice = (entry.lessons[codesFirst[0]] && entry.lessons[codesFirst[0]].ta && entry.lessons[codesFirst[0]].ta.voice) || "";
    const voice = recVoice || (vmap[key] && vmap[key].voice_ta) || "guru_ta_38";
    const voiceLabel = String(voice).startsWith("lotus") ? "Lotus Voice (OmniVoice)" : "Guru Voice (OmniVoice)";

    let ov = document.getElementById("gkdAbPlayerOv");
    if (!ov) {
      ov = document.createElement("div");
      ov.id = "gkdAbPlayerOv";
      ov.setAttribute("role", "dialog");
      ov.setAttribute("aria-modal", "true");
      ov.innerHTML = `<div class="gkd-ab-shell">
        <div class="gkd-ab-head">
          <div class="gkd-ab-head-left">
            <img class="gkd-ab-cov" id="gkdAbCov" src="" alt="">
            <div style="min-width:0;">
              <div class="gkd-ab-title" id="gkdAbTitle"></div>
              <div class="gkd-ab-meta" id="gkdAbMeta"></div>
            </div>
          </div>
          <div class="gkd-ab-head-acts">
            <button type="button" class="gkd-ab-btn" id="gkdAbReadBtn">📖 Read Book</button>
            <a class="gkd-ab-btn" id="gkdAbFolderBtn" href="#" target="_blank" rel="noopener">Drive Folder ↗</a>
            <button type="button" class="gkd-ab-btn" id="gkdAbCloseBtn">✕</button>
          </div>
        </div>
        <div class="gkd-ab-player-box">
          <div class="gkd-ab-now"><span id="gkdAbNowLbl"></span><a id="gkdAbOpenOne" href="#" target="_blank" rel="noopener" style="color:#93C5FD;text-decoration:none;font-size:0.74rem;">Open MP3 ↗</a></div>
          <div id="gkdAbStreamSlot"></div>
        </div>
        <div class="gkd-ab-list" id="gkdAbList"></div>
      </div>`;
      document.body.appendChild(ov);
      const closeOv = () => {
        ov.classList.remove("open");
        const slot = ov.querySelector("#gkdAbStreamSlot");
        if (slot) slot.innerHTML = "";
        document.body.style.overflow = "";
      };
      ov.onclick = (e) => { if (e.target === ov) closeOv(); };
      ov.querySelector("#gkdAbCloseBtn").onclick = closeOv;
      document.addEventListener("keydown", (ke) => {
        if (ke.key === "Escape" && ov.classList.contains("open")) closeOv();
      });
    }

    ov.querySelector("#gkdAbCov").src = im.src;
    ov.querySelector("#gkdAbCov").onerror = function() { this.onerror = null; this.src = im.fb; };
    ov.querySelector("#gkdAbTitle").textContent = title;
    ov.querySelector("#gkdAbMeta").textContent = `Book ${key} · ${codes.length} lessons · ${voiceLabel}`;
    const fldBtn = ov.querySelector("#gkdAbFolderBtn");
    if (entry.gdrive_folder_url) { fldBtn.href = entry.gdrive_folder_url; fldBtn.style.display = ""; }
    else { fldBtn.style.display = "none"; }
    ov.querySelector("#gkdAbReadBtn").onclick = () => {
      ov.classList.remove("open");
      ov.querySelector("#gkdAbStreamSlot").innerHTML = "";
      if (typeof window.GKD_OPEN_FLOATING_BOOK === "function") window.GKD_OPEN_FLOATING_BOOK(bMeta);
    };

    const listEl = ov.querySelector("#gkdAbList");
    const slotEl = ov.querySelector("#gkdAbStreamSlot");
    const nowEl = ov.querySelector("#gkdAbNowLbl");
    const openOne = ov.querySelector("#gkdAbOpenOne");

    function playCode(code) {
      const les = entry.lessons[code];
      const ta = (les && les.ta) || {};
      const lTitle = getLang() === "ta" ? (les.title_ta || les.title_en || code) : (les.title_en || les.title_ta || code);
      nowEl.textContent = `Lesson ${code} — ${lTitle}`;
      if (ta.drive_url) { openOne.href = ta.drive_url; openOne.style.display = ""; }
      else if (ta.web_mp3) { openOne.href = `${rootPath()}/${ta.web_mp3}`; openOne.style.display = ""; }
      else { openOne.style.display = "none"; }

      let fid = ta.drive_id || "";
      if (!fid && ta.drive_url) {
        const m = String(ta.drive_url).match(/[?&]id=([A-Za-z0-9_-]+)|\/d\/([A-Za-z0-9_-]+)/);
        if (m) fid = m[1] || m[2];
      }
      if (ta.web_mp3) {
        slotEl.innerHTML = `<audio class="gkd-ab-audio" controls preload="metadata" src="${esc(rootPath() + "/" + ta.web_mp3)}"></audio>`;
      } else if (fid) {
        slotEl.innerHTML = `<audio class="gkd-ab-audio" controls preload="metadata" src="/api/gdrive-audio/${encodeURIComponent(fid)}"></audio>`;
      } else {
        slotEl.innerHTML = `<div style="color:#94A3B8;font-size:0.82rem;">Stream link unavailable for this lesson.</div>`;
      }
      const audEl = slotEl.querySelector("audio");
      if (audEl) {
        audEl.addEventListener("ended", () => {
          const i = codes.indexOf(code);
          if (i >= 0 && i + 1 < codes.length) {
            playCode(codes[i + 1]);
            const nextAud = slotEl.querySelector("audio");
            if (nextAud) nextAud.play().catch(() => {});
          }
        });
      }
      listEl.querySelectorAll(".gkd-ab-row").forEach((b) => b.classList.toggle("active", b.dataset.code === code));
    }

    listEl.innerHTML = codes.map((c) => {
      const les = entry.lessons[c];
      const lTitle = getLang() === "ta" ? (les.title_ta || les.title_en || c) : (les.title_en || les.title_ta || c);
      const dur = (les.ta && les.ta.duration_label) || "";
      return `<button type="button" class="gkd-ab-row" data-code="${esc(c)}">
        <span class="gkd-ab-row-t">${esc(c)} · ${esc(lTitle)}</span>
        <span class="gkd-ab-row-d">${esc(dur)}</span>
      </button>`;
    }).join("");
    listEl.querySelectorAll(".gkd-ab-row").forEach((btn) => {
      btn.onclick = () => playCode(btn.dataset.code);
    });

    ov.classList.add("open");
    document.body.style.overflow = "hidden";
    playCode(codes[0]);
  }
  window.GKD_OPEN_AUDIOBOOK_PLAYER = openAudiobookPlayer;

  async function loadCourses() {
    if (cache.courses) return cache.courses;
    const r = await fetch(`${rootPath()}/data/character_courses.json`);
    const d = await r.json();
    cache.courses = Array.isArray(d.courses) ? d.courses : [];
    return cache.courses;
  }

  async function loadMedia() {
    if (cache.media) return cache.media;
    const r = await fetch(`${rootPath()}/data/media_vault.json`);
    cache.media = await r.json();
    return cache.media;
  }

  function bookSubcat(b) {
    const k = String(b.key);
    const n = /^\d+$/.test(k) ? parseInt(k, 10) : -1;
    if (PURANA_KEYS.has(k)) return "puranas";
    if (ITIHASA_KEYS.has(k) || (n >= 601 && n <= 1200)) return "itihasas";
    if (n >= 501 && n <= 548) return "sacred-hymns";
    if (n >= 301 && n <= 500) return "upanishads";
    if (n >= 99 && n <= 206) return "sacred-gurus";
    if (n >= 29 && n <= 79) return "research";
    return "stories";
  }

  function bookImg(b) {
    const k = String(b.key);
    const l = getLang();
    if (PURANA_KEYS.has(k) || (parseInt(k, 10) >= 229 && parseInt(k, 10) <= 234)) {
      const thumb = b.cover_thumb || "sage_sacred_scripture.jpg";
      return { src: `${R2_CH}/${thumb}`, fb: `${R2_CH}/sage_sacred_scripture.jpg` };
    }
    const cb = (k === "A") ? (l === "ta" ? "?v=19.0" : (l === "en" ? "?v=17.0" : "?v=20.0")) : "";
    return {
      src: `${R2_COV}/${encodeURIComponent(l)}/book_${encodeURIComponent(k)}_${encodeURIComponent(l)}.jpg${cb}`,
      fb: `${rootPath()}/assets/covers/${encodeURIComponent(l)}/book_${encodeURIComponent(k)}_${encodeURIComponent(l)}.jpg${cb}`,
    };
  }

  function cleanBookTitle(b) {
    const raw = getLang() === "ta" ? (b.title_ta || b.title_en) : (b.title_en || b.title_ta);
    return String(raw || `Book ${b.key}`).split(" — ")[0];
  }

  function buildBookView(books) {
    const counts = { all: books.length, puranas: 0, itihasas: 0, "sacred-hymns": 0, upanishads: 0, "sacred-gurus": 0, research: 0, stories: 0 };
    books.forEach((b) => { counts[bookSubcat(b)] = (counts[bookSubcat(b)] || 0) + 1; });
    const subs = [
      { id: "all", label: "All Books", count: counts.all },
      { id: "sacred-hymns", label: "Sacred Hymns & Meanings", count: counts["sacred-hymns"] },
      { id: "puranas", label: "Puranas", count: counts.puranas },
      { id: "itihasas", label: "Itihasas & Epics", count: counts.itihasas },
      { id: "upanishads", label: "Upanishads", count: counts.upanishads },
      { id: "sacred-gurus", label: "Sacred Gurus", count: counts["sacred-gurus"] },
      { id: "research", label: "Research & Shastras", count: counts.research },
      { id: "stories", label: "Foundational Books", count: counts.stories },
    ];
    const items = activeSub === "all" ? books : books.filter((b) => bookSubcat(b) === activeSub);
    return {
      subs, items, wide: false,
      heading: (subs.find((s) => s.id === activeSub) || subs[0]).label,
      renderCard: (b) => {
        const im = bookImg(b);
        const t = cleanBookTitle(b);
        const isEss = b.edition === "essence" || b.edition_badge === "Essence Version";
        const isVol = b.edition === "unabridged_scholarly" && b.edition_badge;
        return `<button type="button" class="gkd-sb-card" data-sb-book="${esc(b.key)}">
          <img class="poster" src="${esc(im.src)}" onerror="this.onerror=null;this.src='${esc(im.fb)}'" alt="${esc(t)}" loading="lazy">
          <div class="gkd-sb-body">
            ${isEss ? `<span class="gkd-sb-ess-badge">Essence Version</span>` : (isVol ? `<span class="gkd-sb-ess-badge" style="background:rgba(16,185,129,0.22);border-color:rgba(52,211,153,0.45);color:#A7F3D0;">${esc(b.edition_badge)}</span>` : "")}
            <div class="gkd-sb-title">${esc(t)}</div>
            <div class="gkd-sb-subtxt">Book ${esc(b.key)} · ${b.chapters || 7} Ch${b.pages ? ` · ${b.pages}p` : ""}</div>
          </div>
        </button>`;
      },
      bannerHtml: (activeSub === "all" || activeSub === "puranas" || activeSub === "itihasas")
        ? `<div class="gkd-sb-unabridged-bar">
            <div>
              <strong>📖 Vyasa Mahabharata — 108-Volume Scholarly Edition (Vols. 1–79 Contiguous Live · 19,102 Print Pages)</strong>
              <div class="ub-sub">Complete <em>Adi</em> through <em>Stri Parva</em> + <em>Shanti Parva I–X</em> · 553 chapters · 3,871 lessons. Zero-truncation 3D Book Reader + Color/B&amp;W Print PDFs. (Books 211–234 are marked <em>Essence Version</em>.)</div>
            </div>
            <a href="${rootPath()}/reader/?book=641&ch=1&view=book">Read Bhagavad Gita →</a>
          </div>`
        : "",
      bind: (grid) => {
        grid.querySelectorAll("[data-sb-book]").forEach((btn) => {
          btn.onclick = () => {
            const b = books.find((x) => String(x.key) === btn.dataset.sbBook);
            if (b && typeof window.GKD_OPEN_FLOATING_BOOK === "function") {
              window.GKD_OPEN_FLOATING_BOOK(b);
            }
          };
        });
      },
    };
  }

  function buildLessonsView(books) {
    const stu = books.filter((b) => LESSON_TIERS.has(b.tier));
    const tiers = ["Pre-School", "School", "UG", "PG", "PhD"];
    const subs = [{ id: "all", label: "All Student Lessons", count: stu.length }];
    tiers.forEach((tr) => {
      const cnt = stu.filter((b) => b.tier === tr).length;
      if (cnt) subs.push({ id: tr, label: tr, count: cnt });
    });
    const items = activeSub === "all" ? stu : stu.filter((b) => b.tier === activeSub);
    return {
      subs, items, wide: false,
      heading: (subs.find((s) => s.id === activeSub) || subs[0]).label,
      renderCard: (b) => {
        const im = bookImg(b);
        const t = cleanBookTitle(b);
        return `<button type="button" class="gkd-sb-card" data-sb-lesson="${esc(b.key)}">
          <img class="poster" src="${esc(im.src)}" onerror="this.onerror=null;this.src='${esc(im.fb)}'" alt="${esc(t)}" loading="lazy">
          <div class="gkd-sb-body">
            <div class="gkd-sb-title">${esc(t)}</div>
            <div class="gkd-sb-subtxt">${esc(b.tier)} · ${b.chapters || 7} Ch</div>
          </div>
        </button>`;
      },
      bind: (grid) => {
        grid.querySelectorAll("[data-sb-lesson]").forEach((btn) => {
          btn.onclick = () => {
            const b = stu.find((x) => String(x.key) === btn.dataset.sbLesson);
            if (b && typeof window.GKD_OPEN_FLOATING_BOOK === "function") {
              window.GKD_OPEN_FLOATING_BOOK(b);
            }
          };
        });
      },
    };
  }

  function buildCoursesView(courses) {
    const catMap = {};
    courses.forEach((c) => {
      const k = c.category || "General";
      catMap[k] = (catMap[k] || 0) + 1;
    });
    const subs = [{ id: "all", label: "All Courses", count: courses.length }];
    Object.keys(catMap).sort().forEach((k) => subs.push({ id: k, label: k, count: catMap[k] }));
    const items = activeSub === "all" ? courses : courses.filter((c) => (c.category || "General") === activeSub);
    return {
      subs, items, wide: false,
      heading: (subs.find((s) => s.id === activeSub) || subs[0]).label,
      renderCard: (c) => {
        const l = getLang();
        const t = getLang() === "ta" ? (c.title_ta || c.title_en) : (c.title_en || c.title_ta);
        const num = encodeURIComponent(c.num || "");
        const src = `${R2_COV}/courses/${encodeURIComponent(l)}/course_${num}_${encodeURIComponent(l)}.jpg`;
        const fbEn = `${R2_COV}/courses/en/course_${num}_en.jpg`;
        const fbRec = c.recovery_image
          ? `https://media.gurukuladesam.org/assets/recovery/${encodeURIComponent(c.recovery_image)}`
          : "";
        const errJs = fbRec
          ? `if(!this.dataset.fb1){this.dataset.fb1='1';this.src='${esc(fbEn)}';}else if(!this.dataset.fb2){this.dataset.fb2='1';this.src='${esc(fbRec)}';}`
          : `this.onerror=null;this.src='${esc(fbEn)}';`;
        return `<button type="button" class="gkd-sb-card" data-sb-course="${esc(c.id)}">
          <img class="poster" src="${esc(src)}" onerror="${errJs}" alt="${esc(t)}" loading="lazy">
          <div class="gkd-sb-body">
            <div class="gkd-sb-title">${esc(t)}</div>
            <div class="gkd-sb-subtxt">7 Chapters · ${esc(c.category || "Life & Recovery")}</div>
          </div>
        </button>`;
      },
      bind: (grid) => {
        grid.querySelectorAll("[data-sb-course]").forEach((btn) => {
          btn.onclick = () => {
            const c = courses.find((x) => String(x.id) === btn.dataset.sbCourse);
            if (c && typeof window.GKD_OPEN_FLOATING_BOOK === "function") {
              window.GKD_OPEN_FLOATING_BOOK({
                isCourse: true,
                key: c.id,
                id: c.id,
                num: c.num,
                title_en: c.title_en,
                title_ta: c.title_ta,
                title_hi: c.title_hi,
                title_te: c.title_te,
                dataUrl: `${rootPath()}/data/course_books/${encodeURIComponent(c.id)}.json`,
                webUrl: `${rootPath()}/courses/${encodeURIComponent(c.id)}/`,
              });
            } else if (c) {
              location.href = `${rootPath()}/courses/${encodeURIComponent(c.id)}/`;
            }
          };
        });
      },
    };
  }

  function buildVideosView(media) {
    const pls = (media.playlists || []).filter((p) => p.in_videos !== false);
    const catMap = {};
    pls.forEach((p) => {
      const k = p.cat_en || p.category || "Videos";
      catMap[k] = (catMap[k] || 0) + 1;
    });
    const subs = [{ id: "all", label: "All Video Series", count: pls.length }];
    Object.keys(catMap).sort().forEach((k) => subs.push({ id: k, label: k, count: catMap[k] }));
    const items = activeSub === "all" ? pls : pls.filter((p) => (p.cat_en || p.category || "Videos") === activeSub);
    return {
      subs, items, wide: true,
      heading: (subs.find((s) => s.id === activeSub) || subs[0]).label,
      renderCard: (p) => {
        const thumb = p.poster || "";
        return `<a class="gkd-sb-card" href="https://www.youtube.com/playlist?list=${encodeURIComponent(p.id)}" target="_blank" rel="noopener">
          ${thumb ? `<img class="thumb" src="${esc(thumb)}" alt="${esc(p.title)}" loading="lazy">` : `<div class="gkd-sb-course-top">🎬</div>`}
          <div class="gkd-sb-body">
            <div class="gkd-sb-title">${esc(p.title)}</div>
            <div class="gkd-sb-subtxt">${p.count || 0} videos · ${esc(p.channel || "YouTube")}</div>
          </div>
        </a>`;
      },
      bind: () => {},
    };
  }

  function buildAudiosView(media, bookAudio, catalog, vmap) {
    const sortKey = (k) => {
      if (k === "A") return -3;
      if (k === "B") return -2;
      if (k === "C") return -1;
      return /^\d+$/.test(k) ? parseInt(k, 10) : 9999;
    };
    const abKeys = Object.keys(bookAudio || {}).filter((k) => bookAudio[k] && bookAudio[k].lessons_count > 0).sort((a, b) => sortKey(a) - sortKey(b));
    const ab = abKeys.map((k) => {
      const e = bookAudio[k];
      const bMeta = (catalog || []).find((x) => String(x.key) === k) || { key: k, title_en: `Book ${k}`, title_ta: `நூல் ${k}`, chapters: 7 };
      const im = bookImg(bMeta);
      const lCodes = Object.keys(e.lessons || {});
      const firstRec = lCodes.length && e.lessons[lCodes[0]] && e.lessons[lCodes[0]].ta && e.lessons[lCodes[0]].ta.voice;
      const voice = firstRec || (vmap && vmap[k] && vmap[k].voice_ta) || "guru_ta_38";
      const isLotus = String(voice).startsWith("lotus");
      const target = bMeta.lessons || (bMeta.chapters ? bMeta.chapters * 7 : 49);
      const status = e.lessons_count >= target ? `${e.lessons_count} lessons` : `${e.lessons_count}/${target} · live`;
      return {
        kind: "ab", bookKey: k, title: cleanBookTitle(bMeta),
        sub: `Book ${k} · ${status}${e.total_duration_min > 5 ? ` · ${Math.round(e.total_duration_min)}m` : ""}`,
        img: im.src, fb: im.fb, isLotus, voiceTxt: isLotus ? "Lotus" : "Guru Voice",
      };
    });
    const ytm = (media.yt_music_releases || []).map((a) => ({ kind: "ytm", title: a.title, sub: `${a.count || 1} tracks · ${Math.round(a.total_minutes || 0)}m`, img: a.cover || "", href: a.ytm_url || `${rootPath()}/audio/` }));
    const drv = (media.drive_audio_albums || []).map((a) => ({ kind: "drv", title: getLang() === "ta" ? (a.title_ta || a.title) : (a.title_en || a.title), sub: `${a.count || 0} audio masters · Drive`, img: "", href: `${rootPath()}/audio/` }));
    const all = [...ab, ...ytm, ...drv];
    const subs = [
      { id: "ab", label: "Audio Books", count: ab.length },
      { id: "all", label: "All Audios", count: all.length },
      { id: "ytm", label: "YouTube Music Albums", count: ytm.length },
      { id: "drv", label: "Google Drive Masters", count: drv.length },
    ];
    const items = activeSub === "all" ? all : all.filter((x) => x.kind === activeSub);
    return {
      subs, items, wide: false,
      heading: (subs.find((s) => s.id === activeSub) || subs[0]).label,
      renderCard: (a) => {
        if (a.kind === "ab") {
          return `<button type="button" class="gkd-sb-card" data-sb-ab="${esc(a.bookKey)}">
            <img class="poster" src="${esc(a.img)}" onerror="this.onerror=null;this.src='${esc(a.fb)}'" alt="${esc(a.title)}" loading="lazy">
            <div class="gkd-sb-body">
              <span class="gkd-sb-voice-tag ${a.isLotus ? "lotus" : ""}">🎧 ${esc(a.voiceTxt)}</span>
              <div class="gkd-sb-title">${esc(a.title)}</div>
              <div class="gkd-sb-subtxt">${esc(a.sub)}</div>
            </div>
          </button>`;
        }
        return `<a class="gkd-sb-card" href="${esc(a.href)}" ${a.kind === "ytm" ? 'target="_blank" rel="noopener"' : ""}>
          ${a.img ? `<img class="sq" src="${esc(a.img)}" alt="${esc(a.title)}" loading="lazy">` : `<div class="gkd-sb-course-top" style="aspect-ratio:1/1;">🎧</div>`}
          <div class="gkd-sb-body">
            <div class="gkd-sb-title">${esc(a.title)}</div>
            <div class="gkd-sb-subtxt">${esc(a.sub)}</div>
          </div>
        </a>`;
      },
      bind: (grid) => {
        grid.querySelectorAll("[data-sb-ab]").forEach((btn) => {
          btn.onclick = () => openAudiobookPlayer(btn.dataset.sbAb);
        });
      },
    };
  }

  let shellEl = null;

  async function renderActive() {
    if (!shellEl) return;
    shellEl.querySelectorAll(".gkd-sb-tab").forEach((b) => {
      const on = b.dataset.tab === activeTab;
      b.classList.toggle("active", on);
      b.setAttribute("aria-selected", on ? "true" : "false");
    });
    const subPillsEl = shellEl.querySelector(".gkd-sb-subpills");
    const moreSelWrap = shellEl.querySelector(".gkd-sb-more-wrap");
    const grid = shellEl.querySelector(".gkd-sb-grid");
    const head = shellEl.querySelector(".gkd-sb-h");
    const meta = shellEl.querySelector(".gkd-sb-meta");
    const more = shellEl.querySelector(".gkd-sb-more");

    grid.innerHTML = `<div class="gkd-sb-status" style="grid-column:1/-1;">Loading ${esc(activeTab)}…</div>`;
    more.style.display = "none";

    let view;
    try {
      if (activeTab === "books") view = buildBookView(await loadCatalog());
      else if (activeTab === "lessons") view = buildLessonsView(await loadCatalog());
      else if (activeTab === "courses") view = buildCoursesView(await loadCourses());
      else if (activeTab === "videos") view = buildVideosView(await loadMedia());
      else {
        const [mv, ba, cat, vm] = await Promise.all([loadMedia(), loadBookAudio(), loadCatalog(), loadVoiceMap()]);
        view = buildAudiosView(mv, ba, cat, vm);
      }
    } catch (e) {
      grid.innerHTML = `<div class="gkd-sb-status" style="grid-column:1/-1;">Could not load ${esc(activeTab)} right now.</div>`;
      return;
    }

    if (!view.subs.some((s) => s.id === activeSub)) activeSub = "all";

    // Keep "All" first, then sort remaining sub-categories by count desc ONLY if there are >7 total (keeps Books curated order)
    const allItem = view.subs[0];
    const rest = view.subs.slice(1);
    const orderedRest = view.subs.length > MAX_SUB_PILLS
      ? [...rest].sort((a, b) => (b.count || 0) - (a.count || 0))
      : rest;
    const orderedSubs = [allItem, ...orderedRest];
    const topSubs = orderedSubs.slice(0, MAX_SUB_PILLS);
    const overflowSubs = orderedSubs.slice(MAX_SUB_PILLS);

    subPillsEl.innerHTML = topSubs.map((s) =>
      `<button type="button" class="gkd-sb-sub ${s.id === activeSub ? "active" : ""}" data-sub="${esc(s.id)}">
        <span>${esc(s.label)}</span><span class="gkd-sb-cnt">${s.count}</span>
      </button>`
    ).join("");
    subPillsEl.querySelectorAll("[data-sub]").forEach((btn) => {
      btn.onclick = () => {
        activeSub = btn.dataset.sub;
        shownCount = PAGE_SIZE;
        renderActive();
      };
    });

    if (overflowSubs.length > 0) {
      const inOverflow = overflowSubs.some((s) => s.id === activeSub);
      moreSelWrap.innerHTML = `<select class="gkd-sb-more-select ${inOverflow ? "has-selection" : ""}" aria-label="More sub-categories">
        <option value="" ${inOverflow ? "" : "selected"}>More (${overflowSubs.length})</option>
        ${overflowSubs.map((s) => `<option value="${esc(s.id)}" ${s.id === activeSub ? "selected" : ""}>${esc(s.label)} (${s.count})</option>`).join("")}
      </select>`;
      const sel = moreSelWrap.querySelector("select");
      sel.onchange = () => {
        if (!sel.value) return;
        activeSub = sel.value;
        shownCount = PAGE_SIZE;
        renderActive();
      };
    } else {
      moreSelWrap.innerHTML = "";
    }

    head.textContent = view.heading;
    meta.textContent = `${view.items.length} items`;
    let bannerEl = shellEl.querySelector(".gkd-sb-banner-slot");
    if (!bannerEl) {
      bannerEl = document.createElement("div");
      bannerEl.className = "gkd-sb-banner-slot";
      grid.parentNode.insertBefore(bannerEl, grid);
    }
    bannerEl.innerHTML = view.bannerHtml || "";
    grid.classList.toggle("wide", Boolean(view.wide));
    const slice = view.items.slice(0, shownCount);
    grid.innerHTML = slice.map(view.renderCard).join("");
    view.bind(grid);

    if (view.items.length > shownCount) {
      more.style.display = "block";
      more.textContent = `Show More (${view.items.length - shownCount} remaining)`;
      more.onclick = () => {
        shownCount += PAGE_SIZE;
        renderActive();
      };
    } else {
      more.style.display = "none";
    }
  }

  function bindHeaderScroll() {
    const hdr = document.querySelector(".vwa-header");
    if (!hdr) return;
    const sync = () => hdr.classList.toggle("is-scrolled", window.scrollY > 12);
    sync();
    window.addEventListener("scroll", sync, { passive: true });
  }

  function mount() {
    bindHeaderScroll();
    if (!document.body.classList.contains("gkl-netflix-home")) return;
    if (document.getElementById("gkdSectionBrowser")) return;
    injectStyles();

    const anchor = document.getElementById("gklNfRowsMount");
    if (!anchor || !anchor.parentNode) return;

    shellEl = document.createElement("section");
    shellEl.id = "gkdSectionBrowser";
    shellEl.className = "gkd-sb-shell";
    shellEl.innerHTML = `
      <nav class="gkd-sb-tabs" role="tablist" aria-label="Content Sections">
        ${TABS.map((t) => `<button type="button" role="tab" aria-selected="${t.id === activeTab ? "true" : "false"}" class="gkd-sb-tab ${t.id === activeTab ? "active" : ""}" data-tab="${t.id}"><span class="gkd-sb-roman">${t.roman}.</span><span class="gkd-sb-tab-lbl">${esc(L(t))}</span></button>`).join("")}
      </nav>
      <div class="gkd-sb-subbar">
        <div class="gkd-sb-subpills" aria-label="Sub-categories"></div>
        <div class="gkd-sb-subbar-right">
          <div class="gkd-sb-more-wrap"></div>
          <span class="gkd-sb-meta"></span>
        </div>
      </div>
      <div class="gkd-sb-main">
        <h2 class="gkd-sb-h" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0);"></h2>
        <div class="gkd-sb-grid"></div>
        <button type="button" class="gkd-sb-more" style="display:none;"></button>
      </div>
    `;
    anchor.parentNode.insertBefore(shellEl, anchor);

    shellEl.querySelectorAll(".gkd-sb-tab").forEach((btn) => {
      btn.onclick = () => {
        if (btn.dataset.tab === activeTab) return;
        activeTab = btn.dataset.tab;
        activeSub = activeTab === "audios" ? "ab" : "all";
        shownCount = PAGE_SIZE;
        renderActive();
      };
    });

    window.addEventListener("vwa:lang-changed", () => {
      shellEl.querySelectorAll(".gkd-sb-tab").forEach((b) => {
        const t = TABS.find((x) => x.id === b.dataset.tab);
        if (t) b.querySelector(".gkd-sb-tab-lbl").textContent = L(t);
      });
      renderActive();
    });

    renderActive();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();
