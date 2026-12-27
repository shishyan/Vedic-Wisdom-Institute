/**
 * Guru Kula Desam — 6-Mode Studio Reader (v16.0)
 * Modes on the Silk-Mandala Sub-Navigation Bar (ONLY the active pill highlighted in Warm Red):
 *   1. video — Video Tutorial (1080p Classroom Video or Synced Illustrated Classroom + Playlist)
 *   2. audio — Audio Tutorial (Studio Audio Player, Speed Controls, Auto-Next, Synced Transcript)
 *   3. web   — Web Reader (Interactive Gurukulam Web Book Pane + Assessment Progress Strip)
 *   4. book  — Book Reader (Archive.org-style Swipeable 2-Page Flipbook · Real em-Scale Zoom · True Fullscreen)
 *   5. pdf   — PDF Reader (Background-Free Canvas · Zoom · Resizable Height · Color/B&W · True Fullscreen)
 *   6. doc   — Document Reader (Clean Academic Monograph · Print / Copy / Download .md)
 *
 * Universal LMS Progress + Chapter Assessment Popup Modal works identically across ALL 6 modes!
 */
(() => {
  "use strict";

  const VALID_VIEWS = ["video", "audio", "web", "book", "pdf", "doc"];
  let currentView = "web";
  let bookPages = [];
  let pageIdx = 0;
  let singlePage = window.innerWidth < 960;
  let fbZoom = 100; // 80..150, drives --fb-scale CSS variable
  let fbFullscreen = false;
  let pdfEdition = "color";
  let pdfZoom = 100; // 75..150
  let pdfHeight = 760; // px
  let pdfFullscreen = false;
  let activeLesIdx = 0;
  let audioSpeed = 1.0;
  let audioAutoNext = true;
  let swipeStartX = null;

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

  function mountWebProgressStrip(ctx) {
    const pane = document.getElementById("paneReader");
    if (!pane || !ctx) return;
    let host = document.getElementById("gkdWebProgressHost");
    if (!host) {
      host = document.createElement("div");
      host.id = "gkdWebProgressHost";
      host.style.maxWidth = "1120px";
      host.style.margin = "16px auto 28px";
      host.style.padding = "0 18px";
      pane.appendChild(host);
    }
    host.innerHTML = renderProgressStripHtml(ctx);
    bindProgressStrip(host, ctx);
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
    return `${base}/assets/chapters/${String(raw).replace(/\.[^.]+$/, ".jpg")}`;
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
    const coverEn = `${base}/assets/covers/en/book_${encodeURIComponent(bookKey)}_en.jpg?v=12.0`;
    const coverCur = `${base}/assets/covers/${curL}/book_${encodeURIComponent(bookKey)}_${curL}.jpg?v=12.0`;
    const pages = [];

    pages.push({
      type: "cover",
      chIdx: 0,
      headerLeft: "GURU KULA DESAM",
      headerRight: `BOOK ${bookKey}`,
      html: `
        <img src="${coverCur}" alt="${esc(t(ctx.bookTitleEn, ctx.bookTitleTa))}" onerror="this.src='${coverEn}'">
        <div style="margin-top:14px;font-size:0.75em;letter-spacing:0.12em;text-transform:uppercase;color:#A7F3D0;font-weight:700;">
          ${t("Duty. Dignity. Discipline.", "கடமை. கண்ணியம். கட்டுப்பாடு.")}
        </div>
        <h2 style="margin:6px 0 4px;color:#FFFFFF;font-family:'Cinzel','Playfair Display',serif;">${esc(t(ctx.bookTitleEn, ctx.bookTitleTa))}</h2>
        <div style="font-size:0.95em;color:#CCFBF1;">${esc(isTa() ? ctx.bookTitleEn : ctx.bookTitleTa)}</div>
        <div style="margin-top:12px;font-size:0.78em;color:#94A3B8;">
          ${t("Swipe left/right or press → to turn page", "பக்கத்தைத் திருப்ப ஸ்வைப் செய்க அல்லது → அழுத்தவும்")}
        </div>
      `,
    });

    const tocPageIdx = pages.length;
    pages.push({
      type: "toc",
      chIdx: 0,
      headerLeft: t("Table of Contents", "பொருளடக்கம்"),
      headerRight: esc(t(ctx.bookTitleEn, ctx.bookTitleTa)),
      html: "",
    });

    const chStartPages = [];

    chapters.forEach((ch, cIdx) => {
      const chNum = ch.num || cIdx + 1;
      const chTitle = t(ch.title_en || `Chapter ${chNum}`, ch.title_ta || ch.title_en || `இயல் ${chNum}`);
      chStartPages.push({ cIdx, chNum, chTitle, pageNum: pages.length + 1 });

      const outcomes = Array.isArray(ch.learning_outcomes) ? ch.learning_outcomes : [];
      pages.push({
        type: "chapter",
        chIdx: cIdx,
        headerLeft: `${t("Chapter", "இயல்")} ${chNum}`,
        headerRight: esc(t(ctx.bookTitleEn, ctx.bookTitleTa)),
        html: `
          <div style="margin:auto 0;display:flex;flex-direction:column;gap:12px;">
            <span style="display:inline-block;width:fit-content;padding:4px 11px;border-radius:999px;background:#E6F6F4;color:#0F766E;font-size:0.74em;font-weight:800;letter-spacing:0.06em;text-transform:uppercase;">
              ${t(`Chapter ${chNum}`, `இயல் ${chNum}`)}
            </span>
            <h2 style="margin:0;line-height:1.25;color:#0F172A;">${esc(chTitle)}</h2>
            ${ch.title_ta && !isTa() ? `<div style="font-size:1.05em;font-weight:700;color:#0F766E;">${esc(ch.title_ta)}</div>` : ""}
            ${ch.intro ? `<p style="margin:4px 0 0;color:#334155;">${esc(trP(ch.intro))}</p>` : ""}
            ${
              outcomes.length
                ? `<div style="margin-top:8px;padding:12px 14px;border-radius:10px;background:#F0FDFA;border:1px solid #99D5CE;">
                    <div style="font-size:0.74em;font-weight:800;color:#0F766E;text-transform:uppercase;margin-bottom:6px;">✦ ${t("Chapter Intentions", "கற்றல் நோக்கங்கள்")}</div>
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
        const lNum = les.num || `${chNum}.${lIdx + 1}`;
        const lTitleEn = les.title_en || `Lesson ${lNum}`;
        const lTitleTa = les.title_ta || "";
        const imgUrl = resolveLessonImg(les, base);
        const storyTxt = les.story || les.explanation || les.meaning || "";
        pages.push({
          type: "lesson",
          chIdx: cIdx,
          lesIdx: lIdx,
          headerLeft: `${t("Ch.", "இயல்")} ${chNum} · ${esc(chTitle).slice(0, 28)}`,
          headerRight: `${t("Lesson", "பாடம்")} ${esc(lNum)}`,
          html: `
            <div>
              <div style="font-size:0.72em;font-weight:800;color:#0F766E;text-transform:uppercase;letter-spacing:0.06em;">${t("Lesson", "பாடம்")} ${esc(lNum)}</div>
              <h3 style="margin:3px 0 2px;line-height:1.3;color:#0F172A;">${esc(t(lTitleEn, lTitleTa || lTitleEn))}</h3>
              ${lTitleTa && !isTa() ? `<div style="font-size:0.86em;color:#0F766E;font-weight:600;">${esc(lTitleTa)}</div>` : ""}
            </div>
            ${imgUrl ? `<img class="gkd-fb-art" src="${imgUrl}" alt="${esc(lTitleEn)}" loading="lazy" onerror="this.style.display='none'">` : ""}
            ${les.verse_ta ? `<div class="gkd-fb-verse">${esc(les.verse_ta)}</div>` : ""}
            ${les.meaning ? `<p style="margin:0;color:#1E293B;"><strong>${t("Meaning:", "பொருள்:")}</strong> ${esc(trP(les.meaning))}</p>` : ""}
            ${les.story_title ? `<div style="font-size:0.86em;font-weight:800;color:#0F766E;margin-top:2px;">📖 ${esc(trP(les.story_title))}</div>` : ""}
            ${storyTxt && storyTxt !== les.meaning ? `<p style="margin:0;color:#334155;">${esc(String(trP(storyTxt)).slice(0, 620))}${String(trP(storyTxt)).length > 620 ? "…" : ""}</p>` : ""}
            ${
              les.key_takeaway || les.story_moral
                ? `<div style="margin-top:4px;padding:9px 12px;border-radius:8px;background:#F0FDFA;border-left:3px solid #0F766E;font-size:0.86em;color:#0F172A;">
                    <strong>✦ ${t("Essence:", "மையக் கருத்து:")}</strong> ${esc(trP(les.key_takeaway || les.story_moral))}
                  </div>`
                : ""
            }
          `,
        });
      });
    });

    pages[tocPageIdx].html = `
      <h3 style="margin:0 0 4px;color:#0F172A;">${t("Table of Contents", "பொருளடக்கம்")}</h3>
      <p style="margin:0 0 10px;color:#64748B;">${t("Choose any chapter to open its pages directly.", "எந்த இயலுக்கும் உடனே திருப்ப இங்கே கிளிக் செய்க.")}</p>
      <div style="display:flex;flex-direction:column;gap:6px;">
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

  function renderBookFlipbook(stage, ctx, animDir = "") {
    const built = buildBookPages(ctx);
    bookPages = built.pages;
    const total = bookPages.length;
    if (pageIdx >= total) pageIdx = 0;
    if (!singlePage && pageIdx > 0 && pageIdx % 2 === 1) pageIdx = Math.max(0, pageIdx - 1);

    const step = singlePage ? 1 : 2;
    const leftPage = bookPages[pageIdx];
    const rightPage = !singlePage && pageIdx + 1 < total ? bookPages[pageIdx + 1] : null;
    const pageRangeLabel = rightPage
      ? `${t("Pages", "பக்கங்கள்")} ${pageIdx + 1}–${pageIdx + 2} / ${total}`
      : `${t("Page", "பக்கம்")} ${pageIdx + 1} / ${total}`;
    const scaleVal = (fbZoom / 100).toFixed(2);
    const prog = getChapterProgress(ctx);

    const renderSingleSheet = (pg, num, sideCls) => {
      if (!pg) {
        return `<div class="gkd-fb-page ${sideCls}" style="justify-content:center;align-items:center;color:#94A3B8;font-style:italic;">
          <div>✦ ${t("End of Book — Wishing You Inner Clarity!", "நூல் நிறைவுற்றது — நல்வாழ்த்துகள்!")}</div>
        </div>`;
      }
      if (pg.type === "cover") {
        return `<div class="gkd-fb-page ${sideCls} gkd-fb-cover-page">${pg.html}<div class="gkd-fb-page-num" style="background:none;color:#94A3B8;">— ${num} —</div></div>`;
      }
      return `
        <div class="gkd-fb-page ${sideCls}">
          <div class="gkd-fb-running-head">
            <span>${pg.headerLeft}</span>
            <span>${pg.headerRight}</span>
          </div>
          ${pg.html}
          <div class="gkd-fb-page-num">— ${num} —</div>
        </div>`;
    };

    const chOpts = built.chStartPages
      .map(
        (c) =>
          `<option value="${c.pageNum - 1}"${leftPage && leftPage.chIdx === c.cIdx ? " selected" : ""}>Ch.${c.chNum}: ${esc(c.chTitle.slice(0, 34))} (p.${c.pageNum})</option>`
      )
      .join("");

    stage.innerHTML = `
      <div class="gkd-fb-shell${fbFullscreen ? " is-fullscreen" : ""}" id="gkdFlipbookShell" style="--fb-scale:${scaleVal};">
        <div class="gkd-fb-topbar">
          <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
            <span style="font-size:0.75rem;font-weight:800;text-transform:uppercase;letter-spacing:0.08em;color:#A7F3D0;">📚 ${t("Book Reader", "புத்தக வாசிப்பு")}</span>
            <select id="gkdFbChSelect" style="padding:5px 10px;border-radius:8px;border:1px solid #0D9488;background:#082B25;color:#FFFFFF;font-size:0.8rem;font-weight:600;">
              <option value="0">${t("Cover & Table of Contents", "அட்டை & பொருளடக்கம்")}</option>
              ${chOpts}
            </select>
          </div>
          <div class="gkd-fb-controls">
            <button type="button" class="gkd-fb-btn${!singlePage ? " active" : ""}" id="gkdFbSpreadBtn">${t("2-Page", "2-பக்கம்")}</button>
            <button type="button" class="gkd-fb-btn${singlePage ? " active" : ""}" id="gkdFbSingleBtn">${t("1-Page", "1-பக்கம்")}</button>
            <button type="button" class="gkd-fb-btn" id="gkdFbZoomOut" title="Decrease font size">A−</button>
            <span style="font-size:0.76rem;color:#A7F3D0;font-weight:700;min-width:42px;text-align:center;">${fbZoom}%</span>
            <button type="button" class="gkd-fb-btn" id="gkdFbZoomIn" title="Increase font size">A+</button>
            <button type="button" class="gkd-fb-btn" data-open-ch-assess="1">✦ ${prog.assessed ? t("Completed ✓", "நிறைவு ✓") : t("Assessment", "மதிப்பீடு")}</button>
            <button type="button" class="gkd-fb-btn" id="gkdFbFsBtn">${fbFullscreen ? "✕ " + t("Exit Fullscreen", "வெளியேறு") : "⛶ " + t("Fullscreen", "முழுத்திரை")}</button>
          </div>
        </div>

        <div class="gkd-fb-stage" id="gkdFbSwipeZone">
          <button type="button" class="gkd-fb-nav-arrow prev" id="gkdFbPrev" ${pageIdx <= 0 ? "disabled" : ""} aria-label="Previous Page">‹</button>
          <div class="gkd-fb-spread${singlePage ? " single-page" : ""}${animDir === "next" ? " turning-next" : animDir === "prev" ? " turning-prev" : ""}">
            ${renderSingleSheet(leftPage, pageIdx + 1, "left-page")}
            ${!singlePage ? renderSingleSheet(rightPage, pageIdx + 2, "right-page") : ""}
          </div>
          <button type="button" class="gkd-fb-nav-arrow next" id="gkdFbNext" ${pageIdx + step >= total ? "disabled" : ""} aria-label="Next Page">›</button>
        </div>

        <div class="gkd-fb-scrubber">
          <span style="font-size:0.78rem;font-weight:700;color:#CCFBF1;white-space:nowrap;">${pageRangeLabel}</span>
          <input type="range" id="gkdFbRange" min="0" max="${Math.max(0, total - 1)}" value="${pageIdx}" aria-label="Jump to page">
          <span style="font-size:0.74rem;color:#94A3B8;white-space:nowrap;">${t("Swipe left/right or press ← / →", "ஸ்வைப் செய்க அல்லது ← / →")}</span>
        </div>
      </div>
      ${!fbFullscreen ? renderProgressStripHtml(ctx) : ""}
    `;

    bindProgressStrip(stage, ctx);

    const flipTo = (newIdx, dir) => {
      let target = Math.max(0, Math.min(total - 1, newIdx));
      if (!singlePage && target > 0 && target % 2 === 1) target = Math.max(0, target - 1);
      pageIdx = target;
      renderBookFlipbook(stage, ctx, dir);
    };

    stage.querySelector("#gkdFbPrev").onclick = () => flipTo(pageIdx - step, "prev");
    stage.querySelector("#gkdFbNext").onclick = () => flipTo(pageIdx + step, "next");
    stage.querySelector("#gkdFbRange").onchange = (e) => flipTo(Number(e.target.value), "next");
    stage.querySelector("#gkdFbChSelect").onchange = (e) => flipTo(Number(e.target.value), "next");
    stage.querySelector("#gkdFbSpreadBtn").onclick = () => { singlePage = false; renderBookFlipbook(stage, ctx); };
    stage.querySelector("#gkdFbSingleBtn").onclick = () => { singlePage = true; renderBookFlipbook(stage, ctx); };
    stage.querySelector("#gkdFbZoomOut").onclick = () => { fbZoom = Math.max(80, fbZoom - 10); renderBookFlipbook(stage, ctx); };
    stage.querySelector("#gkdFbZoomIn").onclick = () => { fbZoom = Math.min(150, fbZoom + 10); renderBookFlipbook(stage, ctx); };
    stage.querySelector("#gkdFbFsBtn").onclick = () => {
      const sh = document.getElementById("gkdFlipbookShell");
      if (!fbFullscreen) {
        fbFullscreen = true;
        renderBookFlipbook(stage, ctx);
        const fresh = document.getElementById("gkdFlipbookShell");
        if (fresh && fresh.requestFullscreen) fresh.requestFullscreen().catch(() => {});
      } else {
        fbFullscreen = false;
        if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
        renderBookFlipbook(stage, ctx);
      }
    };
    stage.querySelectorAll("[data-fb-jump]").forEach((b) => {
      b.onclick = () => flipTo(Number(b.dataset.fbJump), "next");
    });

    const zone = stage.querySelector("#gkdFbSwipeZone");
    const onStart = (x) => { swipeStartX = x; };
    const onEnd = (x) => {
      if (swipeStartX === null) return;
      const dx = x - swipeStartX;
      swipeStartX = null;
      if (Math.abs(dx) > 55) {
        if (dx < 0 && pageIdx + step < total) flipTo(pageIdx + step, "next");
        else if (dx > 0 && pageIdx > 0) flipTo(pageIdx - step, "prev");
      }
    };
    zone.ontouchstart = (e) => onStart(e.touches[0].clientX);
    zone.ontouchend = (e) => onEnd(e.changedTouches[0].clientX);
    zone.onmousedown = (e) => { if (!e.target.closest("button, a, select, input")) onStart(e.clientX); };
    zone.onmouseup = (e) => onEnd(e.clientX);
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
     4. PDF READER MODE ("pdf" — ZERO Background Box · Zoom · Resize · Fullscreen)
     ====================================================================== */
  function resolvePdfUrl(ctx, edition) {
    const base = getBase();
    const api = getApi();
    const cat = api && api.getCatalog ? api.getCatalog() : null;
    const meta = cat && cat.books ? cat.books.find((b) => String(b.key) === String(ctx.bookKey)) : null;
    const lang = isTa() ? "ta" : "en";
    const edKey = edition === "bw" ? "pdf_bw" : "pdf_color";
    let rel = (meta && (meta[`${edKey}_${lang}`] || meta[edKey] || meta.pdf_color || meta.pdf_bw)) || "";
    if (!rel && meta && meta.pdfs) {
      rel = meta.pdfs[edition] || meta.pdfs.color || meta.pdfs.bw || "";
    }
    if (!rel) return "";
    // Convert Google Drive /open?id=... or /view links to embeddable /preview URLs!
    const mId = String(rel).match(/(?:[?&]id=|\/file\/d\/)([A-Za-z0-9_-]{15,})/);
    if (mId && /drive\.google\.com/i.test(rel)) {
      return `https://drive.google.com/file/d/${mId[1]}/preview`;
    }
    return rel.startsWith("http") ? rel : `${base}/${rel.replace(/^\/+/, "")}`;
  }

  function renderPdfClean(stage, ctx) {
    const pdfUrl = resolvePdfUrl(ctx, pdfEdition);
    const frameW = Math.min(100, Math.round(pdfZoom));
    const iframeStyle =
      pdfZoom <= 100
        ? `width:${frameW}%;height:${pdfHeight}px;`
        : `width:${pdfZoom}%;height:${Math.round(pdfHeight * (pdfZoom / 100))}px;`;

    stage.innerHTML = `
      <div class="gkd-pdf-clean-wrap${pdfFullscreen ? " is-fullscreen" : ""}" id="gkdPdfCleanWrap">
        <div class="gkd-pdf-clean-bar">
          <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
            <strong style="font-size:0.86rem;color:#0F766E;">📄 ${esc(t(ctx.bookTitleEn, ctx.bookTitleTa))}</strong>
            <button type="button" class="vwa-btn vwa-btn-sm ${pdfEdition === "color" ? "vwa-btn-gold" : "vwa-btn-outline"}" id="gkdPdfEdColor">${t("Color Edition", "வண்ணப் பதிப்பு")}</button>
            <button type="button" class="vwa-btn vwa-btn-sm ${pdfEdition === "bw" ? "vwa-btn-gold" : "vwa-btn-outline"}" id="gkdPdfEdBw">${t("Print B&W", "அச்சு கருப்பு-வெள்ளை")}</button>
          </div>
          <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
            <button type="button" class="vwa-btn vwa-btn-sm vwa-btn-outline" id="gkdPdfZOut">−</button>
            <span style="font-size:0.78rem;font-weight:700;color:#0F766E;min-width:44px;text-align:center;">${pdfZoom}%</span>
            <button type="button" class="vwa-btn vwa-btn-sm vwa-btn-outline" id="gkdPdfZIn">+</button>
            <select id="gkdPdfSizeSel" style="padding:5px 8px;border-radius:8px;border:1px solid #99D5CE;font-size:0.78rem;font-weight:600;color:#0F172A;background:#FFFFFF;" aria-label="PDF viewer height">
              <option value="600"${pdfHeight === 600 ? " selected" : ""}>${t("Compact", "சிறியது")}</option>
              <option value="760"${pdfHeight === 760 ? " selected" : ""}>${t("Standard", "நடுத்தரம்")}</option>
              <option value="1020"${pdfHeight === 1020 ? " selected" : ""}>${t("Tall", "உயரம்")}</option>
            </select>
            ${pdfUrl ? `<a class="vwa-btn vwa-btn-sm vwa-btn-outline" href="${pdfUrl}" target="_blank" rel="noopener">↗ ${t("Open PDF", "தனித் தாவல்")}</a>` : ""}
            <button type="button" class="vwa-btn vwa-btn-sm vwa-btn-outline" id="gkdPdfFsBtn">${pdfFullscreen ? "✕ " + t("Exit", "வெளியேறு") : "⛶ " + t("Fullscreen", "முழுத்திரை")}</button>
          </div>
        </div>

        <div class="gkd-pdf-frame-host" style="height:${pdfFullscreen ? "calc(100vh - 90px)" : `${pdfHeight}px`};">
          ${
            pdfUrl
              ? `<iframe src="${pdfUrl}#zoom=${pdfZoom}&toolbar=1&navpanes=0" title="PDF Reader" style="${iframeStyle}"></iframe>`
              : `<div style="padding:36px;text-align:center;color:#475569;">
                   <p style="margin:0 0 12px;">${t("Open the Chapter-Split PDF Study Room to browse individual chapter PDFs for this book.", "இந்நூலின் இயல் வாரியான PDF கோப்புகளைக் காண PDF வாசிப்பகத்தைத் திறக்கவும்.")}</p>
                   <a class="vwa-btn vwa-btn-gold vwa-btn-sm" href="${getBase()}/pdf/?pdf=${encodeURIComponent(ctx.bookKey)}&edition=${pdfEdition}">${t("Open Chapter-Split PDFs →", "இயல் PDF திற →")}</a>
                 </div>`
          }
        </div>
        ${!pdfFullscreen ? renderProgressStripHtml(ctx) : ""}
      </div>`;

    bindProgressStrip(stage, ctx);
    stage.querySelector("#gkdPdfEdColor").onclick = () => { pdfEdition = "color"; renderPdfClean(stage, ctx); };
    stage.querySelector("#gkdPdfEdBw").onclick = () => { pdfEdition = "bw"; renderPdfClean(stage, ctx); };
    stage.querySelector("#gkdPdfZOut").onclick = () => { pdfZoom = Math.max(70, pdfZoom - 15); renderPdfClean(stage, ctx); };
    stage.querySelector("#gkdPdfZIn").onclick = () => { pdfZoom = Math.min(150, pdfZoom + 15); renderPdfClean(stage, ctx); };
    stage.querySelector("#gkdPdfSizeSel").onchange = (e) => { pdfHeight = Number(e.target.value); renderPdfClean(stage, ctx); };
    stage.querySelector("#gkdPdfFsBtn").onclick = () => {
      if (!pdfFullscreen) {
        pdfFullscreen = true;
        renderPdfClean(stage, ctx);
        const w = document.getElementById("gkdPdfCleanWrap");
        if (w && w.requestFullscreen) w.requestFullscreen().catch(() => {});
      } else {
        pdfFullscreen = false;
        if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
        renderPdfClean(stage, ctx);
      }
    };
  }

  /* ======================================================================
     5. DOCUMENT READER MODE ("doc" — Distraction-Free Printable Monograph)
     ====================================================================== */
  function renderDocumentReader(stage, ctx) {
    const lessons = ctx.chapterLessons || [];
    const mdLines = [
      `# ${ctx.bookTitleEn} (${ctx.bookTitleTa})`,
      `## Chapter ${ctx.chapterNumber}: ${ctx.chapterTitleEn} — ${ctx.chapterTitleTa}`,
      "",
      ctx.chapterIntro || "",
      "",
      ...lessons.flatMap((l) => [
        `### ${l.num} ${l.title_en}${l.title_ta ? ` (${l.title_ta})` : ""}`,
        l.verse_ta ? `> ${l.verse_ta}` : "",
        l.meaning ? `**Meaning:** ${l.meaning}` : "",
        l.key_takeaway || l.story_moral ? `**Essence:** ${l.key_takeaway || l.story_moral}` : "",
        "",
      ]),
    ];
    const mdText = mdLines.filter((x) => x !== null).join("\n");

    stage.innerHTML = `
      <article class="gkd-doc-paper">
        <div class="gkd-doc-toolbar no-print">
          <div style="font-size:0.8rem;font-weight:700;color:#0F766E;">
            📝 ${t("Document Reader", "ஆவண வாசிப்பு")}
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" id="gkdDocCopy">📋 ${t("Copy Text", "நகலெடு")}</button>
            <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" id="gkdDocDownload">⬇ ${t("Download .md", "பதிவிறக்கு .md")}</button>
            <button type="button" class="vwa-btn vwa-btn-gold vwa-btn-sm" id="gkdDocPrint">🖨 ${t("Print / Save PDF", "அச்சிடு / PDF")}</button>
          </div>
        </div>

        <header style="margin-bottom:24px;padding-bottom:18px;border-bottom:2px solid #0F766E;">
          <div style="font-family:var(--font-sans);font-size:0.74rem;font-weight:800;letter-spacing:0.1em;text-transform:uppercase;color:#0F766E;">
            GURU KULA DESAM · ${esc(t(ctx.bookTitleEn, ctx.bookTitleTa))}
          </div>
          <h1 style="margin:6px 0 4px;font-size:1.85rem;line-height:1.25;color:#0F172A;">
            ${t("Chapter", "இயல்")} ${ctx.chapterNumber}: ${esc(t(ctx.chapterTitleEn, ctx.chapterTitleTa))}
          </h1>
          ${ctx.chapterTitleTa && !isTa() ? `<div style="font-size:1.12rem;color:#0F766E;font-weight:700;">${esc(ctx.chapterTitleTa)}</div>` : ""}
          ${ctx.chapterIntro ? `<p style="margin:12px 0 0;color:#334155;font-size:1rem;">${esc(trP(ctx.chapterIntro))}</p>` : ""}
        </header>

        <nav class="no-print" style="margin-bottom:24px;padding:12px 16px;background:#F4FAF9;border:1px solid #CBE7E3;border-radius:10px;font-family:var(--font-sans);font-size:0.84rem;">
          <strong style="color:#0F766E;">${t("Chapter Outline:", "இயல் சுருக்கம்:")}</strong>
          <div style="display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:6px;">
            ${lessons.map((l, i) => `<a href="#gkdDocSec${i}" style="color:#0F172A;text-decoration:none;font-weight:600;">${esc(l.num)} ${esc(t(l.title_en, l.title_ta || l.title_en))}</a>`).join("")}
          </div>
        </nav>

        ${lessons
          .map(
            (l, i) => `
          <section id="gkdDocSec${i}" style="margin-bottom:28px;padding-bottom:20px;border-bottom:1px solid #E2E8F0;">
            <h2 style="margin:0 0 6px;font-size:1.28rem;color:#0F172A;">${esc(l.num)} &nbsp; ${esc(t(l.title_en, l.title_ta || l.title_en))}</h2>
            ${l.title_ta && !isTa() ? `<div style="font-size:0.95rem;color:#0F766E;font-weight:700;margin-bottom:8px;">${esc(l.title_ta)}</div>` : ""}
            ${l.verse_ta ? `<blockquote style="margin:10px 0;padding:10px 16px;border-left:3.5px solid #0F766E;background:#F8FCFB;color:#0F766E;white-space:pre-line;">${esc(l.verse_ta)}</blockquote>` : ""}
            ${l.meaning ? `<p style="margin:8px 0;"><strong>${t("Explanation:", "விளக்கம்:")}</strong> ${esc(trP(l.meaning))}</p>` : ""}
            ${l.story_title ? `<p style="margin:8px 0 4px;font-weight:700;color:#0F172A;">${esc(trP(l.story_title))}</p>` : ""}
            ${l.key_takeaway || l.story_moral ? `<p style="margin:8px 0;padding:10px 14px;background:#F0FDFA;border-left:3px solid #0F766E;border-radius:6px;font-family:var(--font-sans);font-size:0.9rem;"><strong>✦ ${t("Essence:", "மையக் கருத்து:")}</strong> ${esc(trP(l.key_takeaway || l.story_moral))}</p>` : ""}
          </section>`
          )
          .join("")}
      </article>
      <div style="max-width:820px;margin:0 auto;">${renderProgressStripHtml(ctx)}</div>`;

    bindProgressStrip(stage, ctx);
    stage.querySelector("#gkdDocPrint").onclick = () => window.print();
    stage.querySelector("#gkdDocCopy").onclick = (ev) => {
      navigator.clipboard?.writeText(mdText).then(() => {
        ev.target.textContent = "✓ " + t("Copied!", "நகலெடுக்கப்பட்டது!");
        setTimeout(() => { ev.target.textContent = "📋 " + t("Copy Text", "நகலெடு"); }, 1800);
      });
    };
    stage.querySelector("#gkdDocDownload").onclick = () => {
      const blob = new Blob([mdText], { type: "text/markdown;charset=utf-8" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `Book_${ctx.bookKey}_Ch${ctx.chapterNumber}.md`;
      a.click();
    };
  }

  /* ======================================================================
     MASTER 6-MODE SWITCHER
     ====================================================================== */
  function setReaderView(view, opts = {}) {
    const clean = VALID_VIEWS.includes(view) ? view : "web";
    currentView = clean;
    syncPillUI(clean);
    if (!opts.skipUrl) syncUrlView(clean);

    const ctx = getCtx();
    const paneReader = document.getElementById("paneReader");
    const panePdf = document.getElementById("panePdfViewer");
    const stage = ensureStage();

    if (clean === "web") {
      if (stage) stage.style.display = "none";
      if (panePdf) { panePdf.classList.remove("active"); panePdf.style.display = "none"; }
      if (paneReader) { paneReader.classList.add("active"); paneReader.style.display = ""; }
      if (ctx) mountWebProgressStrip(ctx);
      if (!opts.skipScroll) window.scrollTo({ top: 0, behavior: "instant" });
      return;
    }

    // video | audio | book | pdf | doc render cleanly inside #gkdModeStage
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
    else if (clean === "pdf") renderPdfClean(stage, ctx);
    else if (clean === "doc") renderDocumentReader(stage, ctx);

    if (!opts.skipScroll) window.scrollTo({ top: 0, behavior: "instant" });
  }

  window.GKD_SET_READER_VIEW = setReaderView;
  window.GKD_OPEN_CHAPTER_ASSESSMENT = () => openChapterAssessmentModal(getCtx());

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

  // Sync browser fullscreen exit (Escape key) cleanly
  document.addEventListener("fullscreenchange", () => {
    if (!document.fullscreenElement && (fbFullscreen || pdfFullscreen)) {
      fbFullscreen = false;
      pdfFullscreen = false;
      setReaderView(currentView, { skipUrl: true, skipScroll: true });
    }
  });

  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") {
      const ov = document.getElementById("gkdAssessOverlay");
      if (ov) { ov.remove(); return; }
      if (fbFullscreen || pdfFullscreen) {
        fbFullscreen = false;
        pdfFullscreen = false;
        setReaderView(currentView, { skipUrl: true, skipScroll: true });
        return;
      }
    }
    if (currentView !== "book") return;
    const tag = (ev.target && ev.target.tagName) || "";
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(tag)) return;
    if (ev.key === "ArrowRight" || ev.key === " ") {
      const btn = document.getElementById("gkdFbNext");
      if (btn && !btn.disabled) { ev.preventDefault(); btn.click(); }
    } else if (ev.key === "ArrowLeft") {
      const btn = document.getElementById("gkdFbPrev");
      if (btn && !btn.disabled) { ev.preventDefault(); btn.click(); }
    }
  });

  window.addEventListener("gkd:reader-rendered", () => {
    bindModePills();
    const ctx = getCtx();
    if (currentView === "web") {
      if (ctx) mountWebProgressStrip(ctx);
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
    const v = (p.get("view") || "web").toLowerCase();
    currentView = VALID_VIEWS.includes(v) ? v : "web";
    syncPillUI(currentView);
    if (currentView !== "web") {
      setTimeout(() => setReaderView(currentView, { skipUrl: true }), 450);
    } else {
      setTimeout(() => { const ctx = getCtx(); if (ctx) mountWebProgressStrip(ctx); }, 600);
    }
  });

  document.addEventListener("DOMContentLoaded", bindModePills);
})();
