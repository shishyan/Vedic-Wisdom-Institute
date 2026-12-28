/* ==========================================================================
   Guru Kula Desam — Scalable Horizontal Wooden Bookshelf Library (v27.0)
   - Strictly separates 3 Collections so they NEVER mix:
       1. Vedic Wisdom Books        (vedic-wisdom)
       2. Indian Board Academic     (indian-boards)
       3. Religious & Sacred Books  (religious-sacred)
   - Provides 7 Distinct Role-Tailored Views of the Library
   - Horizontal Wooden Shelves with Windowed Rendering (ready for 1,00,000+ books)
   - Live Reading Progress Tracking, Continue Reading & Saved Reading List
   ========================================================================== */
(function () {
  "use strict";

  const PAGE_CHUNK = 18; // Windowed shelf chunk size for instant 60fps even with lakhs of books
  const BOARD_PALETTES = {
    cbse: "linear-gradient(155deg, #1E3A8A 0%, #1D4ED8 100%)",
    tn_samacheer: "linear-gradient(155deg, #065F46 0%, #0F766E 100%)",
    icse: "linear-gradient(155deg, #581C87 0%, #7C3AED 100%)",
    nios_bridge: "linear-gradient(155deg, #7C2D12 0%, #C2410C 100%)",
    south_states: "linear-gradient(155deg, #155E75 0%, #0284C7 100%)",
    pan_india_states: "linear-gradient(155deg, #701A75 0%, #A21CAF 100%)"
  };

  let allLibraryBooks = [];
  let boardShelfBooks = [];
  let boardLoaded = false;
  let activeRole = "reader";
  let activeCollection = "vedic-wisdom";
  let searchQuery = "";
  let shelfLimits = {};

  function getRoot() {
    return (window.VWA_ROOT || "..").replace(/\/+$/, "");
  }
  function getLang() {
    const l = document.documentElement.dataset.lang || "en";
    return (l === "ta" || l === "hi" || l === "te") ? l : "en";
  }
  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }
  function L(en, ta, hi, te) {
    const l = getLang();
    if (l === "ta") return ta || en;
    if (l === "hi") return hi || en;
    if (l === "te") return te || en;
    return en;
  }
  function bookTitle(b) {
    const l = getLang();
    const raw = b[`title_${l}`] || (l === "ta" ? b.title_ta : b.title_en) || b.title_en || b.title_ta || "";
    return raw.split("—")[0].trim() || raw;
  }

  // Classify each book into a clean sub-shelf inside its strict top-level collection
  function getShelfMeta(b) {
    const col = window.GKD_PROGRESS ? window.GKD_PROGRESS.classifyBook(b) : "vedic-wisdom";
    const key = String(b.key || "");
    const numKey = parseInt(key, 10);
    const slug = String(b.slug || "").toLowerCase();
    const series = String(b.series || "").toLowerCase();

    if (col === "indian-boards") {
      if (b.boardId === "cbse") return { id: "bd-cbse", order: 1, en: "CBSE / NCERT Textbooks (Classes 1–12)", ta: "CBSE / NCERT பாடநூல்கள் (வகுப்பு 1–12)", hi: "CBSE / NCERT पाठ्यपुस्तकें (कक्षा 1–12)", te: "CBSE / NCERT పాఠ్యపుస్తకాలు (1–12)" };
      if (b.boardId === "tn_samacheer") return { id: "bd-tn", order: 2, en: "Tamil Nadu Samacheer Kalvi (Classes 1–12)", ta: "தமிழ்நாடு சமச்சீர் கல்வி (வகுப்பு 1–12)", hi: "तमिलनाडु समचीर कल्वी (कक्षा 1–12)", te: "తమిళనాడు సమచీర్ కల్వి (1–12)" };
      if (b.boardId === "icse") return { id: "bd-icse", order: 3, en: "ICSE / ISC (CISCE) Textbooks", ta: "ICSE / ISC பாடநூல்கள்", hi: "ICSE / ISC पाठ्यपुस्तकें", te: "ICSE / ISC పాఠ్యపుస్తకాలు" };
      if (b.boardId === "nios_bridge") return { id: "bd-nios", order: 4, en: "NIOS & Open School Textbooks", ta: "NIOS & திறந்தநிலைப் பள்ளி நூல்கள்", hi: "NIOS एवं मुक्त विद्यालय पुस्तकें", te: "NIOS & ఓపెన్ స్కూల్ పుస్తకాలు" };
      if (b.boardId === "south_states" || b.boardId === "pan_india_states") return { id: "bd-states", order: 5, en: "South & Pan-India State Board Books", ta: "மாநில வாரியப் பாடநூல்கள்", hi: "राज्य बोर्ड पाठ्यपुस्तकें", te: "రాష్ట్ర బోర్డ్ పాఠ్యపుస్తకాలు" };
      return { id: "bd-bridge", order: 6, en: "Indian Language & School Bridge Books", ta: "இந்திய மொழி & பள்ளிப் பால நூல்கள்", hi: "भारतीय भाषा एवं विद्यालय सेतु पुस्तकें", te: "భారతీయ భాష & పాఠశాల బ్రిడ్జ్ పుస్తకాలు" };
    }

    if (col === "religious-sacred") {
      if (["229", "230", "231", "15", "16", "46"].includes(key) || series.includes("itihasa")) {
        return { id: "rel-itihasa", order: 1, en: "Supreme Itihasas — Ramayana, Mahabharata & Harivamsa", ta: "மகா இதிகாசங்கள் — இராமாயணம் & மகாபாரதம்", hi: "महाकाव्य इतिहास — रामायण, महाभारत एवं हरिवंश", te: "మహా ఇతిహాసాలు — రామాయణం & మహాభారతం" };
      }
      if ((!isNaN(numKey) && numKey >= 211 && numKey <= 228) || ["23", "47"].includes(key)) {
        return { id: "rel-mahapurana", order: 2, en: "The 18 Mahapuranas (Vaishnava, Brahma & Shaiva Canons)", ta: "18 மகாபுராணங்கள் (வைணவ, பிரம்ம & சைவ மரபு)", hi: "18 महापुराण (वैष्णव, ब्रह्म एवं शैव)", te: "18 మహాపురాణాలు (వైష్ణవ, బ్రహ్మ & శైవ)" };
      }
      if (["232", "233", "234", "53"].includes(key)) {
        return { id: "rel-shakta-tamil", order: 3, en: "Shakta, Upapuranas, Tamil Grand Puranas & Temple Legends", ta: "சாக்த, தமிழ் பெருங்காப்பியப் புராணங்கள் & தல வரலாறு", hi: "शाक्त, उपपुराण एवं तमिल महापुराण", te: "శాక్త, ఉపపురాణాలు & తమిళ మహాపురాణాలు" };
      }
      return { id: "rel-agamas", order: 4, en: "Sacred Agamas, Sampradayas, Hymns & Pilgrimage", ta: "ஆகமங்கள், சமய மரபுகள், கீர்த்தனைகள் & தீர்த்தங்கள்", hi: "पावन आगम, संप्रदाय, स्तोत्र एवं तीर्थ", te: "పవిత్ర ఆగమాలు, సంప్రదాయాలు, కీర్తనలు & తీర్థాలు" };
    }

    // Vedic Wisdom Books shelves
    if (["A", "B", "C", "1", "2", "3", "4", "5", "6"].includes(key)) {
      return { id: "vw-kids", order: 1, en: "Vedic Foundation & Character Books (Ages 4–12)", ta: "அடிப்படை & நற்பண்பு நூல்கள் (வயது 4–12)", hi: "वैदिक आधार एवं चरित्र पुस्तकें (आयु 4–12)", te: "వేద ప్రాథమిక & సత్ప్రవర్తన పుస్తకాలు (4–12)" };
    }
    if (["7", "8", "9", "10", "11", "12"].includes(key)) {
      return { id: "vw-youth", order: 2, en: "Art of Living, Dharma, Yoga & Wisdom (Ages 13–18)", ta: "வாழ்வியல், அறம், யோகம் & ஞானம் (வயது 13–18)", hi: "जीवन-कला, धर्म, योग एवं ज्ञान (आयु 13–18)", te: "జీవన కళ, ధర్మం, యోగం & జ్ఞానం (13–18)" };
    }
    if (!isNaN(numKey) && numKey >= 99 && numKey <= 206) {
      return { id: "vw-lives", order: 3, en: "108 Sacred Lives — Rishis, Siddhars, Acharyas & Saints", ta: "108 மகான்கள் — ரிஷிகள், சித்தர்கள் & ஆசாரியர்கள்", hi: "108 महापुरुष — ऋषि, सिद्धर, आचार्य एवं संत", te: "108 మహనీయులు — ఋషులు, సిద్ధులు & ఆచార్యులు" };
    }
    if (series.includes("vedic wisdom") || series.includes("counseling") || series.includes("karmic") || slug.includes("dhammapada") || slug.includes("vedic-wisdom-series")) {
      return { id: "vw-series", order: 4, en: "Vedic Wisdom Series, Life Counseling & Inner Clarity", ta: "வேத ஞானத் தொடர், வாழ்வியல் & அகத் தெளிவு", hi: "वैदिक ज्ञान शृंखला, जीवन परामर्श एवं स्पष्टता", te: "వేద జ్ఞాన శ్రేణి, జీవన కౌన్సెలింగ్ & స్పష్టత" };
    }
    if (slug.includes("comparative") || ["18", "21", "24", "25", "26", "27", "55", "57", "61", "62", "68"].includes(key)) {
      return { id: "vw-philosophy", order: 5, en: "Vedanta, Saiva Siddhanta, Commentaries & Comparative Research", ta: "வேதாந்தம், சைவ சித்தாந்தம், பாஷ்யம் & ஒப்பீட்டு ஆய்வு", hi: "वेदांत, शैव सिद्धांत, भाष्य एवं तुलनात्मक शोध", te: "వేదాంతం, శైవ సిద్ధాంతం, భాష్యాలు & తులనాత్మక పరిశోధన" };
    }
    return { id: "vw-sciences", order: 6, en: "Classical Tamil & Vedic Sciences — Arts, Grammar, Ayurveda & Vastu", ta: "பழந்தமிழ் & வேத அறிவியல் — கலை, இலக்கணம், மருத்துவம் & வாஸ்து", hi: "शास्त्रीय कला, व्याकरण, आयुर्वेद, संगीत एवं विज्ञान", te: "శాస్త్రీయ కళలు, వ్యాకరణం, ఆయుర్వేదం, సంగీతం & విజ్ఞానం" };
  }

  // Role-specific shelf ordering so each of the 7 roles gets a genuinely tailored view of the books!
  const ROLE_SHELF_PRIORITY = {
    student: ["bd-cbse", "bd-tn", "bd-icse", "bd-nios", "bd-states", "bd-bridge", "vw-kids", "vw-youth", "vw-series", "vw-lives", "rel-itihasa"],
    reader: ["vw-lives", "vw-series", "vw-youth", "vw-kids", "rel-itihasa", "rel-mahapurana", "vw-sciences", "vw-philosophy"],
    researcher: ["vw-philosophy", "vw-sciences", "rel-agamas", "rel-mahapurana", "rel-itihasa", "vw-lives", "vw-series", "rel-shakta-tamil"],
    seeker: ["rel-itihasa", "rel-mahapurana", "rel-shakta-tamil", "rel-agamas", "vw-lives", "vw-philosophy", "vw-series"],
    teacher: ["bd-cbse", "bd-tn", "bd-icse", "bd-states", "vw-kids", "vw-youth", "vw-sciences", "vw-philosophy"],
    parent: ["vw-kids", "vw-youth", "vw-series", "rel-itihasa", "vw-lives", "bd-cbse", "bd-tn"],
    counselor: ["vw-series", "vw-youth", "vw-philosophy", "vw-lives", "vw-kids", "rel-itihasa"]
  };

  async function ensureCatalogs() {
    const root = getRoot();
    if (!allLibraryBooks.length) {
      try {
        const res = await fetch(`${root}/data/library_index.json?v=27.0`);
        if (res.ok) {
          const data = await res.json();
          const list = Array.isArray(data) ? data : (data.books || []);
          allLibraryBooks = list.map((b) => ({
            ...b,
            collection: window.GKD_PROGRESS ? window.GKD_PROGRESS.classifyBook(b) : "vedic-wisdom"
          }));
        }
      } catch {}
    }
    if (!boardLoaded) {
      boardLoaded = true;
      try {
        const res = await fetch(`${root}/data/boards/catalog.json?v=27.0`);
        if (res.ok) {
          const bcat = await res.json();
          const boards = bcat.boards || [];
          const expanded = [];
          // Build clean Indian Board Academic book cards per board & class range (Classes 1-12)
          const classGroups = [
            { cls: "1", lblEn: "Class 1", lblTa: "வகுப்பு 1", lblHi: "कक्षा 1", lblTe: "1వ తరగతి" },
            { cls: "2", lblEn: "Class 2", lblTa: "வகுப்பு 2", lblHi: "कक्षा 2", lblTe: "2వ తరగతి" },
            { cls: "3", lblEn: "Class 3", lblTa: "வகுப்பு 3", lblHi: "कक्षा 3", lblTe: "3వ తరగతి" },
            { cls: "4", lblEn: "Class 4", lblTa: "வகுப்பு 4", lblHi: "कक्षा 4", lblTe: "4వ తరగతి" },
            { cls: "5", lblEn: "Class 5", lblTa: "வகுப்பு 5", lblHi: "कक्षा 5", lblTe: "5వ తరగతి" },
            { cls: "6", lblEn: "Class 6", lblTa: "வகுப்பு 6", lblHi: "कक्षा 6", lblTe: "6వ తరగతి" },
            { cls: "7", lblEn: "Class 7", lblTa: "வகுப்பு 7", lblHi: "कक्षा 7", lblTe: "7వ తరగతి" },
            { cls: "8", lblEn: "Class 8", lblTa: "வகுப்பு 8", lblHi: "कक्षा 8", lblTe: "8వ తరగతి" },
            { cls: "9", lblEn: "Class 9", lblTa: "வகுப்பு 9", lblHi: "कक्षा 9", lblTe: "9వ తరగతి" },
            { cls: "10", lblEn: "Class 10", lblTa: "வகுப்பு 10", lblHi: "कक्षा 10", lblTe: "10వ తరగతి" },
            { cls: "11", lblEn: "Class 11", lblTa: "வகுப்பு 11", lblHi: "कक्षा 11", lblTe: "11వ తరగతి" },
            { cls: "12", lblEn: "Class 12", lblTa: "வகுப்பு 12", lblHi: "कक्षा 12", lblTe: "12వ తరగతి" }
          ];
          boards.forEach((bd) => {
            classGroups.forEach((cg) => {
              expanded.push({
                key: `board-${bd.id}-c${cg.cls}`,
                slug: `board-${bd.id}-c${cg.cls}`,
                isBoardBook: true,
                boardId: bd.id,
                collection: "indian-boards",
                title_en: `${bd.nameEn} · ${cg.lblEn}`,
                title_ta: `${bd.nameTa || bd.nameEn} · ${cg.lblTa}`,
                title_hi: `${bd.nameEn} · ${cg.lblHi}`,
                title_te: `${bd.nameEn} · ${cg.lblTe}`,
                tier: cg.lblEn,
                chapters: Math.max(8, Math.round((bd.totalChapters || 120) / 12)),
                readUrl: `${root}/boards/?board=${encodeURIComponent(bd.id)}&class=${cg.cls}`,
                plateBg: BOARD_PALETTES[bd.id] || BOARD_PALETTES.cbse
              });
            });
          });
          boardShelfBooks = expanded;
        }
      } catch {}
    }
  }

  function getReadUrl(b) {
    const root = getRoot();
    if (b.readUrl) return b.readUrl;
    const numKey = parseInt(b.key, 10);
    // Open the 24 Mahapuranas & Epics directly in the clean Purana & Epic Story Reader!
    if (!isNaN(numKey) && numKey >= 211 && numKey <= 234 && b.slug) {
      return `${root}/puranas/reader.html?epic=${encodeURIComponent(b.slug)}&ch=1`;
    }
    return `${root}/reader/?book=${encodeURIComponent(b.key)}&ch=1&view=book`;
  }

  function renderBookCardHtml(b) {
    const root = getRoot();
    const lang = getLang();
    const prog = window.GKD_PROGRESS ? window.GKD_PROGRESS.getBookProgress(b.key) : null;
    const pct = prog ? (prog.percent || 0) : 0;
    const isSaved = Boolean(prog && prog.saved);
    const title = bookTitle(b);
    const readHref = getReadUrl(b);
    const covRel = b.cov && (b.cov[lang] || b.cov.en);

    const coverInner = covRel
      ? `<img src="${root}/${esc(covRel)}" alt="${esc(title)}" loading="lazy" decoding="async" onerror="this.style.display='none'">`
      : `<div class="gkd-shelf-book-plate" style="background:${esc(b.plateBg || "linear-gradient(155deg,#1E1B4B 0%,#312E81 100%)")};">
           <span class="gkd-shelf-book-plate-badge">${esc(b.tier || L("Textbook", "பாடநூல்", "पाठ्यपुस्तक", "పాఠ్యపుస్తకం"))}</span>
           <div class="gkd-shelf-book-plate-title">${esc(title)}</div>
           <span style="font-size:0.68rem;opacity:0.8;">${b.chapters ? `${b.chapters} ${L("Ch.", "இயல்", "अ.", "అ.")}` : ""}</span>
         </div>`;

    const ctaText = pct >= 100
      ? L("Re-read ✓", "மீண்டும் ✓", "पुनः पढ़ें ✓", "మళ్ళీ ✓")
      : (pct > 0
        ? `${L("Resume", "தொடர்க", "जारी रखें", "కొనసాగించు")} ${pct}%`
        : L("Read →", "படி →", "पढ़ें →", "చదవండి →"));

    return `
      <div class="gkd-shelf-book" data-book-key="${esc(b.key)}">
        <a href="${esc(readHref)}" style="text-decoration:none;color:inherit;display:flex;flex-direction:column;flex:1;">
          <div class="gkd-shelf-book-cover">
            ${coverInner}
            ${pct > 0 ? `<span class="gkd-shelf-prog-badge">${pct >= 100 ? "✓ 100%" : `${pct}%`}</span><div class="gkd-shelf-prog-bar"><div class="gkd-shelf-prog-fill" style="width:${pct}%;"></div></div>` : ""}
          </div>
          <div class="gkd-shelf-book-info">
            <div class="gkd-shelf-book-title" title="${esc(title)}">${esc(title)}</div>
            <div class="gkd-shelf-book-meta">
              <span>${b.chapters ? `${b.chapters} ${L("Ch.", "இயல்", "अ.", "అ.")}` : esc(b.tier || "")}</span>
              <span class="gkd-shelf-read-cta">${ctaText}</span>
            </div>
          </div>
        </a>
        <button type="button" class="gkd-shelf-bm-btn${isSaved ? " saved" : ""}" data-toggle-save="${esc(b.key)}" data-save-title="${esc(title)}" data-save-slug="${esc(b.slug || "")}" data-save-col="${esc(b.collection || "")}" data-save-url="${esc(readHref)}" title="${isSaved ? "Saved in Reading List" : "Save to Reading List"}" aria-label="Bookmark">${isSaved ? "★" : "🔖"}</button>
      </div>`;
  }

  function renderShelfSection(shelfId, title, kicker, subtitle, books) {
    if (!books.length) return "";
    const limit = shelfLimits[shelfId] || PAGE_CHUNK;
    const visible = books.slice(0, limit);
    const remaining = books.length - visible.length;
    return `
      <section class="gkd-shelf-section" data-shelf-id="${esc(shelfId)}">
        <div class="gkd-shelf-head">
          <div>
            ${kicker ? `<div class="gkd-shelf-kicker">${esc(kicker)}</div>` : ""}
            <h2 class="gkd-shelf-title">${esc(title)}</h2>
            ${subtitle ? `<p class="gkd-shelf-sub">${esc(subtitle)}</p>` : ""}
          </div>
          <div class="gkd-shelf-nav">
            <span class="gkd-shelf-count-tag">${books.length} ${L("books", "நூல்கள்", "पुस्तकें", "పుస్తకాలు")}</span>
            <button type="button" class="gkd-shelf-arrow" data-shelf-scroll="-1" aria-label="Scroll left">‹</button>
            <button type="button" class="gkd-shelf-arrow" data-shelf-scroll="1" aria-label="Scroll right">›</button>
          </div>
        </div>
        <div class="gkd-shelf-stage">
          <div class="gkd-shelf-track">
            ${visible.map(renderBookCardHtml).join("")}
            ${remaining > 0 ? `
              <button type="button" class="gkd-shelf-load-more" data-shelf-more="${esc(shelfId)}">
                <span style="font-size:1.3rem;">＋</span>
                <span>${L(`Load ${Math.min(PAGE_CHUNK, remaining)} more`, `மேலும் ${Math.min(PAGE_CHUNK, remaining)} காட்டு`, `${Math.min(PAGE_CHUNK, remaining)} और लोड करें`, `మరో ${Math.min(PAGE_CHUNK, remaining)} చూపు`)}</span>
                <small style="opacity:0.75;">(${remaining} ${L("more on shelf", "அலமாரியில்", "शेष", "మిగిలాయి")})</small>
              </button>` : ""}
          </div>
          <div class="gkd-wooden-ledge" aria-hidden="true"></div>
        </div>
      </section>`;
  }

  function getCombinedPool() {
    return allLibraryBooks.concat(boardShelfBooks);
  }

  function renderLibrary(mount) {
    if (!mount) return;
    const root = getRoot();
    const roles = (window.GKD_ROLES && window.GKD_ROLES.list) || [];
    const roleObj = (window.GKD_ROLES && window.GKD_ROLES.byId[activeRole]) || roles[0] || {};
    const cols = window.GKD_COLLECTIONS || {};
    const pool = getCombinedPool();
    const summary = window.GKD_PROGRESS ? window.GKD_PROGRESS.getSummary() : { reading: [], completed: [], saved: [], totalStarted: 0, streakDays: 0 };

    const countByCol = {
      "vedic-wisdom": pool.filter((b) => b.collection === "vedic-wisdom").length,
      "indian-boards": pool.filter((b) => b.collection === "indian-boards").length,
      "religious-sacred": pool.filter((b) => b.collection === "religious-sacred").length
    };

    const q = searchQuery.trim().toLowerCase();
    const matchesQuery = (b) => {
      if (!q) return true;
      const hay = `${b.title_en || ""} ${b.title_ta || ""} ${b.title_hi || ""} ${b.title_te || ""} ${b.desc_en || ""} ${b.series || ""} ${b.slug || ""} ${b.tier || ""} ${b.key || ""}`.toLowerCase();
      return hay.includes(q);
    };

    // Build shelves for the active collection (strictly separated!) OR "my-progress" tab
    let shelvesHtml = "";
    const byKeyMap = new Map(pool.map((b) => [String(b.key), b]));

    if (activeCollection === "my-progress") {
      const toBooks = (arr) => arr.map((p) => byKeyMap.get(String(p.bookKey)) || {
        key: p.bookKey, slug: p.slug, title_en: p.title, title_ta: p.title, collection: p.collection, readUrl: p.url
      }).filter(matchesQuery);
      const readingBooks = toBooks(summary.reading);
      const savedBooks = toBooks(summary.saved);
      const doneBooks = toBooks(summary.completed);

      shelvesHtml += renderShelfSection("my-reading", L("Currently Reading — Pick Up Where You Left Off", "தற்போது படிப்பவை", "वर्तमान में पढ़ रहे हैं", "ప్రస్తుతం చదువుతున్నవి"), L("Personal Shelf", "தனிப்பட்ட அலமாரி", "व्यक्तिगत शेल्फ", "వ్యక్తిగత అర"), "", readingBooks);
      shelvesHtml += renderShelfSection("my-saved", L("Saved Reading List (Bookmarked)", "சேமித்த வாசிப்புப் பட்டியல்", "सहेजी गई पठन सूची", "సేవ్ చేసిన పఠన జాబితా"), L("Bookmarked", "அடையாளமிட்டவை", "बुकमार्क", "బుక్‌మార్క్"), "", savedBooks);
      shelvesHtml += renderShelfSection("my-done", L("Completed Books", "படித்து முடித்த நூல்கள்", "पूर्ण पुस्तकें", "పూర్తయిన పుస్తకాలు"), L("Finished", "நிறைவுற்றவை", "पूर्ण", "పూర్తయింది"), "", doneBooks);
      if (!shelvesHtml) {
        shelvesHtml = `<div class="gkd-shelf-section" style="text-align:center;padding:34px 20px;">
          <h3 class="gkd-shelf-title">${L("Your Personal Bookshelf Is Ready", "உங்கள் தனிப்பட்ட நூலக அலமாரி தயாராக உள்ளது", "आपकी व्यक्तिगत बुकशेल्फ़ तैयार है", "మీ వ్యక్తిగత పుస్తకాల అర సిద్ధంగా ఉంది")}</h3>
          <p class="gkd-shelf-sub" style="max-width:52ch;margin:8px auto 16px;">${L("Open any book from Vedic Wisdom, Indian Boards, or Religious & Sacred Books — or click 🔖 on any cover — and your progress will automatically appear here.", "வேத ஞானம், பள்ளி வாரியம் அல்லது சமய நூல்களில் எதையேனும் திறந்து படித்தால் உங்கள் முன்னேற்றம் தானாகவே இங்கே பதிவாகும்.", "किसी भी संग्रह से कोई पुस्तक खोलें या 🔖 पर क्लिक करें — आपकी प्रगति स्वतः यहाँ सहेजी जाएगी।", "ఏదైనా పుస్తకాన్ని తెరవండి లేదా 🔖 నొక్కండి — మీ పురోగతి ఇక్కడ స్వయంగా నమోదవుతుంది.")}</p>
        </div>`;
      }
    } else {
      // Optional Continue Reading shelf at top when user has active books in this collection
      const activeInCol = summary.reading
        .filter((p) => (p.collection || "vedic-wisdom") === activeCollection)
        .map((p) => byKeyMap.get(String(p.bookKey)))
        .filter((b) => b && matchesQuery(b));
      if (activeInCol.length && !q) {
        shelvesHtml += renderShelfSection(
          `continue-${activeCollection}`,
          L("Continue Reading", "வாசிப்பைத் தொடரவும்", "पठन जारी रखें", "చదవడం కొనసాగించండి"),
          L("Your Progress", "உங்கள் முன்னேற்றம்", "आपकी प्रगति", "మీ పురోగతి"),
          "",
          activeInCol
        );
      }

      // Group strictly within the chosen collection so Vedic Wisdom, Indian Boards, and Religious Books NEVER mix!
      const colBooks = pool.filter((b) => b.collection === activeCollection && matchesQuery(b));
      const groups = new Map();
      colBooks.forEach((b) => {
        const sm = getShelfMeta(b);
        if (!groups.has(sm.id)) groups.set(sm.id, { meta: sm, books: [] });
        groups.get(sm.id).books.push(b);
      });

      const prio = ROLE_SHELF_PRIORITY[activeRole] || [];
      const sortedGroups = Array.from(groups.values()).sort((a, b) => {
        const ia = prio.indexOf(a.meta.id);
        const ib = prio.indexOf(b.meta.id);
        if (ia !== -1 && ib !== -1) return ia - ib;
        if (ia !== -1) return -1;
        if (ib !== -1) return 1;
        return a.meta.order - b.meta.order;
      });

      const colMeta = cols[activeCollection] || {};
      sortedGroups.forEach((g) => {
        shelvesHtml += renderShelfSection(
          g.meta.id,
          L(g.meta.en, g.meta.ta, g.meta.hi, g.meta.te),
          `${colMeta.icon || "📚"} ${L(colMeta.en || "", colMeta.ta || "", colMeta.hi || "", colMeta.te || "")}`,
          "",
          g.books
        );
      });

      if (!shelvesHtml) {
        shelvesHtml = `<div class="gkd-shelf-section" style="text-align:center;padding:30px;">
          <h3 class="gkd-shelf-title">${L("No matching books in this collection", "இந்தப் பிரிவில் பொருந்தும் நூல்கள் இல்லை", "इस संग्रह में कोई पुस्तक नहीं मिली", "ఈ సేకరణలో పుస్తకాలు లేవు")}</h3>
          <button type="button" class="vwa-btn vwa-btn-primary vwa-btn-sm" id="gkdLibClearSearch" style="margin-top:10px;">${L("Clear Search", "தேடலை நீக்கு", "खोज हटाएँ", "శోధనను తొలగించు")}</button>
        </div>`;
      }
    }

    mount.innerHTML = `
      <div class="gkd-lib-shell">
        <!-- 1. 7-Role Library Perspective Switcher -->
        <div class="gkd-lib-role-bar" style="--role-accent:${esc(roleObj.color || "#1D4ED8")};">
          <div class="gkd-lib-role-top">
            <span class="gkd-lib-role-kicker">☸ ${L("7 Role-Tailored Library Views · Choose Your Perspective", "7 பங்கு வாரியான நூலகப் பார்வைகள் · உங்கள் பங்கைத் தேர்க", "7 भूमिका-आधारित पुस्तकालय दृश्य · अपनी भूमिका चुनें", "7 పాత్రల ఆధారిత గ్రంథాలయ వీక్షణలు · మీ పాత్రను ఎంచుకోండి")}</span>
            <a href="${root}/roles/" style="font-size:0.78rem;font-weight:700;color:#4338CA;text-decoration:none;">${L("Compare All 7 Roles →", "7 பங்குகளையும் காண்க →", "सभी 7 भूमिकाएँ देखें →", "అన్ని 7 పాత్రలు చూడండి →")}</a>
          </div>
          <div class="gkd-lib-role-pills" role="tablist" aria-label="Library Role Views">
            ${roles.map((r) => `
              <button type="button" role="tab" aria-selected="${r.id === activeRole}" class="gkd-lib-role-pill${r.id === activeRole ? " active" : ""}" data-lib-role="${esc(r.id)}" style="--role-accent:${esc(r.color)};">
                <span>${r.icon}</span>
                <span>${esc(L(r.en, r.ta, r.hi, r.te))}</span>
              </button>`).join("")}
          </div>
          <div class="gkd-lib-role-banner" style="--role-accent:${esc(roleObj.color || "#1D4ED8")};">
            <div>
              <strong style="font-size:0.92rem;color:#0F172A;">${roleObj.icon || "📖"} ${esc(L(roleObj.en || "", roleObj.ta || "", roleObj.hi || "", roleObj.te || ""))} ${L("Library View", "நூலகப் பார்வை", "पुस्तकालय दृश्य", "గ్రంథాలయ వీక్షణ")}</strong>
              <p>${esc(L(roleObj.booksViewHintEn || "", roleObj.booksViewHintTa || "", roleObj.booksViewHintHi || "", roleObj.booksViewHintTe || ""))}</p>
            </div>
            <a class="vwa-btn vwa-btn-primary vwa-btn-sm" href="${root}${esc(roleObj.path || "/reader-hub/")}">${L("Open Progress Hub →", "முன்னேற்ற மையம் →", "प्रगति हब खोलें →", "పురోగతి కేంద్రం →")}</a>
          </div>
        </div>

        <!-- 2. 3 Strictly Separated Collections + My Reading Progress -->
        <div class="gkd-lib-col-tabs" role="tablist" aria-label="Book Collections">
          ${["vedic-wisdom", "indian-boards", "religious-sacred"].map((cid) => {
            const c = cols[cid];
            if (!c) return "";
            return `
              <button type="button" role="tab" aria-selected="${activeCollection === cid}" class="gkd-lib-col-tab${activeCollection === cid ? " active" : ""}" data-lib-col="${cid}" style="--col-accent:${esc(c.accent)};">
                <div class="gkd-lib-col-tab-head">
                  <span class="gkd-lib-col-tab-title">${c.icon} ${esc(L(c.en, c.ta, c.hi, c.te))}</span>
                  <span class="gkd-lib-col-count">${countByCol[cid] || 0}</span>
                </div>
                <div class="gkd-lib-col-desc">${esc(L(c.descEn, c.descTa, c.descHi, c.descTe))}</div>
              </button>`;
          }).join("")}
          <button type="button" role="tab" aria-selected="${activeCollection === "my-progress"}" class="gkd-lib-col-tab${activeCollection === "my-progress" ? " active" : ""}" data-lib-col="my-progress" style="--col-accent:#E0AE38;">
            <div class="gkd-lib-col-tab-head">
              <span class="gkd-lib-col-tab-title">★ ${L("My Reading Progress", "எனது வாசிப்பு முன்னேற்றம்", "मेरी पठन प्रगति", "నా పఠన పురోగతి")}</span>
              <span class="gkd-lib-col-count">${summary.totalStarted + summary.saved.length}</span>
            </div>
            <div class="gkd-lib-col-desc">${L(`${summary.reading.length} reading · ${summary.completed.length} completed · ${summary.saved.length} saved`, `${summary.reading.length} வாசிப்பில் · ${summary.completed.length} நிறைவு · ${summary.saved.length} சேமித்தவை`, `${summary.reading.length} पठन में · ${summary.completed.length} पूर्ण · ${summary.saved.length} सहेजे`, `${summary.reading.length} చదువుతున్నవి · ${summary.completed.length} పూర్తి · ${summary.saved.length} సేవ్`)}</div>
          </button>
        </div>

        <!-- 3. Instant Search & Scalable Library Metrics -->
        <div class="gkd-lib-controls">
          <div class="gkd-lib-search-wrap">
            <input type="search" id="gkdLibSearchInput" class="gkd-lib-search-input" value="${esc(searchQuery)}" placeholder="${esc(L("Search books on these shelves by title, sage, board, or topic…", "நூல் பெயர், முனிவர், பள்ளி வாரியம் அல்லது தலைப்பு தேடுக…", "शीर्षक, ऋषि, बोर्ड या विषय से पुस्तकें खोजें…", "శీర్షిక, ఋషి, బోర్డ్ లేదా విషయంతో పుస్తకాలు వెతకండి…"))}">
          </div>
          <div class="gkd-lib-stats-strip">
            <span class="gkd-lib-stat-pill">📚 ${pool.length} ${L("Books Live", "நூல்கள்", "पुस्तकें", "పుస్తకాలు")}</span>
            <span class="gkd-lib-stat-pill">🔥 ${summary.streakDays}d ${L("Streak", "தொடர்ச்சி", "श्रृंखला", "వరుస")}</span>
            <span class="gkd-lib-stat-pill">✓ ${summary.completed.length} ${L("Read", "படித்தவை", "पठित", "చదివినవి")}</span>
          </div>
        </div>

        <!-- 4. Horizontal Wooden Bookshelves -->
        <div class="gkd-shelves-stack">
          ${shelvesHtml}
        </div>
      </div>`;

    // Bind Role Switcher
    mount.querySelectorAll("[data-lib-role]").forEach((btn) => {
      btn.onclick = () => {
        const rId = btn.dataset.libRole;
        activeRole = rId;
        if (window.GKD_ROLES && window.GKD_ROLES.setActive) window.GKD_ROLES.setActive(rId);
        const rMeta = window.GKD_ROLES && window.GKD_ROLES.byId[rId];
        if (rMeta && rMeta.defaultCollection) activeCollection = rMeta.defaultCollection;
        renderLibrary(mount);
      };
    });

    // Bind Collection Tabs
    mount.querySelectorAll("[data-lib-col]").forEach((btn) => {
      btn.onclick = () => {
        activeCollection = btn.dataset.libCol;
        renderLibrary(mount);
      };
    });

    // Bind Search
    const sInp = mount.querySelector("#gkdLibSearchInput");
    if (sInp) {
      let timer = null;
      sInp.addEventListener("input", () => {
        clearTimeout(timer);
        timer = setTimeout(() => {
          searchQuery = sInp.value;
          renderLibrary(mount);
          const fresh = mount.querySelector("#gkdLibSearchInput");
          if (fresh) { fresh.focus(); fresh.setSelectionRange(fresh.value.length, fresh.value.length); }
        }, 160);
      });
    }
    const clr = mount.querySelector("#gkdLibClearSearch");
    if (clr) clr.onclick = () => { searchQuery = ""; renderLibrary(mount); };

    // Bind Horizontal Shelf Arrows
    mount.querySelectorAll("[data-shelf-scroll]").forEach((btn) => {
      btn.onclick = () => {
        const sec = btn.closest(".gkd-shelf-section");
        const track = sec && sec.querySelector(".gkd-shelf-track");
        if (!track) return;
        const dir = Number(btn.dataset.shelfScroll) || 1;
        track.scrollBy({ left: dir * Math.max(420, track.clientWidth * 0.72), behavior: "smooth" });
      };
    });

    // Bind Windowed Load More on Shelf (ready for lakhs of books)
    mount.querySelectorAll("[data-shelf-more]").forEach((btn) => {
      btn.onclick = () => {
        const sid = btn.dataset.shelfMore;
        shelfLimits[sid] = (shelfLimits[sid] || PAGE_CHUNK) + PAGE_CHUNK;
        renderLibrary(mount);
      };
    });

    // Bind Bookmark Save Toggles
    mount.querySelectorAll("[data-toggle-save]").forEach((btn) => {
      btn.onclick = (ev) => {
        ev.preventDefault();
        ev.stopPropagation();
        if (window.GKD_PROGRESS && window.GKD_PROGRESS.toggleSaved) {
          window.GKD_PROGRESS.toggleSaved(btn.dataset.toggleSave, {
            title: btn.dataset.saveTitle,
            slug: btn.dataset.saveSlug,
            collection: btn.dataset.saveCol,
            url: btn.dataset.saveUrl
          });
          renderLibrary(mount);
        }
      };
    });
  }

  async function bootLibraryShelf() {
    const mount = document.getElementById("gkdLibraryShelfMount");
    if (!mount) return;

    const params = new URLSearchParams(location.search);
    activeRole = (window.GKD_ROLES && window.GKD_ROLES.getActive) ? window.GKD_ROLES.getActive() : "reader";
    const urlCol = params.get("collection") || params.get("col");
    if (urlCol && (urlCol === "my-progress" || (window.GKD_COLLECTIONS && window.GKD_COLLECTIONS[urlCol]))) {
      activeCollection = urlCol;
    } else if (window.GKD_ROLES && window.GKD_ROLES.byId[activeRole]) {
      activeCollection = window.GKD_ROLES.byId[activeRole].defaultCollection || "vedic-wisdom";
    }
    if (params.get("q")) searchQuery = params.get("q");

    await ensureCatalogs();
    renderLibrary(mount);

    window.addEventListener("vwa:lang-changed", () => renderLibrary(mount));
    window.addEventListener("gkd:progress-changed", () => renderLibrary(mount));
    window.addEventListener("gkd:role-changed", (e) => {
      if (e.detail && e.detail.role && e.detail.role !== activeRole) {
        activeRole = e.detail.role;
        const rm = window.GKD_ROLES && window.GKD_ROLES.byId[activeRole];
        if (rm && rm.defaultCollection) activeCollection = rm.defaultCollection;
        renderLibrary(mount);
      }
    });
  }

  window.GKD_LIBRARY_SHELF = { boot: bootLibraryShelf };
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => setTimeout(bootLibraryShelf, 40));
  } else {
    setTimeout(bootLibraryShelf, 40);
  }
})();
