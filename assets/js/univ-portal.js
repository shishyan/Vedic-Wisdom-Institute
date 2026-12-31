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
  const ACADEMIC_KEYS = new Set(["A", "B", "C", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"]);
  function isAcademicBook(bookKey, bookData, catMeta) {
    const k = String(bookKey || (bookData && bookData.key) || (catMeta && catMeta.key) || "").trim();
    if (ACADEMIC_KEYS.has(k)) return true;
    const portal = (catMeta && catMeta.portal) || (bookData && bookData.portal) || "";
    const tier = (catMeta && catMeta.tier) || (bookData && bookData.tier) || "";
    if (portal === "school" || tier === "Pre-School" || tier === "School") return true;
    return false;
  }
  window.GKD_IS_ACADEMIC_BOOK = isAcademicBook;

  const TAMIL_CHAR_RE = /[\u0B80-\u0BFF]/;
  const LATIN_CHAR_RE = /[A-Za-z]/;
  function cleanMixedText(raw, lang) {
    if (raw == null || raw === "") return "";
    let s = String(raw).trim();
    const l = lang || getCurLang();
    if (l !== "ta" && TAMIL_CHAR_RE.test(s) && LATIN_CHAR_RE.test(s)) {
      // Split bilingual "Tamil — English" or "Tamil (English)" strings so non-Tamil readers see clean prose
      const parts = s.split(/\s*[—–|]\s*/);
      const nonTamil = parts.filter((p) => p && !TAMIL_CHAR_RE.test(p));
      if (nonTamil.length) {
        s = nonTamil.join(" — ").trim();
      } else {
        // Strip parenthetical Tamil runs
        s = s.replace(/\s*\([^)]*[\u0B80-\u0BFF][^)]*\)/g, "").trim();
      }
    } else if (l === "ta" && TAMIL_CHAR_RE.test(s) && LATIN_CHAR_RE.test(s)) {
      const parts = s.split(/\s*[—–]\s*/);
      const tamilOnly = parts.filter((p) => p && TAMIL_CHAR_RE.test(p));
      if (tamilOnly.length && parts.length === 2 && !TAMIL_CHAR_RE.test(parts[1])) {
        s = tamilOnly[0].trim();
      }
    }
    return s;
  }
  window.GKD_CLEAN_MIXED_TEXT = cleanMixedText;

  function pickFieldLang(obj, baseField) {
    if (!obj) return "";
    const l = getCurLang();
    const direct = obj[`${baseField}_${l}`];
    if (direct && String(direct).trim()) return cleanMixedText(direct, l);
    const enVal = obj[`${baseField}_en`] || "";
    const taVal = obj[`${baseField}_ta`] || "";
    if (l === "ta") return cleanMixedText(taVal || enVal, "ta");
    if (l === "hi" || l === "te") {
      const tr = t(enVal || taVal, taVal || enVal, obj[`${baseField}_hi`], obj[`${baseField}_te`]);
      return cleanMixedText(tr || enVal || taVal, l);
    }
    return cleanMixedText(enVal || taVal, "en");
  }
  window.GKD_PICK_FIELD_LANG = pickFieldLang;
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
    if (l === "ta" || !curBookKey) return cleanMixedText(str, l);
    const tbl = BOOK_PROSE_I18N[`${l}:${curBookKey}`];
    if (tbl) {
      const hk = hashProseKey(str);
      if (tbl[hk]) return cleanMixedText(tbl[hk], l);
      if (tbl[str]) return cleanMixedText(tbl[str], l);
      const norm = str.replace(/\s+/g, " ").trim();
      if (tbl[norm]) return cleanMixedText(tbl[norm], l);
    }
    // Check global books i18n dictionary for hi/te before returning cleaned text
    if (l === "hi" || l === "te") {
      const bTbl = BOOKS_I18N_CACHE[l];
      const cleanedEn = cleanMixedText(str, "en");
      if (bTbl && bTbl[cleanedEn]) return bTbl[cleanedEn];
      return cleanedEn;
    }
    return cleanMixedText(str, l);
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
    const numKey = Number(bookKey);
    if (Number.isInteger(numKey) && numKey >= 80 && numKey <= 98) {
      bookKey = "1";
    }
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
        const bTitle = pickFieldLang(b, "title").split("—")[0].trim() || b.title_en || b.title_ta;
        const label = getCurLang() === "ta" ? `${b.tier_ta} — ${b.title_ta}` : `${t("Book", "நூல்", "पुस्तक", "పుస్తకం")} ${b.key} — ${bTitle}`;
        return `<option value="${esc(b.key)}" ${String(b.key) === curBookKey ? "selected" : ""}>${esc(label)}</option>`;
      }).join("")}</optgroup>`;
    }).join("");
    selBook.onchange = () => openBookInReader(selBook.value, 0, 0, curReaderMode);

    if (!curBookData) return;
    if (selCh) {
      selCh.innerHTML = curBookData.chapters.map((c, i) => {
        const cTitle = pickFieldLang(c, "title") || `${t("Chapter", "இயல்", "अध्याय", "అధ్యాయం")} ${i + 1}`;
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
        const lTitle = pickFieldLang(l, "title") || `${i + 1}`;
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

  function renderLessonArticleHtml(les, lesIdx, stu, isAcademic) {
    const sts = les.sacred_text_study || {};
    const curL = getCurLang();
    const verseTa = sts.stanzas_ta || les.verse_ta || "";
    const verseEn = sts.stanzas_en || les.translit || "";
    const verseTrad = sts.tradition_ta || les.source || "";
    const wordList = Array.isArray(sts.word_by_word) ? sts.word_by_word : [];
    const expoParas = Array.isArray(les.exposition_paragraphs) ? les.exposition_paragraphs : [];
    const schSections = Array.isArray(les.scholarly_reading) ? les.scholarly_reading : [];
    const storyParas = Array.isArray(les.story_paragraphs) ? les.story_paragraphs : [];
    const leadTitle = pickFieldLang(les, "title") || les.title_en || les.title_ta || "";
    // Strict high-level language purity: NEVER inject Tamil subtitles when viewing in Hindi, Telugu, or English on non-academic books
    const subTitle = (isAcademic && curL === "ta" && les.title_en && les.title_en !== leadTitle) ? les.title_en : "";
    const lesImg1 = les.image ? `${BASE}/assets/chapters/${esc(String(les.image).replace(/\.[^.]+$/, ".jpg"))}` : "";

    // Deduplicate narrative paragraphs (Epics & Sacred Lives often store identical prose in exposition_paragraphs and story_paragraphs)
    const seenParas = new Set();
    const dedupParas = (arr) => arr.filter((p) => {
      const norm = String(p || "").replace(/\s+/g, " ").trim().slice(0, 140);
      if (!norm || seenParas.has(norm)) return false;
      seenParas.add(norm);
      return true;
    });

    // Clean, pure reading layout for ALL non-academic books (Epics, Puranas, Sacred Lives, Advanced, Research, Vedic Wisdom Series)
    if (!isAcademic) {
      const mainParas = dedupParas(storyParas.length ? storyParas : expoParas);
      const extraExpo = dedupParas(storyParas.length ? expoParas : []);
      const showVerseMain = curL === "ta" ? verseTa : (verseEn || "");
      const showMeaning = les.meaning && !seenParas.has(String(les.meaning).replace(/\s+/g, " ").trim().slice(0, 140)) ? les.meaning : "";
      const cleanSections = schSections.filter((sec) => {
        const h = String(sec.heading_ta || "").toLowerCase();
        return !/7w|question|quiz|worksheet|activity|homework/i.test(h);
      });

      return `
        <article class="gkd-web-lesson gkd-pure-book-section" id="wbLessonCard-${lesIdx}">
          <header class="gkd-web-lesson-head">
            <h3>${esc(leadTitle)}</h3>
            ${les.source ? `<div class="gkd-web-meta">${esc(cleanMixedText(les.source, curL))}</div>` : ""}
          </header>

          ${lesImg1 ? `
            <figure class="gkd-web-figure">
              <img src="${lesImg1}" alt="${esc(leadTitle)}" loading="lazy" onerror="this.closest('figure').style.display='none'">
            </figure>` : ""}

          ${showVerseMain ? `
            <blockquote class="gkd-web-verse">
              <div class="gkd-web-verse-main">${esc(cleanMixedText(showVerseMain, curL))}</div>
              ${curL === "ta" && verseEn ? `<div class="gkd-web-verse-alt">${esc(verseEn)}</div>` : ""}
            </blockquote>` : ""}

          ${mainParas.length ? `
            <div class="gkd-web-section gkd-pure-prose">
              ${mainParas.map((p) => `<p>${esc(trProse(p))}</p>`).join("")}
            </div>` : ""}

          ${showMeaning ? `
            <div class="gkd-web-section gkd-pure-prose">
              <p>${esc(trProse(showMeaning))}</p>
            </div>` : ""}

          ${extraExpo.length ? `
            <div class="gkd-web-section gkd-pure-prose">
              ${extraExpo.map((p) => `<p>${esc(trProse(p))}</p>`).join("")}
            </div>` : ""}

          ${cleanSections.length ? `
            <div class="gkd-web-section gkd-pure-prose">
              ${cleanSections.map((sec) => {
                const secParas = dedupParas(sec.paragraphs || []);
                if (!secParas.length) return "";
                return `<div class="gkd-web-subsec">
                  ${sec.heading_ta ? `<h5>${esc(trProse(sec.heading_ta))}</h5>` : ""}
                  ${secParas.map((p) => `<p>${esc(trProse(p))}</p>`).join("")}
                </div>`;
              }).join("")}
            </div>` : ""}

          ${(les.story_moral || les.key_takeaway) ? `
            <p class="gkd-web-moral"><em>${esc(trProse(les.story_moral || les.key_takeaway))}</em></p>` : ""}
        </article>`;
    }

    // Academic curriculum layout (strictly for K-12 Pre-School & School books A–C, 1–12)
    const qOrder = [
      ["what", t("What?", "என்ன?", "क्या?", "ఏమిటి?")],
      ["how", t("How?", "எப்படி?", "कैसे?", "ఎలా?")],
      ["who", t("Who?", "யார்?", "कौन?", "ఎవరు?")],
      ["when", t("When?", "எப்போது?", "कब?", "ఎప్పుడు?")],
      ["where", t("Where?", "எங்கே?", "कहाँ?", "ఎక్కడ?")],
      ["why", t("Why?", "ஏன்?", "क्यों?", "ఎందుకు?")],
      ["while", t("While?", "எப்பொழுது?", "किस समय?", "ఎప్పుడు?")],
    ];
    const qs = les.questions || {};
    const ans = les.question_answers || {};
    const hasAnyQa = qOrder.some(([k]) => qs[k] || ans[k]);
    const d3 = les.duty_3ds || {};
    const has3d = Boolean(d3.kadamai || d3.kattuppadu || d3.kanniyam);
    const showVerse = curL === "ta" ? verseTa : (verseEn || verseTa);

    return `
      <article class="gkd-web-lesson" id="wbLessonCard-${lesIdx}">
        <header class="gkd-web-lesson-head">
          <div class="gkd-web-lesson-kicker">${t(`Lesson ${les.code}`, `பாடம் ${les.code}`, `पाठ ${les.code}`, `పాఠం ${les.code}`)}</div>
          <h3>${esc(leadTitle)}</h3>
          ${subTitle ? `<div class="gkd-web-lesson-sub">${esc(subTitle)}</div>` : ""}
        </header>

        ${lesImg1 ? `
          <figure class="gkd-web-figure">
            <img src="${lesImg1}" alt="${esc(leadTitle)}" loading="lazy" onerror="this.closest('figure').style.display='none'">
          </figure>` : ""}

        ${showVerse ? `
          <blockquote class="gkd-web-verse">
            ${verseTrad ? `<div class="gkd-web-verse-src">${esc(trProse(verseTrad))}</div>` : ""}
            <div class="gkd-web-verse-main">${esc(cleanMixedText(showVerse, curL))}</div>
            ${curL === "ta" && verseEn ? `<div class="gkd-web-verse-alt">${esc(verseEn)}</div>` : ""}
          </blockquote>` : ""}

        ${les.meaning ? `
          <div class="gkd-web-section">
            <h4>${t("Meaning", "பொருள்", "अर्थ", "అర్థం")}</h4>
            <p>${esc(trProse(les.meaning))}</p>
          </div>` : ""}

        ${(les.padavurai || wordList.length) ? `
          <div class="gkd-web-section">
            <h4>${t("Key Terms", "சொல் பொருள்", "मुख्य शब्द", "ముఖ్య పదాలు")}</h4>
            ${les.padavurai ? `<p>${esc(trProse(les.padavurai))}</p>` : ""}
            ${wordList.length ? `<ul class="gkd-web-list">${wordList.map((w) => `<li>${esc(trProse(w))}</li>`).join("")}</ul>` : ""}
          </div>` : ""}

        ${expoParas.length ? `
          <div class="gkd-web-section">
            <h4>${t("Explanation", "விளக்கம்", "व्याख्या", "వివరణ")}</h4>
            ${expoParas.map((p) => `<p>${esc(trProse(p))}</p>`).join("")}
            ${sts.deep_commentary ? `<p class="gkd-web-note">${esc(trProse(sts.deep_commentary))}</p>` : ""}
          </div>` : ""}

        ${schSections.length ? `
          <div class="gkd-web-section">
            ${schSections.map((sec) => `
              <div class="gkd-web-subsec">
                ${sec.heading_ta ? `<h5>${esc(trProse(sec.heading_ta))}</h5>` : ""}
                ${(sec.paragraphs || []).map((p) => `<p>${esc(trProse(p))}</p>`).join("")}
                ${sec.callout_ta ? `<p class="gkd-web-note">${esc(trProse(sec.callout_ta))}</p>` : ""}
              </div>`).join("")}
          </div>` : ""}

        ${storyParas.length ? `
          <div class="gkd-web-section gkd-web-story">
            <h4>${esc(trProse(les.story_title) || t("Story", "கதை", "कथा", "కథ"))}</h4>
            ${les.story_source ? `<div class="gkd-web-meta">${t("Source:", "மூலம்:", "स्रोत:", "మూలం:")} ${esc(trProse(les.story_source))}</div>` : ""}
            ${storyParas.map((p) => `<p>${esc(trProse(p))}</p>`).join("")}
            ${les.story_moral ? `<p class="gkd-web-moral"><strong>${t("Moral:", "நீதி:", "शिक्षा:", "నీతి:")}</strong> ${esc(trProse(les.story_moral))}</p>` : ""}
          </div>` : ""}

        ${has3d ? `
          <div class="gkd-web-section">
            <h4>${t("Living Dharma", "அறவாழ்வு நெறி", "धर्म आचरण", "ధర్మ ఆచరణ")}</h4>
            <ul class="gkd-web-list">
              ${d3.kadamai ? `<li><strong>${t("Duty:", "கடமை:", "कर्तव्य:", "కర్తవ్యం:")}</strong> ${esc(trProse(d3.kadamai))}</li>` : ""}
              ${d3.kanniyam ? `<li><strong>${t("Dignity:", "கண்ணியம்:", "गरिमा:", "గౌరవం:")}</strong> ${esc(trProse(d3.kanniyam))}</li>` : ""}
              ${d3.kattuppadu ? `<li><strong>${t("Discipline:", "கட்டுப்பாடு:", "अनुशासन:", "క్రమశిక్షణ:")}</strong> ${esc(trProse(d3.kattuppadu))}</li>` : ""}
            </ul>
          </div>` : ""}

        ${(les.activity || les.key_takeaway || les.parent_note) ? `
          <div class="gkd-web-takeaway">
            ${les.key_takeaway ? `<p><strong>${t("Key Takeaway:", "மையக் கருத்து:", "मुख्य संदेश:", "ముఖ్య అంశం:")}</strong> ${esc(trProse(les.key_takeaway))}</p>` : ""}
            ${les.activity ? `<p><strong>${t("Practice:", "பயிற்சி:", "अभ्यास:", "అభ్యాసం:")}</strong> ${esc(trProse(les.activity))}</p>` : ""}
            ${les.parent_note ? `<p><strong>${t("Reflection:", "சிந்தனை:", "चिंतन:", "ఆలోచన:")}</strong> ${esc(trProse(les.parent_note))}</p>` : ""}
          </div>` : ""}

        ${hasAnyQa ? `
          <details class="gkd-web-qa" data-qa-group="${lesIdx}">
            <summary>${t("Reflection Questions & Answers", "சிந்தனை வினாக்கள் & விடைகள்", "चिंतन प्रश्नोत्तर", "ఆలోచనా ప్రశ్నోత్తరాలు")}</summary>
            <div class="gkd-web-qa-body">
              ${qOrder.map(([k, lbl]) => {
                if (!qs[k] && !ans[k]) return "";
                return `<div class="gkd-web-qa-item">
                  <div class="gkd-web-qa-q"><strong>${lbl}:</strong> ${esc(trProse(qs[k]) || "")}</div>
                  ${ans[k] ? `<div class="gkd-web-qa-a">${esc(trProse(ans[k]))}</div>` : ""}
                </div>`;
              }).join("")}
            </div>
          </details>` : ""}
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
    const isAcademic = isAcademicBook(curBookKey, curBookData, catMeta);
    const totalChapters = chapters.length;
    const curL = getCurLang();

    // Hide academic-only slim bar clutter on non-academic books
    document.body.classList.toggle("gkd-pure-reading-book", !isAcademic);
    const starPill = document.getElementById("vwaSlimStarPill");
    if (starPill) starPill.style.display = isAcademic ? "" : "none";
    const quizTopBtn = document.getElementById("btnTopbarQuiz");
    if (quizTopBtn) quizTopBtn.style.display = isAcademic ? "" : "none";

    // Auto-record reading progress in scalable Library Progress Tracker
    const bookDisplayTitle = pickFieldLang(catMeta, "title") || pickFieldLang(curBookData, "title") || curBookData.title_en || curBookData.title_ta;
    const bookShortTitle = bookDisplayTitle.split("—")[0].trim() || bookDisplayTitle;
    if (window.GKD_PROGRESS && window.GKD_PROGRESS.recordProgress) {
      window.GKD_PROGRESS.recordProgress({
        bookKey: String(curBookKey),
        slug: catMeta.slug || curBookData.slug || "",
        title: bookShortTitle,
        currentChapter: curChIdx + 1,
        totalChapters: totalChapters,
        url: `${location.pathname}?book=${encodeURIComponent(curBookKey)}&ch=${curChIdx + 1}&view=web`,
      });
    }

    const isPrevCh = curChIdx > 0;
    const isNextCh = curChIdx < totalChapters - 1;
    const isPrevLes = curLesIdx > 0 || curChIdx > 0;
    const isNextLes = curLesIdx < lessons.length - 1 || curChIdx < totalChapters - 1;
    const chDisplayTitle = pickFieldLang(ch, "title") || `${t("Chapter", "இயல்", "अध्याय", "అధ్యాయం")} ${curChIdx + 1}`;
    const readPct = totalChapters > 0 ? Math.round(((curChIdx + 1) / totalChapters) * 100) : 0;

    // Clean Top & Bottom Single-Row Navigation (Chapter Navigation)
    const renderNavBar = (pos) => {
      const prevId = pos === "top" ? (curReaderMode === "chapter" ? "btnTopPrevCh" : "btnTopPrevLes") : (curReaderMode === "chapter" ? "btnBotPrevCh" : "btnBotPrevLes");
      const nextId = pos === "top" ? (curReaderMode === "chapter" ? "btnTopNextCh" : "btnTopNextLes") : (curReaderMode === "chapter" ? "btnBotNextCh" : "btnBotNextLes");
      const canPrev = curReaderMode === "chapter" ? isPrevCh : isPrevLes;
      const canNext = curReaderMode === "chapter" ? isNextCh : isNextLes;
      const prevLbl = curReaderMode === "chapter" ? t("Previous Chapter", "முந்தைய இயல்", "पिछला अध्याय", "మునుపటి అధ్యాయం") : t("Previous Section", "முந்தைய பகுதி", "पिछला खंड", "మునుపటి విభాగం");
      const nextLbl = curReaderMode === "chapter" ? t("Next Chapter", "அடுத்த இயல்", "अगला अध्याय", "తదుపరి అధ్యాయం") : t("Next Section", "அடுத்த பகுதி", "अगला खंड", "తదుపరి విభాగం");
      const midLbl = curReaderMode === "chapter"
        ? `${t("Chapter", "இயல்", "अध्याय", "అధ్యాయం")} ${curChIdx + 1} / ${totalChapters}`
        : `${curLesIdx + 1} / ${lessons.length} · ${t("Ch.", "இயல்", "अ.", "అ.")} ${curChIdx + 1}`;
      return `
        <nav class="gkd-web-nav no-print" aria-label="${pos === "top" ? "Top" : "Bottom"} Chapter Navigation">
          <button type="button" class="gkd-web-nav-btn" id="${prevId}" ${canPrev ? "" : "disabled"}>← ${prevLbl}</button>
          <span class="gkd-web-nav-pos">${midLbl}</span>
          <button type="button" class="gkd-web-nav-btn is-primary" id="${nextId}" ${canNext ? "" : "disabled"}>${nextLbl} →</button>
        </nav>`;
    };

    const mainArticlesHtml = curReaderMode === "chapter"
      ? lessons.map((les, li) => renderLessonArticleHtml(les, li, stu, isAcademic)).join("")
      : (activeLes ? renderLessonArticleHtml(activeLes, curLesIdx, stu, isAcademic) : "");

    const isChDone = window.GKD_PROGRESS && window.GKD_PROGRESS.isBookCompleted
      ? window.GKD_PROGRESS.isBookCompleted(String(curBookKey))
      : false;

    // Right-Side Sticky Chapters & Sections Navigator (easy switching without chapter dropdown)
    const rightRailHtml = `
      <aside class="gkd-web-rail no-print" aria-label="${t("Chapters & Sections", "இயல்கள் & பாடங்கள்", "अध्याय एवं खंड", "అధ్యాయాలు & విభాగాలు")}">
        <div class="gkd-web-rail-head">
          <div class="gkd-web-rail-title">${t("Chapters & Sections", "இயல்கள் & பாடங்கள்", "अध्याय एवं खंड", "అధ్యాయాలు & విభాగాలు")}</div>
          <span class="gkd-web-rail-count">${totalChapters} ${t("Ch.", "இயல்", "अ.", "అ.")}</span>
        </div>
        <div class="gkd-web-rail-list">
          ${chapters.map((c, ci) => {
            const isActCh = ci === curChIdx;
            const cTitle = pickFieldLang(c, "title") || `${t("Chapter", "இயல்", "अध्याय", "అధ్యాయం")} ${ci + 1}`;
            const cLes = c.lessons || [];
            return `
              <div class="gkd-web-rail-group${isActCh ? " is-active" : ""}">
                <button type="button" class="gkd-web-rail-ch${isActCh ? " active" : ""}" data-toc-ch="${ci}">
                  <span class="gkd-web-rail-num">${ci + 1}</span>
                  <span class="gkd-web-rail-lbl">${esc(cTitle)}</span>
                </button>
                ${isActCh && cLes.length ? `
                  <div class="gkd-web-rail-secs">
                    ${cLes.map((l, li) => {
                      const sTitle = pickFieldLang(l, "title") || `${t("Section", "பகுதி")} ${li + 1}`;
                      return `<button type="button" class="gkd-web-rail-sec${li === curLesIdx && curReaderMode === "lesson" ? " active" : ""}" data-jump-les="${li}">
                        <span class="gkd-web-rail-code">${esc(l.code || `${ci + 1}.${li + 1}`)}</span>
                        <span>${esc(sTitle)}</span>
                      </button>`;
                    }).join("")}
                  </div>` : ""}
              </div>`;
          }).join("")}
        </div>
      </aside>`;

    box.innerHTML = `
      <div class="gkd-web-sheet-wrap">
        <div class="gkd-web-shell">
          <div class="gkd-web-sheet${isAcademic ? "" : " gkd-pure-book-sheet"}">
            ${renderNavBar("top")}

            ${curChIdx === 0 ? `
            <header class="gkd-web-book-cover">
              <div class="gkd-web-book-thumb">
                <img src="${BASE}/assets/covers/${esc(curL)}/book_${esc(curBookKey)}_${esc(curL)}.jpg?v=15.0" alt="${esc(bookShortTitle)}" loading="eager" onerror="if(!this.dataset.fb1){this.dataset.fb1='1';this.src='${BASE}/assets/covers/en/book_${esc(curBookKey)}_en.jpg?v=15.0';}else if(!this.dataset.fb2&&'${esc(curBookData.cover_image || "")}'){this.dataset.fb2='1';this.src='${BASE}/assets/chapters/${esc(String(curBookData.cover_image || "").replace(/\.[^.]+$/, ".jpg"))}';}else{this.closest('.gkd-web-book-thumb').style.display='none';}">
              </div>
              <div class="gkd-web-book-meta">
                <div class="gkd-web-book-inst">${t("Guru Kula Desam · Duty. Dignity. Discipline. Divinity.", "குரு குல தேசம் · கடமை. கண்ணியம். கட்டுப்பாடு. காருண்யம்.", "गुरु कुल देशम · कर्तव्य. कीर्ति. कर्मनिष्ठा. करुणा.", "గురు కుల దేశం · కర్తవ్యం. కీర్తి. క్రమశిక్షణ. కారుణ్యం.")}</div>
                <h1 class="gkd-web-book-title">${esc(bookShortTitle)}</h1>
                ${curBookData.sources_line ? `<p class="gkd-web-book-src">${esc(trProse(curBookData.sources_line))}</p>` : ""}
              </div>
            </header>` : ""}

            <header class="gkd-web-ch-head">
              <div class="gkd-web-ch-kicker">${t("Chapter", "இயல்", "अध्याय", "అధ్యాయం")} ${curChIdx + 1} · ${esc(bookShortTitle)}</div>
              <h2>${esc(chDisplayTitle)}</h2>
              ${ch.hero_image ? `<figure class="gkd-web-figure"><img src="${BASE}/assets/chapters/${esc(ch.hero_image.replace(/\.[^.]+$/, ".jpg"))}" alt="${esc(chDisplayTitle)}" loading="lazy" onerror="this.closest('figure').style.display='none'"></figure>` : ""}
              ${ch.intro ? `<p class="gkd-web-ch-intro">${esc(trProse(ch.intro))}</p>` : ""}
            </header>

            <div class="gkd-web-lessons">
              ${mainArticlesHtml}
            </div>

            ${renderNavBar("bottom")}

            <div class="gkd-web-sheet-foot no-print">
              ${isAcademic
                ? `<button type="button" class="gkd-web-subtle-btn" id="btnEndChapterQuiz">${t("Take Chapter Quiz", "இயல் தேர்வு எழுதுக", "अध्याय प्रश्नोत्तरी", "అధ్యాయ క్విజ్")}</button>`
                : `<button type="button" class="gkd-web-subtle-btn is-guru-btn" id="btnAskGuruClarity">🧘 ${t("Need clarity? Ask an AI Guru", "விளக்கம் வேண்டுமா? AI குருவிடம் கேளுங்கள்", "स्पष्टता चाहिए? AI गुरु से पूछें", "స్పష్టత కావాలా? AI గురువును అడగండి")}</button>
                   <button type="button" class="gkd-web-subtle-btn" id="btnMarkBookDone">${isChDone ? "✓ " + t("Completed", "படித்து முடித்தேன்", "पूर्ण", "పూర్తయింది") : "★ " + t("Mark Book Read", "படித்ததாகக் குறிக்க", "पठित चिह्नित करें", "చదివినట్లు గుర్తించు")} (${readPct}%)</button>`}
              <button type="button" class="gkd-web-subtle-btn" onclick="window.print()">${t("Print Chapter", "அச்சிடு", "प्रिंट करें", "ప్రింట్")}</button>
            </div>
          </div>

          ${rightRailHtml}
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
    bindClick("btnAskGuruClarity", () => {
      const q = `Please help me understand "${chDisplayTitle}" from "${bookShortTitle}" clearly.`;
      if (window.GKD_TEACHER && window.GKD_TEACHER.ask) {
        window.GKD_TEACHER.ask(q);
      } else if (window.GKD_OPEN_GURU) {
        window.GKD_OPEN_GURU();
      } else {
        window.location.href = `${BASE}/gurus/?q=${encodeURIComponent(q)}`;
      }
    });
    bindClick("btnMarkBookDone", () => {
      if (window.GKD_PROGRESS && window.GKD_PROGRESS.markCompleted) {
        window.GKD_PROGRESS.markCompleted(String(curBookKey), {
          slug: catMeta.slug || curBookData.slug || "",
          title: bookShortTitle,
          totalChapters: totalChapters,
          url: `${location.pathname}?book=${encodeURIComponent(curBookKey)}&ch=${totalChapters}&view=web`,
        });
        renderLesson();
      }
    });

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
