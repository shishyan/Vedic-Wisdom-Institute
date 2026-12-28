/* ==========================================================================
   Guru Kula Desam — Universal Direct Book Download Engine (All 131+ Books)
   Provides instant 1-click direct downloads everywhere on gurukuladesam.org:
     1. Direct Color PDF Download (Google Drive export=download — 62+ books)
     2. Direct B&W Home-Print PDF Download (Google Drive export=download — 58+ books)
     3. Instant Offline eBook (.html — beautifully formatted, printable / Save-as-PDF)
        compiled live from data/books/book<key>.json — works for ALL 131+ books!
     4. Instant Clean Markdown (.md) download of the complete book — ALL 131+ books!
   Auto-wires onto:
     - 86% Book Reader Popup & Wooden Bookshelf / Netflix cards (via window.GkdBookDownload)
     - Every /books/<slug>/ dedicated book page CTA bar
     - /reader/ top bar (dynamically tracks the currently open book)
   ========================================================================== */

(function () {
  "use strict";

  let CATALOG_PROMISE = null;
  let CATALOG_BY_KEY = new Map();
  let CATALOG_BY_SLUG = new Map();

  function getRoot() {
    return (window.VWA_ROOT || ".").replace(/\/+$/, "");
  }

  function getLang() {
    const l = document.documentElement.dataset.lang || "en";
    return (l === "ta" || l === "hi" || l === "te") ? l : "en";
  }

  function t(en, ta, hi, te) {
    const l = getLang();
    if (l === "ta") return ta || en;
    if (l === "hi") return hi || en;
    if (l === "te") return te || en;
    return en;
  }

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function extractDriveId(val) {
    if (!val) return "";
    const s = String(val).trim();
    if (!s) return "";
    if (/^[a-zA-Z0-9_-]{18,}$/.test(s) && !s.includes("/") && !s.includes(".")) return s;
    const m1 = s.match(/[?&]id=([a-zA-Z0-9_-]+)/);
    if (m1) return m1[1];
    const m2 = s.match(/\/d\/([a-zA-Z0-9_-]+)/);
    if (m2) return m2[1];
    return "";
  }

  function toDirectDriveDownload(idOrUrl) {
    const id = extractDriveId(idOrUrl);
    if (id) return `https://drive.google.com/uc?export=download&id=${encodeURIComponent(id)}`;
    return "";
  }

  async function ensureCatalog() {
    if (CATALOG_PROMISE) return CATALOG_PROMISE;
    const root = getRoot();
    CATALOG_PROMISE = fetch(`${root}/data/catalog.json`)
      .then((r) => (r.ok ? r.json() : { books: [] }))
      .then((data) => {
        const list = Array.isArray(data.books) ? data.books : [];
        CATALOG_BY_KEY.clear();
        CATALOG_BY_SLUG.clear();
        for (const b of list) {
          const k = String(b.key);
          CATALOG_BY_KEY.set(k, b);
          if (b.slug) CATALOG_BY_SLUG.set(String(b.slug).toLowerCase(), b);
        }
        return list;
      })
      .catch(() => []);
    return CATALOG_PROMISE;
  }

  function getDownloadMeta(book) {
    if (!book) return null;
    const colorUrl = toDirectDriveDownload(book.color_pdf_id || book.color_pdf_url || book.pdf_color);
    const bwUrl = toDirectDriveDownload(book.bw_pdf_id || book.bw_pdf_url || book.pdf_bw);
    const key = String(book.key);
    const slug = book.slug || `book-${key}`;
    const webJson = book.web_json || `books/book${key}.json`;
    return {
      key,
      slug,
      title_en: book.short_en || book.title_en || `Book ${key}`,
      title_ta: book.title_ta || "",
      colorUrl,
      bwUrl,
      webJson,
      hasDirectPdf: Boolean(colorUrl || bwUrl)
    };
  }

  function triggerBlobDownload(filename, content, mime) {
    const blob = new Blob([content], { type: mime });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    setTimeout(() => {
      a.remove();
      URL.revokeObjectURL(url);
    }, 1500);
  }

  function triggerDirectUrlDownload(url, filename) {
    const a = document.createElement("a");
    a.href = url;
    if (filename) a.download = filename;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    document.body.appendChild(a);
    a.click();
    setTimeout(() => a.remove(), 400);
  }

  function renderParagraphsHtml(arr) {
    if (!arr) return "";
    const list = Array.isArray(arr) ? arr : [arr];
    return list
      .filter((p) => p && String(p).trim())
      .map((p) => `<p>${esc(p)}</p>`)
      .join("\n");
  }

  async function downloadOfflineHtmlBook(meta, triggerPrint) {
    const root = getRoot();
    const res = await fetch(`${root}/data/${meta.webJson}`);
    if (!res.ok) throw new Error(`Could not load book JSON (${res.status})`);
    const data = await res.json();

    const titleEn = data.title_en || meta.title_en;
    const titleTa = data.title_ta || meta.title_ta;
    const chapters = Array.isArray(data.chapters) ? data.chapters : [];

    const tocHtml = chapters.map((ch, idx) => {
      const cNum = ch.num || ch.ch_num || idx + 1;
      return `<li><a href="#ch-${cNum}"><strong>Chapter ${cNum}:</strong> ${esc(ch.title_en || "")}${ch.title_ta ? ` — ${esc(ch.title_ta)}` : ""}</a></li>`;
    }).join("\n");

    const bodyHtml = chapters.map((ch, idx) => {
      const cNum = ch.num || ch.ch_num || idx + 1;
      const lessons = Array.isArray(ch.lessons) ? ch.lessons : [];
      const lessonsHtml = lessons.map((les, li) => {
        const lTitle = `${esc(les.title_en || `Lesson ${li + 1}`)}${les.title_ta ? ` · <span class="ta">${esc(les.title_ta)}</span>` : ""}`;
        const verse = les.verse_ta ? `<blockquote class="verse">${esc(les.verse_ta).replace(/\n/g, "<br>")}${les.translit ? `<div class="translit">${esc(les.translit)}</div>` : ""}${les.source ? `<div class="src">— ${esc(les.source)}</div>` : ""}</blockquote>` : "";
        const meaning = les.meaning ? `<div class="box"><strong>Meaning:</strong> ${esc(les.meaning)}</div>` : "";
        const expo = renderParagraphsHtml(les.exposition_paragraphs);
        const story = (les.story_title || (les.story_paragraphs && les.story_paragraphs.length))
          ? `<div class="story"><h4>${esc(les.story_title || "Story")}</h4>${renderParagraphsHtml(les.story_paragraphs)}${les.story_moral ? `<p class="moral"><strong>Moral:</strong> ${esc(les.story_moral)}</p>` : ""}</div>`
          : "";
        const takeaway = les.key_takeaway ? `<div class="takeaway"><strong>Key Takeaway:</strong> ${esc(les.key_takeaway)}</div>` : "";
        const activity = les.activity ? `<div class="activity"><strong>Practice / Activity:</strong> ${esc(les.activity)}</div>` : "";
        const qs = Array.isArray(les.questions) && les.questions.length
          ? `<div class="qs"><strong>Reflection Questions:</strong><ol>${les.questions.map((q) => `<li>${esc(q)}</li>`).join("")}</ol></div>`
          : "";
        return `
          <article class="lesson">
            <h3>${esc(les.code || `${cNum}.${li + 1}`)} · ${lTitle}</h3>
            ${verse}
            ${meaning}
            ${expo}
            ${story}
            ${takeaway}
            ${activity}
            ${qs}
          </article>
        `;
      }).join("\n");

      return `
        <section class="chapter" id="ch-${cNum}">
          <div class="ch-head">
            <div class="ch-kicker">Chapter ${cNum}${ch.neri_badge ? ` · ${esc(ch.neri_badge)}` : ""}</div>
            <h2>${esc(ch.title_en || "")}${ch.title_ta ? `<div class="ta">${esc(ch.title_ta)}</div>` : ""}</h2>
            ${ch.intro ? `<p class="ch-intro">${esc(ch.intro)}</p>` : ""}
          </div>
          ${lessonsHtml}
        </section>
      `;
    }).join("\n");

    const htmlDoc = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${esc(titleEn)} — Guru Kula Desam</title>
  <style>
    body { font-family: Georgia, "Noto Serif Tamil", "Noto Sans Tamil", serif; color: #1E1914; background: #FAF6EE; margin: 0; padding: 0; line-height: 1.72; }
    .topbar { position: sticky; top: 0; background: #141B2D; color: #FDF8EE; padding: 12px 24px; display: flex; justify-content: space-between; align-items: center; gap: 12px; font-family: system-ui, sans-serif; }
    .topbar button { background: #E0AE38; color: #1A1007; border: 0; padding: 8px 16px; border-radius: 8px; font-weight: 700; cursor: pointer; }
    .wrap { max-width: 820px; margin: 0 auto; background: #FFFFFF; padding: 48px 54px; box-shadow: 0 12px 40px rgba(0,0,0,0.08); }
    .cover { text-align: center; padding: 36px 20px 44px; border-bottom: 3px double #C89B3C; margin-bottom: 36px; }
    .brand { font-family: system-ui, sans-serif; font-size: 0.78rem; letter-spacing: 0.14em; text-transform: uppercase; color: #B83814; font-weight: 800; }
    h1 { font-size: 2.1rem; margin: 12px 0 6px; color: #141B2D; line-height: 1.25; }
    .cover .ta { font-size: 1.35rem; color: #7C4A21; font-weight: 700; margin-top: 6px; }
    .toc { background: #FAF6EE; border: 1px solid #E5D7C2; border-radius: 12px; padding: 20px 26px; margin-bottom: 36px; }
    .toc h2 { margin-top: 0; font-size: 1.15rem; color: #B83814; }
    .toc ol { padding-left: 20px; }
    .toc a { color: #141B2D; text-decoration: none; }
    .chapter { margin-top: 42px; page-break-before: always; }
    .ch-head { border-bottom: 2px solid #E0AE38; padding-bottom: 12px; margin-bottom: 24px; }
    .ch-kicker { font-family: system-ui, sans-serif; font-size: 0.75rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em; color: #B83814; }
    .ch-head h2 { margin: 6px 0 0; font-size: 1.65rem; color: #141B2D; }
    .lesson { margin: 28px 0 34px; padding-bottom: 22px; border-bottom: 1px solid #EFE7D8; }
    .lesson h3 { font-size: 1.22rem; color: #141B2D; margin-bottom: 10px; }
    .verse { margin: 14px 0; padding: 14px 18px; background: #FFFBF0; border-left: 4px solid #E0AE38; border-radius: 6px; font-style: italic; }
    .translit { margin-top: 6px; font-size: 0.9rem; color: #5A4B3C; font-style: normal; }
    .src { margin-top: 6px; font-size: 0.82rem; font-weight: 700; color: #8A6214; font-style: normal; }
    .box { background: #F4F7FC; border-left: 4px solid #1D4ED8; padding: 12px 16px; border-radius: 6px; margin: 12px 0; }
    .story { background: #FCF6EC; border: 1px solid #EBDAC0; padding: 16px 20px; border-radius: 10px; margin: 16px 0; }
    .story h4 { margin: 0 0 8px; color: #9A3412; }
    .takeaway { background: #ECFDF5; border-left: 4px solid #0F6E52; padding: 11px 16px; border-radius: 6px; margin: 12px 0; }
    .activity { background: #FEF3C7; border-left: 4px solid #D97706; padding: 11px 16px; border-radius: 6px; margin: 12px 0; }
    .qs { margin-top: 12px; font-size: 0.94rem; }
    footer { margin-top: 48px; padding-top: 18px; border-top: 1px solid #E5D7C2; text-align: center; font-size: 0.84rem; color: #665B50; font-family: system-ui, sans-serif; }
    @media print { .topbar { display: none; } body { background: #FFF; } .wrap { box-shadow: none; padding: 0; max-width: none; } }
  </style>
</head>
<body>
  <div class="topbar">
    <span><strong>Guru Kula Desam</strong> · Book ${esc(meta.key)} — ${esc(titleEn)}</span>
    <button onclick="window.print()">🖨️ Print / Save as PDF</button>
  </div>
  <div class="wrap">
    <div class="cover">
      <div class="brand">Guru Kula Desam · Duty. Dignity. Discipline. Divinity. · gurukuladesam.org</div>
      <h1>${esc(titleEn)}</h1>
      ${titleTa ? `<div class="ta">${esc(titleTa)}</div>` : ""}
      ${data.sources_line ? `<p style="color:#5A4B3C;font-size:0.9rem;margin-top:12px;">${esc(data.sources_line)}</p>` : ""}
    </div>
    <nav class="toc">
      <h2>Table of Contents (${chapters.length} Chapters)</h2>
      <ol>${tocHtml}</ol>
    </nav>
    ${bodyHtml}
    <footer>
      Freely published by Guru Kula Desam · https://gurukuladesam.org/books/${esc(meta.slug)}/
    </footer>
  </div>
  ${triggerPrint ? "<script>window.addEventListener('load', () => setTimeout(() => window.print(), 350));</script>" : ""}
</body>
</html>`;

    const safeSlug = meta.slug.replace(/[^a-z0-9_-]/gi, "_");
    if (triggerPrint) {
      const w = window.open("", "_blank");
      if (w) {
        w.document.open();
        w.document.write(htmlDoc);
        w.document.close();
        return;
      }
    }
    triggerBlobDownload(`GuruKulaDesam_Book_${meta.key}_${safeSlug}.html`, htmlDoc, "text/html;charset=utf-8");
  }

  async function downloadMarkdownBook(meta) {
    const root = getRoot();
    const res = await fetch(`${root}/data/${meta.webJson}`);
    if (!res.ok) throw new Error(`Could not load book JSON (${res.status})`);
    const data = await res.json();
    const lines = [
      `# ${data.title_en || meta.title_en}`,
      data.title_ta ? `## ${data.title_ta}` : "",
      `> Guru Kula Desam · Book ${meta.key} · https://gurukuladesam.org/books/${meta.slug}/`,
      ""
    ];
    for (const ch of (data.chapters || [])) {
      const cNum = ch.num || ch.ch_num || "";
      lines.push(`---`, `## Chapter ${cNum}: ${ch.title_en || ""}${ch.title_ta ? ` (${ch.title_ta})` : ""}`, "");
      if (ch.intro) lines.push(ch.intro, "");
      for (const les of (ch.lessons || [])) {
        lines.push(`### ${les.code || ""} ${les.title_en || ""}${les.title_ta ? ` — ${les.title_ta}` : ""}`, "");
        if (les.verse_ta) lines.push(`> ${les.verse_ta.replace(/\n/g, "\n> ")}`, "");
        if (les.meaning) lines.push(`**Meaning:** ${les.meaning}`, "");
        if (Array.isArray(les.exposition_paragraphs)) {
          for (const p of les.exposition_paragraphs) lines.push(p, "");
        }
        if (les.story_title) lines.push(`#### ${les.story_title}`, "");
        if (Array.isArray(les.story_paragraphs)) {
          for (const p of les.story_paragraphs) lines.push(p, "");
        }
        if (les.key_takeaway) lines.push(`**Key Takeaway:** ${les.key_takeaway}`, "");
        if (les.activity) lines.push(`**Practice:** ${les.activity}`, "");
      }
    }
    const safeSlug = meta.slug.replace(/[^a-z0-9_-]/gi, "_");
    triggerBlobDownload(`GuruKulaDesam_Book_${meta.key}_${safeSlug}.md`, lines.join("\n"), "text/markdown;charset=utf-8");
  }

  // ------------------------------------------------------------------
  // FLOATING POPOVER MENU (Works cleanly anywhere on any page!)
  // ------------------------------------------------------------------
  let activeMenuEl = null;

  function ensurePopoverStyles() {
    if (document.getElementById("gkdDlPopoverCss")) return;
    const st = document.createElement("style");
    st.id = "gkdDlPopoverCss";
    st.textContent = `
      .gkd-dl-popover {
        position: fixed;
        z-index: 20000;
        width: min(340px, calc(100vw - 24px));
        background: #121A2F;
        color: #FDF8EE;
        border: 1.5px solid rgba(224, 174, 56, 0.6);
        border-radius: 14px;
        box-shadow: 0 22px 54px rgba(0, 0, 0, 0.58);
        padding: 12px;
        font-family: Inter, system-ui, sans-serif;
      }
      .gkd-dl-pop-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        padding-bottom: 9px;
        margin-bottom: 9px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.12);
      }
      .gkd-dl-pop-title {
        font-size: 0.84rem;
        font-weight: 800;
        color: #F6DF9C;
        line-height: 1.25;
      }
      .gkd-dl-pop-close {
        background: rgba(255, 255, 255, 0.1);
        border: 0;
        color: #FFF;
        width: 26px;
        height: 26px;
        border-radius: 50%;
        cursor: pointer;
        font-weight: 700;
        flex-shrink: 0;
      }
      .gkd-dl-list {
        display: flex;
        flex-direction: column;
        gap: 7px;
      }
      .gkd-dl-opt {
        display: flex;
        align-items: center;
        gap: 10px;
        width: 100%;
        text-align: left;
        padding: 10px 12px;
        border-radius: 10px;
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.12);
        color: #FFFFFF;
        text-decoration: none;
        font-family: inherit;
        cursor: pointer;
        transition: background 0.15s ease, border-color 0.15s ease;
      }
      .gkd-dl-opt:hover {
        background: rgba(224, 174, 56, 0.2);
        border-color: rgba(224, 174, 56, 0.7);
      }
      .gkd-dl-opt.is-primary {
        background: linear-gradient(135deg, rgba(224, 174, 56, 0.24) 0%, rgba(184, 56, 20, 0.24) 100%);
        border-color: rgba(224, 174, 56, 0.55);
      }
      .gkd-dl-opt-ic {
        font-size: 1.2rem;
        flex-shrink: 0;
      }
      .gkd-dl-opt strong {
        display: block;
        font-size: 0.84rem;
        color: #FFFFFF;
      }
      .gkd-dl-opt span {
        display: block;
        font-size: 0.72rem;
        color: rgba(253, 248, 238, 0.74);
        margin-top: 2px;
      }
      .gkd-dl-status {
        margin-top: 8px;
        font-size: 0.74rem;
        color: #A7F3D0;
        text-align: center;
        min-height: 16px;
      }
    `;
    document.head.appendChild(st);
  }

  function closeDownloadMenu() {
    if (activeMenuEl) {
      activeMenuEl.remove();
      activeMenuEl = null;
    }
  }

  async function openDownloadMenu(bookKeyOrSlug, anchorEl) {
    ensurePopoverStyles();
    closeDownloadMenu();
    await ensureCatalog();

    const kStr = String(bookKeyOrSlug || "").trim();
    const book = CATALOG_BY_KEY.get(kStr) || CATALOG_BY_SLUG.get(kStr.toLowerCase());
    if (!book) return;
    const meta = getDownloadMeta(book);

    const pop = document.createElement("div");
    pop.className = "gkd-dl-popover";
    pop.setAttribute("role", "dialog");
    pop.setAttribute("aria-label", `Download ${meta.title_en}`);

    const opts = [];
    if (meta.colorUrl) {
      opts.push(`
        <a class="gkd-dl-opt is-primary" href="${esc(meta.colorUrl)}" target="_blank" rel="noopener noreferrer" data-dl-kind="color-pdf">
          <span class="gkd-dl-opt-ic">📕</span>
          <div>
            <strong>${esc(t("Direct Download · Color PDF", "நேரடிப் பதிவிறக்கம் · வண்ண PDF", "सीधा डाउनलोड · रंगीन PDF", "డైరెక్ట్ డౌన్‌లోడ్ · కలర్ PDF"))}</strong>
            <span>${esc(t("Illustrated full-color print edition (instant PDF)", "முழு வண்ணப் படக்கதை PDF பதிப்பு", "सचित्र रंगीन PDF संस्करण", "సచిత్ర కలర్ PDF సంచిక"))}</span>
          </div>
        </a>
      `);
    }
    if (meta.bwUrl) {
      opts.push(`
        <a class="gkd-dl-opt" href="${esc(meta.bwUrl)}" target="_blank" rel="noopener noreferrer" data-dl-kind="bw-pdf">
          <span class="gkd-dl-opt-ic">🖨️</span>
          <div>
            <strong>${esc(t("Direct Download · B&W Home-Print PDF", "நேரடிப் பதிவிறக்கம் · அச்சு B&W PDF", "सीधा डाउनलोड · B&W प्रिंट PDF", "డైరెక్ట్ డౌన్‌లోడ్ · B&W ప్రింట్ PDF"))}</strong>
            <span>${esc(t("Ink-saving black & white printer-ready PDF", "வீட்டில் அச்செடுக்க ஏற்ற கருப்பு–வெள்ளை PDF", "घर पर प्रिंट करने हेतु B&W PDF", "ఇంట్లో ప్రింట్ చేయడానికి B&W PDF"))}</span>
          </div>
        </a>
      `);
    }

    opts.push(`
      <button type="button" class="gkd-dl-opt${meta.hasDirectPdf ? "" : " is-primary"}" data-dl-action="html">
        <span class="gkd-dl-opt-ic">📖</span>
        <div>
          <strong>${esc(t("Download Offline eBook (.html)", "ஆஃப்லைன் மின்நூல் பதிவிறக்கம் (.html)", "ऑफ़लाइन ई-बुक डाउनलोड (.html)", "ఆఫ్‌లైన్ ఈ-బుక్ డౌన్‌లోడ్ (.html)"))}</strong>
          <span>${esc(t("Complete book — works offline + 1-click Save as PDF", "முழு நூலும் இணையமின்றிப் படிக்கலாம் + PDF சேமிக்கலாம்", "संपूर्ण पुस्तक ऑफ़लाइन पढ़ें व PDF सहेजें", "పూర్తి పుస్తకం ఆఫ్‌లైన్‌లో చదవండి + PDF సేవ్"))}</span>
        </div>
      </button>
      <button type="button" class="gkd-dl-opt" data-dl-action="print">
        <span class="gkd-dl-opt-ic">📄</span>
        <div>
          <strong>${esc(t("Print / Save Complete Book as PDF", "முழு நூலையும் PDF-ஆக சேமி / அச்சிடு", "पूरी पुस्तक PDF के रूप में सहेजें / प्रिंट", "పూర్తి పుస్తకాన్ని PDF గా సేవ్ / ప్రింట్"))}</strong>
          <span>${esc(t("Opens clean print layout for instant Save-as-PDF", "உடனடி அச்சு & PDF சேமிப்பு வடிவம்", "तुरंत प्रिंट व PDF सहेजने हेतु", "తక్షణ ప్రింట్ & PDF సేవ్ కోసం"))}</span>
        </div>
      </button>
      <button type="button" class="gkd-dl-opt" data-dl-action="md">
        <span class="gkd-dl-opt-ic">📝</span>
        <div>
          <strong>${esc(t("Download Study Notes (.md)", "படிப்புக் குறிப்புப் பதிவிறக்கம் (.md)", "अध्ययन नोट्स डाउनलोड (.md)", "స్టడీ నోట్స్ డౌన్‌లోడ్ (.md)"))}</strong>
          <span>${esc(t("Clean plain-text Markdown of all chapters", "அனைத்து இயல்களின் தூய உரைக் கோப்பு", "सभी अध्यायों का स्वच्छ मार्कडाउन", "అన్ని అధ్యాయాల మార్క్‌డౌన్ ఫైల్"))}</span>
        </div>
      </button>
    `);

    pop.innerHTML = `
      <div class="gkd-dl-pop-head">
        <div class="gkd-dl-pop-title">⬇ ${esc(t("Download", "பதிவிறக்கம்"))} · Book ${esc(meta.key)} (${esc(meta.title_en.slice(0, 32))})</div>
        <button type="button" class="gkd-dl-pop-close" aria-label="Close">✕</button>
      </div>
      <div class="gkd-dl-list">${opts.join("")}</div>
      <div class="gkd-dl-status" id="gkdDlPopStatus"></div>
    `;

    document.body.appendChild(pop);
    activeMenuEl = pop;

    // Smart viewport-safe positioning near anchor
    const pw = pop.offsetWidth || 330;
    const ph = pop.offsetHeight || 290;
    let left = Math.round((window.innerWidth - pw) / 2);
    let top = Math.round((window.innerHeight - ph) / 2);
    if (anchorEl && anchorEl.getBoundingClientRect) {
      const r = anchorEl.getBoundingClientRect();
      left = Math.min(Math.max(12, r.right - pw), window.innerWidth - pw - 12);
      top = r.bottom + 8;
      if (top + ph > window.innerHeight - 12) {
        top = Math.max(12, r.top - ph - 8);
      }
    }
    pop.style.left = `${left}px`;
    pop.style.top = `${top}px`;

    const statusEl = pop.querySelector("#gkdDlPopStatus");
    pop.querySelector(".gkd-dl-pop-close").addEventListener("click", closeDownloadMenu);

    pop.querySelectorAll("[data-dl-action]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const act = btn.dataset.dlAction;
        if (statusEl) statusEl.textContent = t("Preparing book file…", "நூல் கோப்பு தயாராகிறது…");
        try {
          if (act === "html") await downloadOfflineHtmlBook(meta, false);
          else if (act === "print") await downloadOfflineHtmlBook(meta, true);
          else if (act === "md") await downloadMarkdownBook(meta);
          if (statusEl) statusEl.textContent = t("✓ Download started!", "✓ பதிவிறக்கம் தொடங்கியது!");
          setTimeout(closeDownloadMenu, 1100);
        } catch (err) {
          if (statusEl) statusEl.textContent = `Error: ${err.message}`;
        }
      });
    });

    pop.querySelectorAll("[data-dl-kind]").forEach((a) => {
      a.addEventListener("click", () => {
        if (statusEl) statusEl.textContent = t("✓ Direct PDF download started!", "✓ நேரடி PDF பதிவிறக்கம் தொடங்கியது!");
        setTimeout(closeDownloadMenu, 900);
      });
    });
  }

  // Quick 1-click direct download (for bookshelf/Netflix card ⬇ icon):
  // Immediately downloads Color PDF if available, else opens the clean popover!
  async function quickDownloadBook(bookKeyOrSlug, anchorEl) {
    await ensureCatalog();
    const kStr = String(bookKeyOrSlug || "").trim();
    const book = CATALOG_BY_KEY.get(kStr) || CATALOG_BY_SLUG.get(kStr.toLowerCase());
    if (!book) return;
    const meta = getDownloadMeta(book);
    if (meta.colorUrl) {
      triggerDirectUrlDownload(meta.colorUrl, `GuruKulaDesam_Book_${meta.key}_${meta.slug}_Color.pdf`);
      return;
    }
    if (meta.bwUrl) {
      triggerDirectUrlDownload(meta.bwUrl, `GuruKulaDesam_Book_${meta.key}_${meta.slug}_BW.pdf`);
      return;
    }
    await openDownloadMenu(bookKeyOrSlug, anchorEl);
  }

  document.addEventListener("click", (ev) => {
    if (!activeMenuEl) return;
    if (activeMenuEl.contains(ev.target)) return;
    if (ev.target && ev.target.closest && ev.target.closest("[data-gkd-dl-trigger]")) return;
    closeDownloadMenu();
  });
  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") closeDownloadMenu();
  });

  // ------------------------------------------------------------------
  // AUTO-ENHANCE /books/<slug>/ AND /reader/ PAGES SITE-WIDE
  // ------------------------------------------------------------------
  async function enhanceCurrentPage() {
    await ensureCatalog();
    const path = window.location.pathname || "";

    // 1. Dedicated Book Page (/books/<slug>/)
    const m = path.match(/\/books\/([^/]+)\/?$/i);
    if (m && m[1] && m[1].toLowerCase() !== "index.html") {
      const slug = decodeURIComponent(m[1]).toLowerCase();
      const book = CATALOG_BY_SLUG.get(slug);
      if (book) {
        const meta = getDownloadMeta(book);
        const mainEl = document.querySelector("main") || document.body;
        const ctaHost = mainEl.querySelector(".vwa-book-hero-actions, .vwa-hero-cta") ||
          (mainEl.querySelector('a[href*="/reader/?book="]') && mainEl.querySelector('a[href*="/reader/?book="]').parentElement);
        if (ctaHost && !ctaHost.querySelector("[data-gkd-page-dl]")) {
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = "vwa-btn vwa-btn-primary";
          btn.setAttribute("data-gkd-page-dl", "1");
          btn.setAttribute("data-gkd-dl-trigger", "1");
          btn.innerHTML = `⬇ ${t(
            meta.hasDirectPdf ? "Direct Download PDF / Book" : "Download Book (Offline / PDF)",
            meta.hasDirectPdf ? "நேரடி PDF பதிவிறக்கம்" : "நூலைப் பதிவிறக்க (PDF / eBook)"
          )}`;
          btn.addEventListener("click", () => openDownloadMenu(meta.key, btn));
          ctaHost.appendChild(btn);
        }
      }
    }

    // 2. Web Book Reader (/reader/) Slim Top Bar
    const slimRight = document.querySelector(".vwa-reader-page .vwa-slim-bar .vwa-slim-group:last-child");
    if (slimRight && !slimRight.querySelector("[data-gkd-reader-dl]")) {
      const dlBtn = document.createElement("button");
      dlBtn.type = "button";
      dlBtn.className = "vwa-slim-btn";
      dlBtn.setAttribute("data-gkd-reader-dl", "1");
      dlBtn.setAttribute("data-gkd-dl-trigger", "1");
      dlBtn.style.cssText = "background:#0F6E52 !important;color:#FFFFFF !important;border-color:#0F6E52 !important;font-weight:700;";
      dlBtn.textContent = `⬇ ${t("Download", "பதிவிறக்கம்")}`;
      dlBtn.addEventListener("click", () => {
        const sel = document.getElementById("selBook");
        const paramBook = new URLSearchParams(window.location.search).get("book");
        const key = (sel && sel.value) || paramBook || "1";
        openDownloadMenu(key, dlBtn);
      });
      slimRight.appendChild(dlBtn);
    }
  }

  window.GkdBookDownload = {
    ensureCatalog,
    getMetaByKey: (k) => getDownloadMeta(CATALOG_BY_KEY.get(String(k))),
    openMenu: openDownloadMenu,
    quickDownload: quickDownloadBook,
    downloadOfflineHtmlBook,
    downloadMarkdownBook,
    enhanceCurrentPage
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", enhanceCurrentPage);
  } else {
    enhanceCurrentPage();
  }
  window.addEventListener("vwa:page-swapped", enhanceCurrentPage);
})();
