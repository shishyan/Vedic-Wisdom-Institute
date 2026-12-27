/**
 * Guru Kula Desam — 6-Mode Studio Reader (v15.0)
 * Modes on the Kyndryl Warm Red Sub-Navigation Bar:
 *   1. video — Video Tutorial (1080p Classroom Video or Synced 5-Slide Audio-Visual Player + Playlist)
 *   2. audio — Audio Tutorial (Podcast Studio Player, Speed Controls, Auto-Next, Synced Transcript)
 *   3. web   — Web Reader (Interactive Gurukulam Web Book Pane)
 *   4. book  — Book Reader (Archive.org-style 2-Page Spread Swipeable Flipbook with 3D Page Turns)
 *   5. pdf   — PDF Reader (Embedded Chapter-Split Color & B&W Print PDF Study Room)
 *   6. doc   — Document Reader (Clean Academic Monograph with Print, Copy & Markdown Download)
 */
(() => {
  "use strict";

  const VALID_VIEWS = ["video", "audio", "web", "book", "pdf", "doc"];
  let currentView = "web";
  let bookPages = [];
  let pageIdx = 0; // index of left page (0-based)
  let singlePage = window.innerWidth < 960;
  let fbZoom = 100;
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

  function isTa() {
    return (document.documentElement.dataset.lang || "en") === "ta";
  }
  function t(en, ta) {
    return isTa() && ta ? ta : en;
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
    const durLabel = langTrack.duration_label || (langTrack.duration_sec ? `${Math.floor(langTrack.duration_sec / 60)}:${String(Math.round(langTrack.duration_sec % 60)).padStart(2, "0")}` : "");
    return {
      url: rel ? (rel.startsWith("http") ? rel : `${base}/${rel.replace(/^\/+/, "")}`) : "",
      durLabel,
      driveUrl: langTrack.drive_url || aud.drive_url || "",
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
     PAGINATE ENTIRE BOOK FOR ARCHIVE-STYLE FLIPBOOK ("BOOK READER")
     ====================================================================== */
  function buildBookPages(ctx) {
    const base = getBase();
    const api = getApi();
    const rawBook = api && api.getBookData ? api.getBookData() : null;
    const chapters = (rawBook && Array.isArray(rawBook.chapters)) ? rawBook.chapters : (ctx.allChapters || []);
    const bookKey = ctx.bookKey || "A";
    const coverEn = `${base}/assets/covers/en/book_${encodeURIComponent(bookKey)}_en.jpg?v=12.0`;
    const coverTa = `${base}/assets/covers/ta/book_${encodeURIComponent(bookKey)}_ta.jpg?v=12.0`;
    const pages = [];

    // Page 1: Cover Front Page
    pages.push({
      type: "cover",
      chIdx: 0,
      headerLeft: "GURU KULA DESAM",
      headerRight: `BOOK ${bookKey}`,
      html: `
        <img src="${isTa() ? coverTa : coverEn}" alt="${esc(ctx.bookTitleEn)}" onerror="this.src='${coverEn}'">
        <div style="margin-top:14px;font-size:0.75rem;letter-spacing:0.12em;text-transform:uppercase;color:#5EEAD4;font-weight:800;">
          ${t("Duty. Dignity. Discipline.", "கடமை. கண்ணியம். கட்டுப்பாடு.")}
        </div>
        <h2 style="margin:6px 0 4px;font-size:1.45rem;color:#FFFFFF;">${esc(t(ctx.bookTitleEn, ctx.bookTitleTa))}</h2>
        <div style="font-size:0.95rem;color:#CCFBF1;">${esc(isTa() ? ctx.bookTitleEn : ctx.bookTitleTa)}</div>
        <div style="margin-top:14px;font-size:0.78rem;color:#94A3B8;">
          ${chapters.length} ${t("Chapters", "இயல்கள்")} · ${t("Swipe or press → to turn page", "பக்கத்தைத் திருப்ப ஸ்வைப் செய்யவும் அல்லது → அழுத்தவும்")}
        </div>
      `,
    });

    // Reserve Page 2 for TOC (filled once chapter page numbers are known)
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

      // Chapter Opener Page
      const outcomes = Array.isArray(ch.learning_outcomes) ? ch.learning_outcomes : [];
      pages.push({
        type: "chapter",
        chIdx: cIdx,
        headerLeft: `${t("Chapter", "இயல்")} ${chNum}`,
        headerRight: esc(t(ctx.bookTitleEn, ctx.bookTitleTa)),
        html: `
          <div style="margin:auto 0;display:flex;flex-direction:column;gap:12px;">
            <span style="display:inline-block;width:fit-content;padding:4px 11px;border-radius:999px;background:#FEF1EF;color:#C82517;font-size:0.74rem;font-weight:800;letter-spacing:0.06em;text-transform:uppercase;">
              ${t(`Chapter ${chNum}`, `இயல் ${chNum}`)}
            </span>
            <h2 style="margin:0;font-size:1.55rem;line-height:1.25;color:#0F172A;">${esc(ch.title_en || `Chapter ${chNum}`)}</h2>
            ${ch.title_ta ? `<div style="font-size:1.05rem;font-weight:700;color:#0F766E;">${esc(ch.title_ta)}</div>` : ""}
            ${ch.intro ? `<p style="margin:4px 0 0;color:#334155;font-size:0.94rem;line-height:1.7;">${esc(ch.intro)}</p>` : ""}
            ${
              outcomes.length
                ? `<div style="margin-top:8px;padding:12px 14px;border-radius:10px;background:#F0FDFA;border:1px solid #99D5CE;">
                    <div style="font-size:0.74rem;font-weight:800;color:#0F766E;text-transform:uppercase;margin-bottom:6px;">✦ ${t("What You Will Master", "கற்றல் நோக்கங்கள்")}</div>
                    <ul style="margin:0 0 0 16px;padding:0;font-size:0.86rem;color:#1E293B;line-height:1.6;">
                      ${outcomes.slice(0, 4).map((o) => `<li>${esc(o)}</li>`).join("")}
                    </ul>
                  </div>`
                : ""
            }
          </div>
        `,
      });

      // Individual Lesson Pages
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
              <div style="font-size:0.72rem;font-weight:800;color:#E63222;text-transform:uppercase;letter-spacing:0.06em;">${t("Lesson", "பாடம்")} ${esc(lNum)}</div>
              <h3 style="margin:3px 0 2px;font-size:1.18rem;line-height:1.3;color:#0F172A;">${esc(t(lTitleEn, lTitleTa || lTitleEn))}</h3>
              ${lTitleTa && !isTa() ? `<div style="font-size:0.86rem;color:#0F766E;font-weight:600;">${esc(lTitleTa)}</div>` : ""}
            </div>
            ${imgUrl ? `<img class="gkd-fb-art" src="${imgUrl}" alt="${esc(lTitleEn)}" loading="lazy" onerror="this.style.display='none'">` : ""}
            ${les.verse_ta ? `<div class="gkd-fb-verse">${esc(les.verse_ta)}</div>` : ""}
            ${les.meaning ? `<p style="margin:0;font-size:0.89rem;line-height:1.68;color:#1E293B;"><strong>${t("Meaning:", "பொருள்:")}</strong> ${esc(les.meaning)}</p>` : ""}
            ${les.story_title ? `<div style="font-size:0.84rem;font-weight:800;color:#0F766E;margin-top:2px;">📖 ${esc(les.story_title)}</div>` : ""}
            ${storyTxt && storyTxt !== les.meaning ? `<p style="margin:0;font-size:0.88rem;line-height:1.68;color:#334155;">${esc(String(storyTxt).slice(0, 620))}${String(storyTxt).length > 620 ? "…" : ""}</p>` : ""}
            ${
              les.key_takeaway || les.story_moral
                ? `<div style="margin-top:4px;padding:9px 12px;border-radius:8px;background:#FEF1EF;border-left:3px solid #E63222;font-size:0.84rem;color:#7F1D1D;">
                    <strong>✦ ${t("Golden Takeaway:", "பொன்மொழி:")}</strong> ${esc(les.key_takeaway || les.story_moral)}
                  </div>`
                : ""
            }
          `,
        });
      });
    });

    // Populate TOC page now that all chapter page numbers are known
    pages[tocPageIdx].html = `
      <h3 style="margin:0 0 4px;font-size:1.25rem;color:#0F172A;">${t("Table of Contents", "பொருளடக்கம்")}</h3>
      <p style="margin:0 0 10px;font-size:0.8rem;color:#64748B;">${t("Click any chapter to flip directly to its opening spread.", "எந்த இயலுக்கும் உடனே திருப்ப இங்கே கிளிக் செய்யவும்.")}</p>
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

    const renderSingleSheet = (pg, num, sideCls) => {
      if (!pg) {
        return `<div class="gkd-fb-page ${sideCls}" style="justify-content:center;align-items:center;color:#94A3B8;font-style:italic;">
          <div>✦ ${t("End of Book — Well Done!", "நூல் நிறைவுற்றது — நல்வாழ்த்துகள்!")}</div>
        </div>`;
      }
      if (pg.type === "cover") {
        return `<div class="gkd-fb-page ${sideCls} gkd-fb-cover-page">${pg.html}<div class="gkd-fb-page-num" style="background:none;color:#94A3B8;">— ${num} —</div></div>`;
      }
      return `
        <div class="gkd-fb-page ${sideCls}" style="font-size:${fbZoom}%;">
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
      <div class="gkd-fb-shell" id="gkdFlipbookShell">
        <div class="gkd-fb-topbar">
          <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
            <span style="font-size:0.75rem;font-weight:800;text-transform:uppercase;letter-spacing:0.08em;color:#5EEAD4;">📚 ${t("Book Reader · Interactive Flipbook", "புத்தக வாசிப்பு · பக்கத் திருப்பு")}</span>
            <select id="gkdFbChSelect" style="padding:5px 10px;border-radius:8px;border:1px solid #0D9488;background:#0F2A30;color:#FFFFFF;font-size:0.8rem;font-weight:600;">
              <option value="0">${t("Cover & Table of Contents", "அட்டை & பொருளடக்கம்")}</option>
              ${chOpts}
            </select>
          </div>
          <div class="gkd-fb-controls">
            <button type="button" class="gkd-fb-btn${!singlePage ? " active" : ""}" id="gkdFbSpreadBtn">${t("2-Page Spread", "2-பக்க விரிப்பு")}</button>
            <button type="button" class="gkd-fb-btn${singlePage ? " active" : ""}" id="gkdFbSingleBtn">${t("1-Page", "1-பக்கம்")}</button>
            <button type="button" class="gkd-fb-btn" id="gkdFbZoomOut">A−</button>
            <button type="button" class="gkd-fb-btn" id="gkdFbZoomIn">A+</button>
            <button type="button" class="gkd-fb-btn" id="gkdFbFsBtn">⛶ ${t("Fullscreen", "முழுத்திரை")}</button>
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
          <span style="font-size:0.74rem;color:#94A3B8;white-space:nowrap;">${t("Swipe left/right or press ← / →", "ஸ்வைப் செய்க அல்லது ← / → அழுத்தவும்")}</span>
        </div>
      </div>
    `;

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
    stage.querySelector("#gkdFbZoomOut").onclick = () => { fbZoom = Math.max(85, fbZoom - 10); renderBookFlipbook(stage, ctx); };
    stage.querySelector("#gkdFbZoomIn").onclick = () => { fbZoom = Math.min(125, fbZoom + 10); renderBookFlipbook(stage, ctx); };
    stage.querySelector("#gkdFbFsBtn").onclick = () => {
      const sh = document.getElementById("gkdFlipbookShell");
      if (!document.fullscreenElement && sh && sh.requestFullscreen) sh.requestFullscreen().catch(() => {});
      else if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    };
    stage.querySelectorAll("[data-fb-jump]").forEach((b) => {
      b.onclick = () => flipTo(Number(b.dataset.fbJump), "next");
    });

    // Real Touch + Mouse Swipe Support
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
    zone.onmousedown = (e) => {
      if (e.target.closest("button, a, select, input")) return;
      onStart(e.clientX);
    };
    zone.onmouseup = (e) => onEnd(e.clientX);
  }

  /* ======================================================================
     VIDEO TUTORIAL MODE ("video")
     ====================================================================== */
  function renderVideoTutorial(stage, ctx) {
    const base = getBase();
    const lessons = ctx.chapterLessons || [];
    if (activeLesIdx >= lessons.length) activeLesIdx = 0;
    const les = lessons[activeLesIdx] || lessons[0];
    if (!les) {
      stage.innerHTML = `<div class="vwa-card" style="padding:32px;text-align:center;">${t("No lessons in this chapter.", "இந்த இயலில் பாடங்கள் இல்லை.")}</div>`;
      return;
    }

    const vid = findVideoForLesson(ctx.bookKey, ctx.chapterNumber, les.num, activeLesIdx);
    const aud = findAudioForLesson(ctx.bookKey, ctx.chapterNumber, les.num, activeLesIdx);
    const audInfo = getAudioMeta(aud);
    const imgUrl = (vid && vid.story_web_img) ? `${base}/${vid.story_web_img}` : resolveLessonImg(les, base);
    const audioUrl = audInfo.url;

    let videoPlayerHtml = "";
    if (vid && vid.youtube_id) {
      videoPlayerHtml = `
        <div style="position:relative;padding-top:56.25%;border-radius:12px;overflow:hidden;background:#071921;border:1.5px solid #0D9488;">
          <iframe src="https://www.youtube.com/embed/${esc(vid.youtube_id)}?rel=0" title="${esc(les.title_en)}" style="position:absolute;inset:0;width:100%;height:100%;border:0;" allowfullscreen></iframe>
        </div>`;
    } else if (vid && vid.drive_id) {
      videoPlayerHtml = `
        <div style="position:relative;padding-top:56.25%;border-radius:12px;overflow:hidden;background:#071921;border:1.5px solid #0D9488;">
          <iframe src="https://drive.google.com/file/d/${esc(vid.drive_id)}/preview" title="${esc(les.title_en)}" style="position:absolute;inset:0;width:100%;height:100%;border:0;" allowfullscreen></iframe>
        </div>`;
    } else {
      // Interactive Illustrated Visual Classroom Player synced to lesson audio!
      videoPlayerHtml = `
        <div style="border-radius:14px;overflow:hidden;background:linear-gradient(135deg,#071921 0%,#0B2A30 100%);border:1.5px solid #0D9488;color:#FFFFFF;">
          <div style="display:grid;grid-template-columns:1.1fr 0.9fr;gap:18px;padding:22px;align-items:center;">
            <div>
              <span style="display:inline-block;padding:4px 10px;border-radius:999px;background:#E63222;color:#FFFFFF;font-size:0.72rem;font-weight:800;">▶ ${t("Interactive Visual Classroom", "காட்சி வகுப்பறைப் பாடம்")}</span>
              <h3 style="margin:10px 0 6px;font-size:1.35rem;color:#FFFFFF;">${esc(t(les.title_en, les.title_ta || les.title_en))}</h3>
              ${les.verse_ta ? `<div style="margin:10px 0;padding:10px 12px;border-left:3px solid #5EEAD4;background:rgba(255,255,255,0.06);border-radius:6px;color:#CCFBF1;font-size:0.95rem;white-space:pre-line;">${esc(les.verse_ta)}</div>` : ""}
              ${les.key_takeaway || les.story_moral ? `<p style="margin:8px 0 0;color:#E2E8F0;font-size:0.9rem;">✦ ${esc(les.key_takeaway || les.story_moral)}</p>` : ""}
            </div>
            <div>
              ${imgUrl ? `<img src="${imgUrl}" alt="${esc(les.title_en)}" style="width:100%;border-radius:10px;border:1.5px solid rgba(94,234,212,0.45);box-shadow:0 12px 28px rgba(0,0,0,0.4);">` : ""}
            </div>
          </div>
          ${
            audioUrl
              ? `<div style="padding:12px 20px;background:rgba(0,0,0,0.28);border-top:1px solid rgba(94,234,212,0.22);display:flex;align-items:center;gap:12px;">
                  <span style="font-size:0.78rem;font-weight:700;color:#5EEAD4;white-space:nowrap;">🎙 ${t("Studio Lesson Narration", "ஆசிரியர் ஒலி வகுப்பு")}</span>
                  <audio controls style="width:100%;height:36px;" src="${audioUrl}"></audio>
                </div>`
              : `<div style="padding:10px 20px;background:rgba(0,0,0,0.25);font-size:0.78rem;color:#CCFBF1;">✦ ${t("1080p animated video edition for this book is queued in production — enjoy the full visual lesson & Web/Book Reader right now.", "இந்நூலின் 1080p காணொளி வரிசையில் உள்ளது — இப்போதே காட்சி & புத்தக வாசிப்பில் கற்கலாம்.")}</div>`
          }
        </div>`;
    }

    const railHtml = lessons
      .map((l, idx) => {
        const hasV = Boolean(findVideoForLesson(ctx.bookKey, ctx.chapterNumber, l.num, idx));
        return `
        <button type="button" class="gkd-rail-item${idx === activeLesIdx ? " active" : ""}" data-vid-les="${idx}">
          <span><strong>${esc(l.num)}</strong> ${esc(t(l.title_en, l.title_ta || l.title_en))}</span>
          <span style="font-size:0.72rem;opacity:0.85;">${hasV ? "🎬 HD" : "▶"}</span>
        </button>`;
      })
      .join("");

    stage.innerHTML = `
      <div class="gkd-media-grid">
        <div class="gkd-media-stage">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:14px;">
            <div>
              <div style="font-size:0.74rem;font-weight:800;color:#0F766E;text-transform:uppercase;">${esc(t(ctx.bookTitleEn, ctx.bookTitleTa))} · ${t("Chapter", "இயல்")} ${ctx.chapterNumber}</div>
              <h2 style="margin:3px 0 0;font-size:1.35rem;color:#0F172A;">${esc(les.num)} — ${esc(t(les.title_en, les.title_ta || les.title_en))}</h2>
            </div>
            <div style="display:flex;gap:8px;">
              <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" id="gkdVidPrev" ${activeLesIdx <= 0 ? "disabled" : ""}>← ${t("Prev", "முந்தைய")}</button>
              <button type="button" class="vwa-btn vwa-btn-primary vwa-btn-sm" id="gkdVidNext" ${activeLesIdx >= lessons.length - 1 ? "disabled" : ""}>${t("Next Lesson", "அடுத்த பாடம்")} →</button>
            </div>
          </div>
          ${videoPlayerHtml}
          ${les.meaning ? `<p style="margin:16px 0 0;color:#334155;font-size:0.94rem;line-height:1.7;"><strong>${t("Lesson Summary:", "பாடச் சுருக்கம்:")}</strong> ${esc(les.meaning)}</p>` : ""}
        </div>

        <aside class="gkd-media-rail">
          <h4 style="margin:0 0 10px;font-size:0.82rem;text-transform:uppercase;letter-spacing:0.06em;color:#0F766E;">🎬 ${t("Chapter Video Playlist", "இயல் காணொளிப் பட்டியல்")} (${lessons.length})</h4>
          ${railHtml}
        </aside>
      </div>`;

    stage.querySelectorAll("[data-vid-les]").forEach((b) => {
      b.onclick = () => { activeLesIdx = Number(b.dataset.vidLes); renderVideoTutorial(stage, ctx); };
    });
    const prev = stage.querySelector("#gkdVidPrev");
    const next = stage.querySelector("#gkdVidNext");
    if (prev) prev.onclick = () => { if (activeLesIdx > 0) { activeLesIdx--; renderVideoTutorial(stage, ctx); } };
    if (next) next.onclick = () => { if (activeLesIdx < lessons.length - 1) { activeLesIdx++; renderVideoTutorial(stage, ctx); } };
  }

  /* ======================================================================
     AUDIO TUTORIAL MODE ("audio")
     ====================================================================== */
  function renderAudioTutorial(stage, ctx) {
    const base = getBase();
    const lessons = ctx.chapterLessons || [];
    if (activeLesIdx >= lessons.length) activeLesIdx = 0;
    const les = lessons[activeLesIdx] || lessons[0];
    if (!les) return;

    const aud = findAudioForLesson(ctx.bookKey, ctx.chapterNumber, les.num, activeLesIdx);
    const audInfo = getAudioMeta(aud);
    const audioUrl = audInfo.url;
    const imgUrl = resolveLessonImg(les, base) || `${base}/assets/covers/en/book_${encodeURIComponent(ctx.bookKey)}_en.jpg?v=12.0`;

    const railHtml = lessons
      .map((l, idx) => {
        const a = findAudioForLesson(ctx.bookKey, ctx.chapterNumber, l.num, idx);
        const aInfo = getAudioMeta(a);
        const dur = aInfo.durLabel || "🎧";
        return `
        <button type="button" class="gkd-rail-item${idx === activeLesIdx ? " active" : ""}" data-aud-les="${idx}">
          <span><strong>${esc(l.num)}</strong> ${esc(t(l.title_en, l.title_ta || l.title_en))}</span>
          <span style="font-size:0.72rem;opacity:0.85;">${dur}</span>
        </button>`;
      })
      .join("");

    stage.innerHTML = `
      <div class="gkd-media-grid">
        <div class="gkd-media-stage">
          <div style="display:flex;gap:18px;align-items:center;flex-wrap:wrap;padding:18px;border-radius:14px;background:linear-gradient(135deg,#071921 0%,#0B2A30 100%);color:#FFFFFF;">
            <img src="${imgUrl}" alt="${esc(les.title_en)}" style="width:128px;height:128px;object-fit:cover;border-radius:12px;border:2px solid #5EEAD4;flex-shrink:0;" onerror="this.style.display='none'">
            <div style="flex:1;min-width:220px;">
              <div style="font-size:0.72rem;font-weight:800;color:#5EEAD4;text-transform:uppercase;letter-spacing:0.08em;">🎧 ${t("Audio Tutorial Studio", "ஒலி வகுப்பறை")} · ${esc(t(ctx.bookTitleEn, ctx.bookTitleTa))}</div>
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
                       ✦ ${t("Studio Tamil narration is live for Books A–3 (256 lessons). For this book, use the built-in browser Read-Aloud button below:", "நூல் A–3 (256 பாடங்கள்) ஸ்டுடியோ ஒலி தயார் நிலையில் உள்ளது. இந்நூலுக்குக் கீழே உள்ள வாசிப்பு ஒலியைப் பயன்படுத்தலாம்:")}
                       <button type="button" class="gkd-fb-btn active" id="gkdTtsSpeakBtn" style="margin-left:8px;">🔊 ${t("Read Aloud", "உரக்கப் படி")}</button>
                     </div>`
              }
            </div>
          </div>

          <div style="margin-top:18px;display:flex;flex-direction:column;gap:12px;">
            ${les.verse_ta ? `<div class="gkd-fb-verse">${esc(les.verse_ta)}</div>` : ""}
            ${les.meaning ? `<p style="margin:0;font-size:0.95rem;line-height:1.75;color:#1E293B;"><strong>${t("Meaning:", "பொருள்:")}</strong> ${esc(les.meaning)}</p>` : ""}
            ${les.key_takeaway || les.story_moral ? `<div style="padding:12px 14px;border-radius:10px;background:#F0FDFA;border-left:4px solid #0F766E;color:#0F172A;font-size:0.92rem;"><strong>✦ ${t("Key Takeaway:", "முக்கியக் கருத்து:")}</strong> ${esc(les.key_takeaway || les.story_moral)}</div>` : ""}
          </div>
        </div>

        <aside class="gkd-media-rail">
          <h4 style="margin:0 0 10px;font-size:0.82rem;text-transform:uppercase;letter-spacing:0.06em;color:#0F766E;">🎧 ${t("Chapter Audio Tracks", "இயல் ஒலிப் பாடங்கள்")} (${lessons.length})</h4>
          ${railHtml}
        </aside>
      </div>`;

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
     DOCUMENT READER MODE ("doc" — Distraction-Free Printable Monograph)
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
        l.key_takeaway || l.story_moral ? `**Takeaway:** ${l.key_takeaway || l.story_moral}` : "",
        "",
      ]),
    ];
    const mdText = mdLines.filter((x) => x !== null).join("\n");

    stage.innerHTML = `
      <article class="gkd-doc-paper">
        <div class="gkd-doc-toolbar no-print">
          <div style="font-size:0.8rem;font-weight:700;color:#0F766E;">
            📝 ${t("Clean Academic Document Mode", "தூய ஆவண வாசிப்பு முறை")} · ${lessons.length} ${t("Sections", "பிரிவுகள்")}
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" id="gkdDocCopy">📋 ${t("Copy Text", "நகலெடு")}</button>
            <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" id="gkdDocDownload">⬇ ${t("Download .md", "பதிவிறக்கு .md")}</button>
            <button type="button" class="vwa-btn vwa-btn-primary vwa-btn-sm" id="gkdDocPrint">🖨 ${t("Print / Save PDF", "அச்சிடு / PDF")}</button>
          </div>
        </div>

        <header style="margin-bottom:24px;padding-bottom:18px;border-bottom:2px solid #0F766E;">
          <div style="font-family:var(--font-sans);font-size:0.74rem;font-weight:800;letter-spacing:0.1em;text-transform:uppercase;color:#E63222;">
            GURU KULA DESAM · ${esc(ctx.bookTitleEn)}
          </div>
          <h1 style="margin:6px 0 4px;font-size:1.85rem;line-height:1.25;color:#0F172A;">
            ${t("Chapter", "இயல்")} ${ctx.chapterNumber}: ${esc(ctx.chapterTitleEn)}
          </h1>
          ${ctx.chapterTitleTa ? `<div style="font-size:1.12rem;color:#0F766E;font-weight:700;">${esc(ctx.chapterTitleTa)}</div>` : ""}
          ${ctx.chapterIntro ? `<p style="margin:12px 0 0;color:#334155;font-size:1rem;">${esc(ctx.chapterIntro)}</p>` : ""}
        </header>

        <nav class="no-print" style="margin-bottom:24px;padding:12px 16px;background:#F4FAF9;border:1px solid #CBE7E3;border-radius:10px;font-family:var(--font-sans);font-size:0.84rem;">
          <strong style="color:#0F766E;">${t("Chapter Outline:", "இயல் சுருக்கம்:")}</strong>
          <div style="display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:6px;">
            ${lessons.map((l, i) => `<a href="#gkdDocSec${i}" style="color:#0F172A;text-decoration:none;font-weight:600;">${esc(l.num)} ${esc(l.title_en)}</a>`).join("")}
          </div>
        </nav>

        ${lessons
          .map(
            (l, i) => `
          <section id="gkdDocSec${i}" style="margin-bottom:28px;padding-bottom:20px;border-bottom:1px solid #E2E8F0;">
            <h2 style="margin:0 0 6px;font-size:1.28rem;color:#0F172A;">${esc(l.num)} &nbsp; ${esc(l.title_en)}</h2>
            ${l.title_ta ? `<div style="font-size:0.95rem;color:#0F766E;font-weight:700;margin-bottom:8px;">${esc(l.title_ta)}</div>` : ""}
            ${l.verse_ta ? `<blockquote style="margin:10px 0;padding:10px 16px;border-left:3.5px solid #0F766E;background:#F8FCFB;color:#0F766E;white-space:pre-line;">${esc(l.verse_ta)}</blockquote>` : ""}
            ${l.meaning ? `<p style="margin:8px 0;"><strong>${t("Explanation:", "விளக்கம்:")}</strong> ${esc(l.meaning)}</p>` : ""}
            ${l.story_title ? `<p style="margin:8px 0 4px;font-weight:700;color:#0F172A;">${esc(l.story_title)}</p>` : ""}
            ${l.key_takeaway || l.story_moral ? `<p style="margin:8px 0;padding:10px 14px;background:#FEF1EF;border-left:3px solid #E63222;border-radius:6px;font-family:var(--font-sans);font-size:0.9rem;"><strong>✦ ${t("Key Takeaway:", "முக்கியக் கருத்து:")}</strong> ${esc(l.key_takeaway || l.story_moral)}</p>` : ""}
          </section>`
          )
          .join("")}
      </article>`;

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

    const api = getApi();
    const ctx = getCtx();
    const paneReader = document.getElementById("paneReader");
    const panePdf = document.getElementById("panePdfViewer");
    const stage = ensureStage();

    if (clean === "web") {
      if (stage) stage.style.display = "none";
      if (panePdf) { panePdf.classList.remove("active"); panePdf.style.display = "none"; }
      if (paneReader) { paneReader.classList.add("active"); paneReader.style.display = ""; }
      return;
    }

    if (clean === "pdf") {
      if (stage) stage.style.display = "none";
      if (paneReader) { paneReader.classList.remove("active"); paneReader.style.display = "none"; }
      if (panePdf) { panePdf.classList.add("active"); panePdf.style.display = ""; }
      if (api && api.openPdfViewer && ctx) {
        api.openPdfViewer(ctx.bookKey || "1", "color");
      }
      return;
    }

    // video | audio | book | doc render inside #gkdModeStage
    if (paneReader) { paneReader.classList.remove("active"); paneReader.style.display = "none"; }
    if (panePdf) { panePdf.classList.remove("active"); panePdf.style.display = "none"; }
    if (!stage) return;
    stage.style.display = "";

    if (!ctx || !ctx.bookKey) {
      stage.innerHTML = `<div class="vwa-card" style="padding:36px;text-align:center;color:#0F766E;font-weight:700;">${t("Loading book data…", "நூல் தரவு ஏற்றப்படுகிறது…")}</div>`;
      return;
    }

    if (clean === "book") renderBookFlipbook(stage, ctx);
    else if (clean === "video") renderVideoTutorial(stage, ctx);
    else if (clean === "audio") renderAudioTutorial(stage, ctx);
    else if (clean === "doc") renderDocumentReader(stage, ctx);

    if (!opts.skipScroll) {
      window.scrollTo({ top: 0, behavior: "instant" });
    }
  }

  window.GKD_SET_READER_VIEW = setReaderView;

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

  // Keyboard ← / → page-turning when Book Reader is active
  document.addEventListener("keydown", (ev) => {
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

  // Sync whenever univ-portal loads a new book or chapter
  window.addEventListener("gkd:reader-rendered", () => {
    bindModePills();
    if (currentView !== "web") {
      activeLesIdx = 0;
      if (currentView === "book") {
        // Jump flipbook to the selected chapter opener page!
        const ctx = getCtx();
        if (ctx) {
          const built = buildBookPages(ctx);
          const match = built.chStartPages.find((c) => c.cIdx === ctx.chapterIndex);
          pageIdx = match && ctx.chapterIndex > 0 ? match.pageNum - 1 : 0;
        }
      }
      setReaderView(currentView, { skipUrl: true });
    }
  });

  window.addEventListener("vwa:lang-changed", () => {
    if (currentView !== "web") setReaderView(currentView, { skipUrl: true });
  });

  window.addEventListener("gkd:portal-ready", () => {
    bindModePills();
    const p = new URLSearchParams(location.search);
    const v = (p.get("view") || "web").toLowerCase();
    currentView = VALID_VIEWS.includes(v) ? v : "web";
    syncPillUI(currentView);
    if (currentView !== "web") {
      setTimeout(() => setReaderView(currentView, { skipUrl: true }), 450);
    }
  });

  document.addEventListener("DOMContentLoaded", bindModePills);
})();
