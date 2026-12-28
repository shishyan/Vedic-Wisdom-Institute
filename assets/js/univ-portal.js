/* Guru Kula Desam Open School, College & University — Unified SSOT Web Book + Online LMS (v2.1)
 * 0. Single Live Backend Endpoint (https://shishyan.github.io/GuruKulaDesam-University/data/) with offline fallback
 * 1. Chapter-by-Chapter Web Textbook Reader (#paneReader — Dual Chapter/Lesson Modes, Collapsible TOC, Deep Links)
 * 2. Embedded In-Page Full-Book PDF Viewer (#panePdfViewer — Drive Preview iframe + Color/B&W toggle + 31-Book Switcher + Notes & Bookmarks)
 * 3. Interactive Chapter Assessment & Quiz Engine (#paneAssess — 5 MCQs + 2 Reflections)
 * 4. Multi-Student & Classroom Management Dashboard (#paneProgress — Roster, Mastery, Report Card)
 */
(function () {
  "use strict";

  const BASE = window.GKD_PORTAL_BASE || ".";
  const PORTAL_MODE = window.GKD_PORTAL_MODE || "all"; // 'school' | 'college' | 'university' | 'all'
  const UNIFIED_DATA_BASE = (window.GKD_DATA_BASE || "https://shishyan.github.io/GuruKulaDesam-University/data").replace(/\/+$/, "");
  const LOCAL_DATA_BASE = `${BASE}/data`;
  let ACTIVE_DATA_SOURCE = UNIFIED_DATA_BASE;
  const LEGACY_STORAGE_KEY = "gkd_univ_progress_v1";
  const STORAGE_KEY = "gkd_univ_lms_v2";

  const GRADE_OPTIONS = [
    "பாலர் நிலை (Pre-KG / LKG / UKG)",
    "தரம் 1 — பண்பியல் (Grade 1)",
    "தரம் 2 — குணவியல் (Grade 2)",
    "தரம் 3 — கன்மவியல் (Grade 3)",
    "தரம் 4 — தன்மவியல் (Grade 4)",
    "தரம் 5 — அறவியல் (Grade 5)",
    "தரம் 6 — வாழ்வியல் (Grade 6)",
    "தரம் 7 — பக்தியியல் (Grade 7)",
    "தரம் 8 — கதையியல் (Grade 8)",
    "தரம் 9 — சாத்திரவியல் (Grade 9)",
    "தரம் 10 — ஞானவியல் (Grade 10)",
    "தரம் 11 — மெய்யியல் (Grade 11)",
    "தரம் 12 — யோகவியல் (Grade 12)",
    "இளங்கலை — கல்லூரி (UG / Shastri)",
    "முதுகலை — பல்கலைக்கழகம் (PG / Acharya)",
    "முனைவர் ஆய்வு (PhD / Vidyavaridhi)",
  ];

  let CATALOG = null;
  let CERT_TRACKS = null;
  let CHAPTER_PDFS = {};
  let SCROLL_ATLASES = {};
  let BOOK_AUDIO = {};
  let BOOK_VIDEOS = {};
  let BOOK_CACHE = {};
  let pdfChapterNum = 1;

  let BOOKS_I18N_CACHE = {};
  let BOOKS_I18N_PROMISE = {};
  let BOOK_PROSE_I18N = {};
  let BOOK_PROSE_PROMISE = {};

  function getCurLang() {
    const l = document.documentElement.dataset.lang || "en";
    return (l === "ta" || l === "hi" || l === "te") ? l : "en";
  }
  function isEnMode() {
    return getCurLang() !== "ta";
  }
  function hashProseKey(s) {
    const norm = String(s || "").replace(/\s+/g, " ").trim();
    let h1 = 0x811c9dc5 | 0;
    let h2 = 0x9e3779b9 | 0;
    for (let i = 0; i < norm.length; i++) {
      const c = norm.charCodeAt(i);
      h1 = Math.imul(h1 ^ c, 0x01000193);
      h2 = Math.imul(h2 ^ (c + i), 0x85ebca6b);
    }
    return (h1 >>> 0).toString(36) + "_" + (h2 >>> 0).toString(36);
  }
  async function fetchMaybeGzJson(gzUrl, rawUrl) {
    if (typeof DecompressionStream !== "undefined") {
      try {
        const r = await fetch(gzUrl);
        if (r.ok && r.body) {
          const ds = new DecompressionStream("gzip");
          const txt = await new Response(r.body.pipeThrough(ds)).text();
          return JSON.parse(txt);
        }
      } catch {}
    }
    try {
      const r2 = await fetch(rawUrl);
      if (r2.ok) return await r2.json();
    } catch {}
    return {};
  }
  function ensureBookProseI18n(bookKey, lang) {
    if (!bookKey || lang === "ta") return Promise.resolve({});
    if (lang !== "en" && lang !== "hi" && lang !== "te") return Promise.resolve({});
    const ck = `${lang}:${bookKey}`;
    if (BOOK_PROSE_I18N[ck]) return Promise.resolve(BOOK_PROSE_I18N[ck]);
    if (BOOK_PROSE_PROMISE[ck]) return BOOK_PROSE_PROMISE[ck];
    const base = (window.GKD_PORTAL_BASE || window.VWA_ROOT || "..").replace(/\/+$/, "");
    const encBk = encodeURIComponent(bookKey);
    const gzUrl = `${base}/data/books/i18n/${lang}/book${encBk}.json.gz?v=25.0`;
    const rawUrl = `${base}/data/books/i18n/${lang}/book${encBk}.json?v=25.0`;
    BOOK_PROSE_PROMISE[ck] = fetchMaybeGzJson(gzUrl, rawUrl)
      .then((d) => {
        BOOK_PROSE_I18N[ck] = d || {};
        window.__GKD_BOOK_PROSE_I18N__ = BOOK_PROSE_I18N;
        return BOOK_PROSE_I18N[ck];
      })
      .catch(() => {
        BOOK_PROSE_I18N[ck] = {};
        return {};
      });
    return BOOK_PROSE_PROMISE[ck];
  }
  function trProse(s) {
    if (s == null || s === "") return "";
    const str = String(s);
    const l = getCurLang();
    if (l === "ta" || !curBookKey) return str;
    const tbl = BOOK_PROSE_I18N[`${l}:${curBookKey}`];
    if (!tbl) return str;
    const hk = hashProseKey(str);
    if (tbl[hk]) return tbl[hk];
    if (tbl[str]) return tbl[str];
    const norm = str.replace(/\s+/g, " ").trim();
    return tbl[norm] || str;
  }
  window.GKD_TR_PROSE = trProse;
  function ensureBooksI18n(lang) {
    if (lang !== "hi" && lang !== "te") return Promise.resolve({});
    if (BOOKS_I18N_CACHE[lang]) return Promise.resolve(BOOKS_I18N_CACHE[lang]);
    if (BOOKS_I18N_PROMISE[lang]) return BOOKS_I18N_PROMISE[lang];
    const base = (window.GKD_PORTAL_BASE || window.VWA_ROOT || "..").replace(/\/+$/, "");
    BOOKS_I18N_PROMISE[lang] = fetch(`${base}/data/i18n/${lang}_books.json?v=24.0`)
      .then((r) => (r.ok ? r.json() : {}))
      .then((d) => {
        BOOKS_I18N_CACHE[lang] = d || {};
        window.__GKD_BOOKS_I18N__ = BOOKS_I18N_CACHE;
        return BOOKS_I18N_CACHE[lang];
      })
      .catch(() => {
        BOOKS_I18N_CACHE[lang] = {};
        return {};
      });
    return BOOKS_I18N_PROMISE[lang];
  }
  function t(en, ta, hi, te) {
    const l = getCurLang();
    if (l === "ta") return ta || en;
    if (l === "hi" || l === "te") {
      if (l === "hi" && hi) return hi;
      if (l === "te" && te) return te;
      const bTbl = BOOKS_I18N_CACHE[l];
      if (bTbl && en) {
        if (bTbl[en]) return bTbl[en];
        const unesc = String(en).replace(/&amp;/g, "&").trim();
        if (bTbl[unesc]) return bTbl[unesc];
      }
      if (window.VWA_TR) return window.VWA_TR(en, ta, hi, te);
    }
    return en;
  }

  // Shelf state
  let activeSubFilter = "all";
  let searchQuery = "";
  let shelfPage = 1;
  const CARDS_PER_PAGE = 6;

  // Web Book Reader state
  let curBookKey = null;
  let curBookData = null;
  let curChIdx = 0;
  let curLesIdx = 0;
  let curReaderMode = "chapter"; // 'chapter' (default) | 'lesson'
  let readerTocOpen = true;

  // PDF Viewer state
  let pdfBookKey = null;
  let pdfEdition = "color"; // 'color' | 'bw'
  let pdfNotesOpen = true;
  let pdfExpanded = false;

  // Assessment / Quiz state
  let quizBookKey = null;
  let quizBookData = null;
  let quizChIdx = 0;
  let quizSeed = 0;
  let currentQuizPaper = null;
  let quizSubmittedResult = null;

  // Dashboard state
  let dashShowAllBooks = false;
  let dashToastMsg = "";
  let dashEditingStudentId = null;

  /* =====================================================================
     UTILITIES & GOOGLE DRIVE EMBED CONVERSION
     ===================================================================== */
  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function truncate(s, maxLen) {
    const str = String(s || "").trim().replace(/\s+/g, " ");
    if (str.length <= maxLen) return str;
    return str.slice(0, maxLen - 1).trim() + "…";
  }

  function todayIso() {
    return new Date().toISOString().slice(0, 10);
  }

  function formatTimestamp(ts) {
    if (!ts) return "";
    try {
      const d = new Date(ts);
      if (isNaN(d.getTime())) return String(ts).slice(0, 10);
      return d.toLocaleString("ta-IN", { year: "numeric", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
    } catch {
      return String(ts).slice(0, 16);
    }
  }

  function extractDriveId(url) {
    if (!url) return "";
    const s = String(url).trim();
    let m = s.match(/[?&]id=([a-zA-Z0-9_-]{15,})/);
    if (m) return m[1];
    m = s.match(/\/file\/d\/([a-zA-Z0-9_-]{15,})/);
    if (m) return m[1];
    m = s.match(/\/d\/([a-zA-Z0-9_-]{15,})/);
    if (m) return m[1];
    if (/^[a-zA-Z0-9_-]{20,}$/.test(s)) return s;
    return "";
  }

  function toDrivePreviewUrl(url) {
    const id = extractDriveId(url);
    return id ? `https://drive.google.com/file/d/${id}/preview` : "";
  }

  function toDriveDownloadUrl(url) {
    const id = extractDriveId(url);
    return id ? `https://drive.google.com/uc?export=download&id=${id}` : url;
  }

  function scoreToGrade(pct) {
    if (pct >= 90) return { grade: "A+", gpa: 4.0, label: "சிறப்புத் தேர்ச்சி (Distinction)" };
    if (pct >= 80) return { grade: "A", gpa: 3.7, label: "முதல் வகுப்பு (First Class)" };
    if (pct >= 70) return { grade: "B+", gpa: 3.3, label: "மிக நன்று (Very Good)" };
    if (pct >= 60) return { grade: "B", gpa: 3.0, label: "நன்று (Good)" };
    if (pct >= 40) return { grade: "C", gpa: 2.3, label: "தேர்ச்சி (Pass)" };
    return { grade: "R", gpa: 1.0, label: "மீள்பயிற்சி (Retry)" };
  }

  /* =====================================================================
     MULTI-STUDENT LMS STORAGE (gkd_univ_lms_v2 + v1 auto-migration)
     ===================================================================== */
  function generateStudentId(existingStudents) {
    const existing = new Set((existingStudents || []).map((s) => s.id));
    for (let tries = 0; tries < 50; tries++) {
      const num = 1001 + Math.floor(Math.random() * 8990);
      const id = `GKD-2026-${num}`;
      if (!existing.has(id)) return id;
    }
    return `GKD-2026-${Date.now().toString().slice(-4)}`;
  }

  function defaultGradeForPortal() {
    if (PORTAL_MODE === "college") return isEnMode() ? "Level 5 — Vedic Wisdom Master (UG)" : "இளங்கலை — கல்லூரி (UG / Shastri)";
    if (PORTAL_MODE === "university") return isEnMode() ? "Level 6 — Vedic Wisdom Scholar (PG)" : "முதுகலை — பல்கலைக்கழகம் (PG / Acharya)";
    return isEnMode() ? "Level 1 — Vedic Wisdom Seeker (Brown · 6 Months)" : "தரம் 1 — பண்பியல் (Grade 1)";
  }

  function normalizeStudent(st, existing) {
    return {
      id: (st && st.id && String(st.id).trim()) || generateStudentId(existing),
      name: (st && st.name && String(st.name).trim()) || (isEnMode() ? "Ananya (Sample Learner)" : "குருகுல மாணவர்"),
      grade: (st && st.grade && String(st.grade).trim()) || defaultGradeForPortal(),
      enrolledDate: (st && st.enrolledDate) || todayIso(),
      completed: (st && st.completed && typeof st.completed === "object") ? st.completed : {},
      assessments: Array.isArray(st && st.assessments) ? st.assessments : [],
      notes: (st && st.notes && typeof st.notes === "object") ? st.notes : {},
      teacherRemarks: (st && typeof st.teacherRemarks === "string") ? st.teacherRemarks : "",
    };
  }

  function loadLmsState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (parsed && Array.isArray(parsed.students) && parsed.students.length > 0) {
          parsed.students = parsed.students.map((s) => normalizeStudent(s, parsed.students));
          if (!parsed.students.some((s) => s.id === parsed.activeStudentId)) {
            parsed.activeStudentId = parsed.students[0].id;
          }
          return parsed;
        }
      }
    } catch {}

    // Migrate legacy v1 progress cleanly
    let legacyName = "";
    let legacyCompleted = {};
    try {
      const leg = JSON.parse(localStorage.getItem(LEGACY_STORAGE_KEY) || "null");
      if (leg && typeof leg === "object") {
        legacyName = leg.studentName || "";
        legacyCompleted = leg.completed || {};
      }
    } catch {}

    const first = normalizeStudent({
      id: "GKD-2026-1001",
      name: legacyName || "குருகுல மாணவர்",
      grade: defaultGradeForPortal(),
      enrolledDate: todayIso(),
      completed: legacyCompleted,
      assessments: [],
      notes: {},
      teacherRemarks: "",
    }, []);
    const fresh = { version: 2, activeStudentId: first.id, students: [first] };
    saveLmsState(fresh);
    return fresh;
  }

  function saveLmsState(state) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch {}
  }

  function getActiveStudent(stateOpt) {
    const st = stateOpt || loadLmsState();
    return st.students.find((s) => s.id === st.activeStudentId) || st.students[0];
  }

  function mutateActiveStudent(mutator) {
    const st = loadLmsState();
    const stu = st.students.find((s) => s.id === st.activeStudentId) || st.students[0];
    mutator(stu, st);
    saveLmsState(st);
    renderActiveStudentStrip();
    return stu;
  }

  function getBookBestAssessments(stu, bookKey) {
    const bestByCh = {};
    (stu.assessments || []).forEach((a) => {
      if (String(a.bookKey) !== String(bookKey)) return;
      const k = String(a.chapterIndex);
      if (!bestByCh[k] || a.percentage > bestByCh[k].percentage) {
        bestByCh[k] = a;
      }
    });
    return bestByCh;
  }

  function computeStudentMetrics(stu, scopeBooks) {
    const completedKeys = Object.keys(stu.completed || {});
    const totalScopeLessons = scopeBooks.reduce((s, b) => s + (b.has_json ? (b.lessons || 0) : 0), 0);
    const doneScope = scopeBooks.reduce(
      (s, b) => s + (b.has_json ? completedKeys.filter((k) => k.startsWith(`b${b.key}:`)).length : 0),
      0
    );

    const uniqueChBest = {};
    (stu.assessments || []).forEach((a) => {
      const ck = `b${a.bookKey}:c${a.chapterIndex}`;
      if (!uniqueChBest[ck] || a.percentage > uniqueChBest[ck].percentage) {
        uniqueChBest[ck] = a;
      }
    });
    const bestList = Object.values(uniqueChBest);
    const chaptersAssessed = bestList.length;
    const avgQuizPct = chaptersAssessed > 0
      ? Math.round(bestList.reduce((s, a) => s + (a.percentage || 0), 0) / chaptersAssessed)
      : null;
    const gradeInfo = avgQuizPct != null ? scoreToGrade(avgQuizPct) : null;

    let notesBooksCount = 0;
    let totalBookmarks = 0;
    Object.values(stu.notes || {}).forEach((n) => {
      if (!n) return;
      const hasText = Boolean(n.text && n.text.trim());
      const bms = Array.isArray(n.bookmarks) ? n.bookmarks.length : 0;
      if (hasText || bms > 0) notesBooksCount += 1;
      totalBookmarks += bms;
    });

    return {
      totalScopeLessons,
      doneScope,
      lessonPct: totalScopeLessons > 0 ? Math.round((doneScope / totalScopeLessons) * 100) : 0,
      chaptersAssessed,
      totalAttempts: (stu.assessments || []).length,
      avgQuizPct,
      gradeInfo,
      notesBooksCount,
      totalBookmarks,
    };
  }

  function renderActiveStudentStrip() {
    const strip = document.getElementById("activeStudentStrip");
    if (!strip) return;
    const st = loadLmsState();
    const stu = getActiveStudent(st);
    const scopeBooks = CATALOG
      ? CATALOG.books.filter((b) => PORTAL_MODE === "all" || b.portal === PORTAL_MODE)
      : [];
    const m = computeStudentMetrics(stu, scopeBooks);

    strip.innerHTML = `
      <div class="gkd-student-strip-left">
        <span style="color:#fde68a;font-weight:800;">👤 மாணவர்:</span>
        <select id="quickStudentSwitch" class="gkd-select" style="padding:4px 9px;font-size:0.8rem;" aria-label="மாணவர் மாற்று">
          ${st.students.map((s) => `<option value="${esc(s.id)}" ${s.id === stu.id ? "selected" : ""}>${esc(s.name)} (${esc(s.id)})</option>`).join("")}
        </select>
        <span class="gkd-student-id-tag">${esc(stu.id)}</span>
        <span style="color:#cbd5e1;">${esc(stu.grade)}</span>
      </div>
      <div class="gkd-student-strip-left">
        <span style="color:#5eead4;font-weight:700;">✅ ${m.doneScope} பாடங்கள்</span>
        <span style="color:#c7d2fe;font-weight:700;">📝 ${m.chaptersAssessed} தேர்வுகள்${m.avgQuizPct != null ? ` (${m.avgQuizPct}% • ${m.gradeInfo.grade})` : ""}</span>
        <button class="gkd-btn gkd-btn-sm gkd-btn-gold" id="btnStripManage">வகுப்பு மேலாண்மை →</button>
      </div>`;

    const sw = document.getElementById("quickStudentSwitch");
    if (sw) {
      sw.onchange = () => {
        const cur = loadLmsState();
        cur.activeStudentId = sw.value;
        saveLmsState(cur);
        onStudentChanged();
      };
    }
    const mg = document.getElementById("btnStripManage");
    if (mg) mg.onclick = () => switchMainTab("paneProgress");
  }

  function onStudentChanged() {
    renderActiveStudentStrip();
    renderShelf();
    if (curBookData) renderLesson();
    if (pdfBookKey) renderPdfViewerPane();
    if (quizBookData) {
      populateQuizSelectors();
      renderAssessmentPane();
    }
    const progPane = document.getElementById("paneProgress");
    if (progPane && progPane.classList.contains("active")) {
      renderProgressPane();
    }
  }

  /* =====================================================================
     UNIFIED SINGLE-SOURCE-OF-TRUTH (SSOT) DATA LOADER & TAB SWITCHER
     ===================================================================== */
  async function fetchUnifiedJson(relPath, querySuffix, noCache) {
    const cleanRel = String(relPath || "").replace(/^\/+/, "");
    const qs = querySuffix || "";
    const opts = noCache ? { cache: "no-cache" } : {};
    const primaryUrl = `${UNIFIED_DATA_BASE}/${cleanRel}${qs}`;
    try {
      const resp = await fetch(primaryUrl, opts);
      if (resp.ok) {
        ACTIVE_DATA_SOURCE = UNIFIED_DATA_BASE;
        return await resp.json();
      }
    } catch {}
    const fallbackUrl = `${LOCAL_DATA_BASE}/${cleanRel}${qs}`;
    try {
      const fbResp = await fetch(fallbackUrl, opts);
      if (fbResp.ok) {
        ACTIVE_DATA_SOURCE = LOCAL_DATA_BASE;
        return await fbResp.json();
      }
    } catch {}
    return null;
  }

  function renderRevisionBadge() {
    const rev = (CATALOG && CATALOG.revision) || (CATALOG && CATALOG.generated) || "";
    if (!rev) return;
    const isRemote = ACTIVE_DATA_SOURCE === UNIFIED_DATA_BASE;
    const text = `SSOT Rev ${rev}${isRemote ? " • Unified Cloud" : " • Local Fallback"}`;
    let badge = document.getElementById("gkdRevisionBadge");
    if (!badge) {
      const footer = document.querySelector(".gkd-u-footer");
      if (footer) {
        badge = document.createElement("span");
        badge.id = "gkdRevisionBadge";
        badge.className = "gkd-rev-badge";
        footer.appendChild(badge);
      }
    }
    if (badge) {
      badge.textContent = text;
      badge.title = `Unified Backend: ${ACTIVE_DATA_SOURCE} | Updated: ${(CATALOG && CATALOG.updated_at) || rev}`;
    }
  }

  async function ensureBookJson(bookKey) {
    const k = String(bookKey);
    if (BOOK_CACHE[k]) return BOOK_CACHE[k];
    const meta = CATALOG && CATALOG.books ? CATALOG.books.find((b) => String(b.key) === k) : null;
    const relPath = (meta && meta.web_json) || `books/book${k}.json`;
    const revTag = encodeURIComponent((CATALOG && CATALOG.revision) || (meta && meta.revision) || Date.now());
    const data = await fetchUnifiedJson(relPath, `?v=${revTag}`, false);
    if (!data) return null;
    BOOK_CACHE[k] = data;
    return data;
  }

  function syncReaderUrl() {
    if (!curBookKey || !window.history || !window.history.replaceState) return;
    try {
      const url = new URL(window.location.href);
      url.searchParams.delete("pdf");
      url.searchParams.delete("edition");
      url.searchParams.delete("quiz");
      url.searchParams.delete("les");
      url.searchParams.set("book", String(curBookKey));
      url.searchParams.set("ch", String(curChIdx + 1));
      url.searchParams.set("lesson", String(curLesIdx + 1));
      url.searchParams.set("mode", curReaderMode);
      window.history.replaceState(null, "", url.toString());
    } catch {}
  }

  function syncPdfUrl() {
    if (!pdfBookKey || !window.history || !window.history.replaceState) return;
    try {
      const url = new URL(window.location.href);
      url.searchParams.delete("book");
      url.searchParams.delete("ch");
      url.searchParams.delete("lesson");
      url.searchParams.delete("les");
      url.searchParams.delete("mode");
      url.searchParams.delete("quiz");
      url.searchParams.set("pdf", String(pdfBookKey));
      url.searchParams.set("edition", pdfEdition || "color");
      window.history.replaceState(null, "", url.toString());
    } catch {}
  }

  function switchMainTab(tabId, skipAutoLoad) {
    document.querySelectorAll(".gkd-u-tab").forEach((el) => {
      el.classList.toggle("active", el.dataset.tab === tabId);
    });
    document.querySelectorAll(".gkd-u-pane").forEach((el) => {
      el.classList.toggle("active", el.id === tabId);
    });
    if (tabId === "paneProgress") renderProgressPane();
    if (tabId === "paneCert") renderCertTracksPane();
    if (tabId === "panePdfViewer") {
      if (!pdfBookKey && CATALOG && CATALOG.books.length) {
        const firstScoped = CATALOG.books.find((b) => PORTAL_MODE === "all" || b.portal === PORTAL_MODE) || CATALOG.books[0];
        pdfBookKey = String(firstScoped.key);
      }
      renderPdfViewerPane();
    }
    if (!skipAutoLoad && tabId === "paneAssess") {
      if (!quizBookKey && CATALOG) {
        const firstReadable = CATALOG.books.find((b) => b.has_json && (PORTAL_MODE === "all" || b.portal === PORTAL_MODE))
          || CATALOG.books.find((b) => b.has_json);
        if (firstReadable) {
          openChapterQuiz(firstReadable.key, 0);
          return;
        }
      } else if (quizBookKey && !quizBookData) {
        openChapterQuiz(quizBookKey, quizChIdx || 0);
        return;
      }
    }
    if (!skipAutoLoad && tabId === "paneReader" && curBookKey && !curBookData) {
      openBookInReader(curBookKey, curChIdx, curLesIdx);
    }
  }

  /* =====================================================================
     TAB 1: BOOK SHELF (ZERO EXTERNAL PDF REDIRECTS!)
     ===================================================================== */
  function filteredBooks() {
    if (!CATALOG) return [];
    return CATALOG.books.filter((b) => {
      if (PORTAL_MODE === "school" && b.portal !== "school") return false;
      if (PORTAL_MODE === "college" && b.portal !== "college") return false;
      if (PORTAL_MODE === "university" && b.portal !== "university") return false;
      if (activeSubFilter !== "all" && b.tier !== activeSubFilter) return false;
      if (searchQuery) {
        const hay = `${b.title_ta} ${b.title_en} ${b.tier_ta} ${b.sources_line || ""} ${b.synopsis || ""}`.toLowerCase();
        if (!hay.includes(searchQuery.toLowerCase())) return false;
      }
      return true;
    });
  }

  function renderShelf() {
    const grid = document.getElementById("booksShelfGrid");
    const pager = document.getElementById("booksShelfPager");
    if (!grid || !CATALOG) return;

    const list = filteredBooks();
    const totalPages = Math.max(1, Math.ceil(list.length / CARDS_PER_PAGE));
    if (shelfPage > totalPages) shelfPage = totalPages;
    const slice = list.slice((shelfPage - 1) * CARDS_PER_PAGE, shelfPage * CARDS_PER_PAGE);

    const stu = getActiveStudent();
    grid.innerHTML = slice.map((b) => {
      const tierCls = b.tier === "UG" ? "ug" : (b.tier === "PG" ? "pg" : (b.tier === "PhD" ? "phd" : ""));
      const doneCount = b.has_json
        ? Object.keys(stu.completed || {}).filter((k) => k.startsWith(`b${b.key}:`)).length
        : 0;
      const pct = b.lessons > 0 ? Math.round((doneCount / b.lessons) * 100) : 0;
      const bestMap = getBookBestAssessments(stu, b.key);
      const assessedCount = Object.keys(bestMap).length;
      const covUrl = `${BASE}/assets/covers/${b.cover_thumb}`;
      return `
        <article class="gkd-book-card">
          <div class="gkd-book-top">
            <img class="gkd-book-cover" src="${esc(covUrl)}" alt="${esc(b.title_ta)}" loading="lazy">
            <div>
              <span class="gkd-book-badge ${tierCls}">${esc(b.tier_ta)}</span>
              <h3 class="gkd-book-title">${esc(b.title_ta)}</h3>
              <div class="gkd-book-en">${esc(b.title_en)}</div>
            </div>
          </div>
          <div class="gkd-book-meta">
            <span>📖 ${b.chapters} இயல்கள் • ${b.lessons} பாடங்கள்</span>
            ${b.pages_color ? `<span>📄 ${b.pages_color} பக்.</span>` : ""}
            ${b.has_json ? `<span>✅ ${pct}%</span>` : ""}
            ${assessedCount > 0 ? `<span style="color:#c7d2fe;">📝 ${assessedCount}/${b.chapters} தேர்வு</span>` : ""}
          </div>
          <div class="gkd-book-actions">
            ${b.has_json ? `<button class="gkd-btn gkd-btn-primary" data-open-book="${esc(b.key)}">📖 வலை நூல் →</button>` : ""}
            ${b.pdf_color ? `<button class="gkd-btn ${b.has_json ? "gkd-btn-gold" : "gkd-btn-primary"}" data-open-pdf="${esc(b.key)}" data-pdf-ed="color">📄 முழு PDF</button>` : ""}
            ${b.pdf_bw ? `<button class="gkd-btn" data-open-pdf="${esc(b.key)}" data-pdf-ed="bw">🖨️ அச்சு B&amp;W</button>` : ""}
            ${b.has_json ? `<button class="gkd-btn gkd-btn-indigo" data-open-quiz="${esc(b.key)}">📝 தேர்வு</button>` : ""}
          </div>
        </article>`;
    }).join("") || `<div class="gkd-card-block">பொருந்தும் நூல்கள் இல்லை.</div>`;

    grid.querySelectorAll("[data-open-book]").forEach((btn) => {
      btn.addEventListener("click", () => openBookInReader(btn.dataset.openBook, 0, 0));
    });
    grid.querySelectorAll("[data-open-pdf]").forEach((btn) => {
      btn.addEventListener("click", () => openPdfViewer(btn.dataset.openPdf, btn.dataset.pdfEd || "color"));
    });
    grid.querySelectorAll("[data-open-quiz]").forEach((btn) => {
      btn.addEventListener("click", () => openChapterQuiz(btn.dataset.openQuiz, 0));
    });

    if (pager) {
      if (totalPages <= 1) {
        pager.innerHTML = "";
      } else {
        pager.innerHTML = `
          <button class="gkd-btn" ${shelfPage <= 1 ? "disabled" : ""} id="shelfPrev">← முந்தைய பக்கம்</button>
          <span style="font-size:0.82rem;color:#cbd5e1;">பக்கம் ${shelfPage} / ${totalPages} (${list.length} நூல்கள்)</span>
          <button class="gkd-btn" ${shelfPage >= totalPages ? "disabled" : ""} id="shelfNext">அடுத்த பக்கம் →</button>`;
        const prev = document.getElementById("shelfPrev");
        const next = document.getElementById("shelfNext");
        if (prev) prev.onclick = () => { shelfPage = Math.max(1, shelfPage - 1); renderShelf(); };
        if (next) next.onclick = () => { shelfPage = Math.min(totalPages, shelfPage + 1); renderShelf(); };
      }
    }
  }

  /* =====================================================================
     TAB 2: CHAPTER-BY-CHAPTER WEB BOOK READER (#paneReader — வலை நூல் வாசிப்பகம்)
     ===================================================================== */
  async function openBookInReader(bookKey, chIdx, lesIdx, modeOpt, scrollTargetId) {
    switchMainTab("paneReader", true);
    const box = document.getElementById("readerContent");
    if (box) box.innerHTML = `<div class="gkd-card-block">📖 வலை நூல் ஏற்றப்படுகிறது...</div>`;

    curBookKey = String(bookKey);
    if (modeOpt === "chapter" || modeOpt === "lesson") {
      curReaderMode = modeOpt;
    }

    const curL = getCurLang();
    const [data] = await Promise.all([
      ensureBookJson(curBookKey),
      ensureBooksI18n(curL),
      ensureBookProseI18n(curBookKey, curL),
    ]);
    if (!data || !Array.isArray(data.chapters) || !data.chapters.length) {
      if (box) box.innerHTML = `<div class="gkd-card-block">${t("Unable to load book. Please check your connection and try again.", "நூலை ஏற்ற இயலவில்லை. இணைய இணைப்பைச் சரிபார்த்து மீண்டும் முயற்சிக்கவும்.")}</div>`;
      return;
    }
    curBookData = data;
    curChIdx = Math.max(0, Math.min(Number(chIdx) || 0, curBookData.chapters.length - 1));
    const maxLes = Math.max(0, ((curBookData.chapters[curChIdx] || {}).lessons || []).length - 1);
    curLesIdx = Math.max(0, Math.min(Number(lesIdx) || 0, maxLes));

    populateReaderSelectors();
    renderLesson();
    syncReaderUrl();

    if (scrollTargetId) {
      setTimeout(() => {
        const tgt = document.getElementById(scrollTargetId);
        if (tgt) tgt.scrollIntoView({ behavior: "smooth", block: "start" });
      }, 60);
    } else {
      const pane = document.getElementById("paneReader");
      if (pane) pane.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  function populateReaderSelectors() {
    const selBook = document.getElementById("selBook");
    const selCh = document.getElementById("selChapter");
    const selLes = document.getElementById("selLesson");
    if (!selBook || !CATALOG) return;
    const en = isEnMode();

    const tiers = [
      ["Pre-School", en ? "Early Childhood (Pre-KG · LKG · UKG)" : "பாலர் நிலை (Pre-KG • LKG • UKG)"],
      ["School", en ? "School Curriculum (Grades 1–12)" : "பள்ளிப் பாடநூல்கள் (தரம் 1–12)"],
      ["UG", en ? "College — Undergraduate (UG)" : "கல்லூரி — இளங்கலை (UG)"],
      ["PG", en ? "University — Postgraduate (PG)" : "பல்கலைக்கழகம் — முதுகலை (PG)"],
      ["PhD", en ? "Doctoral Research (PhD)" : "முனைவர் ஆய்வு (PhD)"],
      ["Research", en ? "Vedic Research Volumes (20 Books · 29–48)" : "வேத ஆராய்ச்சி நூல்கள் (20 நூல்கள் • 29–48)"],
    ];
    const readable = CATALOG.books.filter((b) => b.has_json && (PORTAL_MODE === "all" || b.portal === PORTAL_MODE));
    const list = readable.some((b) => String(b.key) === curBookKey) ? readable : CATALOG.books.filter((b) => b.has_json);

    selBook.innerHTML = tiers.map(([tKey, tLbl]) => {
      const grp = list.filter((b) => b.tier === tKey);
      if (!grp.length) return "";
      return `<optgroup label="${esc(tLbl)}">${grp.map((b) => {
        const shortEn = (b.title_en || "").split("—")[0].trim();
        const bTitle = t(shortEn || b.title_ta, b.title_ta);
        const label = getCurLang() === "ta" ? `${b.tier_ta} — ${b.title_ta}` : `${t("Book", "நூல்", "पुस्तक", "పుస్తకం")} ${b.key} — ${bTitle}`;
        return `<option value="${esc(b.key)}" ${String(b.key) === curBookKey ? "selected" : ""}>${esc(label)}</option>`;
      }).join("")}</optgroup>`;
    }).join("");
    selBook.onchange = () => openBookInReader(selBook.value, 0, 0, curReaderMode);

    if (!curBookData) return;
    if (selCh) {
      selCh.innerHTML = curBookData.chapters.map((c, i) => {
        const cTitle = t(c.title_en || c.title_ta, c.title_ta);
        const cLabel = `${t("Ch", "இயல்", "अ.", "అ.")} ${i + 1}: ${cTitle}`;
        return `<option value="${i}" ${i === curChIdx ? "selected" : ""}>${esc(cLabel)}</option>`;
      }).join("");
      selCh.onchange = () => {
        curChIdx = Number(selCh.value);
        curLesIdx = 0;
        populateReaderSelectors();
        renderLesson();
        syncReaderUrl();
      };
    }

    if (selLes) {
      const lessons = (curBookData.chapters[curChIdx] || {}).lessons || [];
      selLes.innerHTML = lessons.map((l, i) => {
        const lTitle = t(l.title_en || l.title_ta, l.title_ta);
        const lLabel = `${l.code} — ${lTitle}`;
        return `<option value="${i}" ${i === curLesIdx ? "selected" : ""}>${esc(lLabel)}</option>`;
      }).join("");
      selLes.onchange = () => {
        curLesIdx = Number(selLes.value);
        renderLesson();
        syncReaderUrl();
        if (curReaderMode === "chapter") {
          const tgt = document.getElementById(`wbLessonCard-${curLesIdx}`);
          if (tgt) tgt.scrollIntoView({ behavior: "smooth", block: "start" });
        }
      };
    }
  }

  function renderLessonArticleHtml(les, lesIdx, stu) {
    const lesId = `b${curBookKey}:${les.code}`;
    const isDone = Boolean(stu.completed && stu.completed[lesId]);
    const sts = les.sacred_text_study || {};
    const verseTa = sts.stanzas_ta || les.verse_ta || "";
    const verseEn = sts.stanzas_en || les.translit || "";
    const verseTrad = sts.tradition_ta || les.source || "";
    const wordList = Array.isArray(sts.word_by_word) ? sts.word_by_word : [];
    const expoParas = Array.isArray(les.exposition_paragraphs) ? les.exposition_paragraphs : [];
    const schSections = Array.isArray(les.scholarly_reading) ? les.scholarly_reading : [];
    const storyParas = Array.isArray(les.story_paragraphs) ? les.story_paragraphs : [];
    const en = isEnMode();
    const qOrder = [
      ["what", t("01 · What?", "01 • என்ன? (What)", "01 · क्या?", "01 · ఏమిటి?")],
      ["how", t("02 · How?", "02 • எப்படி? (How)", "02 · कैसे?", "02 · ఎలా?")],
      ["who", t("03 · Who?", "03 • யார்? (Who)", "03 · कौन?", "03 · ఎవరు?")],
      ["when", t("04 · When?", "04 • எப்போது? (When)", "04 · कब?", "04 · ఎప్పుడు?")],
      ["where", t("05 · Where?", "05 • எங்கே? (Where)", "05 · कहाँ?", "05 · ఎక్కడ?")],
      ["why", t("06 · Why? ★", "06 • ஏன்? ★ (Why)", "06 · क्यों? ★", "06 · ఎందుకు? ★")],
      ["while", t("07 · While?", "07 • எப்பொழுது? (While)", "07 · किस समय?", "07 · ఎప్పుడు (సందర్భం)?")],
    ];
    const qs = les.questions || {};
    const ans = les.question_answers || {};
    const hasAnyQa = qOrder.some(([k]) => qs[k] || ans[k]);
    const d3 = les.duty_3ds || {};
    const has3d = Boolean(d3.kadamai || d3.kattuppadu || d3.kanniyam);
    const leadTitle = t(les.title_en || les.title_ta, les.title_ta);
    const subTitle = getCurLang() === "ta" ? (les.title_en || "") : (les.title_en ? les.title_ta : "");

    const lesImg1 = les.image ? `${BASE}/assets/chapters/${esc(String(les.image).replace(/\.[^.]+$/, ".jpg"))}` : "";
    const lesImg2 = (les.image_2 && les.image_2 !== les.image) ? `${BASE}/assets/chapters/${esc(String(les.image_2).replace(/\.[^.]+$/, ".jpg"))}` : "";
    const visualStripHtml = (lesImg1 || les.key_takeaway || les.story_moral) ? `
        <div class="gkd-les-visual-strip" style="display:grid;grid-template-columns:${lesImg1 ? (lesImg2 ? "1fr 1fr" : "minmax(180px,260px) 1fr") : "1fr"};gap:14px;align-items:stretch;margin:12px 0 14px;padding:14px;border-radius:14px;background:linear-gradient(135deg,#f8fafc 0%,#eef2ff 55%,#f0fdfa 100%);border:1px solid #cbd5e1;">
          ${lesImg1 ? `
            <div style="display:flex;gap:10px;${lesImg2 ? "grid-column:1 / -1;" : ""}">
              <figure style="margin:0;flex:1;overflow:hidden;border-radius:10px;border:2px solid #ffffff;box-shadow:0 4px 12px rgba(15,23,42,0.12);background:#ffffff;">
                <img src="${lesImg1}" alt="${esc(leadTitle)}" loading="lazy" style="width:100%;height:${lesImg2 ? "180px" : "165px"};object-fit:cover;display:block;" onerror="this.closest('figure').style.display='none'">
              </figure>
              ${lesImg2 ? `
              <figure style="margin:0;flex:1;overflow:hidden;border-radius:10px;border:2px solid #ffffff;box-shadow:0 4px 12px rgba(15,23,42,0.12);background:#ffffff;">
                <img src="${lesImg2}" alt="${esc(les.story_title || leadTitle)}" loading="lazy" style="width:100%;height:180px;object-fit:cover;display:block;" onerror="this.closest('figure').style.display='none'">
              </figure>` : ""}
            </div>` : ""}
          ${(les.key_takeaway || les.story_moral) ? `
            <div style="${lesImg2 ? "grid-column:1 / -1;" : ""}display:flex;flex-direction:column;justify-content:center;gap:8px;background:#ffffff;border-radius:10px;padding:12px 14px;border:1px solid #e2e8f0;">
              <div style="font-size:0.70rem;font-weight:800;letter-spacing:0.08em;text-transform:uppercase;color:#4f46e5;">✦ ${t("At-a-Glance Core Insight", "விரைவுக் காட்சிப் புரிதல்")}</div>
              ${les.key_takeaway ? `<div style="font-size:0.90rem;font-weight:700;color:#0f172a;line-height:1.45;">${esc(trProse(les.key_takeaway))}</div>` : ""}
              ${(les.story_moral && les.story_moral !== les.key_takeaway) ? `<div style="font-size:0.82rem;color:#0f766e;font-weight:600;line-height:1.4;border-left:3px solid #0d9488;padding-left:9px;">★ ${esc(trProse(les.story_moral))}</div>` : ""}
            </div>` : ""}
        </div>` : "";

    const bookAud = BOOK_AUDIO && BOOK_AUDIO[String(curBookKey)];
    const lesAud = bookAud && bookAud.lessons && bookAud.lessons[String(les.code)];
    const audSrc = lesAud && lesAud.ta && lesAud.ta.web_mp3 ? `${BASE}/${esc(lesAud.ta.web_mp3)}` : "";
    const audDrive = lesAud && lesAud.ta && lesAud.ta.drive_url ? esc(lesAud.ta.drive_url) : "";
    const audDur = lesAud && lesAud.ta && lesAud.ta.duration_label ? esc(lesAud.ta.duration_label) : "";
    const bookVid = BOOK_VIDEOS && BOOK_VIDEOS[String(curBookKey)];
    const lesVid = bookVid && bookVid.lessons && bookVid.lessons[String(les.code)];
    const vidYtId = lesVid && lesVid.youtube_id ? String(lesVid.youtube_id) : "";
    const vidDriveId = lesVid && lesVid.drive_id ? String(lesVid.drive_id) : "";
    const vidDriveUrl = lesVid && lesVid.drive_url ? esc(lesVid.drive_url) : "";
    const vidEmbedUrl = vidYtId
      ? `https://www.youtube.com/embed/${encodeURIComponent(vidYtId)}?rel=0&modestbranding=1`
      : (vidDriveId ? `https://drive.google.com/file/d/${encodeURIComponent(vidDriveId)}/preview` : "");
    const vidDur = (lesVid && lesVid.duration_label) || audDur;
    const vidStageId = `gkdVidStage-${lesIdx}`;
    const slideStageId = `gkdSlideStage-${lesIdx}`;
    const audioElId = `gkdLesAudio-${lesIdx}`;
    const slideStoryImg = (lesVid && lesVid.story_web_img) ? `${BASE}/${esc(lesVid.story_web_img)}` : (lesImg1 || lesImg2 || "");
    const slideDataPayload = audSrc ? encodeURIComponent(JSON.stringify({
      code: String(les.code || ""),
      titleTa: String(les.title_ta || leadTitle || ""),
      titleEn: String(les.title_en || ""),
      verseTa: String(les.verse_ta || les.title_ta || ""),
      meaningTa: String(les.meaning || "").split("(")[0].trim(),
      storyTitle: String(les.story_title || les.title_ta || ""),
      storyText: (Array.isArray(les.story_paragraphs) ? les.story_paragraphs.join(" ") : "").slice(0, 520),
      moralTa: String(les.story_moral || les.key_takeaway || "").split("★")[0].trim(),
      actionTa: String(les.activity || "").split(":").slice(-1)[0].trim(),
      reflectQ: (Array.isArray(les.story_questions) && les.story_questions[0]) ? String(les.story_questions[0]) : "",
      verseImg: lesImg1 || "",
      storyImg: slideStoryImg,
      moralImg: lesImg2 || lesImg1 || "",
      guruImg: `${BASE}/assets/img/guru_acharya_medallion.jpg`,
    })) : "";
    const studioAudioBarHtml = (audSrc || vidEmbedUrl) ? `
        <div class="gkd-studio-audio-bar no-print" style="margin:10px 0 12px;padding:11px 14px;border-radius:12px;background:linear-gradient(135deg,#0f172a 0%,#1e1b4b 55%,#4c0519 100%);color:#f8fafc;display:flex;flex-direction:column;gap:10px;border:1px solid rgba(251,191,36,0.38);box-shadow:0 6px 18px rgba(15,23,42,0.18);">
          <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;">
            <div style="min-width:170px;flex:0 1 auto;">
              <div style="font-size:0.68rem;font-weight:800;letter-spacing:0.08em;text-transform:uppercase;color:#fbbf24;">✦ ${t("Guru Classroom Video & Audio", "குரு வகுப்பு காணொளி & ஒலிப்பாடம்")}</div>
              <div style="font-size:0.84rem;font-weight:700;color:#ffffff;margin-top:2px;">${t("Voice: Guru Acharya (Tamil)", "குரல்: குரு ஆச்சாரியார் (தமிழ்)")}${vidDur ? ` · <span style="color:#cbd5e1;font-weight:600;">${esc(vidDur)}</span>` : ""}</div>
            </div>
            ${audSrc ? `<audio id="${audioElId}" controls preload="none" src="${audSrc}" style="flex:1 1 220px;height:36px;min-width:190px;border-radius:8px;"></audio>` : ""}
            <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;">
              ${vidEmbedUrl ? `<button type="button" data-toggle-video="${vidStageId}" data-embed-url="${esc(vidEmbedUrl)}" style="cursor:pointer;font-size:0.76rem;font-weight:800;color:#fffdf7;padding:7px 12px;border-radius:8px;border:1px solid #fde68a;background:linear-gradient(135deg,#be123c 0%,#e11d48 55%,#d97706 100%);white-space:nowrap;">▶ ${t("Watch Class Video (1080p)", "வகுப்புக் காணொளி (1080p)")}</button>` : ""}
              ${audSrc ? `<button type="button" data-toggle-slides="${slideStageId}" data-audio-id="${audioElId}" data-slide-json="${slideDataPayload}" style="cursor:pointer;font-size:0.75rem;font-weight:700;color:#ede9fe;padding:6px 11px;border-radius:8px;border:1px solid rgba(167,139,250,0.60);background:rgba(109,40,217,0.32);white-space:nowrap;">▤ ${t("Classroom Slides", "வகுப்புப் படக்காட்சி")}</button>` : ""}
              ${vidDriveUrl ? `<a href="${vidDriveUrl}" target="_blank" rel="noopener" style="font-size:0.73rem;font-weight:700;color:#fde68a;text-decoration:none;padding:6px 9px;border-radius:8px;border:1px solid rgba(251,191,36,0.45);background:rgba(255,255,255,0.08);white-space:nowrap;">⬇ 1080p MP4</a>` : ""}
              ${audDrive ? `<a href="${audDrive}" target="_blank" rel="noopener" style="font-size:0.73rem;font-weight:700;color:#fef3c7;text-decoration:none;padding:6px 9px;border-radius:8px;border:1px solid rgba(251,191,36,0.35);background:rgba(255,255,255,0.06);white-space:nowrap;">⬇ ${t("Studio MP3", "ஸ்டுடியோ ஒலி")}</a>` : ""}
            </div>
          </div>
          ${vidEmbedUrl ? `<div id="${vidStageId}" style="display:none;width:100%;aspect-ratio:16/9;border-radius:10px;overflow:hidden;border:1.5px solid rgba(251,191,36,0.48);background:#090514;"></div>` : ""}
          ${audSrc ? `<div id="${slideStageId}" style="display:none;width:100%;border-radius:10px;overflow:hidden;border:1.5px solid rgba(167,139,250,0.52);background:linear-gradient(145deg,#130924 0%,#280b22 100%);"></div>` : ""}
        </div>` : "";

    return `
      <article class="gkd-wb-lesson-article ${isDone ? "is-done" : ""}" id="wbLessonCard-${lesIdx}">
        <div class="gkd-wb-article-head">
          <div>
            <div style="font-size:0.75rem;color:#0F766E;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;">${t(`Lesson ${les.code}`, `பாடம் ${les.code}`)} (${lesIdx + 1})</div>
            <h3>${esc(leadTitle)}</h3>
            ${subTitle ? `<div style="font-size:0.84rem;color:#64748B;">${esc(subTitle)}</div>` : ""}
          </div>
          <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
            <button type="button" class="vwa-slim-btn" data-ai-lesson-ask="Explain lesson ${esc(les.code)} (${esc(les.title_en || les.title_ta)}) simply in ${en ? "English" : "Tamil"}" data-ai-lesson-mode="text">${t("Ask Acharya", "குரு விளக்கம்")}</button>
            <button type="button" class="vwa-slim-btn" data-ai-lesson-ask="Explain lesson ${esc(les.code)} (${esc(les.title_en || les.title_ta)}) aloud in ${en ? "English" : "Tamil"}" data-ai-lesson-mode="voice">${t("Listen", "கேள்")}</button>
            <button type="button" class="vwa-slim-btn" data-ai-lesson-ask="Show visual diagram for ${esc(les.title_en || les.title_ta)}" data-ai-lesson-mode="visual">${t("Visual Map", "வரைபடம்")}</button>
            <button class="gkd-btn gkd-btn-sm gkd-star-claim-btn ${isDone ? "is-earned" : ""}" data-toggle-done="${esc(lesId)}">
              ${isDone ? t("★★★ Completed (+3 ★)", "★★★ நிறைவு (+3 ★)") : t("★ Complete (+3 ★)", "★ நிறைவு (+3 ★)")}
            </button>
          </div>
        </div>
        ${studioAudioBarHtml}
        ${visualStripHtml}

        ${verseTa ? `
          <div class="gkd-verse-box">
            ${verseTrad ? `<div style="font-size:0.76rem;color:#92400E;font-weight:700;margin-bottom:5px;">✦ ${esc(trProse(verseTrad))}</div>` : ""}
            ${en && verseEn ? `<div class="gkd-verse-ta" style="font-weight:700;margin-bottom:6px;">${esc(verseEn)}</div><div class="gkd-verse-en">${esc(verseTa)}</div>` : `<div class="gkd-verse-ta">${esc(verseTa)}</div>${verseEn ? `<div class="gkd-verse-en">${esc(verseEn)}</div>` : ""}`}
          </div>` : ""}

        ${les.meaning ? `
          <div class="gkd-card-block" style="background:#F8FAFC !important;">
            <h4>${t("Sacred Meaning", "திருவாக்கின் பொருள்", "पवित्र अर्थ", "పవిత్ర అర్థం")}</h4>
            <div>${esc(trProse(les.meaning))}</div>
            ${en ? `<div style="margin-top:8px;"><button type="button" class="vwa-slim-btn" data-ai-lesson-ask="Explain the exact meaning of lesson ${esc(les.code)}: ${esc(les.title_en || les.title_ta)}" data-ai-lesson-mode="text">${t("Explain Meaning with Acharya →", "குருவுடன் பொருள் அறிக →")}</button></div>` : ""}
          </div>` : ""}

        ${(les.padavurai || wordList.length) ? `
          <div class="gkd-card-block">
            <h4>${t("Key Terms & Word Glossary", "சொல் வளம் & பதவுரை")}</h4>
            ${les.padavurai ? `<div style="margin-bottom:${wordList.length ? "8px" : "0"};">${esc(trProse(les.padavurai))}</div>` : ""}
            ${wordList.length ? `<ul style="margin:0;padding-left:18px;color:#475569;font-size:0.88rem;">${wordList.map((w) => `<li style="margin-bottom:3px;">${esc(trProse(w))}</li>`).join("")}</ul>` : ""}
          </div>` : ""}

        ${expoParas.length ? `
          <div class="gkd-card-block">
            <h4>${t("Philosophical Exposition & Context", "விரிவுரை & தத்துவ விளக்கம்")}</h4>
            ${expoParas.map((p) => `<p style="margin:0 0 10px;">${esc(trProse(p))}</p>`).join("")}
            ${sts.deep_commentary ? `<div style="margin-top:8px;padding:10px 12px;border-left:3px solid #4338CA;background:#EEF2FF;border-radius:8px;font-size:0.88rem;">${esc(trProse(sts.deep_commentary))}</div>` : ""}
          </div>` : ""}

        ${schSections.length ? `
          <div class="gkd-card-block">
            <h4>${t(`Deep Reading & Commentary (${schSections.length} Sections)`, `ஆழமான ஆய்வுக் கட்டுரைகள் (${schSections.length} பகுதிகள்)`)}</h4>
            ${schSections.map((sec, si) => `
              <details class="gkd-wb-scholar-details" ${si === 0 ? "open" : ""}>
                <summary>${String(si + 1).padStart(2, "0")}. ${esc(trProse(sec.heading_ta) || t("Deep Reading", "ஆழமான வாசிப்பு"))}</summary>
                <div class="gkd-qa-answer">
                  ${(sec.paragraphs || []).map((p) => `<p style="margin:0 0 9px;">${esc(trProse(p))}</p>`).join("")}
                  ${sec.callout_ta ? `<div style="border-left:3px solid #D97706;padding:7px 11px;background:#FFFBEB;border-radius:8px;font-weight:700;color:#92400E;">✦ ${esc(trProse(sec.callout_ta))}</div>` : ""}
                </div>
              </details>`).join("")}
          </div>` : ""}

        ${storyParas.length ? `
          <div class="gkd-wb-story-box">
            <div class="gkd-wb-section-lbl">${esc(trProse(les.story_title) || t("Story & Living Heritage", "கதை நேரம் & மரபு வரலாறு"))}</div>
            ${les.story_source ? `<div style="font-size:0.78rem;color:#64748B;margin-bottom:8px;">${t("Source:", "மூலம்:")} ${esc(trProse(les.story_source))}</div>` : ""}
            ${storyParas.map((p) => `<p style="margin:0 0 9px;font-size:0.94rem;">${esc(trProse(p))}</p>`).join("")}
            ${les.story_moral ? `<div style="margin-top:8px;color:#0F766E;font-weight:700;font-size:0.92rem;">★ ${t("Moral:", "நீதி:")} ${esc(trProse(les.story_moral))}</div>` : ""}
          </div>` : ""}

        ${hasAnyQa ? `
          <div class="gkd-card-block" data-qa-group="${lesIdx}">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px;">
              <h4 style="margin:0;">${t("Self-Inquiry — 7 Questions (Suya Visaranai)", "சுய விசாரணை — 7 அறிவு வினாக்கள்")}</h4>
              <button class="gkd-btn gkd-btn-sm" data-toggle-all-qa="${lesIdx}">${t("Show All Answers", "அனைத்து விடைகளையும் காட்டு")}</button>
            </div>
            ${qOrder.map(([k, lbl]) => {
              if (!qs[k] && !ans[k]) return "";
              return `
                <details class="gkd-qa-accordion">
                  <summary><span><span style="color:#0F766E;font-weight:700;margin-right:6px;">${lbl}:</span>${esc(trProse(qs[k]) || t("Reflection question", "சிந்தனை வினா"))}</span></summary>
                  <div class="gkd-qa-answer">${esc(trProse(ans[k] || les.meaning || ""))}</div>
                </details>`;
            }).join("")}
          </div>` : ""}

        ${has3d ? `
          <div class="gkd-card-block" style="padding:14px 16px;">
            <h4 style="margin-bottom:10px;">${t("3D Living Dharma Charter (Duty · Discipline · Dignity)", "3D அறவாழ்வுப் பட்டயம் (கடமை • கட்டுப்பாடு • கண்ணியம்)")}</h4>
            <div class="gkd-3d-grid">
              <div class="gkd-card-block" style="margin:0;border-top:3px solid #0F766E !important;background:#F0FDFA !important;"><h4>${t("01 · Duty", "01 • கடமை")}</h4><div style="font-size:0.86rem;">${esc(trProse(d3.kadamai || ""))}</div></div>
              <div class="gkd-card-block" style="margin:0;border-top:3px solid #4338CA !important;background:#EEF2FF !important;"><h4>${t("02 · Discipline", "02 • கட்டுப்பாடு")}</h4><div style="font-size:0.86rem;">${esc(trProse(d3.kattuppadu || ""))}</div></div>
              <div class="gkd-card-block" style="margin:0;border-top:3px solid #D97706 !important;background:#FFFBEB !important;"><h4>${t("03 · Dignity", "03 • கண்ணியம்")}</h4><div style="font-size:0.86rem;">${esc(trProse(d3.kanniyam || ""))}</div></div>
            </div>
          </div>` : ""}

        ${(les.activity || les.key_takeaway || les.parent_note) ? `
          <div class="gkd-card-block" style="margin-bottom:0;">
            ${les.activity ? `<div style="margin-bottom:6px;"><b style="color:#0F766E;">${t("Hands-On Practice:", "செயல்வடிவப் பயிற்சி:")}</b> ${esc(trProse(les.activity))}</div>` : ""}
            ${les.key_takeaway ? `<div style="margin-bottom:6px;color:#92400E;font-weight:700;">★ ${t("Key Takeaway:", "மையக் கருத்து:")} ${esc(trProse(les.key_takeaway))}</div>` : ""}
            ${les.parent_note ? `<div class="gkd-parent-dialogue"><strong>${t("Guru & Parent Reflection:", "ஆசிரியர் / பெற்றோர் உரையாடல்:")}</strong> ${esc(trProse(les.parent_note))}</div>` : ""}
          </div>` : ""}

        <div class="gkd-lesson-reward-foot ${isDone ? "is-earned" : ""}">
          <div class="gkd-lrf-copy">
            <span class="gkd-lrf-stars">${isDone ? "★★★" : "☆☆☆"}</span>
            <div>
              <div class="gkd-lrf-title">${isDone ? t(`Lesson ${les.code} Mastered · +3 Vidya Stars Earned!`, `பாடம் ${les.code} நிறைவு · +3 வித்யா நட்சத்திரங்கள்!`) : t(`Finished studying Lesson ${les.code}?`, `பாடம் ${les.code} படித்து முடித்தீர்களா?`)}</div>
              <div class="gkd-lrf-sub">${isDone ? t("Shabash! Keep going to unlock the +10 ★ Chapter Crown.", "சபாஷ்! இயல் முழுதும் முடித்து +10 ★ மகுடம் வெல்லுங்கள்.") : t("Claim +3 Vidya Stars & a celebratory temple-bell chime for your progress!", "உங்கள் முன்னேற்றத்திற்கு +3 வித்யா நட்சத்திரங்களைப் பெறுங்கள்!")}</div>
            </div>
          </div>
          <button type="button" class="gkd-star-claim-btn gkd-star-claim-lg ${isDone ? "is-earned" : ""}" data-toggle-done="${esc(lesId)}">
            ${isDone ? t("★★★ Earned (+3 ★)", "★★★ பெற்றீர்கள் (+3 ★)") : t("★ Complete Lesson (+3 ★)", "★ நிறைவு & +3 ★ பெறுக")}
          </button>
        </div>
      </article>`;
  }

  function renderLesson() {
    const box = document.getElementById("readerContent");
    if (!box || !curBookData || !CATALOG) return;
    const chapters = curBookData.chapters || [];
    const ch = chapters[curChIdx];
    if (!ch) return;
    const lessons = ch.lessons || [];
    if (curLesIdx >= lessons.length) curLesIdx = 0;
    const activeLes = lessons[curLesIdx];

    const stu = getActiveStudent();
    const catMeta = CATALOG.books.find((b) => String(b.key) === curBookKey) || {};
    const bestAssess = getBookBestAssessments(stu, curBookKey);
    const hasPdf = Boolean(catMeta.pdf_color || catMeta.pdf_bw);
    const totalChapters = chapters.length;

    const chDoneCount = lessons.filter((l) => stu.completed && stu.completed[`b${curBookKey}:${l.code}`]).length;
    const chPct = lessons.length > 0 ? Math.round((chDoneCount / lessons.length) * 100) : 0;
    const isChCrown = lessons.length > 0 && chDoneCount === lessons.length;
    const chStarsEarned = chDoneCount * 3 + (isChCrown ? 10 : 0);
    const chStarsMax = lessons.length * 3 + 10;
    const cel = window.GKD_CELEBRATE;
    const totalStars = cel ? cel.computeTotalStars(stu) : Object.keys(stu.completed || {}).length * 3;
    const rankInfo = cel ? cel.getRank(totalStars) : { cur: { icon: "🌱", en: "Arumbu Seeker", ta: "அரும்பு ஆர்வலர்" }, next: null, toNext: 0 };
    const isMuted = cel ? cel.isMuted() : false;

    // Sync live star counter into top warm-red slim bar if present
    const slimStarEl = document.getElementById("vwaSlimStarPill");
    if (slimStarEl) {
      slimStarEl.textContent = `${rankInfo.cur.icon} ★ ${totalStars} · ${t(`Ch ${curChIdx + 1}: ${chDoneCount}/${lessons.length}`, `இயல் ${curChIdx + 1}: ${chDoneCount}/${lessons.length}`)}`;
    }

    const isPrevCh = curChIdx > 0;
    const isNextCh = curChIdx < totalChapters - 1;
    const isPrevLes = curLesIdx > 0 || curChIdx > 0;
    const isNextLes = curLesIdx < lessons.length - 1 || curChIdx < totalChapters - 1;

    // Collapsible Left Chapter TOC HTML (Prominent Golden Stars & Mini Progress Bar!)
    const en = isEnMode();
    const bookShortEn = (catMeta.title_en || curBookData.title_en || "").split("—")[0].trim() || curBookData.title_ta;
    const tocItemsHtml = chapters.map((c, ci) => {
      const cLes = c.lessons || [];
      const doneN = cLes.filter((l) => stu.completed && stu.completed[`b${curBookKey}:${l.code}`]).length;
      const isAllDone = cLes.length > 0 && doneN === cLes.length;
      const cPct = cLes.length > 0 ? Math.round((doneN / cLes.length) * 100) : 0;
      const bestQ = bestAssess[String(ci)];
      const isActiveCh = ci === curChIdx;
      const chHeading = t(c.title_en || c.title_ta, c.title_ta);
      return `
        <div>
          <button class="gkd-wb-toc-item ${isActiveCh ? "active" : ""} ${isAllDone ? "is-crowned" : ""}" data-toc-ch="${ci}">
            <div class="gkd-wb-toc-ch-num">
              <span>${t("Chapter", "இயல்", "अध्याय", "అధ్యాయం")} ${ci + 1}</span>
              <span class="gkd-toc-star-badge ${isAllDone ? "crown" : (doneN > 0 ? "active" : "")}">${isAllDone ? `👑 ${doneN}/${cLes.length}` : `★ ${doneN}/${cLes.length}`}</span>
            </div>
            <div class="gkd-wb-toc-ch-title">${esc(chHeading)}</div>
            <div class="gkd-toc-mini-bar"><span style="width:${cPct}%;"></span></div>
            <div class="gkd-wb-toc-ch-meta">
              <span>${cLes.length} ${t("Lessons", "பாடங்கள்")} · ★ ${doneN * 3 + (isAllDone ? 10 : 0)}</span>
              ${bestQ ? `<span style="color:#4338CA;">${bestQ.percentage}% (${esc(bestQ.grade)})</span>` : ""}
            </div>
          </button>
          ${isActiveCh ? `
            <div class="gkd-wb-toc-sublist">
              ${cLes.map((l, li) => {
                const lDone = Boolean(stu.completed && stu.completed[`b${curBookKey}:${l.code}`]);
                const subT = t(l.title_en || l.title_ta, l.title_ta);
                return `
                  <button class="gkd-wb-toc-subbtn ${curReaderMode === "lesson" && li === curLesIdx ? "active" : ""} ${lDone ? "is-done" : ""}" data-toc-les="${li}">
                    <span>${esc(l.code)} ${esc(truncate(subT, 26))}</span>
                    <span class="gkd-toc-sub-star">${lDone ? "★" : "☆"}</span>
                  </button>`;
              }).join("")}
            </div>` : ""}
        </div>`;
    }).join("");

    // Chapter Overview & Optional Pedagogy Blocks
    const outcomesHtml = (ch.learning_outcomes && ch.learning_outcomes.length)
      ? `<details class="gkd-wb-scholar-details" style="margin-top:10px;">
           <summary>${t(`Learning Outcomes (${ch.learning_outcomes.length})`, `🎯 இவ்வியலின் கற்றல் விளைவுகள் (${ch.learning_outcomes.length})`)}</summary>
           <ul style="margin:8px 0 0;padding-left:18px;font-size:0.86rem;color:#334155;">
             ${ch.learning_outcomes.map((o) => `<li style="margin-bottom:4px;">${esc(trProse(o))}</li>`).join("")}
           </ul>
         </details>`
      : "";

    const compTableHtml = (ch.comparison_table && ch.comparison_table.length)
      ? `<details class="gkd-wb-scholar-details" style="margin-top:8px;">
           <summary>${t("Comparison Guide", "⚖ ஒப்பீட்டு அட்டவணை (Comparison Guide)")}</summary>
           <div style="overflow-x:auto;margin-top:8px;">
             <table class="gkd-cert-table">
               ${ch.table_headers ? `<thead><tr>${ch.table_headers.map((h) => `<th>${esc(trProse(h))}</th>`).join("")}</tr></thead>` : ""}
               <tbody>${ch.comparison_table.map((row) => `<tr>${row.map((cell) => `<td>${esc(trProse(cell))}</td>`).join("")}</tr>`).join("")}</tbody>
             </table>
           </div>
         </details>`
      : "";

    // Top Navigation Bar (mode-aware)
    const topNavHtml = curReaderMode === "chapter"
      ? `
        <div class="gkd-wb-nav-strip">
          <button class="gkd-btn" id="btnTopPrevCh" ${isPrevCh ? "" : "disabled"}>← ${t("Previous Chapter", "முந்தைய இயல்")}</button>
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
            <span class="gkd-wb-progress-pill">${t(`Chapter ${curChIdx + 1} / ${totalChapters} · ${chDoneCount}/${lessons.length} done`, `📖 இயல் ${curChIdx + 1} / ${totalChapters} • ${chDoneCount}/${lessons.length} நிறைவு`)}</span>
            ${hasPdf ? `<button class="gkd-btn gkd-btn-sm gkd-btn-gold" data-wb-open-pdf="color">${t("Chapter PDF", "முழு நூல் PDF")}</button>` : ""}
          </div>
          <button class="gkd-btn gkd-btn-primary" id="btnTopNextCh" ${isNextCh ? "" : "disabled"}>${t("Next Chapter", "அடுத்த இயல்")} →</button>
        </div>`
      : `
        <div class="gkd-wb-nav-strip">
          <button class="gkd-btn" id="btnTopPrevLes" ${isPrevLes ? "" : "disabled"}>← ${t("Previous Lesson", "முந்தைய பாடம்")}</button>
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
            <span class="gkd-wb-progress-pill">${t(`Lesson ${curLesIdx + 1} / ${lessons.length} (Ch ${curChIdx + 1})`, `📄 பாடம் ${curLesIdx + 1} / ${lessons.length} (இயல் ${curChIdx + 1})`)}</span>
          </div>
          <button class="gkd-btn gkd-btn-primary" id="btnTopNextLes" ${isNextLes ? "" : "disabled"}>${t("Next Lesson", "அடுத்த பாடம்")} →</button>
        </div>`;

    // Main Reading Body
    const mainArticlesHtml = curReaderMode === "chapter"
      ? lessons.map((les, li) => renderLessonArticleHtml(les, li, stu)).join("")
      : (activeLes ? renderLessonArticleHtml(activeLes, curLesIdx, stu) : "");

    // Bottom Navigation & End-of-Chapter Quiz CTA
    const endChTitle = t(ch.title_en || ch.title_ta, ch.title_ta);
    const bottomNavHtml = `
      <div class="gkd-wb-endcap">
        <div class="gkd-wb-endcap-row">
          <div>
            <div style="font-size:0.78rem;color:#4338CA;font-weight:700;">${t(`Chapter ${curChIdx + 1} Mastery & Quiz`, `இயல் ${curChIdx + 1} நிறைவு & மதிப்பீடு`)}</div>
            <div style="font-size:0.96rem;font-weight:800;color:#0F172A;">${esc(endChTitle)} — ${t("Complete the chapter quiz to earn XP!", "தேர்வு எழுதி மதிப்பெண் பெறுங்கள்!")}</div>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button class="gkd-btn gkd-btn-indigo" id="btnEndChapterQuiz">${t("Take Chapter Quiz →", "📝 இந்த இயலின் தேர்வு எழுதுக")}</button>
            ${hasPdf ? `<button class="gkd-btn gkd-btn-gold" data-wb-open-pdf="color">${t("Open Chapter PDF", "📄 முழு நூல் PDF")}</button>` : ""}
          </div>
        </div>
        <div class="gkd-wb-endcap-row" style="border-top:1px solid #E5E7EB;padding-top:12px;">
          ${curReaderMode === "chapter"
            ? `<button class="gkd-btn" id="btnBotPrevCh" ${isPrevCh ? "" : "disabled"}>← ${t("Previous Chapter", "முந்தைய இயல்")}</button>
               <span style="font-size:0.8rem;color:#64748B;">${t(`Chapter ${curChIdx + 1} of ${totalChapters}`, `இயல் ${curChIdx + 1} / ${totalChapters}`)}</span>
               <button class="gkd-btn gkd-btn-primary" id="btnBotNextCh" ${isNextCh ? "" : "disabled"}>${t("Next Chapter", "அடுத்த இயல்")} →</button>`
            : `<button class="gkd-btn" id="btnBotPrevLes" ${isPrevLes ? "" : "disabled"}>← ${t("Previous Lesson", "முந்தைய பாடம்")}</button>
               <span style="font-size:0.8rem;color:#64748B;">${t(`Lesson ${curLesIdx + 1} of ${lessons.length}`, `பாடம் ${curLesIdx + 1} / ${lessons.length}`)}</span>
               <button class="gkd-btn gkd-btn-primary" id="btnBotNextLes" ${isNextLes ? "" : "disabled"}>${t("Next Lesson", "அடுத்த பாடம்")} →</button>`}
        </div>
      </div>`;

    box.innerHTML = `
      <div class="gkd-wb-topbar">
        <div class="gkd-wb-topbar-group">
          <button class="gkd-btn gkd-btn-sm ${readerTocOpen ? "gkd-btn-gold" : ""}" id="btnToggleToc">
            ${readerTocOpen ? t("☰ Hide Chapters", "☰ இயல் பட்டியல் மறை") : t("☰ Show Chapters", "☰ இயல் பட்டியல் காட்டு")}
          </button>
          <div class="gkd-seg-group" role="group" aria-label="Reading mode">
            <button class="gkd-seg-btn ${curReaderMode === "chapter" ? "active" : ""}" id="btnModeChapter">${t("Chapter View", "📖 இயல் வாரியாக")}</button>
            <button class="gkd-seg-btn ${curReaderMode === "lesson" ? "active" : ""}" id="btnModeLesson">${t("Lesson View", "📄 பாடம் வாரியாக")}</button>
          </div>
        </div>
        <div class="gkd-wb-topbar-group">
          ${catMeta.slug ? `<a class="gkd-btn gkd-btn-sm" href="${BASE}/books/${esc(catMeta.slug)}/">${t("Syllabus", "📑 பாடத்திட்டம்")}</a>` : ""}
          ${(SCROLL_ATLASES[curBookKey] && SCROLL_ATLASES[curBookKey].pdf) ? `<a class="gkd-btn gkd-btn-sm" href="${BASE}/${esc(SCROLL_ATLASES[curBookKey].pdf)}" target="_blank" rel="noopener">${t("Scroll Atlas PDF", "🗺️ வரைபட PDF")}</a>` : ""}
          ${hasPdf ? `<button class="gkd-btn gkd-btn-sm gkd-btn-gold" data-wb-open-pdf="color">${t("PDF View", "📄 முழு நூல் PDF")}</button>` : ""}
          <button class="gkd-btn gkd-btn-sm" onclick="window.print()">${t("Print / Save PDF", "🖨️ அச்சிடு")}</button>
          <button class="gkd-btn gkd-btn-sm gkd-btn-indigo" id="btnTopbarQuiz">${t("Quiz", "📝 இயல் தேர்வு")}</button>
        </div>
      </div>

      <nav class="gkd-wb-breadcrumb" aria-label="Breadcrumb">
        <div class="gkd-wb-crumb-trail">
          <button class="gkd-wb-crumb-link" id="btnCrumbShelf">${t("Library", "நூலகம்")}</button>
          <span>›</span>
          <strong>${esc(t(bookShortEn, curBookData.title_ta))}</strong>
          <span>›</span>
          <span>${t("Chapter", "இயல்", "अध्याय", "అధ్యాయం")} ${curChIdx + 1}: ${esc(t(ch.title_en || ch.title_ta, ch.title_ta))}</span>
        </div>
      </nav>

      <div class="gkd-wb-layout ${readerTocOpen ? "" : "toc-collapsed"}" id="wbLayout">
        <aside class="gkd-wb-toc" aria-label="${t("Table of Chapters", "இயல்கள் அட்டவணை")}">
          <div class="gkd-wb-toc-head">
            <h3>${t("Chapters", "இயல்கள்", "अध्याय", "అధ్యాయాలు")} (${totalChapters})</h3>
            <span style="font-size:0.74rem;color:#64748B;">${esc(t(bookShortEn, curBookData.title_ta))}</span>
          </div>
          <div class="gkd-wb-toc-list">${tocItemsHtml}</div>
        </aside>

        <div class="gkd-wb-main">
          ${topNavHtml}

          <!-- PROMINENT CHAPTER STUDENT PROGRESS, VIDYA STARS & AWARD BANNER -->
          <section class="gkd-ch-tracker-banner ${isChCrown ? "is-crowned" : ""}" aria-label="${t("Chapter Progress & Vidya Stars", "இயல் முன்னேற்றம் & வித்யா நட்சத்திரங்கள்")}">
            <div class="gkd-ch-tr-top">
              <div class="gkd-ch-tr-id">
                <span class="gkd-ch-tr-rank">${rankInfo.cur.icon} ${esc(rankInfo.cur[getCurLang()] || rankInfo.cur.en)}</span>
                <span class="gkd-ch-tr-stars">★ ${totalStars} ${t("Vidya Stars", "வித்யா நட்சத்திரங்கள்")}</span>
                ${rankInfo.next ? `<span class="gkd-ch-tr-next">${t(`${rankInfo.toNext} ★ → ${rankInfo.next.icon} ${rankInfo.next[getCurLang()] || rankInfo.next.en}`, `அடுத்த நிலை (${rankInfo.next.icon} ${rankInfo.next.ta}): ${rankInfo.toNext} ★`)}</span>` : `<span class="gkd-ch-tr-next">👑 ${t("Highest Gurukulam Honor!", "உயர்ந்த குருகுலப் பட்டம்!")}</span>`}
              </div>
              <div class="gkd-ch-tr-actions">
                <span class="gkd-ch-tr-pct">${isChCrown ? "👑 " : ""}${t(`Ch ${curChIdx + 1}: ${chDoneCount}/${lessons.length} Lessons`, `இயல் ${curChIdx + 1}: ${chDoneCount}/${lessons.length} பாடங்கள்`)} (${chPct}%) · ★ ${chStarsEarned}/${chStarsMax}</span>
                <button type="button" id="btnChSoundToggle" class="gkd-ch-sound-btn" title="${t("Toggle Dignified Celebration Chimes", "கொண்டாட்ட மணி ஒலி")}">${isMuted ? "🔇" : "🔊"} ${isMuted ? t("Muted", "ஒலி இல்லை") : t("Chime On", "ஒலி உண்டு")}</button>
              </div>
            </div>
            <div class="gkd-ch-tr-bar-wrap" role="progressbar" aria-valuenow="${chPct}" aria-valuemin="0" aria-valuemax="100">
              <div class="gkd-ch-tr-bar-fill" style="width:${Math.max(4, chPct)}%;"></div>
            </div>
            <div class="gkd-ch-tr-constellation">
              ${lessons.map((l, li) => {
                const lDone = Boolean(stu.completed && stu.completed[`b${curBookKey}:${l.code}`]);
                const pillTitle = isEnMode() ? (l.title_en || l.title_ta) : l.title_ta;
                return `<button type="button" class="gkd-star-node ${lDone ? "earned" : ""}" data-jump-les="${li}" title="${esc(l.code)} · ${esc(pillTitle)}">
                  <span class="gkd-star-glyph">${lDone ? "★" : "☆"}</span>
                  <span class="gkd-star-lbl">${esc(l.code)}</span>
                </button>`;
              }).join("")}
              <div class="gkd-star-crown-goal ${isChCrown ? "earned" : ""}" title="${t("Complete all lessons in this chapter to earn +10 ★ Crown Bonus", "இவ்வியலின் அனைத்துப் பாடங்களையும் முடித்து +10 ★ மகுடம் பெறுக")}">
                <span>${isChCrown ? "👑" : "🏆"}</span>
                <span>${isChCrown ? t("Crown +10 ★", "மகுடம் +10 ★") : t("Goal +10 ★", "இலக்கு +10 ★")}</span>
              </div>
            </div>
          </section>

          ${curChIdx === 0 ? `
          <section class="gkd-wb-frontpage" aria-label="${t("Book Front Page", "நூல் முகப்புப் பக்கம்")}">
            <div class="gkd-wb-fp-cover gkd-cover-dual">
              <img class="t-en" src="${BASE}/assets/covers/en/book_${esc(curBookKey)}_en.jpg?v=12.0" alt="${esc(curBookData.title_en || curBookData.title_ta)}" loading="eager">
              <img class="t-ta" src="${BASE}/assets/covers/ta/book_${esc(curBookKey)}_ta.jpg?v=12.0" alt="${esc(curBookData.title_ta || curBookData.title_en)}" loading="eager">
              <img class="t-hi" src="${BASE}/assets/covers/hi/book_${esc(curBookKey)}_hi.jpg?v=12.0" alt="${esc(curBookData.title_en || curBookData.title_ta)}" loading="eager">
              <img class="t-te" src="${BASE}/assets/covers/te/book_${esc(curBookKey)}_te.jpg?v=12.0" alt="${esc(curBookData.title_en || curBookData.title_ta)}" loading="eager">
            </div>
            <div class="gkd-wb-fp-meta">
              <div class="gkd-wb-fp-kicker">
                <span class="gkd-book-badge">${esc(trProse(catMeta.tier_ta || curBookData.tier_ta) || t(`Book ${curBookKey}`, `நூல் ${curBookKey}`))}</span>
                <span class="gkd-wb-fp-inst">${t("Guru Kula Desam · Duty. Dignity. Discipline.", "குரு குல தேசம் · கடமை. கண்ணியம். கட்டுப்பாடு.")}</span>
              </div>
              <h1 class="gkd-wb-fp-title">${esc(t(bookShortEn, curBookData.title_ta))}</h1>
              <div class="gkd-wb-fp-subtitle">${esc(getCurLang() === "ta" ? (curBookData.stage_ta || "") : (getCurLang() === "en" ? ((catMeta.title_en || "").includes("—") ? (catMeta.title_en || "").split("—").slice(1).join("—").trim() : "") : trProse(curBookData.stage_ta || "")))}</div>
              ${curBookData.sources_line ? `<div class="gkd-wb-fp-sources"><strong>${t("Classical Primary Sources:", "மூல ஆதார நூல்கள்:")}</strong> ${esc(trProse(curBookData.sources_line))}</div>` : ""}
              <div class="gkd-wb-fp-stats">
                <span>${totalChapters} ${t("Chapters", "இயல்கள்")}</span>
                <span>${catMeta.lessons || (totalChapters * 7)} ${t("Lessons", "பாடங்கள்")}</span>
                <span>${t("Sacred Open Library Edition", "குரு குல திறந்த நூலகப் பதிப்பு")}</span>
              </div>
            </div>
          </section>` : ""}

          ${(curChIdx === 0 && SCROLL_ATLASES[curBookKey]) ? (() => {
            const at = SCROLL_ATLASES[curBookKey];
            const items = [Object.assign({ spec_id: `book_${curBookKey}` }, at), ...(at.bonus || []).map((b) => Object.assign({ spec_id: b.id && b.id.includes("satya_yuga") ? "satya_yuga" : b.id }, b))];
            return items.map((item) => `
          <section class="gkd-wb-scroll-atlas" style="margin:18px 0 22px;padding:16px 18px;border-radius:14px;background:#ffffff;border:1px solid #cbd5e1;box-shadow:0 4px 18px rgba(15,23,42,0.06);break-inside:avoid;">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px;">
              <div>
                <div style="font-size:0.72rem;font-weight:700;letter-spacing:0.08em;text-transform:uppercase;color:#1e40af;">${t("Illuminated Scroll Atlas · Visual Hierarchy", "காட்சி ஓலைச்சுவடி வரைபடம்")}</div>
                <div style="font-size:0.98rem;font-weight:800;color:#0f172a;">${esc(en ? (item.title_en || item.title_ta) : (item.title_ta || item.title_en))}</div>
              </div>
              <div style="display:flex;gap:8px;flex-wrap:wrap;">
                <button type="button" class="gkd-btn gkd-btn-sm" data-open-atlas-modal="${esc(item.spec_id)}">${t("Zoom & Explore (70%)", "பெரிதாக்கிப் பார் (70%)")}</button>
                <a class="gkd-btn gkd-btn-sm gkd-btn-gold" href="${BASE}/${esc(item.pdf)}" target="_blank" rel="noopener">${t("Atlas PDF", "PDF")}</a>
                ${item.drawio ? `<a class="gkd-btn gkd-btn-sm" href="${BASE}/${esc(item.drawio)}" download>.drawio</a>` : ""}
              </div>
            </div>
            <div class="gkd-scroll-atlas-mount" data-atlas-spec="${esc(item.spec_id)}">
              <img src="${BASE}/${esc(item.jpg)}?v=2026.1" alt="${esc(item.title_en || "")}" loading="lazy" style="width:100%;height:auto;display:block;">
            </div>
          </section>`).join("");
          })() : ""}

          <section class="gkd-wb-chapter-hero">
            ${ch.hero_image ? `<div class="vwa-chapter-art-banner"><img src="${BASE}/assets/chapters/${esc(ch.hero_image.replace(/\.[^.]+$/, ".jpg"))}" alt="${esc(ch.title_en || ch.title_ta)}" loading="lazy" onerror="this.parentElement.style.display='none'"></div>` : ""}
            <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;">
              <span class="gkd-book-badge">${esc(trProse(ch.neri_badge) || t(`Chapter ${curChIdx + 1}`, `இயல் ${curChIdx + 1}`))}</span>
              <span style="font-size:0.78rem;color:#64748B;">${lessons.length} ${t("lessons", "பாடங்கள்")} · ${chDoneCount} ${t("done", "நிறைவு")}</span>
            </div>
            <h2>${t("Chapter", "இயல்", "अध्याय", "అధ్యాయం")} ${curChIdx + 1}: ${esc(t(ch.title_en || ch.title_ta, ch.title_ta))}</h2>
            ${isEnMode() && ch.title_en ? `<div style="font-size:0.88rem;color:#64748B;margin-bottom:8px;">${esc(ch.title_ta)}</div>` : (ch.title_en ? `<div style="font-size:0.86rem;color:#64748B;margin-bottom:8px;">${esc(ch.title_en)}</div>` : "")}
            ${ch.intro ? `<p style="margin:8px 0 0;font-size:0.94rem;color:#3F4450;">${esc(trProse(ch.intro))}</p>` : ""}
            ${outcomesHtml}
            ${compTableHtml}
            <div class="gkd-wb-lesson-pills">
              ${lessons.map((l, li) => {
                const lDone = Boolean(stu.completed && stu.completed[`b${curBookKey}:${l.code}`]);
                const isAct = curReaderMode === "lesson" && li === curLesIdx;
                const pillTitle = t(l.title_en || l.title_ta, l.title_ta);
                return `<button class="gkd-wb-lesson-pill ${isAct ? "active" : ""} ${lDone ? "done" : ""}" data-jump-les="${li}">${lDone ? "✓ " : ""}${esc(l.code)} · ${esc(truncate(pillTitle, 26))}</button>`;
              }).join("")}
            </div>
          </section>

          <div class="gkd-ch-infographic-mount" data-book-key="${esc(curBookKey)}" data-ch-index="${curChIdx}" data-mode="reader"></div>

          ${mainArticlesHtml}

          ${bottomNavHtml}
        </div>
      </div>`;

    // Bind Web Book Reader controls
    const bToc = document.getElementById("btnToggleToc");
    if (bToc) {
      bToc.onclick = () => {
        readerTocOpen = !readerTocOpen;
        const lay = document.getElementById("wbLayout");
        if (lay) lay.classList.toggle("toc-collapsed", !readerTocOpen);
        bToc.textContent = readerTocOpen ? "☰ இயல் பட்டியல் மறை" : "☰ இயல் பட்டியல் காட்டு";
        bToc.classList.toggle("gkd-btn-gold", readerTocOpen);
      };
    }

    const bModeCh = document.getElementById("btnModeChapter");
    if (bModeCh) {
      bModeCh.onclick = () => {
        if (curReaderMode === "chapter") return;
        curReaderMode = "chapter";
        renderLesson();
        syncReaderUrl();
      };
    }
    const bModeLes = document.getElementById("btnModeLesson");
    if (bModeLes) {
      bModeLes.onclick = () => {
        if (curReaderMode === "lesson") return;
        curReaderMode = "lesson";
        renderLesson();
        syncReaderUrl();
      };
    }

    const bCrumb = document.getElementById("btnCrumbShelf");
    if (bCrumb) {
      bCrumb.onclick = () => {
        const shelfEl = document.getElementById("paneShelf");
        if (!shelfEl || window.getComputedStyle(shelfEl).display === "none") {
          window.location.href = `${BASE}/books/`;
        } else {
          switchMainTab("paneShelf");
        }
      };
    }

    box.querySelectorAll("[data-toc-ch]").forEach((btn) => {
      btn.onclick = () => {
        curChIdx = Number(btn.dataset.tocCh);
        curLesIdx = 0;
        populateReaderSelectors();
        renderLesson();
        syncReaderUrl();
        const pane = document.getElementById("paneReader");
        if (pane) pane.scrollIntoView({ behavior: "smooth", block: "start" });
      };
    });

    const jumpToLesson = (li) => {
      curLesIdx = Number(li);
      populateReaderSelectors();
      if (curReaderMode === "lesson") {
        renderLesson();
        syncReaderUrl();
        const pane = document.getElementById("paneReader");
        if (pane) pane.scrollIntoView({ behavior: "smooth", block: "start" });
      } else {
        syncReaderUrl();
        const tgt = document.getElementById(`wbLessonCard-${curLesIdx}`);
        if (tgt) tgt.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    };

    box.querySelectorAll("[data-toc-les]").forEach((btn) => {
      btn.onclick = () => jumpToLesson(btn.dataset.tocLes);
    });
    box.querySelectorAll("[data-jump-les]").forEach((btn) => {
      btn.onclick = () => jumpToLesson(btn.dataset.jumpLes);
    });

    const stepChapter = (delta) => {
      const next = curChIdx + delta;
      if (next < 0 || next >= totalChapters) return;
      curChIdx = next;
      curLesIdx = 0;
      populateReaderSelectors();
      renderLesson();
      syncReaderUrl();
      const pane = document.getElementById("paneReader");
      if (pane) pane.scrollIntoView({ behavior: "smooth", block: "start" });
    };

    const bindClick = (id, fn) => { const el = document.getElementById(id); if (el) el.onclick = fn; };
    bindClick("btnTopPrevCh", () => stepChapter(-1));
    bindClick("btnTopNextCh", () => stepChapter(1));
    bindClick("btnBotPrevCh", () => stepChapter(-1));
    bindClick("btnBotNextCh", () => stepChapter(1));
    bindClick("btnTopPrevLes", () => stepLesson(-1));
    bindClick("btnTopNextLes", () => stepLesson(1));
    bindClick("btnBotPrevLes", () => stepLesson(-1));
    bindClick("btnBotNextLes", () => stepLesson(1));
    bindClick("btnTopbarQuiz", () => openChapterQuiz(curBookKey, curChIdx));
    bindClick("btnEndChapterQuiz", () => openChapterQuiz(curBookKey, curChIdx));

    box.querySelectorAll("[data-wb-open-pdf]").forEach((btn) => {
      btn.onclick = () => openPdfViewer(curBookKey, btn.dataset.wbOpenPdf || "color");
    });

    // Bind Inline 1080p Classroom Video Embeds (YouTube / Google Drive)
    box.querySelectorAll("[data-toggle-video]").forEach((btn) => {
      btn.onclick = () => {
        const stage = document.getElementById(btn.dataset.toggleVideo);
        if (!stage) return;
        const isOpen = stage.style.display !== "none";
        if (isOpen) {
          stage.style.display = "none";
          stage.innerHTML = "";
        } else {
          const url = btn.dataset.embedUrl || "";
          stage.style.display = "block";
          stage.innerHTML = `<iframe src="${esc(url)}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; fullscreen" allowfullscreen style="width:100%;height:100%;border:0;display:block;"></iframe>`;
        }
      };
    });

    // Bind Interactive Synced v4 Classroom Slide Player (synced to live MP3 audio)
    box.querySelectorAll("[data-toggle-slides]").forEach((btn) => {
      btn.onclick = () => {
        const stage = document.getElementById(btn.dataset.toggleSlides);
        const aud = document.getElementById(btn.dataset.audioId);
        if (!stage) return;
        if (stage.style.display !== "none") {
          stage.style.display = "none";
          return;
        }
        let sd = {};
        try { sd = JSON.parse(decodeURIComponent(btn.dataset.slideJson || "{}")); } catch { sd = {}; }
        const slides = [
          { tag: "1. அறிமுகம்", pct: 0.00, title: `பாடம் ${sd.code}: ${sd.titleTa}`, body: sd.titleEn || sd.meaningTa, img: sd.guruImg, isMedallion: true },
          { tag: "2. திருவாக்கு", pct: 0.16, title: sd.verseTa, body: sd.meaningTa, img: sd.verseImg, isMedallion: false },
          { tag: "3. கதை நேரம்", pct: 0.30, title: sd.storyTitle, body: sd.storyText, img: sd.storyImg, isMedallion: false },
          { tag: "4. பாடம் & 3D", pct: 0.72, title: "கதை கூறும் நீதி", body: sd.moralTa + (sd.actionTa ? ` • ${sd.actionTa}` : ""), img: sd.moralImg, isMedallion: false },
          { tag: "5. சிந்தனை", pct: 0.88, title: "சிந்தனை வினா", body: sd.reflectQ || sd.actionTa || sd.moralTa, img: sd.guruImg, isMedallion: true },
        ];
        const drawSlide = (idx) => {
          const s = slides[Math.max(0, Math.min(slides.length - 1, idx))];
          stage.innerHTML = `
            <div style="padding:14px 16px;display:flex;flex-direction:column;gap:12px;">
              <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;justify-content:space-between;">
                <div style="display:flex;flex-wrap:wrap;gap:5px;">
                  ${slides.map((x, i) => `<button type="button" data-slide-pick="${i}" style="cursor:pointer;font-size:0.72rem;font-weight:700;padding:4px 10px;border-radius:999px;border:1px solid ${i === idx ? "#fde68a" : "rgba(167,139,250,0.4)"};background:${i === idx ? "linear-gradient(135deg,#be123c,#d97706)" : "rgba(255,255,255,0.07)"};color:#fff;">${esc(x.tag)}</button>`).join("")}
                </div>
                <span style="font-size:0.72rem;color:#fde68a;font-weight:700;">குரு குல தேசம் இணையப் பள்ளி</span>
              </div>
              <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;align-items:center;">
                <div style="background:rgba(20,9,36,0.72);border:1px solid rgba(251,113,133,0.4);border-radius:12px;padding:14px 16px;">
                  <div style="font-size:1.02rem;font-weight:800;color:#fde68a;line-height:1.35;">${esc(s.title)}</div>
                  <div style="font-size:0.88rem;color:#f1f5f9;line-height:1.55;margin-top:8px;">${esc(s.body)}</div>
                </div>
                <div style="display:flex;justify-content:center;align-items:center;">
                  ${s.img ? (s.isMedallion
                    ? `<img src="${esc(s.img)}" alt="Guru" style="width:170px;height:170px;border-radius:50%;object-fit:cover;object-position:center 18%;border:3px solid #fde68a;box-shadow:0 0 24px rgba(225,29,72,0.45);">`
                    : `<img src="${esc(s.img)}" alt="${esc(s.title)}" style="width:100%;max-height:220px;object-fit:cover;border-radius:12px;border:2px solid rgba(251,191,36,0.5);">`) : ""}
                </div>
              </div>
            </div>`;
          stage.querySelectorAll("[data-slide-pick]").forEach((pBtn) => {
            pBtn.onclick = () => {
              const pi = Number(pBtn.dataset.slidePick);
              drawSlide(pi);
              if (aud && isFinite(aud.duration) && aud.duration > 5) {
                aud.currentTime = slides[pi].pct * aud.duration;
              }
            };
          });
        };
        stage.style.display = "block";
        drawSlide(0);
        if (aud && !aud.dataset.slidesBound) {
          aud.dataset.slidesBound = "1";
          aud.addEventListener("timeupdate", () => {
            if (stage.style.display === "none" || !isFinite(aud.duration) || aud.duration <= 0) return;
            const p = aud.currentTime / aud.duration;
            let active = 0;
            for (let i = slides.length - 1; i >= 0; i--) {
              if (p >= slides[i].pct) { active = i; break; }
            }
            if (stage.dataset.curSlide !== String(active)) {
              stage.dataset.curSlide = String(active);
              drawSlide(active);
            }
          });
        }
        if (aud && aud.paused) aud.play().catch(() => {});
      };
    });

    box.querySelectorAll("[data-toggle-done]").forEach((btn) => {
      btn.onclick = () => {
        const lid = btn.dataset.toggleDone;
        const beforeStars = window.GKD_CELEBRATE ? window.GKD_CELEBRATE.computeTotalStars(getActiveStudent()) : 0;
        const beforeRank = window.GKD_CELEBRATE ? window.GKD_CELEBRATE.getRank(beforeStars).cur.en : "";
        let newlyCompleted = false;
        const updatedStu = mutateActiveStudent((s) => {
          if (!s.completed) s.completed = {};
          if (s.completed[lid]) {
            delete s.completed[lid];
          } else {
            s.completed[lid] = todayIso();
            newlyCompleted = true;
          }
        });
        if (newlyCompleted && window.GKD_CELEBRATE) {
          const nowDone = lessons.filter((l) => updatedStu.completed && updatedStu.completed[`b${curBookKey}:${l.code}`]).length;
          const justCrowned = lessons.length > 0 && nowDone === lessons.length;
          const afterStars = window.GKD_CELEBRATE.computeTotalStars(updatedStu);
          const afterRankObj = window.GKD_CELEBRATE.getRank(afterStars);
          const rankedUp = afterRankObj.cur.en !== beforeRank;

          if (justCrowned) {
            window.GKD_CELEBRATE.chimeChapter();
            window.GKD_CELEBRATE.showAwardToast({
              icon: "👑",
              kicker: t("Chapter Crown Unlocked!", "இயல் மகுடம் வென்றீர்கள்!"),
              title: t(`Chapter ${curChIdx + 1} Mastered!`, `இயல் ${curChIdx + 1} முழுதும் நிறைவு!`),
              subtitle: rankedUp
                ? t(`New Rank Earned: ${afterRankObj.cur.icon} ${afterRankObj.cur.en}!`, `புதிய பட்டம்: ${afterRankObj.cur.icon} ${afterRankObj.cur.ta}!`)
                : t(`All ${lessons.length} lessons completed — Shabash!`, `அனைத்து ${lessons.length} பாடங்களும் நிறைவு — சபாஷ்!`),
              starsText: "+13 ★",
              duration: 5000,
            });
          } else if (rankedUp) {
            window.GKD_CELEBRATE.chimeChapter();
            window.GKD_CELEBRATE.showAwardToast({
              icon: afterRankObj.cur.icon,
              kicker: t("New Gurukulam Award Rank!", "புதிய குருகுலப் பட்டம்!"),
              title: t(`Promoted to ${afterRankObj.cur.en}!`, `${afterRankObj.cur.ta} நிலைக்கு உயர்வு!`),
              subtitle: t(`You now hold ★ ${afterStars} Vidya Stars!`, `மொத்தம் ★ ${afterStars} வித்யா நட்சத்திரங்கள்!`),
              starsText: "+3 ★",
              duration: 4800,
            });
          } else {
            window.GKD_CELEBRATE.chimeLesson();
            window.GKD_CELEBRATE.showAwardToast({
              icon: "★★★",
              kicker: t("Gurukulam Vidya Star", "குருகுல வித்யா நட்சத்திரம்"),
              title: t("Shabash! Lesson Completed!", "சபாஷ்! பாடம் நிறைவு!"),
              subtitle: t(`${nowDone} of ${lessons.length} lessons in Chapter ${curChIdx + 1} · Total ★ ${afterStars}`, `இயல் ${curChIdx + 1}: ${nowDone}/${lessons.length} நிறைவு · மொத்தம் ★ ${afterStars}`),
              starsText: "+3 ★",
            });
          }
        }
        renderLesson();
        renderShelf();
      };
    });

    const soundBtn = document.getElementById("btnChSoundToggle");
    if (soundBtn && window.GKD_CELEBRATE) {
      soundBtn.onclick = () => {
        window.GKD_CELEBRATE.toggleMute();
        renderLesson();
      };
    }

    // Generous +1 Curiosity Star when student explores Self-Inquiry Q&A on a lesson
    box.querySelectorAll("details.gkd-qa-accordion").forEach((det) => {
      det.addEventListener("toggle", () => {
        if (!det.open) return;
        const art = det.closest("article.gkd-wb-lesson-article");
        const cKey = art ? `${curBookKey}:${art.id}` : `ch${curChIdx}`;
        let awarded = false;
        mutateActiveStudent((s) => {
          if (!s.curiosityStars) s.curiosityStars = {};
          if (!s.curiosityStars[cKey]) {
            s.curiosityStars[cKey] = todayIso();
            awarded = true;
          }
        });
        if (awarded && window.GKD_CELEBRATE) {
          window.GKD_CELEBRATE.chimeStep();
          window.GKD_CELEBRATE.showAwardToast({
            icon: "✦",
            kicker: t("Curiosity Star Earned", "அறிவுத் தேடல் நட்சத்திரம்"),
            title: t("Great Self-Inquiry!", "அருமையான சுய விசாரணை!"),
            starsText: "+1 ★",
            duration: 2600,
          });
        }
      });
    });

    box.querySelectorAll("[data-toggle-all-qa]").forEach((btn) => {
      btn.onclick = () => {
        const grp = box.querySelector(`[data-qa-group="${btn.dataset.toggleAllQa}"]`);
        if (!grp) return;
        const items = Array.from(grp.querySelectorAll("details.gkd-qa-accordion"));
        const anyClosed = items.some((d) => !d.open);
        items.forEach((d) => { d.open = anyClosed; });
        btn.textContent = anyClosed ? t("Hide All Answers", "அனைத்து விடைகளையும் மறை") : t("Show All Answers", "அனைத்து விடைகளையும் காட்டு");
      };
    });

    box.querySelectorAll("[data-ai-lesson-ask]").forEach((btn) => {
      btn.onclick = () => {
        if (window.VWA_AI_TEACHER && window.VWA_AI_TEACHER.ask) {
          window.VWA_AI_TEACHER.ask(btn.dataset.aiLessonAsk, btn.dataset.aiLessonMode || "text");
        }
      };
    });

    if (window.GKDChapterInfographics && window.GKDChapterInfographics.scan) {
      window.GKDChapterInfographics.scan(box);
    }
    if (window.GKDScrollAtlas && window.GKDScrollAtlas.scan) {
      window.GKDScrollAtlas.scan(box);
    }
    window.dispatchEvent(new CustomEvent("gkd:reader-rendered", { detail: { bookKey: curBookKey, chIdx: curChIdx, lesIdx: curLesIdx } }));
  }

  function stepLesson(delta) {
    if (!curBookData) return;
    let c = curChIdx, l = curLesIdx + delta;
    if (l < 0) {
      if (c > 0) { c--; l = curBookData.chapters[c].lessons.length - 1; } else return;
    } else if (l >= curBookData.chapters[c].lessons.length) {
      if (c < curBookData.chapters.length - 1) { c++; l = 0; } else return;
    }
    curChIdx = c;
    curLesIdx = l;
    populateReaderSelectors();
    renderLesson();
    syncReaderUrl();
    const pane = document.getElementById("paneReader");
    if (pane) pane.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  /* =====================================================================
     TAB 4: EMBEDDED IN-PAGE PDF VIEWER (#panePdfViewer)
     ===================================================================== */
  function openPdfViewer(bookKey, edition) {
    pdfBookKey = String(bookKey);
    const book = CATALOG && CATALOG.books.find((b) => String(b.key) === pdfBookKey);
    if (book) {
      if (edition === "bw" && book.pdf_bw) pdfEdition = "bw";
      else if (book.pdf_color) pdfEdition = "color";
      else if (book.pdf_bw) pdfEdition = "bw";
    } else {
      pdfEdition = edition || "color";
    }
    switchMainTab("panePdfViewer");
    renderPdfViewerPane();
    syncPdfUrl();
  }

  function renderPdfViewerPane() {
    const wrap = document.getElementById("pdfViewerBody");
    if (!wrap || !CATALOG) return;

    const book = CATALOG.books.find((b) => String(b.key) === String(pdfBookKey)) || CATALOG.books[0];
    if (!book) return;
    pdfBookKey = String(book.key);

    if (pdfEdition === "bw" && !book.pdf_bw) pdfEdition = "color";
    const splitMap = (CHAPTER_PDFS && CHAPTER_PDFS[pdfBookKey]) || null;
    const splitKeys = splitMap ? Object.keys(splitMap).sort((a, b) => Number(a) - Number(b)) : [];
    const useSplit = pdfEdition === "color" && splitKeys.length > 0;
    if (useSplit && !splitMap[String(pdfChapterNum)]) pdfChapterNum = Number(splitKeys[0] || 1);

    const activeSplit = useSplit ? splitMap[String(pdfChapterNum)] : null;
    const activeUrl = activeSplit ? activeSplit.view_url : (pdfEdition === "bw" ? book.pdf_bw : book.pdf_color);
    const previewUrl = activeSplit ? activeSplit.preview_url : toDrivePreviewUrl(activeUrl);
    const downloadUrl = toDriveDownloadUrl(activeUrl);
    const chapterTabsHtml = useSplit
      ? `<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;padding:8px 14px;background:#F6F7F9;border-bottom:1px solid #E5E7EB;">
           <span style="font-size:0.76rem;font-weight:700;color:#64748B;margin-right:4px;">${t("Fast Chapter PDFs:", "இயல் PDF:")}</span>
           ${splitKeys.map((ck) => `<button type="button" class="vwa-slim-btn ${String(pdfChapterNum) === String(ck) ? "active" : ""}" data-pdf-ch="${esc(ck)}">${t(`Ch ${ck}`, `இயல் ${ck}`)} (${esc(splitMap[ck].size_mb)}MB)</button>`).join("")}
         </div>`
      : "";

    const stu = getActiveStudent();
    const noteRec = (stu.notes && stu.notes[pdfBookKey]) || { text: "", bookmarkPage: "", bookmarks: [], updatedAt: "" };
    const bookmarks = Array.isArray(noteRec.bookmarks) ? noteRec.bookmarks : [];

    // Group all 31 books by tier for clean 31-book dropdown
    const enPdf = isEnMode();
    const tiers = [
      ["Pre-School", enPdf ? "Early Childhood (Pre-School · 3 Books)" : "பாலர் நிலை (Pre-School • 3 நூல்கள்)"],
      ["School", enPdf ? "School Curriculum (Grades 1–12 · 12 Books)" : "பள்ளிப் பாடநூல்கள் (தரம் 1–12 • 12 நூல்கள்)"],
      ["UG", enPdf ? "College — Undergraduate (UG · 6 Books)" : "கல்லூரி — இளங்கலை (UG • 6 நூல்கள்)"],
      ["PG", enPdf ? "University — Postgraduate (PG · 6 Books)" : "பல்கலைக்கழகம் — முதுகலை (PG • 6 நூல்கள்)"],
      ["PhD", enPdf ? "Doctoral Research (PhD · 4 Books)" : "முனைவர் ஆய்வு (PhD • 4 நூல்கள்)"],
      ["Research", enPdf ? "Vedic Research Volumes (20 Books)" : "வேத ஆராய்ச்சி நூல்கள் (20 நூல்கள்)"],
    ];
    const bookOptionsHtml = tiers.map(([tKey, tLbl]) => {
      const grp = CATALOG.books.filter((b) => b.tier === tKey);
      if (!grp.length) return "";
      return `<optgroup label="${esc(tLbl)}">${grp.map((b) => {
        const sEn = (b.title_en || "").split("—")[0].trim();
        const bLbl = enPdf ? `Book ${b.key} — ${sEn || b.title_ta}` : `${b.tier_ta} — ${b.title_ta}`;
        return `<option value="${esc(b.key)}" ${String(b.key) === pdfBookKey ? "selected" : ""}>${esc(bLbl)}</option>`;
      }).join("")}</optgroup>`;
    }).join("");

    wrap.innerHTML = `
      <div class="gkd-pdf-shell ${pdfExpanded ? "gkd-pdf-expanded" : ""}" id="pdfViewerShell">
        <div class="gkd-pdf-toolbar">
          <div class="gkd-pdf-toolbar-group">
            <select id="pdfBookSelect" class="gkd-select" aria-label="${t("Select Book", "31 நூல்கள் தேர்வு")}" style="max-width:300px;">
              ${bookOptionsHtml}
            </select>
            <div class="gkd-seg-group" role="group" aria-label="PDF Edition">
              <button class="gkd-seg-btn ${pdfEdition === "color" ? "active" : ""}" id="btnPdfColor" ${book.pdf_color ? "" : "disabled"}>${t("Color Edition (Chapter PDFs)", "வண்ணப் பதிப்பு (Color PDF)")}</button>
              <button class="gkd-seg-btn ${pdfEdition === "bw" ? "active" : ""}" id="btnPdfBw" ${book.pdf_bw ? "" : "disabled"}>${t("Clean B&W Print PDF", "அச்சுப் பதிப்பு (Clean B&W)")}</button>
            </div>
          </div>
          <div class="gkd-pdf-toolbar-group">
            ${book.has_json ? `<button class="gkd-btn gkd-btn-sm gkd-btn-primary" id="btnPdfToReader">← ${t("Back to Web Reader", "வலை நூலுக்குத் திரும்புக")}</button>` : ""}
            ${(SCROLL_ATLASES[pdfBookKey] && SCROLL_ATLASES[pdfBookKey].pdf) ? `<a class="gkd-btn gkd-btn-sm gkd-btn-gold" href="${BASE}/${esc(SCROLL_ATLASES[pdfBookKey].pdf)}" target="_blank" rel="noopener">${t("Scroll Atlas PDF", "🗺️ வரைபட PDF")}</a>` : ""}
            <button class="gkd-btn gkd-btn-sm ${pdfNotesOpen ? "gkd-btn-gold" : ""}" id="btnTogglePdfNotes">${pdfNotesOpen ? t("Hide Notes", "குறிப்புகள் மறை") : t("Notes & Bookmarks", "குறிப்புகள் & பக்கம்")}</button>
            <button class="gkd-btn gkd-btn-sm" id="btnPdfFullscreen">${pdfExpanded ? t("Exit Fullscreen", "முழுத்திரை மூடு") : t("Fullscreen", "முழுத்திரை")}</button>
            ${downloadUrl ? `<a class="gkd-link-subtle" href="${esc(downloadUrl)}" target="_blank" rel="noopener">${t("Download PDF", "பதிவிறக்கம்")}</a>` : ""}
          </div>
        </div>
        ${chapterTabsHtml}
        <div class="gkd-pdf-workspace ${pdfNotesOpen ? "" : "notes-collapsed"}" id="pdfWorkspace">
          <div class="gkd-pdf-frame-wrap">
            ${previewUrl
              ? `<iframe class="gkd-pdf-iframe" id="pdfIframe" src="${esc(previewUrl)}" title="${esc(book.title_en || book.title_ta)} PDF" allow="autoplay; fullscreen" allowfullscreen></iframe>`
              : (SCROLL_ATLASES[pdfBookKey]
                  ? `<div style="padding:20px;background:#f8fafc;height:100%;overflow:auto;">
                       <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:12px;">
                         <strong style="color:#0f172a;">${esc(SCROLL_ATLASES[pdfBookKey].title_en || book.title_en)} — ${t("Illuminated Scroll Atlas", "காட்சி ஓலைச்சுவடி வரைபடம்")}</strong>
                         <div style="display:flex;gap:8px;flex-wrap:wrap;">
                           <button type="button" class="gkd-btn gkd-btn-sm" data-open-atlas-modal="book_${esc(pdfBookKey)}">${t("Zoom & Explore (70%)", "பெரிதாக்கிப் பார் (70%)")}</button>
                           <a class="gkd-btn gkd-btn-sm gkd-btn-primary" href="${BASE}/${esc(SCROLL_ATLASES[pdfBookKey].pdf)}" target="_blank" rel="noopener">${t("Download Vector Atlas PDF", "வரைபட PDF பதிவிறக்கம்")}</a>
                         </div>
                       </div>
                       <div class="gkd-scroll-atlas-mount" data-atlas-spec="book_${esc(pdfBookKey)}">
                         <img src="${BASE}/${esc(SCROLL_ATLASES[pdfBookKey].jpg)}?v=2026.1" alt="${esc(book.title_en || "")}" style="width:100%;height:auto;display:block;">
                       </div>
                     </div>`
                  : `<div class="gkd-card-block" style="margin:20px;">${t("PDF preview is unavailable for this edition.", "இந்நூலுக்கான PDF இணைப்பு கிடைக்கவில்லை.")}</div>`)}
          </div>

          <aside class="gkd-pdf-notes-panel" aria-label="${t("Personal Study Notes", "தனிப்பட்ட ஆய்வுக் குறிப்புகள்")}">
            <div>
              <div style="font-size:0.74rem;color:#0F766E;font-weight:700;">${esc(stu.name)} · ${esc(enPdf ? `Book ${book.key}` : book.tier_ta)}</div>
              <h4 style="margin:3px 0 0;color:#0F172A;font-size:0.95rem;">${esc(enPdf ? ((book.title_en || "").split("—")[0].trim() || book.title_ta) : book.title_ta)} — ${t("Study Notes", "குறிப்புகள்")}</h4>
              <div style="font-size:0.75rem;color:#64748B;">${activeSplit ? `${t("Viewing", "பார்க்கும் பகுதி")}: ${t(`Chapter ${pdfChapterNum}`, `இயல் ${pdfChapterNum}`)} (${activeSplit.size_mb} MB)` : (book.pages_color ? `${t("Total Pages:", "மொத்தப் பக்கங்கள்:")} ${book.pages_color}` : "")}</div>
            </div>

            <div style="border-top:1px solid var(--border);padding-top:10px;">
              <div style="font-size:0.8rem;font-weight:700;color:#0F172A;margin-bottom:6px;">${t("Page Bookmarks", "பக்க அடையாளம்")}</div>
              <div class="gkd-form-row" style="margin-bottom:6px;">
                <input type="number" min="1" max="1500" id="inpBmPage" class="gkd-input" style="width:92px;padding:6px 9px;" placeholder="${t("Page #", "பக்கம் #")}" value="${esc(noteRec.bookmarkPage || "")}">
                <input type="text" id="inpBmLabel" class="gkd-input" style="flex:1;min-width:120px;padding:6px 9px;" placeholder="${t("Note (e.g. Ch 2)", "குறிப்பு (எ.கா. இயல் 2)")}">
              </div>
              <button class="gkd-btn gkd-btn-sm gkd-btn-gold" id="btnAddBookmark" style="width:100%;justify-content:center;">${t("Add Bookmark", "பக்கம் அடையாளமிடு")}</button>
              <div class="gkd-bm-list" id="pdfBookmarkList" style="margin-top:8px;">
                ${bookmarks.length ? bookmarks.map((bm, idx) => `
                  <div class="gkd-bm-chip">
                    <span><b>${t("p.", "பக்.")} ${esc(bm.page)}</b>${bm.label ? ` — ${esc(bm.label)}` : ""}</span>
                    <button class="gkd-btn gkd-btn-sm gkd-btn-danger" data-del-bm="${idx}" style="padding:2px 6px;">✕</button>
                  </div>`).join("") : `<div style="font-size:0.76rem;color:#64748B;">${t("No page bookmarks saved yet.", "இன்னும் பக்க அடையாளங்கள் சேர்க்கப்படவில்லை.")}</div>`}
              </div>
            </div>

            <div style="border-top:1px solid var(--border);padding-top:10px;display:flex;flex-direction:column;gap:6px;flex:1;">
              <div style="display:flex;justify-content:space-between;align-items:center;">
                <span style="font-size:0.8rem;font-weight:700;color:#0F172A;">${t("Personal Study Notes", "தனிப்பட்ட ஆய்வுக் குறிப்புகள்")}</span>
                <span id="pdfNoteSavedTag" style="font-size:0.72rem;color:#0F766E;">${noteRec.updatedAt ? t("Saved", "சேமிக்கப்பட்டது") : ""}</span>
              </div>
              <textarea id="txtPdfNotes" class="gkd-textarea" rows="9" placeholder="${t("Write key takeaways, reflections, or questions here...", "இந்நூலில் நீங்கள் கற்ற முக்கியக் கருத்துகள், வினாக்கள் ஆகியவற்றை இங்கே எழுதிச் சேமிக்கலாம்...")}">${esc(noteRec.text || "")}</textarea>
              <button class="gkd-btn gkd-btn-sm gkd-btn-primary" id="btnSavePdfNote" style="justify-content:center;">${t("Save Notes", "குறிப்புகளைச் சேமி")}</button>
            </div>
          </aside>
        </div>
      </div>`;

    const sel = document.getElementById("pdfBookSelect");
    if (sel) sel.onchange = () => { pdfChapterNum = 1; openPdfViewer(sel.value, pdfEdition); };
    wrap.querySelectorAll("[data-pdf-ch]").forEach((btn) => {
      btn.onclick = () => { pdfChapterNum = Number(btn.dataset.pdfCh || 1); renderPdfViewerPane(); };
    });

    const bCol = document.getElementById("btnPdfColor");
    if (bCol) bCol.onclick = () => { if (book.pdf_color) { pdfEdition = "color"; renderPdfViewerPane(); syncPdfUrl(); } };
    const bBw = document.getElementById("btnPdfBw");
    if (bBw) bBw.onclick = () => { if (book.pdf_bw) { pdfEdition = "bw"; renderPdfViewerPane(); syncPdfUrl(); } };

    const bReader = document.getElementById("btnPdfToReader");
    if (bReader) {
      bReader.onclick = () => {
        const targetCh = String(curBookKey) === String(book.key) ? curChIdx : 0;
        const targetLes = String(curBookKey) === String(book.key) ? curLesIdx : 0;
        openBookInReader(book.key, targetCh, targetLes, curReaderMode);
      };
    }

    const bNotes = document.getElementById("btnTogglePdfNotes");
    if (bNotes) {
      bNotes.onclick = () => {
        pdfNotesOpen = !pdfNotesOpen;
        const ws = document.getElementById("pdfWorkspace");
        if (ws) ws.classList.toggle("notes-collapsed", !pdfNotesOpen);
        bNotes.textContent = pdfNotesOpen ? "📝 குறிப்புகள் மறை" : "📝 குறிப்புகள் & பக்கம்";
        bNotes.classList.toggle("gkd-btn-gold", pdfNotesOpen);
      };
    }

    const bFs = document.getElementById("btnPdfFullscreen");
    if (bFs) {
      bFs.onclick = () => {
        const shell = document.getElementById("pdfViewerShell");
        if (!shell) return;
        if (document.fullscreenElement) {
          document.exitFullscreen().catch(() => {});
          pdfExpanded = false;
          shell.classList.remove("gkd-pdf-expanded");
          bFs.textContent = "⛶ முழுத்திரை";
        } else if (!pdfExpanded && shell.requestFullscreen) {
          shell.requestFullscreen().catch(() => {
            pdfExpanded = true;
            shell.classList.add("gkd-pdf-expanded");
            bFs.textContent = "✕ முழுத்திரை மூடு";
          });
        } else {
          pdfExpanded = !pdfExpanded;
          shell.classList.toggle("gkd-pdf-expanded", pdfExpanded);
          bFs.textContent = pdfExpanded ? "✕ முழுத்திரை மூடு" : "⛶ முழுத்திரை";
        }
      };
    }

    const saveCurrentNotes = () => {
      const txt = (document.getElementById("txtPdfNotes") || {}).value || "";
      const pg = (document.getElementById("inpBmPage") || {}).value || "";
      mutateActiveStudent((s) => {
        if (!s.notes) s.notes = {};
        const prev = s.notes[pdfBookKey] || { bookmarks: [] };
        s.notes[pdfBookKey] = {
          text: txt,
          bookmarkPage: pg,
          bookmarks: Array.isArray(prev.bookmarks) ? prev.bookmarks : [],
          updatedAt: new Date().toISOString(),
        };
      });
      const tag = document.getElementById("pdfNoteSavedTag");
      if (tag) tag.textContent = "✓ சேமிக்கப்பட்டது (" + new Date().toLocaleTimeString("ta-IN", { hour: "2-digit", minute: "2-digit" }) + ")";
    };

    let noteTimer = null;
    const txtEl = document.getElementById("txtPdfNotes");
    if (txtEl) {
      txtEl.addEventListener("input", () => {
        clearTimeout(noteTimer);
        noteTimer = setTimeout(saveCurrentNotes, 550);
      });
    }
    const btnSaveN = document.getElementById("btnSavePdfNote");
    if (btnSaveN) btnSaveN.onclick = saveCurrentNotes;

    const btnBm = document.getElementById("btnAddBookmark");
    if (btnBm) {
      btnBm.onclick = () => {
        const pgVal = (document.getElementById("inpBmPage") || {}).value.trim();
        const lblVal = (document.getElementById("inpBmLabel") || {}).value.trim();
        if (!pgVal) return;
        mutateActiveStudent((s) => {
          if (!s.notes) s.notes = {};
          const prev = s.notes[pdfBookKey] || { text: (txtEl && txtEl.value) || "", bookmarks: [] };
          const list = Array.isArray(prev.bookmarks) ? prev.bookmarks.slice() : [];
          list.unshift({ page: pgVal, label: lblVal, date: todayIso() });
          s.notes[pdfBookKey] = {
            text: (txtEl && txtEl.value) || prev.text || "",
            bookmarkPage: pgVal,
            bookmarks: list.slice(0, 25),
            updatedAt: new Date().toISOString(),
          };
        });
        renderPdfViewerPane();
      };
    }

    wrap.querySelectorAll("[data-del-bm]").forEach((btn) => {
      btn.onclick = () => {
        const idx = Number(btn.dataset.delBm);
        mutateActiveStudent((s) => {
          if (s.notes && s.notes[pdfBookKey] && Array.isArray(s.notes[pdfBookKey].bookmarks)) {
            s.notes[pdfBookKey].bookmarks.splice(idx, 1);
            s.notes[pdfBookKey].updatedAt = new Date().toISOString();
          }
        });
        renderPdfViewerPane();
      };
    });
  }

  /* =====================================================================
     TAB 3: COMPLETE INTERACTIVE ASSESSMENT & QUIZ ENGINE (#paneAssess)
     ===================================================================== */
  function seededShuffle(arr, seed) {
    const out = arr.slice();
    let s = (seed + 1) * 9301 + 49297;
    for (let i = out.length - 1; i > 0; i--) {
      s = (s * 9301 + 49297) % 233280;
      const j = Math.floor((s / 233280) * (i + 1));
      const tmp = out[i];
      out[i] = out[j];
      out[j] = tmp;
    }
    return out;
  }

  function lessonVerse(les) {
    return ((les.sacred_text_study && les.sacred_text_study.stanzas_ta) || les.verse_ta || "").trim();
  }

  function lessonSource(les) {
    return (les.source || (les.sacred_text_study && les.sacred_text_study.tradition_ta) || "").trim();
  }

  function buildUniqueOptions(correctText, candidatePool, seed) {
    const norm = (x) => String(x || "").trim().replace(/\s+/g, " ");
    const target = truncate(norm(correctText), 210);
    const seen = new Set([target.toLowerCase()]);
    const distractors = [];
    for (const c of seededShuffle(candidatePool, seed)) {
      const t = truncate(norm(c), 210);
      if (!t || seen.has(t.toLowerCase())) continue;
      seen.add(t.toLowerCase());
      distractors.push(t);
      if (distractors.length >= 3) break;
    }
    if (distractors.length < 3) return null;
    const all = seededShuffle([
      { text: target, isCorrect: true },
      ...distractors.map((d) => ({ text: d, isCorrect: false })),
    ], seed + 7);
    const correctIndex = all.findIndex((o) => o.isCorrect);
    return { options: all.map((o) => o.text), correctIndex };
  }

  function buildChapterAssessment(bookData, chIdx, seedOffset) {
    const ch = bookData.chapters[chIdx];
    const lessons = (ch && ch.lessons) ? ch.lessons : [];
    const allBookLessons = bookData.chapters.reduce((acc, c) => acc.concat(c.lessons || []), []);
    const rawGrade = bookData.grade || bookData.book_num || 1;
    const gradeNumSeed = Number.isFinite(Number(rawGrade)) ? Number(rawGrade) : String(rawGrade).charCodeAt(0);
    const baseSeed = (gradeNumSeed * 31) + (chIdx * 17) + (seedOffset * 53);

    const ordered = seededShuffle(lessons, baseSeed);
    const pickLes = (i) => ordered[i % ordered.length];

    const chapterMeanings = lessons.map((l) => l.meaning).filter(Boolean);
    const bookMeanings = allBookLessons.map((l) => l.meaning).filter(Boolean);
    const chapterTitles = lessons.map((l) => `${l.code} • ${l.title_ta}`);
    const chapterSources = lessons.map(lessonSource).filter(Boolean);
    const bookSources = allBookLessons.map(lessonSource).filter(Boolean);

    const mcqs = [];

    // Q1: verse_ta -> meaning
    {
      const les = pickLes(0);
      const opts = buildUniqueOptions(les.meaning, chapterMeanings.concat(bookMeanings), baseSeed + 1);
      if (opts) {
        mcqs.push({
          id: "q1",
          typeLabel: "திருவாக்கு → பொருள்",
          prompt: "கீழ்க்காணும் திருவாக்கு / மூலப்பாடலின் சரியான பொருள் எது?",
          quote: truncate(lessonVerse(les), 240),
          options: opts.options,
          correctIndex: opts.correctIndex,
          explain: `பாடம் ${les.code} (${les.title_ta}) • மூலம்: ${lessonSource(les) || "பாடநூல்"} — பொருள்: ${les.meaning}`,
        });
      }
    }

    // Q2: meaning -> title_ta
    {
      const les = pickLes(1);
      const opts = buildUniqueOptions(`${les.code} • ${les.title_ta}`, chapterTitles, baseSeed + 2);
      if (opts) {
        mcqs.push({
          id: "q2",
          typeLabel: "பொருள் → பாடம்",
          prompt: "கீழ்க்காணும் அறக்கருத்தை உணர்த்தும் பாடம் எது?",
          quote: truncate(les.meaning || les.key_takeaway, 230),
          options: opts.options,
          correctIndex: opts.correctIndex,
          explain: `இது பாடம் ${les.code} — "${les.title_ta}" பாடத்தின் மையப் பொருள் ஆகும்.`,
        });
      }
    }

    // Q3: title_ta + verse_ta -> source (fallback to verse_ta -> meaning if <4 distinct sources)
    {
      const les = pickLes(2);
      const src = lessonSource(les);
      let opts = src ? buildUniqueOptions(src, chapterSources.concat(bookSources), baseSeed + 3) : null;
      if (opts) {
        mcqs.push({
          id: "q3",
          typeLabel: "பாடம் → மூல நூல்",
          prompt: `"${les.title_ta}" (பாடம் ${les.code}) பாடத்தில் இடம்பெறும் திருவாக்கின் மூல நூல் எது?`,
          quote: truncate(lessonVerse(les), 200),
          options: opts.options,
          correctIndex: opts.correctIndex,
          explain: `பாடம் ${les.code} (${les.title_ta}) திருவாக்கின் மூலம்: ${src}.`,
        });
      } else {
        const fbOpts = buildUniqueOptions(les.meaning, chapterMeanings.concat(bookMeanings), baseSeed + 13);
        if (fbOpts) {
          mcqs.push({
            id: "q3",
            typeLabel: "திருவாக்கு → பொருள்",
            prompt: `"${les.title_ta}" பாடத்தின் திருவாக்கு உணர்த்தும் பொருள் எது?`,
            quote: truncate(lessonVerse(les), 220),
            options: fbOpts.options,
            correctIndex: fbOpts.correctIndex,
            explain: `பாடம் ${les.code} (${les.title_ta}) — பொருள்: ${les.meaning}`,
          });
        }
      }
    }

    // Helper for Q4 & Q5: questions <-> question_answers with fallback to 3D / takeaway
    const qaKeysPrimary = ["what", "why", "who", "how", "when", "where", "while"];
    const allChapterAnswers = [];
    lessons.forEach((l) => {
      if (l.question_answers) {
        qaKeysPrimary.forEach((k) => { if (l.question_answers[k]) allChapterAnswers.push(l.question_answers[k]); });
      }
    });
    const allChapterKadamai = lessons.map((l) => l.duty_3ds && l.duty_3ds.kadamai).filter(Boolean);
    const allChapterTakeaways = lessons.map((l) => l.key_takeaway || l.meaning).filter(Boolean);

    function addQaOr3dQuestion(id, lesIdxOffset, preferredKeys, seedAdd) {
      const les = pickLes(lesIdxOffset);
      if (les.questions && les.question_answers) {
        for (const k of preferredKeys) {
          const q = les.questions[k];
          const a = les.question_answers[k];
          if (q && a) {
            const opts = buildUniqueOptions(a, allChapterAnswers.concat(chapterMeanings), baseSeed + seedAdd);
            if (opts) {
              mcqs.push({
                id,
                typeLabel: "வினா → விடை",
                prompt: `${q} (${les.code} • ${les.title_ta})`,
                quote: "",
                options: opts.options,
                correctIndex: opts.correctIndex,
                explain: `பாடம் ${les.code} (${les.title_ta}) — சரியான விடை: ${a}`,
              });
              return;
            }
          }
        }
      }
      // Fallback: title_ta -> 3D kadamai or key_takeaway
      const kadamai = les.duty_3ds && les.duty_3ds.kadamai;
      const ansText = kadamai || les.key_takeaway || les.meaning;
      const pool = kadamai ? allChapterKadamai.concat(allChapterTakeaways) : allChapterTakeaways.concat(bookMeanings);
      const opts = buildUniqueOptions(ansText, pool, baseSeed + seedAdd + 11);
      if (opts) {
        mcqs.push({
          id,
          typeLabel: kadamai ? "3D கடமை → பாடம்" : "மையக் கருத்து",
          prompt: kadamai
            ? `"${les.title_ta}" (பாடம் ${les.code}) உணர்த்தும் நடைமுறைக் 'கடமை (Duty)' எது?`
            : `"${les.title_ta}" (பாடம் ${les.code}) பாடத்தின் மையக் கருத்து எது?`,
          quote: "",
          options: opts.options,
          correctIndex: opts.correctIndex,
          explain: `பாடம் ${les.code} (${les.title_ta}) — ${ansText}`,
        });
      }
    }

    addQaOr3dQuestion("q4", 3, ["why", "what", "who", "how"], 4);
    addQaOr3dQuestion("q5", 4, ["how", "when", "while", "where", "what"], 5);

    // Part B: 2 Written Reflection Prompts (2 x 5 = 10 marks)
    const p1Les = pickLes(5 % ordered.length);
    const inquiryQ =
      (p1Les.questions && (p1Les.questions.why || p1Les.questions.how)) ||
      `"${p1Les.title_ta}" என்ற பாடம் ஏன் நம் அன்றாட வாழ்விற்கு அவசியமானது? இதை எவ்வாறு கடைப்பிடிக்கலாம்?`;

    const p2Les = pickLes(0);
    const d3Sample = p2Les.duty_3ds || {};

    return {
      bookKey: String(quizBookKey),
      bookTitle: bookData.title_ta,
      chapterIndex: chIdx,
      chapterTitle: ch.title_ta,
      mcqs,
      partB: [
        {
          id: "pb1",
          title: "பகுதி ஆ — வினா 1: சுய விசாரணை (Why / How Reflection • 5 மதிப்பெண்கள்)",
          prompt: `${inquiryQ}\n(குறிப்பு: பாடம் ${p1Les.code} — "${p1Les.title_ta}" அடிப்படையில் உங்கள் சொந்த சிந்தனையுடன் 3–5 வரிகளில் எழுதுக.)`,
          hint: (p1Les.question_answers && (p1Les.question_answers.why || p1Les.question_answers.how)) || p1Les.meaning || "",
          rubric: [
            { label: "பாடத்தின் மூலக்கருத்தைத் தெளிவாக விளக்கினேன்", marks: 2 },
            { label: "ஏன் / எப்படி என்ற காரணத்தை ஆழமாகச் சிந்தித்து எழுதினேன்", marks: 2 },
            { label: "வாழ்வியல் எடுத்துக்காட்டு அல்லது திருவாக்கு குறிப்பிட்டேன்", marks: 1 },
          ],
        },
        {
          id: "pb2",
          title: "பகுதி ஆ — வினா 2: 3D அறவாழ்வுப் பயிற்சி (கடமை • கட்டுப்பாடு • கண்ணியம் • 5 மதிப்பெண்கள்)",
          prompt: `"இயல் ${chIdx + 1}: ${ch.title_ta}" பாடத்திலிருந்து நீங்கள் உங்கள் குடும்பம், கல்வி அல்லது சமூக வாழ்வில் நடைமுறைப்படுத்தப் போகும் கடமை (Duty), கட்டுப்பாடு (Discipline), கண்ணியம் (Integrity) ஆகிய மூன்றையும் எழுதுக.`,
          hint: `கடமை: ${d3Sample.kadamai || "-"} | கட்டுப்பாடு: ${d3Sample.kattuppadu || "-"} | கண்ணியம்: ${d3Sample.kanniyam || "-"}`,
          rubric: [
            { label: "கடமை (Duty) — தெளிவான செயல் திட்டம் எழுதினேன்", marks: 2 },
            { label: "கட்டுப்பாடு (Discipline) — தவிர்க்க வேண்டிய/கடைப்பிடிக்க வேண்டிய ஒழுக்கம் எழுதினேன்", marks: 2 },
            { label: "கண்ணியம் (Integrity) — உயர்ந்த பண்பு உறுதியை வெளிப்படுத்தினேன்", marks: 1 },
          ],
        },
      ],
    };
  }

  async function openChapterQuiz(bookKey, chIdx) {
    switchMainTab("paneAssess", true);
    const box = document.getElementById("assessContent");
    if (box) box.innerHTML = `<div class="gkd-card-block">இயல் வினாத்தாள் உருவாக்கப்படுகிறது...</div>`;

    quizBookKey = String(bookKey);
    quizChIdx = chIdx || 0;
    quizSubmittedResult = null;

    const data = await ensureBookJson(quizBookKey);
    if (!data) {
      if (box) box.innerHTML = `<div class="gkd-card-block">இந்நூலின் தேர்வுத் தரவை ஏற்ற இயலவில்லை.</div>`;
      return;
    }
    quizBookData = data;
    currentQuizPaper = buildChapterAssessment(quizBookData, quizChIdx, quizSeed);
    populateQuizSelectors();
    renderAssessmentPane();
  }

  function populateQuizSelectors() {
    const selB = document.getElementById("quizBookSelect");
    const selC = document.getElementById("quizChapterSelect");
    if (!selB || !selC || !CATALOG) return;

    const readable = CATALOG.books.filter((b) => b.has_json && (PORTAL_MODE === "all" || b.portal === PORTAL_MODE));
    const list = readable.some((b) => String(b.key) === quizBookKey) ? readable : CATALOG.books.filter((b) => b.has_json);
    selB.innerHTML = list.map((b) =>
      `<option value="${esc(b.key)}" ${String(b.key) === quizBookKey ? "selected" : ""}>${esc(b.tier_ta)} — ${esc(b.title_ta)}</option>`
    ).join("");
    selB.onchange = () => { quizSeed = 0; openChapterQuiz(selB.value, 0); };

    if (!quizBookData) return;
    const stu = getActiveStudent();
    const bestMap = getBookBestAssessments(stu, quizBookKey);
    selC.innerHTML = quizBookData.chapters.map((c, i) => {
      const best = bestMap[String(i)];
      const tag = best ? ` ✓ [${best.grade} • ${best.totalScore}/${best.maxScore}]` : "";
      return `<option value="${i}" ${i === quizChIdx ? "selected" : ""}>இயல் ${i + 1}: ${esc(c.title_ta)}${tag}</option>`;
    }).join("");
    selC.onchange = () => { quizSeed = 0; openChapterQuiz(quizBookKey, Number(selC.value)); };
  }

  function renderAssessmentPane() {
    const box = document.getElementById("assessContent");
    if (!box || !currentQuizPaper) return;

    const p = currentQuizPaper;
    const stu = getActiveStudent();
    const res = quizSubmittedResult;
    const pastAttempts = (stu.assessments || [])
      .filter((a) => String(a.bookKey) === String(p.bookKey) && Number(a.chapterIndex) === Number(p.chapterIndex))
      .slice()
      .reverse();

    let resultBannerHtml = "";
    if (res) {
      resultBannerHtml = `
        <div class="gkd-score-banner">
          <div style="display:flex;align-items:center;gap:14px;">
            <div class="gkd-grade-circle">${esc(res.grade)}</div>
            <div>
              <div style="font-size:0.78rem;color:#5eead4;font-weight:700;">தேர்வு மதிப்பீடு சேமிக்கப்பட்டது • ${esc(stu.name)} (${esc(stu.id)})</div>
              <h3 style="margin:2px 0;color:#fff;font-size:1.2rem;">மொத்த மதிப்பெண்: ${res.totalScore} / ${res.maxScore} (${res.percentage}%)</h3>
              <div style="font-size:0.84rem;color:#cbd5e1;">
                பகுதி அ (MCQ): <b>${res.partAScore} / 10</b> • பகுதி ஆ (எழுத்துப் பயிற்சி): <b>${res.partBScore} / 10</b> • நிலை: <b style="color:#fde68a;">${esc(res.gradeLabel)}</b>
              </div>
            </div>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button class="gkd-btn gkd-btn-indigo" id="btnRetakeQuiz">🔄 மீண்டும் தேர்வு எழுதுக</button>
            <button class="gkd-btn gkd-btn-gold" id="btnViewReportFromQuiz">📊 தேர்ச்சி அறிக்கை →</button>
          </div>
        </div>`;
    }

    const partAHtml = p.mcqs.map((q, qi) => {
      const review = res && res.mcqReview ? res.mcqReview[qi] : null;
      return `
        <div class="gkd-mcq-card" data-mcq-idx="${qi}">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px;">
            <span class="gkd-book-badge ug" style="margin:0;">வினா ${qi + 1} • ${esc(q.typeLabel)}</span>
            <span style="font-size:0.76rem;color:#fde68a;font-weight:700;">2 மதிப்பெண்கள்</span>
          </div>
          <div class="gkd-mcq-qtext">${esc(q.prompt)}</div>
          ${q.quote ? `<div class="gkd-mcq-quote">${esc(q.quote)}</div>` : ""}
          <div class="gkd-mcq-options">
            ${q.options.map((opt, oi) => {
              let cls = "";
              let checked = "";
              if (review) {
                if (oi === review.chosenIndex) checked = "checked";
                if (oi === q.correctIndex) cls = "correct";
                else if (oi === review.chosenIndex && !review.isCorrect) cls = "wrong";
              }
              return `
                <label class="gkd-mcq-opt ${cls}">
                  <input type="radio" name="mcq_${qi}" value="${oi}" ${checked} ${res ? "disabled" : ""}>
                  <span><b>${String.fromCharCode(65 + oi)}.</b> ${esc(opt)}</span>
                </label>`;
            }).join("")}
          </div>
          ${review ? `
            <div class="gkd-mcq-explain ${review.isCorrect ? "" : "wrong"}">
              <b>${review.isCorrect ? "✔ சரியான விடை! (+2 மதிப்பெண்கள்)" : "✘ தவறான விடை (0 மதிப்பெண்கள்)"}</b><br>
              ${esc(q.explain)}
            </div>` : ""}
        </div>`;
    }).join("");

    const partBHtml = p.partB.map((pb, pi) => {
      const savedAns = res && res.writtenPartB ? (pi === 0 ? res.writtenPartB.q1Answer : res.writtenPartB.q2Answer) : "";
      const savedSc = res && res.writtenPartB ? (pi === 0 ? res.writtenPartB.q1Score : res.writtenPartB.q2Score) : null;
      return `
        <div class="gkd-mcq-card">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px;">
            <span class="gkd-book-badge pg" style="margin:0;">${esc(pb.title)}</span>
            ${savedSc != null ? `<span class="gkd-toast">மதிப்பெண்: ${savedSc} / 5</span>` : `<span style="font-size:0.76rem;color:#fde68a;font-weight:700;">5 மதிப்பெண்கள்</span>`}
          </div>
          <div class="gkd-mcq-qtext">${esc(pb.prompt)}</div>
          <textarea id="txtPartB_${pi}" class="gkd-textarea" rows="4" ${res ? "readonly" : ""} placeholder="உங்கள் சுய சிந்தனை / அறவாழ்வுப் பயிற்சி விடையை இங்கே எழுதுக...">${esc(savedAns)}</textarea>
          <details style="margin-top:8px;font-size:0.8rem;color:#94a3b8;">
            <summary style="cursor:pointer;color:#5eead4;font-weight:700;">💡 பாட வழிகாட்டிக் குறிப்பைக் காண்க (Hint)</summary>
            <div style="margin-top:6px;padding:8px 10px;background:rgba(15,31,52,0.7);border-radius:8px;color:#cbd5e1;">${esc(pb.hint)}</div>
          </details>
          <div class="gkd-rubric-list">
            <div style="font-size:0.76rem;color:#fde68a;font-weight:700;">சுய மதிப்பீடு / ஆசிரியர் மதிப்பீட்டு அளவுகோல் (Rubric — மொத்தம் 5 மதிப்.):</div>
            ${pb.rubric.map((r, ri) => `
              <label class="gkd-rubric-item">
                <input type="checkbox" class="pb-rubric-${pi}" data-marks="${r.marks}" ${res ? "disabled" : ""}>
                <span>${esc(r.label)} <b>(+${r.marks})</b></span>
              </label>`).join("")}
            <div class="gkd-form-row" style="margin-top:4px;font-size:0.78rem;color:#94a3b8;">
              <label for="teacherOverride_${pi}">ஆசிரியர் நேரடி மதிப்பெண் (விருப்பத் தேர்வு):</label>
              <select id="teacherOverride_${pi}" class="gkd-select" style="padding:3px 8px;font-size:0.78rem;" ${res ? "disabled" : ""}>
                <option value="auto">சுய மதிப்பீடு (Rubric) பயன்படுத்து</option>
                <option value="5">5 / 5 (மிகச் சிறப்பு)</option>
                <option value="4">4 / 5 (நன்று)</option>
                <option value="3">3 / 5 (திருப்தி)</option>
                <option value="2">2 / 5 (மேம்படுத்தலாம்)</option>
                <option value="1">1 / 5 (தொடக்க முயற்சி)</option>
                <option value="0">0 / 5</option>
              </select>
            </div>
          </div>
        </div>`;
    }).join("");

    const historyHtml = pastAttempts.length ? `
      <div class="gkd-card-block" style="margin-top:16px;">
        <h4>📜 இவ்வியலின் கடந்த தேர்வுப் பதிவுகள் (${pastAttempts.length})</h4>
        <div style="overflow-x:auto;">
          <table class="gkd-cert-table">
            <thead>
              <tr><th>தேதி &amp; நேரம்</th><th>பகுதி அ (MCQ)</th><th>பகுதி ஆ (எழுத்து)</th><th>மொத்தம்</th><th>தரம்</th><th>ஆசிரியர் மதிப்பாய்வு</th></tr>
            </thead>
            <tbody>
              ${pastAttempts.map((a) => `
                <tr>
                  <td>${esc(formatTimestamp(a.timestamp))}</td>
                  <td>${a.partAScore} / 10</td>
                  <td>${a.partBScore} / 10</td>
                  <td><b>${a.totalScore} / ${a.maxScore} (${a.percentage}%)</b></td>
                  <td><span class="gkd-status-pill">${esc(a.grade)}</span></td>
                  <td>
                    <details>
                      <summary style="cursor:pointer;color:#5eead4;font-size:0.78rem;">விடை காண்க / திருத்து</summary>
                      <div style="margin-top:6px;font-size:0.78rem;color:#cbd5e1;max-width:340px;">
                        <div><b>வினா 1 (${a.writtenPartB ? a.writtenPartB.q1Score : 0}/5):</b> ${esc((a.writtenPartB && a.writtenPartB.q1Answer) || "(எழுதப்படவில்லை)")}</div>
                        <div style="margin-top:4px;"><b>வினா 2 (${a.writtenPartB ? a.writtenPartB.q2Score : 0}/5):</b> ${esc((a.writtenPartB && a.writtenPartB.q2Answer) || "(எழுதப்படவில்லை)")}</div>
                        <div class="gkd-form-row" style="margin-top:6px;">
                          <label>ஆசிரியர் Part B:</label>
                          <input type="number" min="0" max="10" value="${a.partBScore}" data-edit-attempt-score="${esc(a.id)}" class="gkd-input" style="width:66px;padding:3px 6px;font-size:0.78rem;">
                          <button class="gkd-btn gkd-btn-sm gkd-btn-gold" data-save-attempt-score="${esc(a.id)}">புதுப்பி</button>
                        </div>
                      </div>
                    </details>
                  </td>
                </tr>`).join("")}
            </tbody>
          </table>
        </div>
      </div>` : "";

    box.innerHTML = `
      <div class="gkd-quiz-shell">
        <div class="gkd-lesson-head">
          <div>
            <div style="font-size:0.78rem;color:#5eead4;font-weight:700;">${esc(p.bookTitle)} • இயல் ${p.chapterIndex + 1} மதிப்பீட்டுத் தேர்வு</div>
            <h2>${esc(p.chapterTitle)}</h2>
            <div style="font-size:0.82rem;color:#94a3b8;">மொத்த மதிப்பெண்கள்: 20 (பகுதி அ: 5×2 = 10 • பகுதி ஆ: 2×5 = 10) • மாணவர்: <b style="color:#fde68a;">${esc(stu.name)}</b></div>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button class="gkd-btn" id="btnQuizBackReader">← வகுப்பறைக்குத் திரும்பு</button>
          </div>
        </div>

        ${resultBannerHtml}

        <div class="gkd-quiz-section-title">
          <h3>பகுதி அ — பல்தேர்வு வினாக்கள் (Auto-Graded MCQs • 5 × 2 = 10 மதிப்பெண்கள்)</h3>
        </div>
        ${partAHtml}

        <div class="gkd-quiz-section-title">
          <h3>பகுதி ஆ — சுய விசாரணை &amp; 3D அறவாழ்வு எழுத்துப் பயிற்சி (2 × 5 = 10 மதிப்பெண்கள்)</h3>
        </div>
        ${partBHtml}

        ${!res ? `
          <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:16px;flex-wrap:wrap;">
            <button class="gkd-btn gkd-btn-primary" id="btnSubmitQuiz" style="padding:10px 22px;font-size:0.9rem;">✅ தேர்வைச் சமர்ப்பி &amp; மதிப்பீடு காண்க</button>
          </div>` : ""}

        ${historyHtml}
      </div>`;

    // Selection highlight on radio click
    box.querySelectorAll(".gkd-mcq-opt input[type='radio']").forEach((inp) => {
      inp.addEventListener("change", () => {
        const card = inp.closest(".gkd-mcq-card");
        if (!card) return;
        card.querySelectorAll(".gkd-mcq-opt").forEach((l) => l.classList.remove("selected"));
        const lbl = inp.closest(".gkd-mcq-opt");
        if (lbl) lbl.classList.add("selected");
      });
    });

    const bBack = document.getElementById("btnQuizBackReader");
    if (bBack) bBack.onclick = () => openBookInReader(p.bookKey, p.chapterIndex, 0);

    const bSubmit = document.getElementById("btnSubmitQuiz");
    if (bSubmit) bSubmit.onclick = gradeAndSaveCurrentQuiz;

    const bRetake = document.getElementById("btnRetakeQuiz");
    if (bRetake) {
      bRetake.onclick = () => {
        quizSeed += 1;
        quizSubmittedResult = null;
        currentQuizPaper = buildChapterAssessment(quizBookData, quizChIdx, quizSeed);
        renderAssessmentPane();
      };
    }

    const bRep = document.getElementById("btnViewReportFromQuiz");
    if (bRep) bRep.onclick = () => switchMainTab("paneProgress");

    box.querySelectorAll("[data-save-attempt-score]").forEach((btn) => {
      btn.onclick = () => {
        const aid = btn.dataset.saveAttemptScore;
        const inp = box.querySelector(`[data-edit-attempt-score="${aid}"]`);
        if (!inp) return;
        const newPb = Math.max(0, Math.min(10, Number(inp.value) || 0));
        mutateActiveStudent((s) => {
          const att = (s.assessments || []).find((x) => x.id === aid);
          if (att) {
            att.partBScore = newPb;
            att.totalScore = att.partAScore + newPb;
            att.percentage = Math.round((att.totalScore / att.maxScore) * 100);
            const gi = scoreToGrade(att.percentage);
            att.grade = gi.grade;
            att.gradeLabel = gi.label;
          }
        });
        populateQuizSelectors();
        renderAssessmentPane();
        renderShelf();
      };
    });
  }

  function gradeAndSaveCurrentQuiz() {
    if (!currentQuizPaper) return;
    const p = currentQuizPaper;

    // Grade Part A
    let partAScore = 0;
    const mcqReview = p.mcqs.map((q, qi) => {
      const checked = document.querySelector(`input[name="mcq_${qi}"]:checked`);
      const chosenIndex = checked ? Number(checked.value) : -1;
      const isCorrect = chosenIndex === q.correctIndex;
      if (isCorrect) partAScore += 2;
      return { chosenIndex, correctIndex: q.correctIndex, isCorrect };
    });

    // Grade Part B
    const partBScores = [0, 0];
    const partBAnswers = ["", ""];
    for (let pi = 0; pi < 2; pi++) {
      const ans = ((document.getElementById(`txtPartB_${pi}`) || {}).value || "").trim();
      partBAnswers[pi] = ans;
      const ov = (document.getElementById(`teacherOverride_${pi}`) || {}).value || "auto";
      if (ov !== "auto") {
        partBScores[pi] = Math.max(0, Math.min(5, Number(ov)));
      } else {
        let rub = 0;
        document.querySelectorAll(`.pb-rubric-${pi}:checked`).forEach((cb) => {
          rub += Number(cb.dataset.marks || 0);
        });
        // If written reflection is meaningful (>= 12 chars) and rubric not checked, award baseline 3/5; if blank, 0
        if (ans.length < 10) {
          partBScores[pi] = 0;
        } else if (rub > 0) {
          partBScores[pi] = Math.min(5, rub);
        } else {
          partBScores[pi] = ans.length >= 60 ? 4 : 3;
        }
      }
    }

    const partBScore = partBScores[0] + partBScores[1];
    const maxScore = (p.mcqs.length * 2) + 10;
    const totalScore = partAScore + partBScore;
    const percentage = Math.round((totalScore / maxScore) * 100);
    const gi = scoreToGrade(percentage);

    const record = {
      id: `att_${Date.now()}_${Math.floor(Math.random() * 1000)}`,
      bookKey: p.bookKey,
      bookTitle: p.bookTitle,
      chapterIndex: p.chapterIndex,
      chapterTitle: p.chapterTitle,
      partAScore,
      partBScore,
      totalScore,
      maxScore,
      percentage,
      grade: gi.grade,
      gradeLabel: gi.label,
      writtenPartB: {
        q1Prompt: p.partB[0].prompt,
        q1Answer: partBAnswers[0],
        q1Score: partBScores[0],
        q2Prompt: p.partB[1].prompt,
        q2Answer: partBAnswers[1],
        q2Score: partBScores[1],
      },
      mcqReview,
      timestamp: new Date().toISOString(),
    };

    mutateActiveStudent((s) => {
      if (!Array.isArray(s.assessments)) s.assessments = [];
      s.assessments.push(record);
    });

    quizSubmittedResult = record;
    populateQuizSelectors();
    renderAssessmentPane();
    renderShelf();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  /* =====================================================================
     TAB 5: STUDENT & CLASSROOM MANAGEMENT DASHBOARD (#paneProgress)
     ===================================================================== */
  function renderProgressPane() {
    const el = document.getElementById("progressPaneBody");
    if (!el || !CATALOG) return;

    const st = loadLmsState();
    const stu = getActiveStudent(st);
    const scopeBooks = CATALOG.books.filter((b) => dashShowAllBooks || PORTAL_MODE === "all" || b.portal === PORTAL_MODE);
    const m = computeStudentMetrics(stu, scopeBooks);
    const logoSrc = `${BASE}/assets/logo.png`;

    const rosterHtml = st.students.map((s) => {
      const sm = computeStudentMetrics(s, CATALOG.books);
      const isAct = s.id === stu.id;
      const isEditing = dashEditingStudentId === s.id;
      if (isEditing) {
        return `
          <div class="gkd-roster-card active-student">
            <div style="font-size:0.76rem;color:#fde68a;font-weight:700;">மாணவர் விவரம் திருத்தம்</div>
            <input id="editStuName" class="gkd-input" value="${esc(s.name)}" placeholder="மாணவர் பெயர்">
            <select id="editStuGrade" class="gkd-select">
              ${GRADE_OPTIONS.map((g) => `<option value="${esc(g)}" ${g === s.grade ? "selected" : ""}>${esc(g)}</option>`).join("")}
            </select>
            <input id="editStuId" class="gkd-input" value="${esc(s.id)}" placeholder="GKD-2026-XXXX">
            <div class="gkd-form-row">
              <button class="gkd-btn gkd-btn-sm gkd-btn-primary" id="btnConfirmEditStu">💾 சேமி</button>
              <button class="gkd-btn gkd-btn-sm" id="btnCancelEditStu">ரத்து</button>
            </div>
          </div>`;
      }
      return `
        <div class="gkd-roster-card ${isAct ? "active-student" : ""}">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
            <span class="gkd-student-id-tag">${esc(s.id)}</span>
            ${isAct ? `<span class="gkd-status-pill">★ செயலில் உள்ளவர்</span>` : ""}
          </div>
          <div style="font-weight:800;color:#fff;font-size:0.96rem;">${esc(s.name)}</div>
          <div style="font-size:0.78rem;color:#94a3b8;">${esc(s.grade)}</div>
          <div style="font-size:0.78rem;color:#cbd5e1;">
            ✅ ${sm.doneScope} பாடங்கள் • 📝 ${sm.chaptersAssessed} தேர்வுகள்${sm.avgQuizPct != null ? ` (${sm.avgQuizPct}% • ${sm.gradeInfo.grade})` : ""}
          </div>
          <div class="gkd-form-row" style="margin-top:4px;">
            ${!isAct ? `<button class="gkd-btn gkd-btn-sm gkd-btn-primary" data-switch-stu="${esc(s.id)}">தேர்ந்தெடு</button>` : ""}
            <button class="gkd-btn gkd-btn-sm" data-edit-stu="${esc(s.id)}">✎ திருத்து</button>
            ${st.students.length > 1 ? `<button class="gkd-btn gkd-btn-sm gkd-btn-danger" data-del-stu="${esc(s.id)}">நீக்கு</button>` : ""}
          </div>
        </div>`;
    }).join("");

    // Per-book visual mastery rows
    const masteryCardsHtml = scopeBooks.map((b) => {
      const done = b.has_json
        ? Object.keys(stu.completed || {}).filter((k) => k.startsWith(`b${b.key}:`)).length
        : 0;
      const pct = b.has_json && b.lessons > 0 ? Math.round((done / b.lessons) * 100) : 0;
      const bestMap = getBookBestAssessments(stu, b.key);
      const assessedChs = Object.values(bestMap);
      const avgB = assessedChs.length
        ? Math.round(assessedChs.reduce((s, a) => s + a.percentage, 0) / assessedChs.length)
        : null;
      const noteObj = stu.notes && stu.notes[String(b.key)];
      const hasNote = Boolean(noteObj && ((noteObj.text && noteObj.text.trim()) || (noteObj.bookmarks && noteObj.bookmarks.length)));
      return `
        <div class="gkd-mastery-card">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;">
            <div>
              <span class="gkd-book-badge ${b.tier === "UG" ? "ug" : (b.tier === "PG" ? "pg" : (b.tier === "PhD" ? "phd" : ""))}">${esc(b.tier_ta)}</span>
              <div style="font-weight:800;color:#fff;font-size:0.92rem;">${esc(b.title_ta)}</div>
            </div>
            <span style="font-size:0.78rem;color:#fde68a;font-weight:700;">${b.has_json ? `${pct}%` : "PDF நூல்"}</span>
          </div>
          ${b.has_json ? `<div class="gkd-prog-bar"><div class="gkd-prog-fill" style="width:${pct}%;"></div></div>` : ""}
          <div style="font-size:0.76rem;color:#cbd5e1;display:flex;gap:10px;flex-wrap:wrap;">
            ${b.has_json ? `<span>✅ பாடங்கள்: <b>${done}/${b.lessons}</b></span>` : `<span>📄 ${b.pages_color || 0} பக்கங்கள்</span>`}
            ${b.has_json ? `<span>📝 தேர்வு: <b>${assessedChs.length}/${b.chapters}</b>${avgB != null ? ` (${avgB}%)` : ""}</span>` : ""}
            ${hasNote ? `<span style="color:#5eead4;">🔖 குறிப்பு${noteObj.bookmarkPage ? ` (பக்.${esc(noteObj.bookmarkPage)})` : ""}</span>` : ""}
          </div>
          <div class="gkd-form-row">
            ${b.has_json ? `<button class="gkd-btn gkd-btn-sm gkd-btn-primary" data-dash-read="${esc(b.key)}">📖 படி</button>` : ""}
            ${b.has_json ? `<button class="gkd-btn gkd-btn-sm gkd-btn-indigo" data-dash-quiz="${esc(b.key)}">📝 தேர்வு</button>` : ""}
            ${b.pdf_color ? `<button class="gkd-btn gkd-btn-sm gkd-btn-gold" data-dash-pdf="${esc(b.key)}">📄 PDF</button>` : ""}
          </div>
        </div>`;
    }).join("");

    // Transcript table rows (only books with activity, or first 5 scoped if none yet)
    const activeTranscriptBooks = CATALOG.books.filter((b) => {
      const done = Object.keys(stu.completed || {}).filter((k) => k.startsWith(`b${b.key}:`)).length;
      const bestMap = getBookBestAssessments(stu, b.key);
      return done > 0 || Object.keys(bestMap).length > 0;
    });
    const transcriptRows = (activeTranscriptBooks.length ? activeTranscriptBooks : scopeBooks.slice(0, 5)).map((b) => {
      const done = Object.keys(stu.completed || {}).filter((k) => k.startsWith(`b${b.key}:`)).length;
      const bestMap = getBookBestAssessments(stu, b.key);
      const assessed = Object.values(bestMap);
      const avgB = assessed.length
        ? Math.round(assessed.reduce((s, a) => s + a.percentage, 0) / assessed.length)
        : null;
      const gB = avgB != null ? scoreToGrade(avgB).grade : (done > 0 ? "பயில்கிறார்" : "—");
      return `
        <tr>
          <td><b>${esc(b.tier_ta)}</b></td>
          <td>${esc(b.title_ta)} <span style="font-size:0.75rem;color:#64748b;">(${esc(b.title_en)})</span></td>
          <td>${done} / ${b.lessons}</td>
          <td>${assessed.length} / ${b.chapters}</td>
          <td>${avgB != null ? `${avgB}%` : "—"}</td>
          <td><span class="gkd-status-pill">${esc(gB)}</span></td>
        </tr>`;
    }).join("");

    const recentAssessments = (stu.assessments || []).slice(-6).reverse();

    el.innerHTML = `
      <!-- 0. Active Saved Study Plan — 1-Click Continue Reading -->
      ${(() => {
        try {
          const raw = JSON.parse(localStorage.getItem("vwa_custom_plans_v4") || "{}");
          const byStu = (raw && raw.byStudent) || {};
          const stuPlans = byStu[stu.id] || byStu["default"] || {};
          const planEntries = Object.values(stuPlans).sort((a, b) => String(b.updatedAt || "").localeCompare(String(a.updatedAt || "")));
          if (!planEntries.length) {
            return `<div class="gkd-card-block no-print" style="margin-bottom:16px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;">
              <div><h4 style="margin:0 0 4px;">🧭 Your Custom Study Plan</h4><div style="font-size:0.86rem;color:var(--ink-2,#64748b);">No custom study plan saved for ${esc(stu.name)} yet. Pick a Level (1–7) and choose Mandatory Core + Electives.</div></div>
              <a class="gkd-btn gkd-btn-primary gkd-btn-sm" href="${BASE}/study-plan/">Build Custom Study Plan →</a>
            </div>`;
          }
          const plan = planEntries[0];
          const allKeys = [...new Set([...(plan.mandatory || []).map(String), ...(plan.electives || []).map(String)])];
          const cards = allKeys.map((k) => {
            const b = CATALOG.books.find((x) => String(x.key) === k);
            if (!b) return "";
            const done = Object.keys(stu.completed || {}).filter((ck) => ck.startsWith(`b${k}:`)).length;
            const total = b.lessons || 49;
            return `<div style="padding:12px 14px;border-radius:10px;border:1px solid var(--border);background:var(--bg,#faf8f4);display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;">
              <div>
                <div style="font-weight:700;font-size:0.93rem;">${esc(b.title_ta)} <span style="font-size:0.78rem;font-weight:500;color:var(--ink-muted,#64748b);">(${done}/${total} lessons)</span></div>
                <div style="font-size:0.78rem;color:var(--ink-2,#64748b);">${esc((b.title_en || "").split("—")[0].trim())}</div>
              </div>
              <div style="display:flex;gap:6px;flex-wrap:wrap;">
                <a class="gkd-btn gkd-btn-sm gkd-btn-primary" href="${BASE}/reader/?book=${esc(k)}&ch=1">Continue Reading →</a>
                ${b.slug ? `<a class="gkd-btn gkd-btn-sm" href="${BASE}/books/${esc(b.slug)}/">Syllabus</a>` : ""}
              </div>
            </div>`;
          }).join("");
          return `<div class="gkd-card-block no-print" style="margin-bottom:16px;">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:12px;">
              <div>
                <h4 style="margin:0;">🧭 Saved Study Plan — Level ${esc(plan.level)}: ${esc(plan.rank || "")} (${esc(plan.color || "")})</h4>
                <div style="font-size:0.82rem;color:var(--ink-2,#64748b);">Quick resume for ${esc(stu.name)} • ${allKeys.length} planned books</div>
              </div>
              <a class="gkd-btn gkd-btn-sm" href="${BASE}/study-plan/?level=${esc(plan.level)}">Edit Study Plan</a>
            </div>
            <div style="display:grid;gap:8px;">${cards}</div>
          </div>`;
        } catch { return ""; }
      })()}

      <!-- 1. Multi-Student Classroom Roster Manager -->
      <div class="gkd-card-block no-print">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px;">
          <div>
            <h4 style="margin:0;">👨‍👩‍👧‍👦 மாணவர் &amp; வகுப்புப் பட்டியல் (Multi-Student &amp; Classroom Manager)</h4>
            <div style="font-size:0.78rem;color:#94a3b8;">பெற்றோர் / ஆசிரியர் பல மாணவர்களைச் சேர்த்து ஒவ்வொருவரின் முன்னேற்றம், தேர்வு, குறிப்புகளைத் தனித்தனியாக நிர்வகிக்கலாம்.</div>
          </div>
          ${dashToastMsg ? `<span class="gkd-toast">${esc(dashToastMsg)}</span>` : ""}
        </div>

        <div class="gkd-form-row" style="background:var(--bg-soft,rgba(15,31,52,0.7));padding:10px 12px;border-radius:11px;border:1px solid var(--border);margin-bottom:10px;">
          <input id="inpNewStuName" class="gkd-input" style="min-width:190px;flex:1;" placeholder="புதிய மாணவர் பெயர் (எ.கா. கார்த்திக்)">
          <select id="selNewStuGrade" class="gkd-select" style="max-width:260px;">
            ${GRADE_OPTIONS.map((g) => `<option value="${esc(g)}">${esc(g)}</option>`).join("")}
          </select>
          <input id="inpNewStuId" class="gkd-input" style="width:155px;" placeholder="ID (தானாக உருவாகும்)" value="${esc(generateStudentId(st.students))}">
          <button class="gkd-btn gkd-btn-primary" id="btnAddStudent">+ மாணவர் சேர்</button>
        </div>

        <div class="gkd-roster-grid">${rosterHtml}</div>
      </div>

      <!-- 2. Visual Mastery KPIs -->
      <div class="gkd-kpi-grid no-print">
        <div class="gkd-kpi-card">
          <b>${m.doneScope} / ${m.totalScopeLessons}</b>
          <span>நிறைவு பெற்ற பாடங்கள் (${m.lessonPct}%)</span>
        </div>
        <div class="gkd-kpi-card">
          <b>${m.chaptersAssessed}</b>
          <span>தேர்வு எழுதிய இயல்கள் (${m.totalAttempts} முயற்சிகள்)</span>
        </div>
        <div class="gkd-kpi-card">
          <b>${m.avgQuizPct != null ? `${m.avgQuizPct}%` : "—"}</b>
          <span>சராசரித் தேர்வு மதிப்பெண்</span>
        </div>
        <div class="gkd-kpi-card">
          <b>${m.gradeInfo ? `${m.gradeInfo.grade} (${m.gradeInfo.gpa.toFixed(1)})` : "—"}</b>
          <span>ஒட்டுமொத்தத் தரம் &amp; GPA</span>
        </div>
        <div class="gkd-kpi-card">
          <b>${m.notesBooksCount} நூல் • ${m.totalBookmarks}</b>
          <span>ஆய்வுக் குறிப்புகள் &amp; பக்க அடையாளங்கள்</span>
        </div>
      </div>

      <!-- 3. Teacher / Parent Management Tools (Remarks + JSON Export/Import + Print) -->
      <div class="gkd-card-block no-print">
        <h4>🧑‍🏫 ஆசிரியர் / பெற்றோர் மேலாண்மைக் கருவிகள் (Remarks • Backup • Official Print)</h4>
        <div style="margin-bottom:10px;">
          <label for="txtTeacherRemarks" style="display:block;font-size:0.8rem;color:#cbd5e1;margin-bottom:5px;">
            <b>${esc(stu.name)}</b> அவர்களுக்கான ஆசிரியர் / வழிகாட்டி கருத்துரை (மதிப்பெண் சான்றிதழில் அச்சாகும்):
          </label>
          <textarea id="txtTeacherRemarks" class="gkd-textarea" rows="3" placeholder="மாணவரின் ஒழுக்கம், 3D அறவாழ்வுப் பயிற்சி மற்றும் கல்வி முன்னேற்றம் குறித்த கருத்துரை...">${esc(stu.teacherRemarks || "")}</textarea>
        </div>
        <div class="gkd-form-row">
          <button class="gkd-btn gkd-btn-primary" id="btnSaveRemarks">💾 கருத்துரை சேமி</button>
          <button class="gkd-btn gkd-btn-gold" id="btnPrintReport">🖨️ மதிப்பெண் சான்றிதழ் &amp; பட்டயம் அச்சிடு</button>
          <button class="gkd-btn gkd-btn-indigo" id="btnExportJson">⬇ முழு தரவு ஏற்றுமதி (Export JSON)</button>
          <label class="gkd-btn" style="cursor:pointer;">
            ⬆ தரவு மீட்டெடுப்பு (Import JSON)
            <input type="file" id="inpImportJson" accept="application/json,.json" style="display:none;">
          </label>
        </div>
      </div>

      <!-- 4. Per-Book Visual Mastery Tracker -->
      <div class="gkd-card-block no-print">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px;">
          <h4 style="margin:0;">📈 நூல் வாரியான தேர்ச்சி முன்னேற்றம் (${scopeBooks.length} நூல்கள்)</h4>
          ${PORTAL_MODE !== "all" ? `
            <button class="gkd-btn gkd-btn-sm" id="btnToggleAllBooks">
              ${dashShowAllBooks ? "இப்பிரிவு நூல்கள் மட்டும் காண்க" : "அனைத்து 31 நூல்களையும் காண்க"}
            </button>` : ""}
        </div>
        <div class="gkd-mastery-grid">${masteryCardsHtml}</div>
      </div>

      <!-- 5. OFFICIAL PRINTABLE REPORT CARD / TRANSCRIPT & DHARMA COMPLETION CERTIFICATE -->
      <section class="gkd-report-card" id="printableReportCard">
        <div class="gkd-report-header">
          <div style="display:flex;align-items:center;gap:12px;">
            <img src="${esc(logoSrc)}" alt="குரு குல தேசம்" style="width:54px;height:54px;border-radius:50%;border:2px solid #fbbf24;object-fit:cover;">
            <div>
              <div style="font-size:0.78rem;color:#5eead4;font-weight:700;">குரு குல தேசம் • திறந்த இணையப் பள்ளி, கல்லூரி &amp; பல்கலைக்கழகம்</div>
              <h2 style="margin:2px 0;color:#fde68a;font-size:1.3rem;">அதிகாரப்பூர்வ கல்வித் தேர்ச்சி அறிக்கை &amp; அறநெறிச் சான்றிதழ்</h2>
              <div style="font-size:0.8rem;color:#94a3b8;">Official Academic Transcript, Report Card &amp; Dharma Completion Certificate</div>
            </div>
          </div>
          <div style="text-align:right;font-size:0.82rem;">
            <div><span class="gkd-student-id-tag">${esc(stu.id)}</span></div>
            <div style="margin-top:4px;">தேதி: <b>${esc(todayIso())}</b></div>
          </div>
        </div>

        <div class="gkd-kpi-grid" style="margin-bottom:14px;">
          <div class="gkd-kpi-card">
            <span style="display:block;">மாணவர் பெயர் (Student Name)</span>
            <b style="font-size:1.08rem;">${esc(stu.name)}</b>
          </div>
          <div class="gkd-kpi-card">
            <span style="display:block;">வகுப்பு / பிரிவு (Grade / Program)</span>
            <b style="font-size:0.95rem;">${esc(stu.grade)}</b>
          </div>
          <div class="gkd-kpi-card">
            <span style="display:block;">நிறைவு பாடங்கள் &amp; தேர்வுகள்</span>
            <b style="font-size:1.05rem;">${m.doneScope} பாடங்கள் • ${m.chaptersAssessed} இயல்கள்</b>
          </div>
          <div class="gkd-kpi-card">
            <span style="display:block;">சராசரி &amp; தரம் (GPA)</span>
            <b style="font-size:1.08rem;">${m.avgQuizPct != null ? `${m.avgQuizPct}% • ${m.gradeInfo.grade} (${m.gradeInfo.gpa.toFixed(1)})` : "பயில்கிறார்"}</b>
          </div>
        </div>

        <h4 style="margin:12px 0 8px;color:#fde68a;">பாடநூல் தேர்ச்சிப் பட்டியல் (Course Mastery Transcript)</h4>
        <div style="overflow-x:auto;margin-bottom:14px;">
          <table class="gkd-cert-table">
            <thead>
              <tr><th>நிலை</th><th>பாடநூல்</th><th>பாடங்கள்</th><th>தேர்வு இயல்கள்</th><th>சராசரி</th><th>தரம்</th></tr>
            </thead>
            <tbody>${transcriptRows}</tbody>
          </table>
        </div>

        ${recentAssessments.length ? `
          <h4 style="margin:12px 0 8px;color:#fde68a;">சமீபத்திய இயல் தேர்வு மதிப்பெண்கள் (Recent Assessments)</h4>
          <div style="overflow-x:auto;margin-bottom:14px;">
            <table class="gkd-cert-table">
              <thead>
                <tr><th>நூல் &amp; இயல்</th><th>பகுதி அ</th><th>பகுதி ஆ</th><th>மொத்தம்</th><th>தரம்</th><th>தேதி</th></tr>
              </thead>
              <tbody>
                ${recentAssessments.map((a) => `
                  <tr>
                    <td><b>${esc(a.bookTitle)}</b> — இயல் ${a.chapterIndex + 1}: ${esc(a.chapterTitle)}</td>
                    <td>${a.partAScore}/10</td>
                    <td>${a.partBScore}/10</td>
                    <td><b>${a.totalScore}/${a.maxScore} (${a.percentage}%)</b></td>
                    <td><span class="gkd-status-pill">${esc(a.grade)}</span></td>
                    <td>${esc((a.timestamp || "").slice(0, 10))}</td>
                  </tr>`).join("")}
              </tbody>
            </table>
          </div>` : ""}

        <div class="gkd-card-block" style="margin-bottom:14px;">
          <h4>ஆசிரியர் / பெற்றோர் கருத்துரை (Teacher / Mentor Remarks)</h4>
          <p style="margin:0;">${esc(stu.teacherRemarks || "மாணவர் இல்லறம், தர்மம், பக்தி, ஞானம் ஆகிய நான்கு நெறிகளிலும் 3D அறவாழ்வுப் பயிற்சியுடன் சிறப்பாகக் கல்வி பயின்று வருகிறார்.")}</p>
        </div>

        <div style="text-align:center;padding:12px;border:1px dashed rgba(251,191,36,0.45);border-radius:12px;">
          <div style="font-size:0.86rem;font-weight:700;color:#fde68a;">✦ அறநெறிப் பட்டயச் சான்று (Dharma Study Declaration) ✦</div>
          <p style="margin:6px 0 0;font-size:0.86rem;">
            <b>${esc(stu.name)}</b> (${esc(stu.id)}) அவர்கள் குரு குல தேசம் திறந்த இணையக் கல்வி அமைப்பில்
            <b>${m.doneScope}</b> பாடங்களை நிறைவு செய்து, <b>${m.chaptersAssessed}</b> இயல் தேர்வுகளில் பங்கேற்று
            வேத–தமிழ் அறக் கல்வியில் சிறந்து விளங்குகிறார் என இதன் மூலம் சான்றளிக்கப்படுகிறது.
          </p>
        </div>

        <div class="gkd-sign-row">
          <div class="gkd-sign-box">ஆசிரியர் / பெற்றோர் கையொப்பம்<br>(Teacher / Parent Signature)</div>
          <div class="gkd-sign-box">மாணவர் கையொப்பம்<br>(Student Signature)</div>
          <div class="gkd-sign-box">குரு குல தேசம் — ஆச்சாரியர் முத்திரை<br>(gurukuladesam.org • Dharma Learning Sanctuary)</div>
        </div>
      </section>`;

    // Bind Dashboard actions
    document.getElementById("btnAddStudent").onclick = () => {
      const name = (document.getElementById("inpNewStuName") || {}).value.trim();
      const grade = (document.getElementById("selNewStuGrade") || {}).value;
      const customId = (document.getElementById("inpNewStuId") || {}).value.trim();
      if (!name) {
        dashToastMsg = "⚠ தயவுசெய்து மாணவர் பெயரை உள்ளிடவும்.";
        renderProgressPane();
        return;
      }
      const cur = loadLmsState();
      const id = customId && !cur.students.some((s) => s.id === customId) ? customId : generateStudentId(cur.students);
      const added = normalizeStudent({ id, name, grade, enrolledDate: todayIso() }, cur.students);
      cur.students.push(added);
      cur.activeStudentId = added.id;
      saveLmsState(cur);
      dashToastMsg = `✓ "${added.name}" (${added.id}) சேர்க்கப்பட்டார்!`;
      onStudentChanged();
    };

    el.querySelectorAll("[data-switch-stu]").forEach((btn) => {
      btn.onclick = () => {
        const cur = loadLmsState();
        cur.activeStudentId = btn.dataset.switchStu;
        saveLmsState(cur);
        dashEditingStudentId = null;
        dashToastMsg = "✓ மாணவர் மாற்றப்பட்டார்.";
        onStudentChanged();
      };
    });

    el.querySelectorAll("[data-edit-stu]").forEach((btn) => {
      btn.onclick = () => {
        dashEditingStudentId = btn.dataset.editStu;
        renderProgressPane();
      };
    });

    const bConfEdit = document.getElementById("btnConfirmEditStu");
    if (bConfEdit) {
      bConfEdit.onclick = () => {
        const cur = loadLmsState();
        const target = cur.students.find((s) => s.id === dashEditingStudentId);
        if (target) {
          const newName = (document.getElementById("editStuName") || {}).value.trim();
          const newGrade = (document.getElementById("editStuGrade") || {}).value;
          const newId = (document.getElementById("editStuId") || {}).value.trim();
          if (newName) target.name = newName;
          if (newGrade) target.grade = newGrade;
          if (newId && (newId === target.id || !cur.students.some((s) => s.id === newId))) {
            if (cur.activeStudentId === target.id) cur.activeStudentId = newId;
            target.id = newId;
          }
          saveLmsState(cur);
        }
        dashEditingStudentId = null;
        dashToastMsg = "✓ மாணவர் விவரம் புதுப்பிக்கப்பட்டது.";
        onStudentChanged();
      };
    }
    const bCancEdit = document.getElementById("btnCancelEditStu");
    if (bCancEdit) bCancEdit.onclick = () => { dashEditingStudentId = null; renderProgressPane(); };

    el.querySelectorAll("[data-del-stu]").forEach((btn) => {
      btn.onclick = () => {
        const cur = loadLmsState();
        if (cur.students.length <= 1) return;
        cur.students = cur.students.filter((s) => s.id !== btn.dataset.delStu);
        if (!cur.students.some((s) => s.id === cur.activeStudentId)) {
          cur.activeStudentId = cur.students[0].id;
        }
        saveLmsState(cur);
        dashToastMsg = "✓ மாணவர் நீக்கப்பட்டார்.";
        onStudentChanged();
      };
    });

    document.getElementById("btnSaveRemarks").onclick = () => {
      const rem = (document.getElementById("txtTeacherRemarks") || {}).value.trim();
      mutateActiveStudent((s) => { s.teacherRemarks = rem; });
      dashToastMsg = "✓ ஆசிரியர் கருத்துரை சேமிக்கப்பட்டது.";
      renderProgressPane();
    };

    document.getElementById("btnPrintReport").onclick = () => window.print();

    document.getElementById("btnExportJson").onclick = () => {
      const payload = {
        exportedAt: new Date().toISOString(),
        platform: "Guru Kula Desam Open School, College & University LMS",
        data: loadLmsState(),
      };
      const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `gkd-lms-backup-${todayIso()}.json`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      dashToastMsg = "✓ முழு LMS தரவு JSON கோப்பாகப் பதிவிறக்கப்பட்டது.";
      renderProgressPane();
    };

    const inpImp = document.getElementById("inpImportJson");
    if (inpImp) {
      inpImp.onchange = (ev) => {
        const file = ev.target.files && ev.target.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = () => {
          try {
            const raw = JSON.parse(String(reader.result || "{}"));
            const incoming = raw.data && raw.data.students ? raw.data : (raw.students ? raw : null);
            if (!incoming || !Array.isArray(incoming.students) || !incoming.students.length) {
              throw new Error("Invalid format");
            }
            const cleaned = {
              version: 2,
              activeStudentId: incoming.activeStudentId || incoming.students[0].id,
              students: incoming.students.map((s) => normalizeStudent(s, incoming.students)),
            };
            if (!cleaned.students.some((s) => s.id === cleaned.activeStudentId)) {
              cleaned.activeStudentId = cleaned.students[0].id;
            }
            saveLmsState(cleaned);
            dashToastMsg = `✓ ${cleaned.students.length} மாணவர் தரவுகள் வெற்றிகரமாக மீட்டெடுக்கப்பட்டன!`;
            onStudentChanged();
          } catch {
            dashToastMsg = "⚠ செல்லுபடியாகும் GKD LMS JSON கோப்பைத் தேர்ந்தெடுக்கவும்.";
            renderProgressPane();
          }
        };
        reader.readAsText(file);
      };
    }

    const bTogAll = document.getElementById("btnToggleAllBooks");
    if (bTogAll) {
      bTogAll.onclick = () => {
        dashShowAllBooks = !dashShowAllBooks;
        renderProgressPane();
      };
    }

    el.querySelectorAll("[data-dash-read]").forEach((b) => {
      b.onclick = () => openBookInReader(b.dataset.dashRead, 0, 0);
    });
    el.querySelectorAll("[data-dash-quiz]").forEach((b) => {
      b.onclick = () => openChapterQuiz(b.dataset.dashQuiz, 0);
    });
    el.querySelectorAll("[data-dash-pdf]").forEach((b) => {
      b.onclick = () => openPdfViewer(b.dataset.dashPdf, "color");
    });
  }

  /* =====================================================================
     TAB 6: CERTIFICATION TRACKS
     ===================================================================== */
  function renderCertTracksPane() {
    const el = document.getElementById("certTracksBody");
    if (!el || !CERT_TRACKS) return;
    el.innerHTML = `
      <div class="gkd-card-block">
        <h4>${esc(CERT_TRACKS.title_ta)}</h4>
        <p style="margin:0 0 12px;color:#cbd5e1;font-size:0.88rem;">${esc(CERT_TRACKS.subtitle_ta)}</p>
        <div style="overflow-x:auto;">
          <table class="gkd-cert-table">
            <thead>
              <tr><th>பிரிவு (Tier)</th><th>பாடத் தலைப்பு (Subject)</th><th>நோக்கம் &amp; வாழ்வாதாரத் திறன் (Scope)</th><th>நிலை (Status)</th></tr>
            </thead>
            <tbody>
              ${CERT_TRACKS.tracks.map((t) => `
                <tr>
                  <td><b>${esc(t.tier_ta)}</b></td>
                  <td><b style="color:#fde68a;">${esc(t.subject_ta)}</b><br><span style="font-size:0.76rem;color:#94a3b8;">${esc(t.subject_en)}</span></td>
                  <td>${esc(t.scope_ta)}</td>
                  <td><span class="gkd-status-pill">${esc(t.status_ta)}</span></td>
                </tr>`).join("")}
            </tbody>
          </table>
        </div>
      </div>`;
  }

  /* =====================================================================
     INITIALIZATION
     ===================================================================== */
  async function init() {
    document.querySelectorAll(".gkd-u-tab").forEach((btn) => {
      btn.addEventListener("click", () => switchMainTab(btn.dataset.tab));
    });
    document.querySelectorAll(".gkd-u-pill").forEach((pill) => {
      pill.addEventListener("click", () => {
        document.querySelectorAll(".gkd-u-pill").forEach((p) => p.classList.remove("active"));
        pill.classList.add("active");
        activeSubFilter = pill.dataset.filter || "all";
        shelfPage = 1;
        renderShelf();
      });
    });
    const search = document.getElementById("booksSearch");
    if (search) {
      search.addEventListener("input", () => {
        searchQuery = search.value.trim();
        shelfPage = 1;
        renderShelf();
      });
    }
    const btnRebuild = document.getElementById("btnRebuildQuiz");
    if (btnRebuild) {
      btnRebuild.addEventListener("click", () => {
        if (!quizBookData) return;
        quizSeed += 1;
        quizSubmittedResult = null;
        currentQuizPaper = buildChapterAssessment(quizBookData, quizChIdx, quizSeed);
        renderAssessmentPane();
      });
    }
    document.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape" && pdfExpanded) {
        pdfExpanded = false;
        renderPdfViewerPane();
        return;
      }
      // Keyboard Left/Right navigation in Web Book Reader (when not typing in a form field)
      const tag = ev.target && ev.target.tagName ? ev.target.tagName.toUpperCase() : "";
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      const readerPane = document.getElementById("paneReader");
      if (!readerPane || !readerPane.classList.contains("active") || !curBookData) return;
      if (ev.key === "ArrowLeft") {
        if (curReaderMode === "lesson") {
          stepLesson(-1);
        } else if (curChIdx > 0) {
          curChIdx -= 1; curLesIdx = 0; populateReaderSelectors(); renderLesson(); syncReaderUrl();
        }
      } else if (ev.key === "ArrowRight") {
        if (curReaderMode === "lesson") {
          stepLesson(1);
        } else if (curChIdx < curBookData.chapters.length - 1) {
          curChIdx += 1; curLesIdx = 0; populateReaderSelectors(); renderLesson(); syncReaderUrl();
        }
      }
    });
    document.addEventListener("fullscreenchange", () => {
      const bFs = document.getElementById("btnPdfFullscreen");
      if (bFs) {
        const isFs = Boolean(document.fullscreenElement) || pdfExpanded;
        bFs.textContent = isFs ? "✕ முழுத்திரை மூடு" : "⛶ முழுத்திரை";
      }
    });

    CATALOG = await fetchUnifiedJson("catalog.json", `?v=${Date.now()}`, true);
    const certRev = encodeURIComponent((CATALOG && CATALOG.revision) || Date.now());
    CERT_TRACKS = await fetchUnifiedJson("certification_tracks.json", `?v=${certRev}`, false);
    CHAPTER_PDFS = (await fetchUnifiedJson("chapter_pdfs.json", `?v=${certRev}`, false)) || {};
    const saData = await fetchUnifiedJson("scroll_atlases.json", `?v=${certRev}`, false);
    SCROLL_ATLASES = (saData && saData.books) || {};
    const baData = await fetchUnifiedJson("book_audio.json", `?v=${certRev}`, false);
    BOOK_AUDIO = (baData && baData.books) || {};
    const bvData = await fetchUnifiedJson("book_videos.json", `?v=${certRev}`, false);
    BOOK_VIDEOS = (bvData && bvData.books) || {};
    if (!CATALOG) {
      const grid = document.getElementById("booksShelfGrid");
      if (grid) grid.innerHTML = `<div class="gkd-card-block">நூலகப் பட்டியலை ஏற்ற இயலவில்லை. பக்கத்தைப் புதுப்பிக்கவும்.</div>`;
      return;
    }

    renderRevisionBadge();
    renderActiveStudentStrip();
    renderShelf();

    // Auto-prepare default reader/quiz/pdf selections
    const firstReadable = CATALOG.books.find((b) => b.has_json && (PORTAL_MODE === "all" || b.portal === PORTAL_MODE))
      || CATALOG.books.find((b) => b.has_json);
    if (firstReadable) {
      curBookKey = String(firstReadable.key);
      quizBookKey = String(firstReadable.key);
      populateReaderSelectors();
    }
    const firstScoped = CATALOG.books.find((b) => PORTAL_MODE === "all" || b.portal === PORTAL_MODE) || CATALOG.books[0];
    if (firstScoped) {
      pdfBookKey = String(firstScoped.key);
    }

    // Deep-link URL query parameters support (?book=6&ch=2&lesson=1&mode=chapter|lesson)
    const params = new URLSearchParams(window.location.search);
    if (params.get("pdf")) {
      openPdfViewer(params.get("pdf"), params.get("edition") || "color");
    } else if (params.get("quiz")) {
      const qChRaw = Number(params.get("ch") || 1);
      openChapterQuiz(params.get("quiz"), qChRaw > 0 ? qChRaw - 1 : 0);
    } else if (params.get("book")) {
      const chParam = params.get("ch");
      const chIdx = chParam != null ? Math.max(0, Number(chParam) - 1) : 0;
      let lesIdx = 0;
      if (params.get("lesson") != null) {
        lesIdx = Math.max(0, Number(params.get("lesson")) - 1);
      } else if (params.get("les") != null) {
        lesIdx = Math.max(0, Number(params.get("les")));
      }
      const modeParam = params.get("mode") === "lesson" ? "lesson" : "chapter";
      const scrollId = (modeParam === "chapter" && params.get("lesson") != null) ? `wbLessonCard-${lesIdx}` : null;
      openBookInReader(params.get("book"), chIdx, lesIdx, modeParam, scrollId);
    }
    // Expose clean bridge API for Vedic Wisdom Academy v3 companion module
    window.GKD_PORTAL_API = {
      switchMainTab,
      openBookInReader,
      openPdfViewer,
      openChapterQuiz,
      getCatalog: () => CATALOG,
      getBookData: () => curBookData,
      getBookAudio: () => BOOK_AUDIO,
      getBookVideos: () => BOOK_VIDEOS,
      getActiveStudent: () => getActiveStudent(),
      loadLmsState: () => loadLmsState(),
      saveLmsState: (s) => saveLmsState(s),
      mutateActiveStudent: (fn) => mutateActiveStudent(fn),
      renderActiveStudentStrip: () => renderActiveStudentStrip(),
      renderProgressPane: () => renderProgressPane(),
      getCurrentContext: () => {
        const chapters = (curBookData && Array.isArray(curBookData.chapters)) ? curBookData.chapters : [];
        const ch = chapters[curChIdx] || null;
        const les = ch && ch.lessons ? ch.lessons[curLesIdx] : null;
        const catMeta = CATALOG && CATALOG.books ? CATALOG.books.find((b) => String(b.key) === String(curBookKey)) : null;
        const mapLesson = (l, idx, chNum) => ({
          num: l.num || `${chNum}.${idx + 1}`,
          code: l.code || "",
          title_en: l.title_en || "",
          title_ta: l.title_ta || "",
          verse_ta: l.verse_ta || "",
          translit: l.translit || "",
          meaning: l.meaning || "",
          key_takeaway: l.key_takeaway || "",
          story_title: l.story_title || "",
          story_moral: l.story_moral || "",
          activity: l.activity || "",
          duty_3ds: l.duty_3ds || null,
          questions: l.questions || null,
          question_answers: l.question_answers || null,
        });
        const activeChNum = (ch && ch.num) || (curChIdx + 1);
        const chapterLessons = ch && Array.isArray(ch.lessons)
          ? ch.lessons.map((l, idx) => mapLesson(l, idx, activeChNum))
          : [];
        const allChapters = chapters.map((c, idx) => {
          const cNum = c.num || (idx + 1);
          return {
            index: idx,
            num: cNum,
            title_en: c.title_en || "",
            title_ta: c.title_ta || "",
            intro: c.intro || "",
            learning_outcomes: Array.isArray(c.learning_outcomes) ? c.learning_outcomes : [],
            tracker_items: Array.isArray(c.tracker_items) ? c.tracker_items : [],
            lessons: Array.isArray(c.lessons) ? c.lessons.map((l, li) => mapLesson(l, li, cNum)) : [],
          };
        });
        return {
          bookKey: curBookKey,
          bookTitleTa: (catMeta && catMeta.title_ta) || (curBookData && curBookData.title_ta) || "",
          bookTitleEn: (catMeta && catMeta.title_en) || (curBookData && curBookData.title_en) || "",
          chapterIndex: curChIdx,
          chapterNumber: activeChNum,
          chapterTitleTa: (ch && ch.title_ta) || "",
          chapterTitleEn: (ch && ch.title_en) || "",
          chapterIntro: (ch && ch.intro) || "",
          learningOutcomes: (ch && Array.isArray(ch.learning_outcomes)) ? ch.learning_outcomes : [],
          trackerItems: (ch && Array.isArray(ch.tracker_items)) ? ch.tracker_items : [],
          chapterLessons,
          allChapters,
          heroImage: (ch && ch.hero_image) || "",
          lesson: les || null,
        };
      },
    };
    const refreshLangViews = () => {
      const l = getCurLang();
      const doRender = () => {
        if (curBookData && document.getElementById("readerContent")) {
          populateReaderSelectors();
          renderLesson();
        }
        if (document.getElementById("pdfViewerBody") && document.getElementById("panePdfViewer") && document.getElementById("panePdfViewer").classList.contains("active")) renderPdfViewerPane();
        window.dispatchEvent(new CustomEvent("gkd:book-prose-ready", { detail: { lang: l, bookKey: curBookKey } }));
      };
      Promise.all([
        (l === "hi" || l === "te") ? ensureBooksI18n(l) : Promise.resolve({}),
        (curBookKey && l !== "ta") ? ensureBookProseI18n(curBookKey, l) : Promise.resolve({}),
      ]).then(doRender);
    };
    window.addEventListener("vwa:lang-changed", refreshLangViews);
    window.addEventListener("vwa:i18n-ready", refreshLangViews);
    if (getCurLang() !== "ta") {
      ensureBooksI18n(getCurLang()).then(refreshLangViews);
    }
    window.dispatchEvent(new CustomEvent("gkd:portal-ready", { detail: { catalog: CATALOG } }));
  }

  document.addEventListener("DOMContentLoaded", init);
})();
