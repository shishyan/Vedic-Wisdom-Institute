/**
 * Guru Kula Desam — 4-Mode Studio Reader (v26.0)
 * Clean, distraction-free modes:
 *   1. book  — Book Reader (Swipeable 2-Page/1-Page Flipbook · Auto-Zoom-to-Fit · Zero Vertical Scrollbar · True Fullscreen)
 *   2. web   — Web Reader (Clean Single-Column PDF-Like Page · Top & Bottom Navigation)
 *   3. audio — Audio Tutorial (Studio Audio Player, Speed Controls, Auto-Next, Synced Transcript)
 *   4. video — Video Tutorial (1080p Classroom Video or Synced Illustrated Classroom + Playlist)
 */
(() => {
  "use strict";

  const VALID_VIEWS = ["book", "web", "audio", "video"];
  let currentView = "book";
  let bookPages = [];
  let pageIdx = 0;
  let singlePage = window.innerWidth < 960;
  let fbAutoFit = true; // Auto zoom in/out per page so text fits with ZERO vertical scrollbar
  let fbZoom = 100; // Manual zoom override (60..185) when fbAutoFit is false
  let fbFullscreen = false;
  let fbTurning = false;
  let fbBuilt = null;
  let fbCtx = null;
  let activeLesIdx = 0;
  let audioSpeed = 1.0;
  let audioAutoNext = true;
  let swipeStartX = null;
  let resizeTimer = null;

  const esc = (s) =>
    String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

  function getLang() {
    const l = document.documentElement.dataset.lang || "en";
    return (l === "ta" || l === "hi" || l === "te") ? l : "en";
  }
  function isTa() {
    return getLang() === "ta";
  }
  function trP(s) {
    if (s == null || s === "") return "";
    return window.GKD_TR_PROSE ? window.GKD_TR_PROSE(s) : String(s);
  }
  function t(en, ta, hi, te) {
    const l = getLang();
    if (l === "ta") return ta || en;
    if (l === "hi" || l === "te") {
      if (l === "hi" && hi) return hi;
      if (l === "te" && te) return te;
      const bTbl = window.__GKD_BOOKS_I18N__ && window.__GKD_BOOKS_I18N__[l];
      if (bTbl && bTbl[en]) return bTbl[en];
      if (window.VWA_TR) return window.VWA_TR(en, ta, hi, te);
    }
    return en;
  }
  function getBase() {
    return (window.GKD_PORTAL_BASE || window.VWA_ROOT || "..").replace(/\/+$/, "");
  }
  function getApi() {
    return window.GKD_PORTAL_API || null;
  }
  function getCtx() {
    const api = getApi();
    if (!api || !api.getCurrentContext) return null;
    return api.getCurrentContext();
  }

  function ensureStage() {
    let stage = document.getElementById("gkdModeStage");
    if (!stage) {
      const wrap = document.querySelector("#vwaStudioShell .gkd-u-wrap");
      if (!wrap) return null;
      stage = document.createElement("section");
      stage.id = "gkdModeStage";
      stage.style.display = "none";
      wrap.appendChild(stage);
    }
    return stage;
  }

  function syncUrlView(view) {
    try {
      const p = new URLSearchParams(location.search);
      p.set("view", view);
      history.replaceState(null, "", `${location.pathname}?${p.toString()}`);
    } catch {}
  }

  function syncPillUI(view) {
    document.querySelectorAll("[data-reader-view]").forEach((btn) => {
      const active = btn.dataset.readerView === view;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-pressed", String(active));
    });
  }

  /* ======================================================================
     LMS CHAPTER PROGRESS HELPERS & UNIVERSAL ASSESSMENT POPUP MODAL
     ====================================================================== */
  function getChapterProgress(ctx) {
    const lessons = (ctx && ctx.chapterLessons) || [];
    const total = lessons.length || 1;
    let done = 0;
    const api = getApi();
    const stu = api && api.getActiveStudent ? api.getActiveStudent() : null;
    const completed = (stu && stu.completed) || {};
    lessons.forEach((l, i) => {
      const code = l.code || `${ctx.bookKey}-${ctx.chapterNumber}-${i + 1}`;
      const k1 = `${ctx.bookKey}:${code}`;
      const k2 = `${ctx.bookKey}:ch${ctx.chapterNumber}:l${i + 1}`;
      if (completed[k1] || completed[k2] || completed[code]) done++;
    });
    const chKey = `${ctx.bookKey}:ch${ctx.chapterNumber}:assessed`;
    const assessed = Boolean(completed[chKey] || (stu && stu.chapterAssessments && stu.chapterAssessments[chKey]));
    if (assessed && done < total) done = total;
    const pct = Math.min(100, Math.round((done / total) * 100));
    return { done, total, pct, assessed };
  }

  function markChapterCompleteInLms(ctx, scorePct) {
    const api = getApi();
    if (!api || !api.mutateActiveStudent) return;
    const lessons = (ctx && ctx.chapterLessons) || [];
    const today = new Date().toISOString().slice(0, 10);
    const chKey = `${ctx.bookKey}:ch${ctx.chapterNumber}:assessed`;
    api.mutateActiveStudent((s) => {
      if (!s.completed) s.completed = {};
      if (!s.chapterAssessments) s.chapterAssessments = {};
      lessons.forEach((l, i) => {
        const code = l.code || `${ctx.bookKey}-${ctx.chapterNumber}-${i + 1}`;
        s.completed[`${ctx.bookKey}:${code}`] = today;
        s.completed[`${ctx.bookKey}:ch${ctx.chapterNumber}:l${i + 1}`] = today;
      });
      s.completed[chKey] = today;
      s.chapterAssessments[chKey] = { date: today, score: scorePct, chapter: ctx.chapterNumber, book: ctx.bookKey };
    });
    // Refresh slim bar star counter & any active views
    const starPill = document.getElementById("vwaSlimStarPill");
    if (starPill) {
      starPill.textContent = `✓ Ch.${ctx.chapterNumber}: ${lessons.length}/${lessons.length} (100%)`;
    }
    if (window.GKD_CELEBRATE && window.GKD_CELEBRATE.showAwardToast) {
      window.GKD_CELEBRATE.showAwardToast({
        icon: "✦",
        kicker: t("Chapter Completed", "இயல் நிறைவுற்றது"),
        title: `${t("Chapter", "இயல்")} ${ctx.chapterNumber}: ${t(ctx.chapterTitleEn, ctx.chapterTitleTa)}`,
        subtitle: `${t("Assessment score", "மதிப்பீட்டு மதிப்பெண்")}: ${scorePct}%`,
        starsText: "✓ 100%",
      });
    }
  }

  function renderProgressStripHtml(ctx) {
    const prog = getChapterProgress(ctx);
    const hasNextCh = ctx && ctx.allChapters && ctx.chapterIndex < ctx.allChapters.length - 1;
    return `
      <div class="gkd-progress-strip no-print" data-progress-strip="1">
        <div style="display:flex;align-items:center;gap:10px;min-width:210px;">
          <strong style="font-size:0.84rem;color:#0F766E;">
            ${prog.assessed ? "✓ " + t("Chapter Completed", "இயல் நிறைவு") : t(`Chapter ${ctx.chapterNumber} Progress`, `இயல் ${ctx.chapterNumber} முன்னேற்றம்`)}
          </strong>
          <span style="font-size:0.78rem;color:#475569;font-weight:700;">${prog.done}/${prog.total} (${prog.pct}%)</span>
        </div>
        <div class="gkd-progress-track" aria-label="Chapter completion progress">
          <div class="gkd-progress-fill" style="width:${prog.pct}%;"></div>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <button type="button" class="vwa-btn vwa-btn-sm vwa-btn-outline" data-open-ch-assess="1">
            ✦ ${prog.assessed ? t("Retake Assessment", "மதிப்பீடு மீண்டும்") : t("Take Assessment & Complete", "மதிப்பீடு முடித்து நிறைவு செய்க")}
          </button>
          ${
            hasNextCh
              ? `<button type="button" class="vwa-btn vwa-btn-sm vwa-btn-gold" data-jump-next-ch="1">${t("Next Chapter", "அடுத்த இயல்")} →</button>`
              : ""
          }
        </div>
      </div>`;
  }

  function bindProgressStrip(container, ctx) {
    if (!container) return;
    container.querySelectorAll("[data-open-ch-assess]").forEach((btn) => {
      btn.onclick = () => openChapterAssessmentModal(ctx);
    });
    container.querySelectorAll("[data-jump-next-ch]").forEach((btn) => {
      btn.onclick = () => {
        const api = getApi();
        if (api && api.openBookInReader && ctx && ctx.allChapters && ctx.chapterIndex < ctx.allChapters.length - 1) {
          api.openBookInReader(ctx.bookKey, ctx.chapterIndex + 1, 0, "chapter");
        }
      };
    });
  }

  function openChapterAssessmentModal(ctx) {
    if (!ctx) return;
    const old = document.getElementById("gkdAssessOverlay");
    if (old) old.remove();

    const lessons = (ctx.chapterLessons || []).slice(0, 4);
    const questions = lessons.map((les, idx) => {
      const correctText = (les.key_takeaway || les.story_moral || les.meaning || les.title_en || "").slice(0, 140);
      const other1 = lessons[(idx + 1) % Math.max(1, lessons.length)];
      const other2 = lessons[(idx + 2) % Math.max(1, lessons.length)];
      const dist1 =
        other1 && other1 !== les
          ? (other1.key_takeaway || other1.meaning || other1.title_en || "Focusing only on outward speed without calm awareness").slice(0, 130)
          : "Acting hastily without reflection or kindness";
      const dist2 =
        other2 && other2 !== les && other2 !== other1
          ? (other2.key_takeaway || other2.meaning || other2.title_en || "Setting aside daily discipline when convenient").slice(0, 130)
          : "Forgetting gratitude toward parents, teachers, and nature";
      const opts = [
        { text: correctText || `Practice ${les.title_en} sincerely in daily life`, ok: true },
        { text: dist1, ok: false },
        { text: dist2, ok: false },
      ];
      // Deterministic gentle shuffle by index
      const rot = idx % opts.length;
      const ordered = opts.slice(rot).concat(opts.slice(0, rot));
      return {
        prompt: `${t("Lesson", "பாடம்")} ${les.num}: ${t("Which essence best reflects", "எது இப்பாடத்தின் மையக் கருத்தைச் சிறப்பாக உணர்த்துகிறது")} "${t(les.title_en, les.title_ta || les.title_en)}"?`,
        options: ordered,
      };
    });

    const overlay = document.createElement("div");
    overlay.id = "gkdAssessOverlay";
    overlay.className = "gkd-assess-overlay";
    overlay.innerHTML = `
      <div class="gkd-assess-modal" role="dialog" aria-modal="true" aria-label="Chapter Assessment">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;padding-bottom:14px;border-bottom:1px solid #DCEEEB;">
          <div>
            <div style="font-size:0.74rem;font-weight:800;text-transform:uppercase;letter-spacing:0.08em;color:#0F766E;">
              ✦ ${t("Chapter Mastery & Reflection", "இயல் மதிப்பீடு & சிந்தனை")}
            </div>
            <h2 style="margin:4px 0 0;font-size:1.3rem;color:#0F172A;">
              ${t("Chapter", "இயல்")} ${ctx.chapterNumber}: ${esc(t(ctx.chapterTitleEn, ctx.chapterTitleTa))}
            </h2>
          </div>
          <button type="button" id="gkdAssessClose" class="vwa-btn vwa-btn-outline vwa-btn-sm" aria-label="Close">✕</button>
        </div>

        <form id="gkdAssessForm" style="margin-top:12px;">
          ${questions
            .map(
              (q, qi) => `
            <div class="gkd-assess-q">
              <div style="font-weight:700;font-size:0.94rem;color:#0F172A;margin-bottom:6px;">${qi + 1}. ${esc(q.prompt)}</div>
              ${q.options
                .map(
                  (o, oi) => `
                <label class="gkd-assess-opt">
                  <input type="radio" name="q_${qi}" value="${o.ok ? "1" : "0"}" required>
                  <span>${esc(o.text)}</span>
                </label>`
                )
                .join("")}
            </div>`
            )
            .join("")}

          <div class="gkd-assess-q" style="border-left:3.5px solid #0F766E;">
            <label for="gkdAssessReflect" style="display:block;font-weight:700;font-size:0.9rem;color:#0F766E;margin-bottom:6px;">
              🪷 ${t("Personal Reflection (Optional): One virtue or practice from this chapter I will live today", "தனிப்பட்ட சிந்தனை (விருப்பம்): இன்றைய வாழ்வில் நான் கடைப்பிடிக்க விரும்பும் நற்பண்பு")}
            </label>
            <textarea id="gkdAssessReflect" rows="2" style="width:100%;padding:9px 11px;border-radius:8px;border:1px solid #99D5CE;font-size:0.9rem;" placeholder="${esc(t("Write one calm, sincere intention…", "ஒரு அமைதியான நல்லெண்ணத்தை எழுதுங்கள்…"))}"></textarea>
          </div>

          <div id="gkdAssessResult" style="display:none;margin:12px 0;padding:12px 14px;border-radius:10px;background:#E6F6F4;border:1px solid #0F766E;color:#0F766E;font-weight:700;"></div>

          <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:16px;">
            <button type="button" id="gkdAssessCancel" class="vwa-btn vwa-btn-outline vwa-btn-sm">${t("Close", "மூடு")}</button>
            <button type="submit" id="gkdAssessSubmit" class="vwa-btn vwa-btn-gold vwa-btn-sm">✦ ${t("Submit & Complete Chapter", "சமர்ப்பித்து இயலை நிறைவு செய்க")}</button>
          </div>
        </form>
      </div>`;

    document.body.appendChild(overlay);
    const close = () => overlay.remove();
    overlay.querySelector("#gkdAssessClose").onclick = close;
    overlay.querySelector("#gkdAssessCancel").onclick = close;
    overlay.addEventListener("click", (ev) => { if (ev.target === overlay) close(); });

    overlay.querySelector("#gkdAssessForm").onsubmit = (ev) => {
      ev.preventDefault();
      let correct = 0;
      questions.forEach((_, qi) => {
        const picked = overlay.querySelector(`input[name="q_${qi}"]:checked`);
        if (picked && picked.value === "1") correct++;
      });
      const pct = questions.length ? Math.round((correct / questions.length) * 100) : 100;
      const resBox = overlay.querySelector("#gkdAssessResult");
      resBox.style.display = "block";
      if (pct >= 60) {
        markChapterCompleteInLms(ctx, pct);
        resBox.innerHTML = `✓ ${t(`Well done! You scored ${pct}% (${correct}/${questions.length}). Chapter ${ctx.chapterNumber} is now marked complete and your progress is saved.`, `நன்று! மதிப்பெண்: ${pct}% (${correct}/${questions.length}). இயல் ${ctx.chapterNumber} நிறைவுற்றதாகப் பதிவு செய்யப்பட்டது.`)}`;
        setTimeout(() => {
          close();
          if (currentView === "web") mountWebProgressStrip(ctx);
          else setReaderView(currentView, { skipUrl: true, skipScroll: true });
        }, 1200);
      } else {
        resBox.style.background = "#FEF1EF";
        resBox.style.borderColor = "#E63222";
        resBox.style.color = "#C82517";
        resBox.innerHTML = `${t(`You scored ${pct}% (${correct}/${questions.length}). Please review the highlighted lessons gently and try once more to complete the chapter.`, `மதிப்பெண்: ${pct}%. பாடத்தை அமைதியாக மீண்டும் ஒருமுறை படித்து முயற்சிக்கவும்.`)}`;
      }
    };
  }

  function mountWebProgressStrip() {
    // Removed from Web Reader to keep the single-column reading view completely clutter-free
    const host = document.getElementById("gkdWebProgressHost");
    if (host) host.remove();
  }

  /* ======================================================================
     MEDIA HELPERS (AUDIO & VIDEO)
     ====================================================================== */
  function findAudioForLesson(bookKey, chNum, lesNum, lesIdx) {
    const api = getApi();
    const ba = api && api.getBookAudio ? api.getBookAudio() : {};
    const bookEntry = ba && ba[String(bookKey)];
    if (!bookEntry || !bookEntry.lessons) return null;
    const key1 = `${chNum}.${lesIdx + 1}`;
    return bookEntry.lessons[lesNum] || bookEntry.lessons[key1] || null;
  }

  function getAudioMeta(aud) {
    if (!aud) return { url: "", durLabel: "" };
    const base = getBase();
    const langTrack = (isTa() ? (aud.ta || aud.en) : (aud.en || aud.ta)) || aud;
    const rel = langTrack.web_mp3 || langTrack.mp3 || aud.web_mp3 || aud.mp3 || "";
    const durLabel =
      langTrack.duration_label ||
      (langTrack.duration_sec
        ? `${Math.floor(langTrack.duration_sec / 60)}:${String(Math.round(langTrack.duration_sec % 60)).padStart(2, "0")}`
        : "");
    return {
      url: rel ? (rel.startsWith("http") ? rel : `${base}/${rel.replace(/^\/+/, "")}`) : "",
      durLabel,
    };
  }

  function findVideoForLesson(bookKey, chNum, lesNum, lesIdx) {
    const api = getApi();
    const bv = api && api.getBookVideos ? api.getBookVideos() : {};
    const bookEntry = bv && bv[String(bookKey)];
    if (!bookEntry || !bookEntry.lessons) return null;
    const key1 = `${chNum}.${lesIdx + 1}`;
    return bookEntry.lessons[lesNum] || bookEntry.lessons[key1] || null;
  }

  function resolveLessonImg(les, base) {
    if (!les) return "";
    const raw = les.image || les.image_2 || "";
    if (!raw) return "";
    return `https://media.gurukuladesam.org/assets/chapters/${String(raw).replace(/\.[^.]+$/, ".jpg")}`;
  }

  /* ======================================================================
     1. BOOK READER (Archive.org-Style Swipeable Flipbook · Working A-/A+ · True Fullscreen)
     ====================================================================== */
  function buildBookPages(ctx) {
    const base = getBase();
    const api = getApi();
    const rawBook = api && api.getBookData ? api.getBookData() : null;
    const chapters = (rawBook && Array.isArray(rawBook.chapters)) ? rawBook.chapters : (ctx.allChapters || []);
    const bookKey = ctx.bookKey || "A";
    const curL = getLang();
    const isAcademic = window.GKD_IS_ACADEMIC_BOOK ? window.GKD_IS_ACADEMIC_BOOK(bookKey, rawBook) : false;
    const pickTitle = (obj, fallback) => {
      if (window.GKD_PICK_FIELD_LANG) {
        const v = window.GKD_PICK_FIELD_LANG(obj, "title");
        if (v) return v;
      }
      const raw = (obj && (obj[`title_${curL}`] || (curL === "ta" ? obj.title_ta : obj.title_en))) || fallback || "";
      return window.GKD_CLEAN_MIXED_TEXT ? window.GKD_CLEAN_MIXED_TEXT(raw, curL) : raw;
    };
    const bookTitleClean = pickTitle(rawBook || { title_en: ctx.bookTitleEn, title_ta: ctx.bookTitleTa }, ctx.bookTitleEn || ctx.bookTitleTa);
    const coverEn = `${base}/assets/covers/en/book_${encodeURIComponent(bookKey)}_en.jpg?v=12.0`;
    const coverCur = `${base}/assets/covers/${curL}/book_${encodeURIComponent(bookKey)}_${curL}.jpg?v=12.0`;
    const pages = [];

    pages.push({
      type: "cover",
      chIdx: 0,
      headerLeft: "GURU KULA DESAM",
      headerRight: `${t("BOOK", "நூல்", "पुस्तक", "పుస్తకం")} ${bookKey}`,
      html: `
        <img src="${coverCur}" alt="${esc(bookTitleClean)}" draggable="false" onerror="this.src='${coverEn}'">
        <div style="margin-top:14px;font-size:0.75em;letter-spacing:0.12em;text-transform:uppercase;color:#A7F3D0;font-weight:700;">
          ${t("Duty. Dignity. Discipline. Divinity.", "கடமை. கண்ணியம். கட்டுப்பாடு. காருண்யம்.", "कर्तव्य. कीर्ति. कर्मनिष्ठा. करुणा.", "కర్తవ్యం. కీర్తి. క్రమశిక్షణ. కారుణ్యం.")}
        </div>
        <h2 style="margin:6px 0 4px;color:#FFFFFF;font-family:'Cinzel','Playfair Display',serif;">${esc(bookTitleClean)}</h2>
        <div style="margin-top:12px;font-size:0.78em;color:#94A3B8;">
          ${t("Swipe left/right or press → to turn page", "பக்கத்தைத் திருப்ப ஸ்வைப் செய்க அல்லது → அழுத்தவும்", "पृष्ठ पलटने के लिए स्वाइप करें या → दबाएँ", "పేజీ తిప్పడానికి స్వైప్ చేయండి లేదా → నొక్కండి")}
        </div>
      `,
    });

    const tocPageIdx = pages.length;
    pages.push({
      type: "toc",
      chIdx: 0,
      headerLeft: t("Table of Contents", "பொருளடக்கம்", "विषय-सूची", "విషయ సూచిక"),
      headerRight: esc(bookTitleClean),
      html: "",
    });

    const chStartPages = [];

    chapters.forEach((ch, cIdx) => {
      const chNum = ch.num || cIdx + 1;
      const chTitle = pickTitle(ch, `${t("Chapter", "இயல்", "अध्याय", "అధ్యాయం")} ${chNum}`);
      chStartPages.push({ cIdx, chNum, chTitle, pageNum: pages.length + 1 });

      const outcomes = isAcademic && Array.isArray(ch.learning_outcomes) ? ch.learning_outcomes : [];
      pages.push({
        type: "chapter",
        chIdx: cIdx,
        headerLeft: `${t("Chapter", "இயல்", "अध्याय", "అధ్యాయం")} ${chNum}`,
        headerRight: esc(bookTitleClean),
        html: `
          <div style="margin:auto 0;display:flex;flex-direction:column;gap:12px;">
            <span style="display:inline-block;width:fit-content;padding:4px 11px;border-radius:999px;background:#E6F6F4;color:#0F766E;font-size:0.74em;font-weight:800;letter-spacing:0.06em;text-transform:uppercase;">
              ${t(`Chapter ${chNum}`, `இயல் ${chNum}`, `अध्याय ${chNum}`, `అధ్యాయం ${chNum}`)}
            </span>
            <h2 style="margin:0;line-height:1.25;color:#0F172A;">${esc(chTitle)}</h2>
            ${ch.intro ? `<p style="margin:4px 0 0;color:#334155;">${esc(trP(ch.intro))}</p>` : ""}
            ${
              outcomes.length
                ? `<div style="margin-top:8px;padding:12px 14px;border-radius:10px;background:#F0FDFA;border:1px solid #99D5CE;">
                    <div style="font-size:0.74em;font-weight:800;color:#0F766E;text-transform:uppercase;margin-bottom:6px;">✦ ${t("Chapter Intentions", "கற்றல் நோக்கங்கள்", "अध्याय उद्देश्य", "అధ్యాయ లక్ష్యాలు")}</div>
                    <ul style="margin:0 0 0 16px;padding:0;color:#1E293B;">
                      ${outcomes.slice(0, 4).map((o) => `<li>${esc(trP(o))}</li>`).join("")}
                    </ul>
                  </div>`
                : ""
            }
          </div>
        `,
      });

      const lessons = Array.isArray(ch.lessons) ? ch.lessons : [];
      lessons.forEach((les, lIdx) => {
        const lNum = les.code || les.num || `${chNum}.${lIdx + 1}`;
        const lTitle = pickTitle(les, `${lNum}`);
        const imgUrl = resolveLessonImg(les, base);
        const img2Url = les.image_2 ? `${base}/assets/chapters/${encodeURIComponent(les.image_2)}` : "";
        const hLeft = `${t("Ch.", "இயல்", "अ.", "అ.")} ${chNum} · ${esc(chTitle).slice(0, 44)}`;
        const expParasRaw = Array.isArray(les.exposition_paragraphs) ? les.exposition_paragraphs.filter(Boolean) : [];
        const stParasRaw = Array.isArray(les.story_paragraphs) ? les.story_paragraphs.filter(Boolean) : [];
        const isRichLesson = Boolean(
          (rawBook && (rawBook.isItihasaVolume || rawBook.isSacredHymn || rawBook.edition === "unabridged_scholarly")) ||
          expParasRaw.length >= 2 ||
          (les.sacred_text_study && typeof les.sacred_text_study === "object") ||
          (Array.isArray(les.scholarly_reading) && les.scholarly_reading.length > 0) ||
          (les.questions && les.question_answers) ||
          stParasRaw.join(" ").length > 680
        );

        if (isRichLesson) {
          // ZERO-TRUNCATION MULTI-PAGE DIGESTIBLE BOOK SPREADS (matches print PDF 1:1!)
          // Page 1: Title, Artwork, Root Verse, Transliteration, Source, Padavurai & Meaning
          const vTa = les.verse_ta || "";
          const trLine = les.translit || "";
          const srcLine = les.source || "";
          const padav = les.padavurai ? trP(les.padavurai) : "";
          const mean = les.meaning ? trP(les.meaning) : "";
          const take = les.key_takeaway ? trP(les.key_takeaway) : "";
          pages.push({
            type: "lesson",
            chIdx: cIdx,
            lesIdx: lIdx,
            headerLeft: hLeft,
            headerRight: `${esc(lNum)} · ${t("Verse", "மூலம்")}`,
            html: `
              <div>
                <div style="font-size:0.70em;font-weight:800;color:#3730A3;text-transform:uppercase;letter-spacing:0.08em;">${t("Lesson", "பாடம்")} ${esc(lNum)}</div>
                <h3 style="margin:2px 0 4px;line-height:1.28;color:#0F172A;">${esc(lTitle)}</h3>
              </div>
              ${imgUrl ? `<img class="gkd-fb-art" src="${imgUrl}" alt="${esc(lTitle)}" draggable="false" loading="eager" decoding="async" onerror="this.style.display='none'">` : ""}
              ${vTa ? `<div class="gkd-fb-verse" style="white-space:pre-line;">${esc(vTa)}</div>` : ""}
              ${trLine ? `<div style="font-style:italic;font-size:0.84em;color:#475569;">${esc(trLine)}</div>` : ""}
              ${srcLine ? `<div style="font-size:0.76em;color:#64748B;">— ${esc(srcLine)}</div>` : ""}
              ${padav ? `<p style="margin:4px 0 0;font-size:0.88em;color:#1E293B;"><strong>${t("Padavurai:", "பதவுரை:")}</strong> ${esc(padav)}</p>` : ""}
              ${mean ? `<p style="margin:3px 0 0;font-size:0.90em;color:#0F172A;"><strong>${t("Meaning:", "முழுப்பொருள்:")}</strong> ${esc(mean)}</p>` : ""}
            `,
          });

          // Page 2+: Full Literary Exposition (2 airy paragraphs max per page, ZERO slicing!)
          const expParas = Array.isArray(les.exposition_paragraphs) ? les.exposition_paragraphs.map((p) => trP(p)) : [];
          for (let ei = 0; ei < expParas.length; ei += 2) {
            const chunk = expParas.slice(ei, ei + 2);
            pages.push({
              type: "lesson",
              chIdx: cIdx,
              lesIdx: lIdx,
              headerLeft: hLeft,
              headerRight: `${esc(lNum)} · ${t("Exposition", "விரிவுரை")}`,
              html: `
                <div style="font-size:0.70em;font-weight:800;color:#3730A3;text-transform:uppercase;letter-spacing:0.08em;">${esc(lNum)} · ${t("Literary Exposition", "இலக்கிய விரிவுரை")}</div>
                <h3 style="margin:2px 0 6px;line-height:1.28;color:#0F172A;font-size:1.05em;">${esc(lTitle)}</h3>
                ${chunk.map((p) => `<p style="margin:0 0 8px;color:#1E293B;text-align:justify;line-height:1.68;">${esc(p)}</p>`).join("")}
                ${(ei + 2 >= expParas.length && take) ? `<div style="margin-top:6px;padding:9px 12px;border-radius:8px;background:#FDF6E7;border-left:3px solid #B45309;font-size:0.88em;color:#1E293B;"><strong>${t("Core Insight:", "மையக் கருத்து:")}</strong> ${esc(take)}</div>` : ""}
              `,
            });
          }

          // Page 3: Canonical Narrative Story (Complete, skip if identical to exposition_paragraphs!)
          const stParas = Array.isArray(les.story_paragraphs) ? les.story_paragraphs.map((p) => trP(p)) : [];
          const isDupStory = stParas.length > 0 && expParas.length > 0 && stParas[0].slice(0, 120) === expParas[0].slice(0, 120);
          if (stParas.length && !isDupStory) {
            const stQs = Array.isArray(les.story_questions) ? les.story_questions.map((q) => trP(q)) : [];
            pages.push({
              type: "lesson",
              chIdx: cIdx,
              lesIdx: lIdx,
              headerLeft: hLeft,
              headerRight: `${esc(lNum)} · ${t("Story", "வரலாற்றுக் கதை")}`,
              html: `
                <div style="font-size:0.70em;font-weight:800;color:#0F766E;text-transform:uppercase;letter-spacing:0.08em;">${t("Canonical Narrative", "மூல வரலாற்றுக் கதை")}</div>
                <h3 style="margin:2px 0 6px;line-height:1.28;color:#0F172A;font-size:1.05em;">${esc(trP(les.story_title || lTitle))}</h3>
                ${img2Url ? `<img class="gkd-fb-art" src="${img2Url}" alt="${esc(les.story_title || lTitle)}" draggable="false" loading="eager" style="max-height:24%;" onerror="this.style.display='none'">` : ""}
                ${stParas.map((p) => `<p style="margin:0 0 7px;color:#1E293B;text-align:justify;line-height:1.62;font-size:0.92em;">${esc(p)}</p>`).join("")}
                ${les.story_moral ? `<div style="margin-top:4px;padding:8px 11px;border-radius:8px;background:#F0FDFA;border-left:3px solid #0F766E;font-size:0.86em;color:#0F172A;"><strong>${t("Moral:", "நீதி:")}</strong> ${esc(trP(les.story_moral))}</div>` : ""}
                ${stQs.length ? `<div style="margin-top:5px;font-size:0.82em;color:#475569;"><strong>${t("Reflect:", "சிந்தனை:")}</strong> ${stQs.map(esc).join(" · ")}</div>` : ""}
              `,
            });
          }

          // Page 4: Sacred Text Study (Word-by-Word + Deep Commentary + Recension Note)
          const sts = les.sacred_text_study;
          if (sts && typeof sts === "object") {
            const wbw = Array.isArray(sts.word_by_word) ? sts.word_by_word : [];
            const dc = Array.isArray(sts.deep_commentary) ? sts.deep_commentary : (sts.deep_commentary ? [sts.deep_commentary] : []);
            pages.push({
              type: "lesson",
              chIdx: cIdx,
              lesIdx: lIdx,
              headerLeft: hLeft,
              headerRight: `${esc(lNum)} · ${t("Text Study", "பாடல் ஆய்வு")}`,
              html: `
                <div style="font-size:0.70em;font-weight:800;color:#3730A3;text-transform:uppercase;letter-spacing:0.08em;">${t("Sacred Text Study", "மூலப் பாடல் ஆய்வு")} · ${esc(sts.text_type_ta || "")}</div>
                <div style="font-size:0.82em;color:#475569;margin-bottom:4px;"><strong>${t("Tradition:", "மரபு:")}</strong> ${esc(sts.tradition_ta || "")}</div>
                ${sts.stanzas_en ? `<div style="padding:7px 10px;border-radius:6px;background:#F8FAFC;border-left:3px solid #0F766E;font-size:0.84em;color:#134E4A;font-style:italic;margin-bottom:6px;">${esc(sts.stanzas_en)}</div>` : ""}
                ${wbw.length ? `<ul style="margin:2px 0 6px 16px;padding:0;font-size:0.84em;color:#1E293B;line-height:1.45;">${wbw.map((w) => { const txt = (w && typeof w === "object") ? [w.word || w.term || "", w.meaning || w.gloss || ""].filter(Boolean).join(" — ") : w; return `<li>${esc(trP(txt))}</li>`; }).join("")}</ul>` : ""}
                ${dc.map((p) => `<p style="margin:0 0 6px;font-size:0.86em;color:#1E293B;text-align:justify;line-height:1.58;">${esc(trP(p))}</p>`).join("")}
                ${sts.recitation_note ? `<div style="margin-top:4px;padding:7px 10px;border-radius:6px;background:#FDF6E7;border:1px solid #E5C17B;font-size:0.80em;color:#4A1820;"><strong>${t("Recension / Recitation:", "பாடபேத / பாராயணக் குறிப்பு:")}</strong> ${esc(trP(sts.recitation_note))}</div>` : ""}
              `,
            });
          }

          // Page 5A/5B: Scholarly Reading Essays + 3Ds (spread cleanly across 2 balanced pages)
          const srList = Array.isArray(les.scholarly_reading) ? les.scholarly_reading : [];
          if (srList.length) {
            const d3 = les.duty_3ds || {};
            const d3Html = (d3.kadamai || d3.kattuppadu || d3.kanniyam)
              ? `<div style="margin-top:8px;padding:7px 10px;border-radius:7px;background:#F0FDFA;border:1px solid #99D5CE;font-size:0.82em;color:#0F172A;">
                  <strong>கடமை:</strong> ${esc(trP(d3.kadamai || ""))} · <strong>கட்டுப்பாடு:</strong> ${esc(trP(d3.kattuppadu || ""))} · <strong>கண்ணியம்:</strong> ${esc(trP(d3.kanniyam || ""))}
                </div>`
              : "";
            const renderSrHtml = (items) => items.map((sr) => `
                  <div style="margin-top:7px;">
                    <h4 style="margin:0 0 4px;color:#172554;font-size:0.96em;">${esc(trP(sr.heading_ta || ""))}</h4>
                    ${(Array.isArray(sr.paragraphs) ? sr.paragraphs : []).map((p) => `<p style="margin:0 0 6px;font-size:0.88em;color:#1E293B;text-align:justify;line-height:1.58;">${esc(trP(p))}</p>`).join("")}
                    ${sr.callout_ta ? `<div style="font-size:0.82em;font-style:italic;color:#3B1D5C;border-left:3px solid #7E22CE;background:rgba(126,34,206,0.055);padding:5px 9px;border-radius:0 6px 6px 0;margin-bottom:5px;">★ ${esc(trP(sr.callout_ta))}</div>` : ""}
                  </div>
                `).join("");
            if (srList.length >= 2) {
              const weights = srList.map((sr) => String(sr.heading_ta || "").length + (Array.isArray(sr.paragraphs) ? sr.paragraphs.reduce((acc, p) => acc + String(p || "").length, 0) : 0) + String(sr.callout_ta || "").length + 40);
              const totalW = weights.reduce((a, b) => a + b, 0);
              let accW = 0, splitIdx = 1;
              for (let i = 0; i < srList.length - 1; i++) {
                accW += weights[i];
                splitIdx = i + 1;
                if (accW >= totalW * 0.48) break;
              }
              pages.push({
                type: "lesson",
                chIdx: cIdx,
                lesIdx: lIdx,
                headerLeft: hLeft,
                headerRight: `${esc(lNum)} · ${t("Essays I", "ஆய்வுரை 1/2")}`,
                html: `<div style="font-size:0.70em;font-weight:800;color:#3730A3;text-transform:uppercase;letter-spacing:0.08em;">${t("Scholarly Reading (1/2)", "ஆய்வுரை (1/2)")}</div>${renderSrHtml(srList.slice(0, splitIdx))}`,
              });
              pages.push({
                type: "lesson",
                chIdx: cIdx,
                lesIdx: lIdx,
                headerLeft: hLeft,
                headerRight: `${esc(lNum)} · ${t("Essays II", "ஆய்வுரை 2/2")}`,
                html: `<div style="font-size:0.70em;font-weight:800;color:#3730A3;text-transform:uppercase;letter-spacing:0.08em;">${t("Scholarly Reading & 3Ds (2/2)", "ஆய்வுரை & 3Ds (2/2)")}</div>${renderSrHtml(srList.slice(splitIdx))}${d3Html}`,
              });
            } else {
              pages.push({
                type: "lesson",
                chIdx: cIdx,
                lesIdx: lIdx,
                headerLeft: hLeft,
                headerRight: `${esc(lNum)} · ${t("Essays", "ஆய்வுரை")}`,
                html: `<div style="font-size:0.70em;font-weight:800;color:#3730A3;text-transform:uppercase;letter-spacing:0.08em;">${t("Scholarly Essays & Synthesis", "ஆய்வுரை & ஒருங்கிணைப்பு")}</div>${renderSrHtml(srList)}${d3Html}`,
              });
            }
          }

          // Page 6: 7W Inquiry, Activity & Parent Note
          if (les.questions && les.question_answers) {
            const qKeys = ["what", "how", "who", "when", "where", "why", "while"];
            const qRows = qKeys.map((qk) => {
              const q = les.questions[qk];
              const a = les.question_answers[qk];
              return q ? `<li style="margin-bottom:4px;"><strong>${qk.toUpperCase()}:</strong> ${esc(trP(q))}<br/><span style="color:#334155;"><em>${t("Ans:", "விடை:")}</em> ${esc(trP(a || ""))}</span></li>` : "";
            }).join("");
            pages.push({
              type: "lesson",
              chIdx: cIdx,
              lesIdx: lIdx,
              headerLeft: hLeft,
              headerRight: `${esc(lNum)} · ${t("7W Q&A", "வினா–விடை")}`,
              html: `
                <div style="font-size:0.70em;font-weight:800;color:#0F766E;text-transform:uppercase;letter-spacing:0.08em;">${t("Seven-W Inquiry & Family Reflection", "ஏழு வினா–விடை & குடும்பச் சிந்தனை")}</div>
                <ul style="margin:6px 0 6px 16px;padding:0;font-size:0.80em;color:#1E293B;line-height:1.42;">${qRows}</ul>
                ${les.activity ? `<div style="margin-top:4px;padding:6px 9px;border-radius:6px;background:#F8FAFC;border-left:3px solid #0F766E;font-size:0.79em;color:#334155;"><strong>${t("Activity:", "செயல்பாடு:")}</strong> ${esc(trP(les.activity))}</div>` : ""}
                ${les.parent_note ? `<div style="margin-top:4px;padding:6px 9px;border-radius:6px;background:#FDF6E7;border-left:3px solid #B45309;font-size:0.79em;color:#334155;"><strong>${t("Parent Note:", "பெற்றோர் குறிப்பு:")}</strong> ${esc(trP(les.parent_note))}</div>` : ""}
              `,
            });
          }
          return;
        }

        const paras = Array.isArray(les.story_paragraphs) && les.story_paragraphs.length
          ? les.story_paragraphs
          : (Array.isArray(les.exposition_paragraphs) && les.exposition_paragraphs.length ? les.exposition_paragraphs : []);
        const storyTxt = paras.length ? paras.join(" ") : (les.story || les.explanation || les.meaning || "");
        const verseShow = curL === "ta" ? (les.verse_ta || "") : (les.translit || "");
        pages.push({
          type: "lesson",
          chIdx: cIdx,
          lesIdx: lIdx,
          headerLeft: `${t("Ch.", "இயல்", "अ.", "అ.")} ${chNum} · ${esc(chTitle).slice(0, 28)}`,
          headerRight: isAcademic ? `${t("Lesson", "பாடம்", "पाठ", "పాఠం")} ${esc(lNum)}` : `${esc(lNum)}`,
          html: `
            <div>
              ${isAcademic ? `<div style="font-size:0.72em;font-weight:800;color:#0F766E;text-transform:uppercase;letter-spacing:0.06em;">${t("Lesson", "பாடம்", "पाठ", "పాఠం")} ${esc(lNum)}</div>` : ""}
              <h3 style="margin:3px 0 2px;line-height:1.3;color:#0F172A;">${esc(lTitle)}</h3>
            </div>
            ${imgUrl ? `<img class="gkd-fb-art" src="${imgUrl}" alt="${esc(lTitle)}" draggable="false" loading="eager" decoding="async" fetchpriority="high" onerror="this.style.display='none'">` : ""}
            ${verseShow ? `<div class="gkd-fb-verse">${esc(verseShow)}</div>` : ""}
            ${storyTxt ? `<p style="margin:0;color:#1E293B;">${esc(String(trP(storyTxt)).slice(0, 740))}${String(trP(storyTxt)).length > 740 ? "…" : ""}</p>` : ""}
            ${
              (isAcademic && les.meaning && les.meaning !== storyTxt)
                ? `<p style="margin:0;color:#334155;"><strong>${t("Meaning:", "பொருள்:", "अर्थ:", "అర్థం:")}</strong> ${esc(trP(les.meaning))}</p>`
                : ""
            }
            ${
              (les.key_takeaway || les.story_moral)
                ? `<div style="margin-top:4px;padding:9px 12px;border-radius:8px;background:#F0FDFA;border-left:3px solid #0F766E;font-size:0.86em;color:#0F172A;">
                    ${esc(trP(les.story_moral || les.key_takeaway))}
                  </div>`
                : ""
            }
          `,
        });
      });
    });

    const tocGridStyle = chStartPages.length > 9
      ? "display:grid;grid-template-columns:1fr 1fr;gap:5px 8px;"
      : "display:flex;flex-direction:column;gap:6px;";
    pages[tocPageIdx].html = `
      <h3 style="margin:0 0 4px;color:#0F172A;">${t("Table of Contents", "பொருளடக்கம்")}</h3>
      <p style="margin:0 0 8px;color:#64748B;">${t("Choose any chapter to open its pages directly.", "எந்த இயலுக்கும் உடனே திருப்ப இங்கே கிளிக் செய்க.")}</p>
      <div style="${tocGridStyle}">
        ${chStartPages
          .map(
            (c) => `
          <button type="button" class="gkd-fb-toc-btn" data-fb-jump="${c.pageNum - 1}">
            <span><strong>Ch.${c.chNum}</strong> · ${esc(c.chTitle)}</span>
            <span style="color:#0F766E;font-weight:800;">p.${c.pageNum}</span>
          </button>`
          )
          .join("")}
      </div>
    `;

    return { pages, chStartPages };
  }

  function autoFitFlipbookPages(stage) {
    const shell = document.getElementById("gkdFlipbookShell") || stage;
    if (!shell) return;
    const isFs = Boolean(document.fullscreenElement || fbFullscreen);
    const pages = shell.querySelectorAll(".gkd-fb-spread > .gkd-fb-page");
    const manualMult = fbZoom / 100;
    let firstScalePct = fbZoom;
    pages.forEach((page, idx) => {
      const body = page.querySelector(".gkd-fb-body");
      if (!body) {
        page.style.setProperty("--page-scale", (fbAutoFit ? (isFs ? 1.15 : 1) : manualMult).toFixed(3));
        return;
      }
      if (!fbAutoFit) {
        page.style.setProperty("--page-scale", manualMult.toFixed(3));
        page.classList.toggle("is-manual-scroll", body.scrollHeight > body.clientHeight + 2);
        return;
      }
      page.classList.remove("is-manual-scroll");
      let lo = 0.48;
      let hi = isFs ? 1.68 : 1.32;
      for (let i = 0; i < 11; i++) {
        const mid = (lo + hi) / 2;
        page.style.setProperty("--page-scale", mid.toFixed(3));
        if (body.scrollHeight <= body.clientHeight + 1) {
          lo = mid;
        } else {
          hi = mid;
        }
      }
      const finalScale = Math.max(0.48, Math.min(isFs ? 1.62 : 1.28, lo * 0.985));
      page.style.setProperty("--page-scale", finalScale.toFixed(3));
      if (idx === 0) firstScalePct = Math.round(finalScale * 100);
    });
    const zoomLbl = shell.querySelector("#gkdFbZoomLbl");
    if (zoomLbl) {
      zoomLbl.textContent = fbAutoFit ? `${firstScalePct}%` : `${fbZoom}%`;
    }
  }

  function renderSingleSheetHtml(pg, num, sideCls, canPrev, canNext) {
    const turnCls = sideCls === "left-page"
      ? (canPrev ? " can-turn-prev" : "")
      : (canNext ? " can-turn-next" : "");
    const curlHtml = sideCls === "left-page"
      ? (canPrev ? `<span class="gkd-fb-corner-curl left" aria-hidden="true"></span>` : "")
      : (canNext ? `<span class="gkd-fb-corner-curl right" aria-hidden="true"></span>` : "");
    const singleCurls = singlePage
      ? `${canPrev ? `<span class="gkd-fb-corner-curl left" aria-hidden="true"></span>` : ""}${canNext ? `<span class="gkd-fb-corner-curl right" aria-hidden="true"></span>` : ""}`
      : curlHtml;
    const singleTurnCls = singlePage
      ? `${canPrev ? " can-turn-prev" : ""}${canNext ? " can-turn-next" : ""}`
      : turnCls;

    if (!pg) {
      return `<div class="gkd-fb-page ${sideCls}${singleTurnCls}" data-sheet-side="${sideCls}" style="justify-content:center;align-items:center;color:#94A3B8;font-style:italic;">
        <div>✦ ${t("End of Book — Wishing You Inner Clarity!", "நூல் நிறைவுற்றது — நல்வாழ்த்துகள்!")}</div>
        ${singleCurls}
      </div>`;
    }
    if (pg.type === "cover") {
      return `<div class="gkd-fb-page ${sideCls} gkd-fb-cover-page${singleTurnCls}" data-sheet-side="${sideCls}">${pg.html}<div class="gkd-fb-page-num" style="background:none;color:#94A3B8;">— ${num} —</div>${singleCurls}</div>`;
    }
    return `
      <div class="gkd-fb-page ${sideCls}${singleTurnCls}" data-sheet-side="${sideCls}">
        <div class="gkd-fb-running-head">
          <span>${pg.headerLeft}</span>
          <span>${pg.headerRight}</span>
        </div>
        <div class="gkd-fb-body">
          ${pg.html}
        </div>
        <div class="gkd-fb-page-num">— ${num} —</div>
        ${singleCurls}
      </div>`;
  }

  function updateBookSpreadInPlace(shell, animDir = "", oldLeftHtml = "", oldRightHtml = "") {
    if (!shell || !fbBuilt) return;
    bookPages = fbBuilt.pages;
    const total = bookPages.length;
    if (pageIdx >= total) pageIdx = 0;
    if (!singlePage && pageIdx > 0 && pageIdx % 2 === 1) pageIdx = Math.max(0, pageIdx - 1);

    const step = singlePage ? 1 : 2;
    const canPrev = pageIdx > 0;
    const canNext = pageIdx + step < total;
    const leftPage = bookPages[pageIdx];
    const rightPage = !singlePage && pageIdx + 1 < total ? bookPages[pageIdx + 1] : null;
    const pageRangeLabel = rightPage
      ? `${t("Pages", "பக்கங்கள்")} ${pageIdx + 1}–${pageIdx + 2} / ${total}`
      : `${t("Page", "பக்கம்")} ${pageIdx + 1} / ${total}`;

    // Record reading progress in scalable Library Progress Tracker
    if (fbCtx && window.GKD_PROGRESS && window.GKD_PROGRESS.recordProgress && total > 0) {
      window.GKD_PROGRESS.recordProgress({
        bookKey: String(fbCtx.bookKey || ""),
        title: t(fbCtx.bookTitleEn, fbCtx.bookTitleTa),
        currentPage: Math.min(total, pageIdx + (rightPage ? 2 : 1)),
        totalPages: total,
        currentChapter: (leftPage && typeof leftPage.chIdx === "number") ? leftPage.chIdx + 1 : 1,
        totalChapters: (fbCtx.allChapters && fbCtx.allChapters.length) || 1,
        url: `${location.pathname}?book=${encodeURIComponent(fbCtx.bookKey || "")}&ch=${((leftPage && leftPage.chIdx) || 0) + 1}&view=book`,
      });
    }

    const casing = shell.querySelector(".gkd-fb-book-casing");
    const spread = shell.querySelector(".gkd-fb-spread");
    const rangeLbl = shell.querySelector(".gkd-fb-page-range");
    const rangeInput = shell.querySelector("#gkdFbRange");
    const spreadBtn = shell.querySelector("#gkdFbSpreadBtn");
    const singleBtn = shell.querySelector("#gkdFbSingleBtn");
    const autoBtn = shell.querySelector("#gkdFbAutoFitBtn");
    const fsBtn = shell.querySelector("#gkdFbFsBtn");

    if (casing) casing.classList.toggle("single-page", singlePage);
    if (spread) {
      spread.classList.toggle("single-page", singlePage);
      const newLeftHtml = renderSingleSheetHtml(leftPage, pageIdx + 1, "left-page", canPrev, canNext);
      const newRightHtml = !singlePage ? renderSingleSheetHtml(rightPage, pageIdx + 2, "right-page", canPrev, canNext) : "";

      // Real 3D physical turning leaf overlay when navigating prev/next
      let leafHtml = "";
      if (animDir === "next" && oldRightHtml) {
        leafHtml = `
          <div class="gkd-fb-turning-leaf turn-next" aria-hidden="true">
            <div class="gkd-fb-leaf-face gkd-fb-leaf-front">${oldRightHtml}<div class="gkd-fb-leaf-shade"></div></div>
            <div class="gkd-fb-leaf-face gkd-fb-leaf-back">${newLeftHtml}<div class="gkd-fb-leaf-shade"></div></div>
          </div>`;
      } else if (animDir === "prev" && oldLeftHtml) {
        leafHtml = `
          <div class="gkd-fb-turning-leaf turn-prev" aria-hidden="true">
            <div class="gkd-fb-leaf-face gkd-fb-leaf-front">${oldLeftHtml}<div class="gkd-fb-leaf-shade"></div></div>
            <div class="gkd-fb-leaf-face gkd-fb-leaf-back">${singlePage ? newLeftHtml : newRightHtml}<div class="gkd-fb-leaf-shade"></div></div>
          </div>`;
      }

      spread.innerHTML = newLeftHtml + newRightHtml + leafHtml;

      if (leafHtml) {
        fbTurning = true;
        const leaf = spread.querySelector(".gkd-fb-turning-leaf");
        const cleanup = () => {
          if (leaf && leaf.parentNode) leaf.remove();
          fbTurning = false;
        };
        if (leaf) leaf.addEventListener("animationend", cleanup, { once: true });
        setTimeout(cleanup, 580);
      }

      // Bind TOC buttons inside pages
      spread.querySelectorAll("[data-fb-jump]").forEach((b) => {
        b.onclick = (ev) => {
          ev.stopPropagation();
          flipBookTo(Number(b.dataset.fbJump), "next");
        };
      });

      // Run Auto-Fit immediately + after images load
      requestAnimationFrame(() => autoFitFlipbookPages(shell));
      // Silently preload next 2 spreads so page images appear instantly on flip
      for (let pi = pageIdx + 1; pi <= Math.min(total - 1, pageIdx + 5); pi++) {
        const pgHtml = (bookPages[pi] && bookPages[pi].html) || "";
        const m = pgHtml.match(/class="gkd-fb-art"\s+src="([^"]+)"/);
        if (m && m[1]) {
          const pre = new Image();
          pre.decoding = "async";
          pre.src = m[1];
        }
      }
      spread.querySelectorAll("img").forEach((img) => {
        if (!img.complete) {
          img.addEventListener("load", () => autoFitFlipbookPages(shell), { once: true });
          img.addEventListener("error", () => autoFitFlipbookPages(shell), { once: true });
        }
      });
    }

    if (rangeLbl) rangeLbl.textContent = pageRangeLabel;
    if (rangeInput) {
      rangeInput.max = String(Math.max(0, total - 1));
      rangeInput.value = String(pageIdx);
    }
    if (spreadBtn) spreadBtn.classList.toggle("active", !singlePage);
    if (singleBtn) singleBtn.classList.toggle("active", singlePage);
    if (autoBtn) autoBtn.classList.toggle("active", fbAutoFit);
    if (fsBtn) fsBtn.textContent = (document.fullscreenElement || fbFullscreen) ? "✕" : "⛶";
  }

  function flipBookTo(newIdx, dir = "") {
    const shell = document.getElementById("gkdFlipbookShell");
    if (!shell || !fbBuilt) return;
    const total = fbBuilt.pages.length;
    let target = Math.max(0, Math.min(total - 1, newIdx));
    if (!singlePage && target > 0 && target % 2 === 1) target = Math.max(0, target - 1);
    if (target === pageIdx) return;

    const spread = shell.querySelector(".gkd-fb-spread");
    const curLeft = spread ? spread.querySelector(".gkd-fb-page.left-page") : null;
    const curRight = spread ? spread.querySelector(".gkd-fb-page.right-page") : null;
    const oldLeftHtml = curLeft ? curLeft.outerHTML : "";
    const oldRightHtml = curRight ? curRight.outerHTML : (curLeft ? curLeft.outerHTML : "");

    pageIdx = target;
    updateBookSpreadInPlace(shell, dir, oldLeftHtml, oldRightHtml);
  }

  function stepBookPage(dir) {
    if (!fbBuilt) return;
    if (fbTurning) {
      const activeLeaf = document.querySelector("#gkdFlipbookShell .gkd-fb-turning-leaf");
      if (activeLeaf) activeLeaf.remove();
      fbTurning = false;
    }
    const step = singlePage ? 1 : 2;
    const total = fbBuilt.pages.length;
    if (dir === "next" && pageIdx + step < total) {
      flipBookTo(pageIdx + step, "next");
    } else if (dir === "prev" && pageIdx > 0) {
      flipBookTo(pageIdx - step, "prev");
    }
  }

  function renderBookFlipbook(stage, ctx, animDir = "") {
    fbCtx = ctx;
    fbBuilt = buildBookPages(ctx);
    bookPages = fbBuilt.pages;
    const total = bookPages.length;
    if (pageIdx >= total) pageIdx = 0;

    // Preserve existing #gkdFlipbookShell if already mounted (keeps Fullscreen alive across flips & zooms!)
    let shell = document.getElementById("gkdFlipbookShell");
    if (!shell || !stage.contains(shell)) {
      stage.innerHTML = `
        <div class="gkd-fb-shell${fbFullscreen ? " is-fullscreen" : ""}" id="gkdFlipbookShell">
          <div class="gkd-fb-stage" id="gkdFbSwipeZone">
            <div class="gkd-fb-book-casing${singlePage ? " single-page" : ""}">
              <div class="gkd-fb-paper-block">
                <div class="gkd-fb-spread${singlePage ? " single-page" : ""}"></div>
              </div>
            </div>
          </div>

          <button type="button" class="gkd-fb-menu-toggle" id="gkdFbMenuToggle" title="Controls" aria-label="Toggle book controls">☰</button>
          <div class="gkd-fb-scrubber">
            <span class="gkd-fb-page-range"></span>
            <input type="range" id="gkdFbRange" min="0" max="${Math.max(0, total - 1)}" value="${pageIdx}" aria-label="Jump to page">
            <div class="gkd-fb-mini-controls">
              <button type="button" class="gkd-fb-mini-btn${fbAutoFit ? " active" : ""}" id="gkdFbAutoFitBtn" title="Auto-fit text to page">✦</button>
              <button type="button" class="gkd-fb-mini-btn" id="gkdFbZoomOut" title="Decrease font size">A−</button>
              <span id="gkdFbZoomLbl" style="font-size:0.72rem;font-weight:700;min-width:34px;text-align:center;color:inherit;">100%</span>
              <button type="button" class="gkd-fb-mini-btn" id="gkdFbZoomIn" title="Increase font size">A+</button>
              <button type="button" class="gkd-fb-mini-btn${!singlePage ? " active" : ""}" id="gkdFbSpreadBtn" title="2-Page Spread">2P</button>
              <button type="button" class="gkd-fb-mini-btn${singlePage ? " active" : ""}" id="gkdFbSingleBtn" title="1-Page View">1P</button>
              <button type="button" class="gkd-fb-mini-btn" id="gkdFbFsBtn" title="Fullscreen">⛶</button>
              <button type="button" class="gkd-fb-mini-btn" id="gkdFbCloseBtn" title="Close" style="display:none;">✕</button>
            </div>
          </div>
        </div>
      `;
      shell = document.getElementById("gkdFlipbookShell");

      const menuBtn = shell.querySelector("#gkdFbMenuToggle");
      if (menuBtn) {
        menuBtn.onclick = (ev) => {
          ev.stopPropagation();
          shell.classList.toggle("menu-open");
        };
      }
      const closeBtn = shell.querySelector("#gkdFbCloseBtn");
      if (closeBtn && document.documentElement.dataset.embed === "1") {
        closeBtn.style.display = "inline-flex";
        closeBtn.onclick = (ev) => {
          ev.stopPropagation();
          try { window.parent.postMessage({ type: "gkd-close-stage" }, "*"); } catch {}
        };
      }

      shell.querySelector("#gkdFbRange").onchange = (e) => {
        const tgt = Number(e.target.value);
        flipBookTo(tgt, tgt > pageIdx ? "next" : "prev");
      };
      shell.querySelector("#gkdFbSpreadBtn").onclick = () => {
        singlePage = false;
        updateBookSpreadInPlace(shell);
      };
      shell.querySelector("#gkdFbSingleBtn").onclick = () => {
        singlePage = true;
        updateBookSpreadInPlace(shell);
      };
      shell.querySelector("#gkdFbAutoFitBtn").onclick = () => {
        fbAutoFit = true;
        autoFitFlipbookPages(shell);
        shell.querySelector("#gkdFbAutoFitBtn").classList.add("active");
      };
      shell.querySelector("#gkdFbZoomOut").onclick = () => window.GKD_BOOK_ZOOM(-10);
      shell.querySelector("#gkdFbZoomIn").onclick = () => window.GKD_BOOK_ZOOM(10);
      shell.querySelector("#gkdFbFsBtn").onclick = (ev) => {
        ev.stopPropagation();
        if (!document.fullscreenElement && !fbFullscreen) {
          fbFullscreen = true;
          shell.classList.add("is-fullscreen");
          document.body.classList.add("gkd-fb-fullscreen");
          if (shell.requestFullscreen) {
            shell.requestFullscreen().catch(() => {
              setTimeout(() => autoFitFlipbookPages(shell), 60);
            });
          } else {
            setTimeout(() => autoFitFlipbookPages(shell), 60);
          }
          shell.querySelector("#gkdFbFsBtn").textContent = "✕";
        } else {
          fbFullscreen = false;
          shell.classList.remove("is-fullscreen");
          document.body.classList.remove("gkd-fb-fullscreen");
          if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
          shell.querySelector("#gkdFbFsBtn").textContent = "⛶";
          setTimeout(() => autoFitFlipbookPages(shell), 60);
        }
      };

      // Intuitive direct click-on-page + drag/swipe page turning (ZERO separate side arrow buttons!)
      const zone = shell.querySelector("#gkdFbSwipeZone");
      zone.addEventListener("dragstart", (e) => e.preventDefault());
      let downX = null;
      let downY = null;
      let dragged = false;

      zone.addEventListener("touchstart", (e) => {
        if (e.touches && e.touches[0]) swipeStartX = e.touches[0].clientX;
      }, { passive: true });
      zone.addEventListener("touchend", (e) => {
        if (swipeStartX === null || !e.changedTouches || !e.changedTouches[0]) return;
        const dx = e.changedTouches[0].clientX - swipeStartX;
        swipeStartX = null;
        if (Math.abs(dx) > 45) stepBookPage(dx < 0 ? "next" : "prev");
      }, { passive: true });

      zone.addEventListener("mousedown", (e) => {
        if (e.button !== 0 || e.target.closest("button, a, select, input")) return;
        downX = e.clientX;
        downY = e.clientY;
        dragged = false;
      });
      zone.addEventListener("mouseup", (e) => {
        if (downX === null) return;
        const dx = e.clientX - downX;
        const dy = e.clientY - downY;
        downX = null;
        downY = null;
        if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy)) {
          dragged = true;
          stepBookPage(dx < 0 ? "next" : "prev");
        }
      });

      zone.addEventListener("click", (e) => {
        if (dragged) { dragged = false; return; }
        if (e.target.closest("button, a, select, input")) return;
        const sel = window.getSelection ? window.getSelection().toString() : "";
        if (sel && sel.trim().length > 0) return;

        const pageEl = e.target.closest(".gkd-fb-page");
        if (!pageEl) return;

        if (!singlePage) {
          const side = pageEl.dataset.sheetSide;
          if (side === "right-page") stepBookPage("next");
          else if (side === "left-page") stepBookPage("prev");
        } else {
          const rect = pageEl.getBoundingClientRect();
          const relX = (e.clientX - rect.left) / Math.max(1, rect.width);
          stepBookPage(relX < 0.42 ? "prev" : "next");
        }
      });
    }

    updateBookSpreadInPlace(shell, animDir);
  }

  /* ======================================================================
     2. VIDEO TUTORIAL MODE ("video")
     ====================================================================== */
  function renderVideoTutorial(stage, ctx) {
    const base = getBase();
    const lessons = ctx.chapterLessons || [];
    if (activeLesIdx >= lessons.length) activeLesIdx = 0;
    const les = lessons[activeLesIdx] || lessons[0];
    if (!les) return;

    const vid = findVideoForLesson(ctx.bookKey, ctx.chapterNumber, les.num, activeLesIdx);
    const audInfo = getAudioMeta(findAudioForLesson(ctx.bookKey, ctx.chapterNumber, les.num, activeLesIdx));
    const imgUrl = (vid && vid.story_web_img) ? `${base}/${vid.story_web_img}` : resolveLessonImg(les, base);
    const audioUrl = audInfo.url;

    let videoPlayerHtml = "";
    if (vid && vid.youtube_id) {
      videoPlayerHtml = `
        <div style="position:relative;padding-top:56.25%;border-radius:12px;overflow:hidden;background:#05221D;border:1.5px solid #0D9488;">
          <iframe src="https://www.youtube.com/embed/${esc(vid.youtube_id)}?rel=0" title="${esc(les.title_en)}" style="position:absolute;inset:0;width:100%;height:100%;border:0;" allowfullscreen></iframe>
        </div>`;
    } else if (vid && vid.drive_id) {
      videoPlayerHtml = `
        <div style="position:relative;padding-top:56.25%;border-radius:12px;overflow:hidden;background:#05221D;border:1.5px solid #0D9488;">
          <iframe src="https://drive.google.com/file/d/${esc(vid.drive_id)}/preview" title="${esc(les.title_en)}" style="position:absolute;inset:0;width:100%;height:100%;border:0;" allowfullscreen></iframe>
        </div>`;
    } else {
      videoPlayerHtml = `
        <div style="border-radius:14px;overflow:hidden;background:linear-gradient(135deg,#05221D 0%,#0A3830 100%);border:1.5px solid #0D9488;color:#FFFFFF;">
          <div style="display:grid;grid-template-columns:1.1fr 0.9fr;gap:18px;padding:22px;align-items:center;">
            <div>
              <span style="display:inline-block;padding:4px 10px;border-radius:999px;background:#0F766E;color:#FFFFFF;font-size:0.72rem;font-weight:700;">▶ ${t("Illustrated Classroom Lesson", "காட்சி வகுப்பறைப் பாடம்")}</span>
              <h3 style="margin:10px 0 6px;font-size:1.35rem;color:#FFFFFF;">${esc(t(les.title_en, les.title_ta || les.title_en))}</h3>
              ${les.verse_ta ? `<div style="margin:10px 0;padding:10px 12px;border-left:3px solid #5EEAD4;background:rgba(255,255,255,0.06);border-radius:6px;color:#CCFBF1;font-size:0.95rem;white-space:pre-line;">${esc(les.verse_ta)}</div>` : ""}
              ${les.key_takeaway || les.story_moral ? `<p style="margin:8px 0 0;color:#E2E8F0;font-size:0.9rem;">✦ ${esc(les.key_takeaway || les.story_moral)}</p>` : ""}
            </div>
            <div>${imgUrl ? `<img src="${imgUrl}" alt="${esc(les.title_en)}" style="width:100%;border-radius:10px;border:1.5px solid rgba(94,234,212,0.45);">` : ""}</div>
          </div>
          ${audioUrl ? `<div style="padding:12px 20px;background:rgba(0,0,0,0.28);border-top:1px solid rgba(94,234,212,0.22);display:flex;align-items:center;gap:12px;"><span style="font-size:0.78rem;font-weight:700;color:#A7F3D0;white-space:nowrap;">🎙 ${t("Lesson Narration", "ஆசிரியர் ஒலி")}</span><audio controls style="width:100%;height:36px;" src="${audioUrl}"></audio></div>` : ""}
        </div>`;
    }

    const railHtml = lessons
      .map((l, idx) => {
        const hasV = Boolean(findVideoForLesson(ctx.bookKey, ctx.chapterNumber, l.num, idx));
        return `<button type="button" class="gkd-rail-item${idx === activeLesIdx ? " active" : ""}" data-vid-les="${idx}"><span><strong>${esc(l.num)}</strong> ${esc(t(l.title_en, l.title_ta || l.title_en))}</span><span style="font-size:0.72rem;opacity:0.85;">${hasV ? "HD" : "▶"}</span></button>`;
      })
      .join("");

    stage.innerHTML = `
      <div class="gkd-media-grid">
        <div class="gkd-media-stage" style="border-top-color:#0F766E;">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:14px;">
            <div>
              <div style="font-size:0.74rem;font-weight:800;color:#0F766E;text-transform:uppercase;">${esc(t(ctx.bookTitleEn, ctx.bookTitleTa))} · ${t("Chapter", "இயல்")} ${ctx.chapterNumber}</div>
              <h2 style="margin:3px 0 0;font-size:1.35rem;color:#0F172A;">${esc(les.num)} — ${esc(t(les.title_en, les.title_ta || les.title_en))}</h2>
            </div>
            <div style="display:flex;gap:8px;">
              <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" id="gkdVidPrev" ${activeLesIdx <= 0 ? "disabled" : ""}>← ${t("Prev", "முந்தைய")}</button>
              <button type="button" class="vwa-btn vwa-btn-gold vwa-btn-sm" id="gkdVidNext" ${activeLesIdx >= lessons.length - 1 ? "disabled" : ""}>${t("Next Lesson", "அடுத்த பாடம்")} →</button>
            </div>
          </div>
          ${videoPlayerHtml}
          ${les.meaning ? `<p style="margin:16px 0 0;color:#334155;font-size:0.94rem;line-height:1.7;"><strong>${t("Summary:", "சுருக்கம்:")}</strong> ${esc(trP(les.meaning))}</p>` : ""}
        </div>
        <aside class="gkd-media-rail">
          <h4 style="margin:0 0 10px;font-size:0.82rem;text-transform:uppercase;letter-spacing:0.06em;color:#0F766E;">🎬 ${t("Chapter Lessons", "இயல் பாடங்கள்")}</h4>
          ${railHtml}
        </aside>
      </div>
      ${renderProgressStripHtml(ctx)}`;

    bindProgressStrip(stage, ctx);
    stage.querySelectorAll("[data-vid-les]").forEach((b) => { b.onclick = () => { activeLesIdx = Number(b.dataset.vidLes); renderVideoTutorial(stage, ctx); }; });
    const prev = stage.querySelector("#gkdVidPrev");
    const next = stage.querySelector("#gkdVidNext");
    if (prev) prev.onclick = () => { if (activeLesIdx > 0) { activeLesIdx--; renderVideoTutorial(stage, ctx); } };
    if (next) next.onclick = () => { if (activeLesIdx < lessons.length - 1) { activeLesIdx++; renderVideoTutorial(stage, ctx); } };
  }

  /* ======================================================================
     3. AUDIO TUTORIAL MODE ("audio")
     ====================================================================== */
  function renderAudioTutorial(stage, ctx) {
    const base = getBase();
    const lessons = ctx.chapterLessons || [];
    if (activeLesIdx >= lessons.length) activeLesIdx = 0;
    const les = lessons[activeLesIdx] || lessons[0];
    if (!les) return;

    const audInfo = getAudioMeta(findAudioForLesson(ctx.bookKey, ctx.chapterNumber, les.num, activeLesIdx));
    const audioUrl = audInfo.url;
    const imgUrl = resolveLessonImg(les, base) || `${base}/assets/covers/en/book_${encodeURIComponent(ctx.bookKey)}_en.jpg?v=12.0`;

    const railHtml = lessons
      .map((l, idx) => {
        const aInfo = getAudioMeta(findAudioForLesson(ctx.bookKey, ctx.chapterNumber, l.num, idx));
        return `<button type="button" class="gkd-rail-item${idx === activeLesIdx ? " active" : ""}" data-aud-les="${idx}"><span><strong>${esc(l.num)}</strong> ${esc(t(l.title_en, l.title_ta || l.title_en))}</span><span style="font-size:0.72rem;opacity:0.85;">${aInfo.durLabel || "🎧"}</span></button>`;
      })
      .join("");

    stage.innerHTML = `
      <div class="gkd-media-grid">
        <div class="gkd-media-stage" style="border-top-color:#0F766E;">
          <div style="display:flex;gap:18px;align-items:center;flex-wrap:wrap;padding:18px;border-radius:14px;background:linear-gradient(135deg,#05221D 0%,#0A3830 100%);color:#FFFFFF;">
            <img src="${imgUrl}" alt="${esc(les.title_en)}" style="width:128px;height:128px;object-fit:cover;border-radius:12px;border:2px solid #5EEAD4;flex-shrink:0;" onerror="this.style.display='none'">
            <div style="flex:1;min-width:220px;">
              <div style="font-size:0.72rem;font-weight:800;color:#A7F3D0;text-transform:uppercase;letter-spacing:0.08em;">🎧 ${t("Audio Tutorial", "ஒலி வகுப்பு")} · ${esc(t(ctx.bookTitleEn, ctx.bookTitleTa))}</div>
              <h2 style="margin:5px 0 4px;font-size:1.35rem;color:#FFFFFF;">${esc(les.num)} — ${esc(t(les.title_en, les.title_ta || les.title_en))}</h2>
              ${
                audioUrl
                  ? `<audio id="gkdStudioAudioEl" controls style="width:100%;margin-top:10px;height:38px;" src="${audioUrl}"></audio>
                     <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:8px;align-items:center;">
                       <button type="button" class="gkd-fb-btn" id="gkdAudBack10">↺ -10s</button>
                       <button type="button" class="gkd-fb-btn" id="gkdAudFwd10">+10s ↻</button>
                       ${[0.85, 1.0, 1.15, 1.25].map((sp) => `<button type="button" class="gkd-fb-btn${audioSpeed === sp ? " active" : ""}" data-aud-spd="${sp}">${sp}x</button>`).join("")}
                       <label style="margin-left:auto;font-size:0.76rem;color:#CCFBF1;display:inline-flex;align-items:center;gap:5px;cursor:pointer;">
                         <input type="checkbox" id="gkdAudAutoNext" ${audioAutoNext ? "checked" : ""}> ${t("Auto-Next", "தொடர் இயக்கம்")}
                       </label>
                     </div>`
                  : `<div style="margin-top:10px;padding:10px 12px;border-radius:8px;background:rgba(255,255,255,0.08);font-size:0.84rem;color:#CCFBF1;">
                       ✦ ${t("Listen using built-in voice reading while studio narration for this volume is prepared:", "இந்நூலின் ஒலிப்பதிவு தயாராகும் வரை வாசிப்பு ஒலியைப் பயன்படுத்தலாம்:")}
                       <button type="button" class="gkd-fb-btn active" id="gkdTtsSpeakBtn" style="margin-left:8px;">🔊 ${t("Read Aloud", "உரக்கப் படி")}</button>
                     </div>`
              }
            </div>
          </div>

          <div style="margin-top:18px;display:flex;flex-direction:column;gap:12px;">
            ${les.verse_ta ? `<div class="gkd-fb-verse">${esc(les.verse_ta)}</div>` : ""}
            ${les.meaning ? `<p style="margin:0;font-size:0.95rem;line-height:1.75;color:#1E293B;"><strong>${t("Meaning:", "பொருள்:")}</strong> ${esc(trP(les.meaning))}</p>` : ""}
            ${les.key_takeaway || les.story_moral ? `<div style="padding:12px 14px;border-radius:10px;background:#F0FDFA;border-left:4px solid #0F766E;color:#0F172A;font-size:0.92rem;"><strong>✦ ${t("Essence:", "மையக் கருத்து:")}</strong> ${esc(trP(les.key_takeaway || les.story_moral))}</div>` : ""}
          </div>
        </div>

        <aside class="gkd-media-rail">
          <h4 style="margin:0 0 10px;font-size:0.82rem;text-transform:uppercase;letter-spacing:0.06em;color:#0F766E;">🎧 ${t("Chapter Audio", "இயல் ஒலிப் பாடங்கள்")}</h4>
          ${railHtml}
        </aside>
      </div>
      ${renderProgressStripHtml(ctx)}`;

    bindProgressStrip(stage, ctx);
    const audioEl = stage.querySelector("#gkdStudioAudioEl");
    if (audioEl) {
      audioEl.playbackRate = audioSpeed;
      audioEl.onended = () => {
        if (audioAutoNext && activeLesIdx < lessons.length - 1) {
          activeLesIdx++;
          renderAudioTutorial(stage, ctx);
          setTimeout(() => {
            const nxt = document.getElementById("gkdStudioAudioEl");
            if (nxt) nxt.play().catch(() => {});
          }, 120);
        }
      };
      stage.querySelector("#gkdAudBack10").onclick = () => { audioEl.currentTime = Math.max(0, audioEl.currentTime - 10); };
      stage.querySelector("#gkdAudFwd10").onclick = () => { audioEl.currentTime = Math.min(audioEl.duration || 9999, audioEl.currentTime + 10); };
      stage.querySelectorAll("[data-aud-spd]").forEach((b) => {
        b.onclick = () => { audioSpeed = Number(b.dataset.audSpd); audioEl.playbackRate = audioSpeed; renderAudioTutorial(stage, ctx); };
      });
      stage.querySelector("#gkdAudAutoNext").onchange = (e) => { audioAutoNext = e.target.checked; };
    }
    const ttsBtn = stage.querySelector("#gkdTtsSpeakBtn");
    if (ttsBtn && window.speechSynthesis) {
      ttsBtn.onclick = () => {
        window.speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance([les.title_en, les.meaning, les.key_takeaway].filter(Boolean).join(". "));
        u.lang = isTa() ? "ta-IN" : "en-IN";
        window.speechSynthesis.speak(u);
      };
    }
    stage.querySelectorAll("[data-aud-les]").forEach((b) => {
      b.onclick = () => { activeLesIdx = Number(b.dataset.audLes); renderAudioTutorial(stage, ctx); };
    });
  }

  /* ======================================================================
     MASTER 4-MODE SWITCHER (book · web · audio · video)
     ====================================================================== */
  function normalizeView(view) {
    const v = String(view || "book").toLowerCase();
    if (v === "pdf") return "book";
    if (v === "doc") return "web";
    return VALID_VIEWS.includes(v) ? v : "book";
  }

  const ACADEMIC_BOOK_KEYS = new Set(["A", "B", "C", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "15"]);
  function isAcademicCtx(ctx) {
    if (!ctx || !ctx.bookKey) return true;
    const api = getApi();
    const rawBook = api && api.getBookData ? api.getBookData() : null;
    if (window.GKD_IS_ACADEMIC_BOOK) return Boolean(window.GKD_IS_ACADEMIC_BOOK(ctx.bookKey, rawBook));
    return ACADEMIC_BOOK_KEYS.has(String(ctx.bookKey).trim().toUpperCase());
  }

  function setReaderView(view, opts = {}) {
    const ctx = getCtx();
    const isAcad = isAcademicCtx(ctx);
    let clean = normalizeView(view);
    if (ctx && ctx.bookKey && !isAcad && (clean === "audio" || clean === "video")) {
      clean = "book";
    }
    currentView = clean;
    document.body.dataset.readerView = clean;
    if (ctx && ctx.bookKey) {
      document.body.classList.toggle("gkd-pure-reading-book", !isAcad);
    }
    syncPillUI(clean);
    if (!opts.skipUrl) syncUrlView(clean);

    const paneReader = document.getElementById("paneReader");
    const panePdf = document.getElementById("panePdfViewer");
    const stage = ensureStage();

    if (clean === "web") {
      if (stage) stage.style.display = "none";
      if (panePdf) { panePdf.classList.remove("active"); panePdf.style.display = "none"; }
      if (paneReader) { paneReader.classList.add("active"); paneReader.style.display = ""; }
      mountWebProgressStrip();
      if (!opts.skipScroll) window.scrollTo({ top: 0, behavior: "instant" });
      return;
    }

    // book | audio | video render cleanly inside #gkdModeStage
    if (paneReader) { paneReader.classList.remove("active"); paneReader.style.display = "none"; }
    if (panePdf) { panePdf.classList.remove("active"); panePdf.style.display = "none"; }
    if (!stage) return;
    stage.style.display = "";

    if (!ctx || !ctx.bookKey) {
      stage.innerHTML = `<div class="vwa-card" style="padding:36px;text-align:center;color:#0F766E;font-weight:700;">${t("Loading book…", "நூல் ஏற்றப்படுகிறது…")}</div>`;
      return;
    }

    if (clean === "book") renderBookFlipbook(stage, ctx);
    else if (clean === "video") renderVideoTutorial(stage, ctx);
    else if (clean === "audio") renderAudioTutorial(stage, ctx);

    if (!opts.skipScroll) window.scrollTo({ top: 0, behavior: "instant" });
  }

  window.GKD_SET_READER_VIEW = setReaderView;
  window.GKD_OPEN_CHAPTER_ASSESSMENT = () => openChapterAssessmentModal(getCtx());
  window.GKD_BOOK_ZOOM = (delta) => {
    if (currentView !== "book") return false;
    const shell = document.getElementById("gkdFlipbookShell");
    if (!shell) return false;
    if (fbAutoFit) {
      const cur = parseFloat(shell.querySelector(".gkd-fb-spread > .gkd-fb-page")?.style.getPropertyValue("--page-scale")) || 1;
      fbZoom = Math.round(cur * 100);
      fbAutoFit = false;
      const autoBtn = shell.querySelector("#gkdFbAutoFitBtn");
      if (autoBtn) autoBtn.classList.remove("active");
    }
    fbZoom = Math.max(60, Math.min(185, fbZoom + delta));
    autoFitFlipbookPages(shell);
    return true;
  };

  function bindModePills() {
    document.querySelectorAll("[data-reader-view]").forEach((btn) => {
      if (btn.dataset.boundView) return;
      btn.dataset.boundView = "1";
      btn.addEventListener("click", (ev) => {
        ev.preventDefault();
        setReaderView(btn.dataset.readerView);
      });
    });
  }

  // Re-fit Book Reader pages smoothly on resize or fullscreen toggle
  window.addEventListener("resize", () => {
    if (currentView !== "book") return;
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => {
      const stage = document.getElementById("gkdModeStage");
      if (stage) autoFitFlipbookPages(stage);
    }, 90);
  });

  // Sync browser fullscreen enter/exit cleanly WITHOUT destroying #gkdFlipbookShell
  document.addEventListener("fullscreenchange", () => {
    const shell = document.getElementById("gkdFlipbookShell");
    const isNowFs = Boolean(document.fullscreenElement);
    fbFullscreen = isNowFs;
    document.body.classList.toggle("gkd-fb-fullscreen", isNowFs);
    if (shell) {
      shell.classList.toggle("is-fullscreen", isNowFs);
      const fsBtn = shell.querySelector("#gkdFbFsBtn");
      if (fsBtn) fsBtn.textContent = isNowFs ? "✕" : "⛶";
      setTimeout(() => autoFitFlipbookPages(shell), 60);
    }
  });

  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") {
      const ov = document.getElementById("gkdAssessOverlay");
      if (ov) { ov.remove(); return; }
      if (fbFullscreen && !document.fullscreenElement) {
        fbFullscreen = false;
        document.body.classList.remove("gkd-fb-fullscreen");
        const shell = document.getElementById("gkdFlipbookShell");
        if (shell) {
          shell.classList.remove("is-fullscreen");
          const fsBtn = shell.querySelector("#gkdFbFsBtn");
          if (fsBtn) fsBtn.textContent = "⛶";
          setTimeout(() => autoFitFlipbookPages(shell), 60);
        }
        return;
      }
    }
    if (currentView !== "book") return;
    const tag = (ev.target && ev.target.tagName) || "";
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(tag)) return;
    if (ev.key === "ArrowRight" || ev.key === " ") {
      ev.preventDefault();
      stepBookPage("next");
    } else if (ev.key === "ArrowLeft") {
      ev.preventDefault();
      stepBookPage("prev");
    } else if (ev.key === "+" || ev.key === "=") {
      ev.preventDefault();
      window.GKD_BOOK_ZOOM(10);
    } else if (ev.key === "-" || ev.key === "_") {
      ev.preventDefault();
      window.GKD_BOOK_ZOOM(-10);
    }
  });

  window.addEventListener("gkd:reader-rendered", () => {
    bindModePills();
    const ctx = getCtx();
    if (currentView === "web") {
      mountWebProgressStrip();
      return;
    }
    activeLesIdx = 0;
    if (currentView === "book" && ctx) {
      const built = buildBookPages(ctx);
      const match = built.chStartPages.find((c) => c.cIdx === ctx.chapterIndex);
      pageIdx = match && ctx.chapterIndex > 0 ? match.pageNum - 1 : 0;
    }
    setReaderView(currentView, { skipUrl: true, skipScroll: true });
  });

  const refreshModeLang = () => {
    if (currentView !== "web") setReaderView(currentView, { skipUrl: true, skipScroll: true });
  };
  window.addEventListener("vwa:lang-changed", refreshModeLang);
  window.addEventListener("vwa:i18n-ready", refreshModeLang);
  window.addEventListener("gkd:book-prose-ready", refreshModeLang);

  window.addEventListener("gkd:portal-ready", () => {
    bindModePills();
    const p = new URLSearchParams(location.search);
    currentView = normalizeView(p.get("view") || "book");
    syncPillUI(currentView);
    if (currentView !== "web") {
      setTimeout(() => setReaderView(currentView, { skipUrl: true }), 180);
    } else {
      setReaderView("web", { skipUrl: true });
    }
  });

  document.addEventListener("DOMContentLoaded", bindModePills);
})();
