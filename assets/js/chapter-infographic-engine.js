/* Guru Kula Desam — Student-First Chapter Visual Infographic Studio (v1.0)
 * Powered by AntV Infographic (https://github.com/antvis/Infographic — self-hosted assets/vendor/infographic.min.js)
 *
 * Features:
 * - Instant visual concept infographics for all 571 chapters across all 82 books
 * - Live 4-language switching (EN | தமிழ் | हिन्दी | తెలుగు) synced to vwa:lang-changed
 * - Student layout switcher right on each chapter card: Flow · Cards · Mind Map · Track
 * - Click / "Zoom 70%" opens a 70vw x 70vh infinite-zoom & drag-to-pan interactive studio modal
 * - One-click SVG poster download for student notes & printing
 * - Optional bonus side-by-side Comparison Infographic (Avoid vs. Practice) when chapter has comparison_table
 */
(function () {
  "use strict";

  const VALID_LANGS = ["en", "ta", "hi", "te"];
  const BOOK_CACHE = new Map();
  const INSTANCE_MAP = new WeakMap();
  let VENDOR_PROMISE = null;
  let MODAL_EL = null;
  let MODAL_STATE = {
    open: false,
    bookKey: null,
    chIndex: 0,
    viewKey: null,
    lang: "en",
    scale: 1,
    tx: 0,
    ty: 0,
    dragging: false,
    sx: 0,
    sy: 0,
    ig: null,
  };

  const VIEWS = [
    { key: "flow", tpl: "sequence-snake-steps-compact-card", label: { en: "Flow", ta: "ஓட்டம்", hi: "प्रवाह", te: "ప్రవాహం" } },
    { key: "cards", tpl: "list-grid-badge-card", label: { en: "Cards", ta: "அட்டைகள்", hi: "कार्ड", te: "కార్డులు" } },
    { key: "mindmap", tpl: "hierarchy-mindmap-branch-gradient-capsule-item", label: { en: "Mind Map", ta: "மனவரைபடம்", hi: "माइंड मैप", te: "మైండ్ మ్యాప్" } },
    { key: "track", tpl: "sequence-roadmap-vertical-simple", label: { en: "Track", ta: "பாதை", hi: "पथ", te: "మార్గం" } },
  ];

  const TPL_TO_VIEW = {};
  VIEWS.forEach((v) => { TPL_TO_VIEW[v.tpl] = v.key; });

  const UI = {
    en: {
      kicker: "Chapter Visual Infographic · Grasp in 15 Seconds",
      compareKicker: "Visual Choice Guide · Avoid vs. Practice",
      zoomBtn: "Zoom 70%",
      svgBtn: "SVG",
      openChapter: "Open Chapter →",
      dragHint: "Scroll to zoom infinitely · Drag to move · Switch layout or language above",
      fit: "Fit",
      reset: "100%",
      close: "Close",
      loading: "Rendering visual infographic…",
    },
    ta: {
      kicker: "இயல் காட்சி விளக்கப்படம் · 15 விநாடியில் புரிதல்",
      compareKicker: "நடைமுறை ஒப்பீடு · தவிர்க்க vs. கடைப்பிடிக்க",
      zoomBtn: "பெரிதாக்கு 70%",
      svgBtn: "SVG",
      openChapter: "இயலைப் படி →",
      dragHint: "சுழற்றி எல்லையின்றி பெரிதாக்குக · இழுத்து நகர்த்துக · மேலே வடிவத்தை மாற்றலாம்",
      fit: "பொருத்து",
      reset: "100%",
      close: "மூடு",
      loading: "காட்சி விளக்கப்படம் உருவாகிறது…",
    },
    hi: {
      kicker: "अध्याय सचित्र इन्फोग्राफ़िक · 15 सेकंड में सार समझें",
      compareKicker: "व्यावहारिक तुलना · त्याज्य बनाम आचरणीय",
      zoomBtn: "ज़ूम 70%",
      svgBtn: "SVG",
      openChapter: "अध्याय पढ़ें →",
      dragHint: "अनंत ज़ूम के लिए स्क्रॉल करें · खिसकाने के लिए खींचें · ऊपर लेआउट बदलें",
      fit: "फ़िट",
      reset: "100%",
      close: "बंद करें",
      loading: "सचित्र इन्फोग्राफ़िक तैयार हो रहा है…",
    },
    te: {
      kicker: "అధ్యాయ దృశ్య ఇన్ఫోగ్రాఫిక్ · 15 సెకన్లలో అవగాహన",
      compareKicker: "ఆచరణ పోలిక · విడనాడవలసినవి vs. ఆచరించవలసినవి",
      zoomBtn: "జూమ్ 70%",
      svgBtn: "SVG",
      openChapter: "అధ్యాయం చదవండి →",
      dragHint: "అనంత జూమ్ కోసం స్క్రోల్ చేయండి · కదపడానికి లాగండి · పైన లేఅవుట్ మార్చండి",
      fit: "ఫిట్",
      reset: "100%",
      close: "మూసివేయి",
      loading: "దృశ్య ఇన్ఫోగ్రాఫిక్ లోడ్ అవుతోంది…",
    },
  };

  function getLang() {
    const l = (document.documentElement.dataset.lang || "en").toLowerCase();
    return VALID_LANGS.indexOf(l) >= 0 ? l : "en";
  }

  function getRoot() {
    return (window.VWA_ROOT || window.GKD_PORTAL_BASE || ".").replace(/\/+$/, "");
  }

  function fontForLang(lang) {
    if (lang === "ta") return "Noto Sans Tamil, sans-serif";
    if (lang === "hi") return "Noto Sans Devanagari, sans-serif";
    if (lang === "te") return "Noto Sans Telugu, sans-serif";
    return "Inter, sans-serif";
  }

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function sanitizeDsl(s) {
    return String(s == null ? "" : s)
      .replace(/[\r\n]+/g, " ")
      .replace(/\s+/g, " ")
      .trim();
  }

  function pickL(obj, lang) {
    if (!obj) return "";
    if (typeof obj === "string") return obj;
    return obj[lang] || obj.en || obj.ta || "";
  }

  function ensureVendor() {
    if (window.AntVInfographic && window.AntVInfographic.Infographic) {
      return Promise.resolve(window.AntVInfographic);
    }
    if (VENDOR_PROMISE) return VENDOR_PROMISE;
    VENDOR_PROMISE = new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = `${getRoot()}/assets/vendor/infographic.min.js?v=1.0`;
      s.async = true;
      s.onload = () => {
        if (window.AntVInfographic && window.AntVInfographic.Infographic) {
          resolve(window.AntVInfographic);
        } else {
          reject(new Error("AntVInfographic failed to initialize"));
        }
      };
      s.onerror = () => reject(new Error("Could not load assets/vendor/infographic.min.js"));
      document.head.appendChild(s);
    });
    return VENDOR_PROMISE;
  }

  function loadInfographicPack(packId) {
    const k = String(packId);
    if (BOOK_CACHE.has(k)) return BOOK_CACHE.get(k);
    const fname = k.includes("/") ? k : (k.startsWith("book_") || k.startsWith("course_") || k === "levels" || k === "site_hubs" ? k : `book_${k}`);
    const p = fetch(`${getRoot()}/data/chapter_infographics/${fname}.json?v=2.0`)
      .then((r) => (r.ok ? r.json() : null))
      .catch(() => null);
    BOOK_CACHE.set(k, p);
    return p;
  }

  function cleanRootLabel(rawTitle) {
    const t = sanitizeDsl(rawTitle);
    if (!t) return "Overview";
    // Prefer a complete phrase before "—" or ":" when the full title is long; never slice mid-word
    if (t.length > 42) {
      for (const sep of [" — ", " – ", ": "]) {
        const idx = t.indexOf(sep);
        if (idx >= 10) return t.slice(0, idx).trim();
      }
    }
    return t;
  }

  function buildMainOptions(ch, bookPalette, viewKey, lang) {
    const view = VIEWS.find((v) => v.key === viewKey) || VIEWS[0];
    const tpl = view.tpl;
    const palette = (bookPalette && bookPalette.length
      ? bookPalette
      : ["#4f46e5", "#0284c7", "#0d9488", "#d97706", "#7c3aed", "#e11d48"]);
    const font = fontForLang(lang);
    const rawItems = (ch.items || []).slice(0, 8);

    const mappedItems = rawItems.map((it) => {
      const obj = {
        label: sanitizeDsl(pickL(it.label, lang)),
        icon: sanitizeDsl(it.icon || (tpl.startsWith("sequence-") ? "compass" : tpl.startsWith("hierarchy-") ? "sparkles" : "star")),
      };
      const d = sanitizeDsl(pickL(it.desc, lang));
      if (d) obj.desc = d;
      return obj;
    });

    const maxLabelLen = mappedItems.reduce((m, it) => Math.max(m, (it.label || "").length), 0);
    const maxDescLen = mappedItems.reduce((m, it) => Math.max(m, (it.desc || "").length), 0);
    const isIndic = lang === "ta" || lang === "hi" || lang === "te";
    const lenFactor = isIndic ? 1.15 : 1.0;
    const effLabel = Math.round(maxLabelLen * lenFactor);
    const effDesc = Math.round(maxDescLen * lenFactor);

    let dataObj;
    let designObj;
    let itemTheme;

    if (viewKey === "track") {
      // Vertical Roadmap Track: generous side text columns so complete titles & descriptions breathe
      const colW = effLabel > 62 ? 390 : effLabel > 44 ? 360 : 320;
      const itemH = (effLabel > 50 || effDesc > 58) ? 128 : 108;
      const itemCfg = { type: "simple", showIcon: false, width: colW, height: itemH, gap: 6 };
      dataObj = { sequences: mappedItems };
      designObj = {
        title: "default",
        structure: { type: "sequence-roadmap-vertical", spacing: 26 },
        item: itemCfg,
        items: [itemCfg],
      };
      itemTheme = {
        label: { "font-size": isIndic ? 14 : 15, "line-height": 1.32 },
        desc: { "font-size": isIndic ? 12 : 12.5, "line-height": 1.35 },
      };
    } else if (viewKey === "flow") {
      // Snake Steps Flow: wide compact-cards with generous vertical height for 2–3 lines
      const cols = rawItems.length <= 4 ? 2 : 3;
      const cardW = cols === 2 ? 380 : (effLabel > 52 ? 340 : 310);
      const cardH = (effLabel > 52 || effDesc > 64) ? 126 : 106;
      const itemCfg = { type: "compact-card", width: cardW, height: cardH, iconSize: 22, gap: 10 };
      dataObj = { sequences: mappedItems };
      designObj = {
        title: "default",
        structure: { type: "sequence-snake-steps", itemsPerRow: cols, gap: 34, rowGap: 52 },
        item: itemCfg,
        items: [itemCfg],
      };
      itemTheme = {
        label: { "font-size": isIndic ? 12.5 : 13.5, "line-height": 1.3 },
        desc: { "font-size": isIndic ? 11 : 11.5, "line-height": 1.32 },
      };
    } else if (viewKey === "cards") {
      // Grid Badge Cards: generous card width & height so full titles + descriptions never clip
      const cols = rawItems.length <= 4 ? 2 : 3;
      const cardW = cols === 2 ? 400 : (effLabel > 52 ? 350 : 320);
      const cardH = (effLabel > 52 || effDesc > 64) ? 142 : 122;
      const itemCfg = { type: "badge-card", width: cardW, height: cardH, iconSize: 20, badgeSize: 30, gap: 10 };
      dataObj = { lists: mappedItems };
      designObj = {
        title: "default",
        structure: { type: "list-grid", columns: cols, gap: 20 },
        item: itemCfg,
        items: [itemCfg],
      };
      itemTheme = {
        label: { "font-size": isIndic ? 12.5 : 13.5, "line-height": 1.3 },
        desc: { "font-size": isIndic ? 11 : 11.5, "line-height": 1.32 },
      };
    } else {
      // Mind Map: wider capsule items so full titles & descriptions fit cleanly inside each pill
      const rootLabel = cleanRootLabel(pickL(ch.title, lang));
      const pillW = effLabel > 58 ? 460 : effLabel > 40 ? 420 : 370;
      const pillH = (effLabel > 54 || effDesc > 56) ? 108 : 94;
      const itemCfg = { type: "capsule-item", width: pillW, height: pillH, gap: 12 };
      dataObj = {
        root: {
          label: rootLabel,
          icon: "sparkles",
          children: mappedItems,
        },
      };
      designObj = {
        title: "default",
        structure: {
          type: "hierarchy-mindmap",
          edgeType: "curved",
          edgeColorMode: "gradient",
          edgeWidth: 2,
          colorMode: "branch",
          levelGap: 72,
          nodeGap: 20,
        },
        item: itemCfg,
        items: [itemCfg],
      };
      itemTheme = {
        label: { "font-size": isIndic ? 13 : 14, "line-height": 1.28 },
        desc: { "font-size": isIndic ? 11 : 11.5, "line-height": 1.3 },
      };
    }

    return {
      template: tpl,
      design: designObj,
      data: dataObj,
      themeConfig: {
        palette,
        base: {
          text: {
            "font-family": font,
          },
        },
        item: itemTheme,
      },
    };
  }

  function parseTranslate(el) {
    const tr = el.getAttribute("transform") || "";
    const m = tr.match(/translate\(\s*([-\d.]+)(?:[\s,]+([-\d.]+))?\s*\)/);
    return m ? { x: parseFloat(m[1]) || 0, y: parseFloat(m[2]) || 0 } : { x: 0, y: 0 };
  }

  function setTranslate(el, x, y) {
    if (!el) return;
    el.setAttribute("x", String(x));
    el.setAttribute("y", String(y));
    el.setAttribute("transform", `translate(${x}, ${y})`);
  }

  function reflowSvgTextBoxes(containerEl, viewKey) {
    if (!containerEl) return;
    const svg = containerEl.querySelector("svg");
    if (!svg) return;

    // Pair every item-label and item-desc by their data-indexes so wrapped labels NEVER overlap descs.
    // Note: AntV renders every Text node as <g transform="translate(tx, ty)"><foreignObject x="0" y="0"><span>...</span></foreignObject></g>.
    const labelMap = new Map();
    const descMap = new Map();
    svg.querySelectorAll('foreignObject[data-element-type="item-label"]').forEach((fo) => {
      labelMap.set(fo.getAttribute("data-indexes") || "", fo);
    });
    svg.querySelectorAll('foreignObject[data-element-type="item-desc"]').forEach((fo) => {
      descMap.set(fo.getAttribute("data-indexes") || "", fo);
    });

    const measureSpanHeight = (fo) => {
      const sp = fo && fo.querySelector("span");
      if (!sp) return 0;
      const prevH = sp.style.height;
      const prevDisplay = sp.style.display;
      const prevAlign = sp.style.alignContent;
      const prevItems = sp.style.alignItems;
      sp.style.display = "block";
      sp.style.height = "auto";
      sp.style.alignContent = "flex-start";
      sp.style.alignItems = "flex-start";
      const h = Math.ceil(sp.scrollHeight || sp.offsetHeight || 0);
      sp.style.display = prevDisplay;
      sp.style.height = prevH;
      sp.style.alignContent = prevAlign;
      sp.style.alignItems = prevItems;
      return h;
    };

    const allKeys = new Set([...labelMap.keys(), ...descMap.keys()]);
    allKeys.forEach((key) => {
      const lfo = labelMap.get(key);
      const dfo = descMap.get(key);
      if (!lfo) return;

      const lWrap = lfo.parentElement;
      const dWrap = dfo ? dfo.parentElement : null;
      const lsp = lfo.querySelector("span");
      const dsp = dfo ? dfo.querySelector("span") : null;

      if (lsp) {
        lsp.style.overflowWrap = "break-word";
        lsp.style.wordBreak = "normal";
        lsp.style.lineHeight = "1.28";
      }
      if (dsp) {
        dsp.style.overflowWrap = "break-word";
        dsp.style.wordBreak = "normal";
        dsp.style.lineHeight = "1.32";
      }

      // Find enclosing item card/pill rect if present (for flow, cards, mindmap)
      const itemGroup = lWrap && lWrap.parentElement ? lWrap.parentElement : null;
      let cardScope = itemGroup;
      let bgRect = null;
      if (viewKey !== "track") {
        let cur = itemGroup;
        for (let depth = 0; depth < 3 && cur && cur.tagName && cur.tagName.toLowerCase() === "g"; depth++) {
          const rects = Array.from(cur.querySelectorAll(':scope > rect[data-element-type="shape"]'));
          if (rects.length) {
            bgRect = rects.sort((a, b) => (parseFloat(b.getAttribute("width")) || 0) - (parseFloat(a.getAttribute("width")) || 0))[0];
            cardScope = cur;
            break;
          }
          cur = cur.parentElement;
        }
      }
      const boxH = bgRect ? (parseFloat(bgRect.getAttribute("height")) || 0) : 0;

      // For bounded cards/capsules, gently scale down font only if a very long title/desc would exceed box height
      if (boxH > 0 && lsp) {
        let lFs = parseFloat(lsp.style.fontSize) || 14;
        let dFs = dsp ? (parseFloat(dsp.style.fontSize) || 11.5) : 11.5;
        const maxContentH = Math.max(44, boxH - (viewKey === "cards" ? 22 : 16));
        for (let step = 0; step < 6; step++) {
          const lh = measureSpanHeight(lfo);
          const dh = dfo ? measureSpanHeight(dfo) : 0;
          if (lh + (dh ? dh + 4 : 0) <= maxContentH) break;
          lFs = Math.max(10.5, lFs - 0.7);
          dFs = Math.max(9.5, dFs - 0.45);
          lsp.style.fontSize = `${lFs.toFixed(1)}px`;
          if (dsp) dsp.style.fontSize = `${dFs.toFixed(1)}px`;
        }
      }

      const lh = Math.max(measureSpanHeight(lfo), 18);
      const dh = dfo ? Math.max(measureSpanHeight(dfo), 15) : 0;
      const gap = dfo ? (viewKey === "track" ? 6 : 4) : 0;
      const totalH = lh + gap + dh;

      // Always keep foreignObject internal y="0" and move the parent <g transform="translate(x, y)">
      lfo.setAttribute("y", "0");
      lfo.setAttribute("height", String(lh + 2));
      if (lsp) { lsp.style.alignContent = "flex-start"; lsp.style.alignItems = "flex-start"; }
      if (dfo) {
        dfo.setAttribute("y", "0");
        dfo.setAttribute("height", String(dh + 2));
        if (dsp) { dsp.style.alignContent = "flex-start"; dsp.style.alignItems = "flex-start"; }
      }

      const lPos = parseTranslate(lWrap);
      const dPos = dWrap ? parseTranslate(dWrap) : null;

      if (viewKey === "track") {
        // Re-center the combined (label + desc) pair vertically around the roadmap item midpoint
        const origTop = lPos.y;
        const origLH = parseFloat(lWrap.getAttribute("height")) || 26;
        const origDH = dWrap ? (parseFloat(dWrap.getAttribute("height")) || 40) : 0;
        const origBottom = dPos ? Math.max(origTop + origLH, dPos.y + origDH) : (origTop + origLH);
        const origCenter = (origTop + origBottom) / 2;
        const newTop = Math.round(origCenter - totalH / 2);
        setTranslate(lWrap, lPos.x, newTop);
        if (dWrap && dPos) {
          setTranslate(dWrap, dPos.x, newTop + lh + gap);
        }
      } else if (viewKey === "mindmap" && boxH > 0) {
        // Vertically center label (+ desc when present) inside the capsule pill
        const topPad = Math.max(8, Math.round((boxH - totalH) / 2));
        setTranslate(lWrap, lPos.x, topPad);
        if (dWrap && dPos) {
          setTranslate(dWrap, dPos.x, topPad + lh + gap);
        }
      } else if (viewKey === "cards" && boxH > 0) {
        // Badge-card: lWrap sits inside a flex column group beside the icon badge; dWrap is a direct child of cardScope
        const colGroup = lWrap.parentElement;
        const colPos = (colGroup && colGroup !== cardScope) ? parseTranslate(colGroup) : { x: 0, y: 0 };
        const lTopInCard = colPos.y + lPos.y;
        // Center label vertically alongside the 30px badge when short, or anchor at top padding when multi-line
        if (colGroup && colGroup !== cardScope) {
          const desiredLabelTop = lh <= 34 ? Math.max(10, Math.round(10 + (30 - lh) / 2)) : 10;
          setTranslate(colGroup, colPos.x, desiredLabelTop);
          setTranslate(lWrap, lPos.x, 0);
          if (dWrap && dPos) {
            const minDescY = Math.max(48, desiredLabelTop + lh + 8);
            setTranslate(dWrap, dPos.x, Math.round(minDescY));
          }
        } else if (dWrap && dPos) {
          const minDescY = Math.max(dPos.y, lTopInCard + lh + 8);
          setTranslate(dWrap, dPos.x, Math.round(minDescY));
        }
      } else if (viewKey === "flow" && boxH > 0) {
        // Compact-card: lWrap is inside a row group inside the main column flex group; dWrap is a sibling of that row group
        const rowGroup = lWrap.parentElement;
        const colGroup = rowGroup ? rowGroup.parentElement : null;
        if (rowGroup && colGroup && dWrap && dWrap.parentElement === colGroup) {
          const colH = Math.max(40, boxH - 20);
          const topPad = Math.max(4, Math.round((colH - totalH) / 2));
          const rowPos = parseTranslate(rowGroup);
          setTranslate(rowGroup, rowPos.x, topPad);
          setTranslate(lWrap, lPos.x, 0);
          setTranslate(dWrap, dPos.x, topPad + lh + gap);
        } else if (dWrap && dPos) {
          setTranslate(dWrap, dPos.x, lPos.y + lh + gap);
        }
      }
    });

    // Ensure SVG viewBox has generous breathing room so nothing clips at the edges
    try {
      const vb = (svg.getAttribute("viewBox") || "").trim().split(/\s+/).map(Number);
      if (vb.length === 4 && vb.every(Number.isFinite)) {
        const bbox = svg.getBBox();
        const pad = 18;
        const minX = Math.min(vb[0], Math.floor(bbox.x - pad));
        const minY = Math.min(vb[1], Math.floor(bbox.y - pad));
        const maxX = Math.max(vb[0] + vb[2], Math.ceil(bbox.x + bbox.width + pad));
        const maxY = Math.max(vb[1] + vb[3], Math.ceil(bbox.y + bbox.height + pad));
        svg.setAttribute("viewBox", `${minX} ${minY} ${maxX - minX} ${maxY - minY}`);
      }
    } catch {}
  }

  function computeHeight(viewKey, itemCount) {
    if (viewKey === "mindmap") return Math.max(440, itemCount * 96);
    if (viewKey === "cards") return itemCount > 6 ? 480 : 350;
    if (viewKey === "track") return Math.max(520, itemCount * 108);
    return itemCount > 6 ? 480 : 370; // snake flow
  }

  function injectStyles() {
    if (document.getElementById("gkd-ch-infog-css")) return;
    const st = document.createElement("style");
    st.id = "gkd-ch-infog-css";
    st.textContent = `
      .gkd-ig-card { background:#ffffff; border:1px solid #cbd5e1; border-radius:16px; overflow:hidden; margin:14px 0 18px; box-shadow:0 6px 22px rgba(15,23,42,0.06); break-inside:avoid; }
      .gkd-ig-hdr { display:flex; align-items:center; justify-content:space-between; gap:12px; flex-wrap:wrap; padding:14px 18px; background:linear-gradient(135deg,#f8fafc 0%,#eef2ff 60%,#f0fdfa 100%); border-bottom:1px solid #e2e8f0; }
      .gkd-ig-hdr-left { display:flex; align-items:center; gap:12px; min-width:0; flex:1 1 280px; }
      .gkd-ig-thumb { width:64px; height:44px; border-radius:10px; object-fit:cover; flex:0 0 auto; border:2px solid #ffffff; box-shadow:0 2px 8px rgba(15,23,42,0.14); }
      .gkd-ig-kicker { font-size:0.68rem; font-weight:800; letter-spacing:0.08em; text-transform:uppercase; color:#4f46e5; line-height:1.2; }
      .gkd-ig-title { font-size:1.0rem; font-weight:800; color:#0f172a; line-height:1.25; margin-top:2px; }
      .gkd-ig-sub { font-size:0.80rem; color:#475569; line-height:1.35; margin-top:2px; }
      .gkd-ig-controls { display:flex; align-items:center; gap:6px; flex-wrap:wrap; }
      .gkd-ig-pills { display:inline-flex; background:#ffffff; border:1px solid #cbd5e1; border-radius:999px; padding:2px; gap:2px; }
      .gkd-ig-pill { appearance:none; border:none; background:transparent; color:#475569; font-size:0.74rem; font-weight:700; padding:4px 10px; border-radius:999px; cursor:pointer; transition:all 0.15s ease; }
      .gkd-ig-pill:hover { color:#0f172a; background:#f1f5f9; }
      .gkd-ig-pill.active { background:#4f46e5; color:#ffffff; }
      .gkd-ig-act { appearance:none; border:1px solid #cbd5e1; background:#ffffff; color:#1e293b; font-size:0.74rem; font-weight:700; padding:5px 10px; border-radius:8px; cursor:pointer; transition:all 0.15s ease; }
      .gkd-ig-act:hover { border-color:#4f46e5; color:#4f46e5; background:#eef2ff; }
      .gkd-ig-stage-wrap { position:relative; padding:12px 14px 14px; background:#ffffff; cursor:zoom-in; overflow:hidden; }
      .gkd-ig-stage { width:100%; min-height:260px; display:flex; align-items:center; justify-content:center; }
      .gkd-ig-stage svg { width:100% !important; max-width:100% !important; height:auto !important; display:block; }
      .gkd-ig-comp-wrap { border-top:1px dashed #cbd5e1; padding:14px 18px 16px; background:linear-gradient(180deg,#fffdf9 0%,#ffffff 100%); }
      .gkd-ig-comp-lbl { font-size:0.72rem; font-weight:800; letter-spacing:0.08em; text-transform:uppercase; color:#0f766e; margin-bottom:10px; }
      .gkd-ig-comp-grid { display:grid; grid-template-columns:1fr auto 1fr; gap:12px; align-items:stretch; }
      .gkd-ig-comp-col { border-radius:12px; padding:12px 14px; display:flex; flex-direction:column; gap:8px; }
      .gkd-ig-comp-col.left { background:#fff1f2; border:1.5px solid #fda4af; }
      .gkd-ig-comp-col.right { background:#ecfdf5; border:1.5px solid #6ee7b7; }
      .gkd-ig-comp-head { font-size:0.84rem; font-weight:800; display:flex; align-items:center; gap:6px; padding-bottom:6px; border-bottom:1px solid rgba(15,23,42,0.08); }
      .gkd-ig-comp-col.left .gkd-ig-comp-head { color:#be123c; }
      .gkd-ig-comp-col.right .gkd-ig-comp-head { color:#047857; }
      .gkd-ig-comp-item { background:#ffffff; border-radius:9px; padding:8px 10px; border:1px solid rgba(15,23,42,0.07); box-shadow:0 1px 4px rgba(15,23,42,0.04); }
      .gkd-ig-comp-it-t { font-size:0.82rem; font-weight:700; color:#0f172a; line-height:1.35; }
      .gkd-ig-comp-it-d { font-size:0.74rem; color:#475569; margin-top:2px; line-height:1.3; }
      .gkd-ig-comp-vs { align-self:center; width:34px; height:34px; border-radius:999px; background:linear-gradient(135deg,#e11d48 0%,#059669 100%); color:#ffffff; font-size:0.72rem; font-weight:900; display:flex; align-items:center; justify-content:center; box-shadow:0 4px 12px rgba(15,23,42,0.16); flex:0 0 auto; }
      @media (max-width: 720px) { .gkd-ig-comp-grid { grid-template-columns:1fr; } .gkd-ig-comp-vs { justify-self:center; } }
      .gkd-ig-modal-bg { position:fixed; inset:0; z-index:99999; background:rgba(7,17,29,0.70); backdrop-filter:blur(6px); display:none; align-items:center; justify-content:center; padding:16px; }
      .gkd-ig-modal-bg.open { display:flex; }
      .gkd-ig-dialog { width:70vw; height:70vh; min-width:min(94vw, 340px); min-height:min(86vh, 380px); max-width:96vw; max-height:92vh; background:#ffffff; border-radius:16px; box-shadow:0 28px 80px rgba(2,6,23,0.45); border:1px solid rgba(148,163,184,0.35); display:flex; flex-direction:column; overflow:hidden; }
      .gkd-ig-mbar { display:flex; align-items:center; justify-content:space-between; gap:8px; padding:10px 14px; background:#0f172a; color:#f8fafc; flex-wrap:wrap; border-bottom:1px solid #1e293b; }
      .gkd-ig-mtitle { font-size:0.90rem; font-weight:700; color:#f8fafc; max-width:34vw; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
      .gkd-ig-mbtn { appearance:none; border:1px solid #334155; background:#1e293b; color:#f1f5f9; font-size:11.5px; font-weight:600; padding:4px 9px; border-radius:7px; cursor:pointer; }
      .gkd-ig-mbtn:hover { background:#334155; border-color:#60a5fa; }
      .gkd-ig-mbtn.active { background:#4f46e5; border-color:#818cf8; color:#ffffff; }
      .gkd-ig-mbtn-close { background:#991b1b; border-color:#dc2626; }
      .gkd-ig-mstage { flex:1; position:relative; overflow:hidden; background:#f1f5f9; cursor:grab; touch-action:none; }
      .gkd-ig-mstage.dragging { cursor:grabbing; }
      .gkd-ig-mcanvas { position:absolute; left:0; top:0; transform-origin:0 0; will-change:transform; background:#ffffff; border-radius:14px; padding:14px; box-shadow:0 12px 36px rgba(15,23,42,0.14); }
      .gkd-ig-mfoot { display:flex; align-items:center; justify-content:space-between; padding:6px 14px; background:#f8fafc; border-top:1px solid #e2e8f0; font-size:11px; color:#475569; }
      @media (max-width: 820px) { .gkd-ig-dialog { width:92vw; height:76vh; } .gkd-ig-mtitle { max-width:75vw; } }
      @media print { .gkd-ig-controls, .gkd-ig-modal-bg { display:none !important; } .gkd-ig-card { box-shadow:none; } }
    `;
    document.head.appendChild(st);
  }

  async function renderMount(el, forceViewKey) {
    const packId = el.dataset.igPack || (el.dataset.bookKey ? `book_${el.dataset.bookKey}` : "");
    const chIndex = parseInt(el.dataset.igIndex != null ? el.dataset.igIndex : (el.dataset.chIndex || "0"), 10);
    if (!packId) return;

    const lang = getLang();
    const ui = UI[lang] || UI.en;
    const [AntV, bookData] = await Promise.all([ensureVendor(), loadInfographicPack(packId)]);
    if (!bookData || !bookData.chapters || !bookData.chapters[chIndex]) return;

    const ch = bookData.chapters[chIndex];
    const defaultView = TPL_TO_VIEW[ch.template] || "flow";
    const viewKey = forceViewKey || el.dataset.activeView || defaultView;
    el.dataset.activeView = viewKey;
    el.dataset.renderedLang = lang;

    const prev = INSTANCE_MAP.get(el);
    if (prev) {
      try { if (prev.main) prev.main.destroy(); } catch {}
      try { if (prev.comp) prev.comp.destroy(); } catch {}
    }

    const root = getRoot();
    const chTitle = pickL(ch.title, lang);
    const bigIdea = pickL(ch.big_idea, lang);
    const customKicker = ch.kicker ? pickL(ch.kicker, lang) : ui.kicker;
    const artUrl = ch.art_path
      ? `${root}/${ch.art_path.replace(/^\/+/, "")}`
      : (ch.hero_image ? `${root}/assets/chapters/${encodeURIComponent(ch.hero_image)}` : "");

    const pillsHtml = VIEWS.map((v) =>
      `<button type="button" class="gkd-ig-pill ${v.key === viewKey ? "active" : ""}" data-ig-view="${v.key}">${esc(v.label[lang] || v.label.en)}</button>`
    ).join("");

    const compHtml = ch.compare ? `
          <div class="gkd-ig-comp-wrap">
            <div class="gkd-ig-comp-lbl">${esc(ui.compareKicker)}</div>
            <div class="gkd-ig-comp-grid">
              <div class="gkd-ig-comp-col left">
                <div class="gkd-ig-comp-head"><span>✕</span><span>${esc(pickL(ch.compare.left_label, lang) || "Avoid")}</span></div>
                ${(ch.compare.left_items || []).slice(0, 4).map((it) => `
                  <div class="gkd-ig-comp-item">
                    <div class="gkd-ig-comp-it-t">${esc(it.label)}</div>
                    ${it.desc ? `<div class="gkd-ig-comp-it-d">${esc(it.desc)}</div>` : ""}
                  </div>`).join("")}
              </div>
              <div class="gkd-ig-comp-vs">VS</div>
              <div class="gkd-ig-comp-col right">
                <div class="gkd-ig-comp-head"><span>✓</span><span>${esc(pickL(ch.compare.right_label, lang) || "Practice")}</span></div>
                ${(ch.compare.right_items || []).slice(0, 4).map((it) => `
                  <div class="gkd-ig-comp-item">
                    <div class="gkd-ig-comp-it-t">${esc(it.label)}</div>
                    ${it.desc ? `<div class="gkd-ig-comp-it-d">${esc(it.desc)}</div>` : ""}
                  </div>`).join("")}
              </div>
            </div>
          </div>` : "";

    el.innerHTML = `
      <div class="gkd-ig-card">
        <div class="gkd-ig-hdr">
          <div class="gkd-ig-hdr-left">
            ${artUrl ? `<img class="gkd-ig-thumb" src="${artUrl}" alt="${esc(chTitle)}" loading="lazy" onerror="this.style.display='none'">` : ""}
            <div style="min-width:0;">
              <div class="gkd-ig-kicker">${esc(customKicker)}</div>
              <div class="gkd-ig-title">${esc(chTitle)}</div>
              ${bigIdea ? `<div class="gkd-ig-sub">${esc(bigIdea)}</div>` : ""}
            </div>
          </div>
          <div class="gkd-ig-controls">
            <div class="gkd-ig-pills" role="group" aria-label="Infographic layout">${pillsHtml}</div>
            <button type="button" class="gkd-ig-act" data-ig-zoom="1">${esc(ui.zoomBtn)}</button>
            <button type="button" class="gkd-ig-act" data-ig-dl="1">${esc(ui.svgBtn)}</button>
          </div>
        </div>
        <div class="gkd-ig-stage-wrap" data-ig-zoom="1" title="${esc(ui.zoomBtn)}">
          <div class="gkd-ig-stage"></div>
        </div>
        ${compHtml}
      </div>`;

    const stage = el.querySelector(".gkd-ig-stage");
    const stageW = 1140;
    const stageH = computeHeight(viewKey, (ch.items || []).length);

    const mainIg = new AntV.Infographic({ container: stage, width: stageW, height: stageH });
    const mainOpts = buildMainOptions(ch, bookData.palette, viewKey, lang);
    mainIg.render(mainOpts);
    requestAnimationFrame(() => reflowSvgTextBoxes(stage, viewKey));

    INSTANCE_MAP.set(el, { main: mainIg, comp: null });

    // Re-render once fonts settle so Tamil/Hindi/Telugu glyph widths are exact
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(() => {
        if (INSTANCE_MAP.get(el)?.main === mainIg) {
          try {
            mainIg.render(mainOpts);
            requestAnimationFrame(() => reflowSvgTextBoxes(stage, viewKey));
          } catch {}
        }
      }).catch(() => {});
    }

    // Bind controls
    el.querySelectorAll("[data-ig-view]").forEach((btn) => {
      btn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        const vk = btn.getAttribute("data-ig-view");
        if (vk && vk !== el.dataset.activeView) renderMount(el, vk);
      });
    });

    el.querySelectorAll("[data-ig-zoom]").forEach((btn) => {
      btn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        openModal(packId, chIndex, el.dataset.activeView || viewKey);
      });
    });

    const dlBtn = el.querySelector("[data-ig-dl]");
    if (dlBtn) {
      dlBtn.addEventListener("click", async (ev) => {
        ev.stopPropagation();
        try {
          const url = await mainIg.toDataURL({ type: "svg" });
          const a = document.createElement("a");
          a.href = url;
          a.download = `${packId}_v${ch.ch_num || (chIndex + 1)}_infographic_${lang}.svg`;
          document.body.appendChild(a);
          a.click();
          a.remove();
        } catch {}
      });
    }
  }

  /* =====================================================================
     70% SCREEN-SIZE INFINITE-ZOOM & DRAG-TO-PAN INFOGRAPHIC STUDIO MODAL
     ===================================================================== */
  function applyModalTransform() {
    if (!MODAL_EL) return;
    const canvas = MODAL_EL.querySelector(".gkd-ig-mcanvas");
    const readout = MODAL_EL.querySelector(".gkd-ig-zread");
    if (canvas) canvas.style.transform = `translate3d(${MODAL_STATE.tx.toFixed(1)}px, ${MODAL_STATE.ty.toFixed(1)}px, 0) scale(${MODAL_STATE.scale.toFixed(5)})`;
    if (readout) readout.textContent = `${Math.round(MODAL_STATE.scale * 100)}%`;
  }

  function fitModal() {
    if (!MODAL_EL) return;
    const stage = MODAL_EL.querySelector(".gkd-ig-mstage");
    const canvas = MODAL_EL.querySelector(".gkd-ig-mcanvas");
    if (!stage || !canvas) return;
    const sw = stage.clientWidth || 800;
    const sh = stage.clientHeight || 480;
    const cw = canvas.offsetWidth || 1040;
    const ch = canvas.offsetHeight || 420;
    const fit = Math.min((sw - 32) / cw, (sh - 32) / ch, 1.15);
    MODAL_STATE.scale = Math.max(0.15, fit);
    MODAL_STATE.tx = (sw - cw * MODAL_STATE.scale) / 2;
    MODAL_STATE.ty = (sh - ch * MODAL_STATE.scale) / 2;
    applyModalTransform();
  }

  function zoomModalAt(factor, cx, cy) {
    const stage = MODAL_EL.querySelector(".gkd-ig-mstage");
    if (!stage) return;
    const rect = stage.getBoundingClientRect();
    const px = cx != null ? cx - rect.left : rect.width / 2;
    const py = cy != null ? cy - rect.top : rect.height / 2;
    const prev = MODAL_STATE.scale;
    const next = Math.max(0.08, prev * factor); // infinite upper zoom!
    const ratio = next / prev;
    MODAL_STATE.tx = px - (px - MODAL_STATE.tx) * ratio;
    MODAL_STATE.ty = py - (py - MODAL_STATE.ty) * ratio;
    MODAL_STATE.scale = next;
    applyModalTransform();
  }

  function ensureModal() {
    if (MODAL_EL) return MODAL_EL;
    const bg = document.createElement("div");
    bg.className = "gkd-ig-modal-bg";
    bg.setAttribute("role", "dialog");
    bg.setAttribute("aria-modal", "true");
    bg.innerHTML = `
      <div class="gkd-ig-dialog">
        <div class="gkd-ig-mbar">
          <div class="gkd-ig-mtitle"></div>
          <div style="display:flex;align-items:center;gap:5px;flex-wrap:wrap;">
            <span class="gkd-ig-mviews" style="display:inline-flex;gap:3px;"></span>
            <span style="width:1px;height:16px;background:#334155;margin:0 2px;"></span>
            <button type="button" class="gkd-ig-mbtn" data-mlang="en">EN</button>
            <button type="button" class="gkd-ig-mbtn" data-mlang="ta">தமிழ்</button>
            <button type="button" class="gkd-ig-mbtn" data-mlang="hi">हिन्दी</button>
            <button type="button" class="gkd-ig-mbtn" data-mlang="te">తెలుగు</button>
            <span style="width:1px;height:16px;background:#334155;margin:0 2px;"></span>
            <button type="button" class="gkd-ig-mbtn" data-mact="out">−</button>
            <span class="gkd-ig-zread" style="font-size:11.5px;font-weight:700;color:#93c5fd;min-width:44px;text-align:center;">100%</span>
            <button type="button" class="gkd-ig-mbtn" data-mact="in">+</button>
            <button type="button" class="gkd-ig-mbtn" data-mact="fit">Fit</button>
            <button type="button" class="gkd-ig-mbtn" data-mact="100">100%</button>
            <button type="button" class="gkd-ig-mbtn gkd-ig-mbtn-close" data-mact="close">× Close</button>
          </div>
        </div>
        <div class="gkd-ig-mstage"><div class="gkd-ig-mcanvas"></div></div>
        <div class="gkd-ig-mfoot">
          <span class="gkd-ig-mhint"></span>
          <span>AntV Infographic · Vector Infinite Zoom</span>
        </div>
      </div>`;
    document.body.appendChild(bg);
    MODAL_EL = bg;

    bg.addEventListener("click", (e) => { if (e.target === bg) closeModal(); });
    document.addEventListener("keydown", (e) => {
      if (!MODAL_STATE.open) return;
      if (e.key === "Escape") closeModal();
      else if (e.key === "+" || e.key === "=") zoomModalAt(1.25);
      else if (e.key === "-") zoomModalAt(0.8);
      else if (e.key === "0") fitModal();
    });

    bg.querySelectorAll("[data-mlang]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const l = btn.getAttribute("data-mlang");
        MODAL_STATE.lang = l;
        document.documentElement.dataset.lang = l;
        window.dispatchEvent(new CustomEvent("vwa:lang-changed", { detail: { lang: l } }));
        renderModalContent(false);
      });
    });

    bg.querySelectorAll("[data-mact]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const a = btn.getAttribute("data-mact");
        if (a === "close") closeModal();
        else if (a === "in") zoomModalAt(1.3);
        else if (a === "out") zoomModalAt(1 / 1.3);
        else if (a === "fit") fitModal();
        else if (a === "100") { MODAL_STATE.scale = 1; applyModalTransform(); }
      });
    });

    const stage = bg.querySelector(".gkd-ig-mstage");
    stage.addEventListener("wheel", (e) => {
      e.preventDefault();
      zoomModalAt(Math.pow(1.0018, -e.deltaY), e.clientX, e.clientY);
    }, { passive: false });
    stage.addEventListener("dblclick", (e) => zoomModalAt(1.6, e.clientX, e.clientY));
    stage.addEventListener("pointerdown", (e) => {
      if (e.button !== 0) return;
      MODAL_STATE.dragging = true;
      MODAL_STATE.sx = e.clientX - MODAL_STATE.tx;
      MODAL_STATE.sy = e.clientY - MODAL_STATE.ty;
      stage.classList.add("dragging");
      try { stage.setPointerCapture(e.pointerId); } catch {}
    });
    stage.addEventListener("pointermove", (e) => {
      if (!MODAL_STATE.dragging) return;
      MODAL_STATE.tx = e.clientX - MODAL_STATE.sx;
      MODAL_STATE.ty = e.clientY - MODAL_STATE.sy;
      applyModalTransform();
    });
    const endDrag = () => { MODAL_STATE.dragging = false; stage.classList.remove("dragging"); };
    stage.addEventListener("pointerup", endDrag);
    stage.addEventListener("pointercancel", endDrag);

    return bg;
  }

  async function renderModalContent(resetFit) {
    if (!MODAL_EL) return;
    const [AntV, bookData] = await Promise.all([ensureVendor(), loadInfographicPack(MODAL_STATE.bookKey)]);
    if (!bookData || !bookData.chapters[MODAL_STATE.chIndex]) return;
    const ch = bookData.chapters[MODAL_STATE.chIndex];
    const lang = MODAL_STATE.lang;
    const ui = UI[lang] || UI.en;

    MODAL_EL.querySelector(".gkd-ig-mtitle").textContent = pickL(ch.title, lang);
    MODAL_EL.querySelector(".gkd-ig-mhint").textContent = ui.dragHint;
    MODAL_EL.querySelectorAll("[data-mlang]").forEach((b) => b.classList.toggle("active", b.getAttribute("data-mlang") === lang));

    const vWrap = MODAL_EL.querySelector(".gkd-ig-mviews");
    vWrap.innerHTML = VIEWS.map((v) =>
      `<button type="button" class="gkd-ig-mbtn ${v.key === MODAL_STATE.viewKey ? "active" : ""}" data-mview="${v.key}">${esc(v.label[lang] || v.label.en)}</button>`
    ).join("");
    vWrap.querySelectorAll("[data-mview]").forEach((b) => {
      b.addEventListener("click", () => {
        MODAL_STATE.viewKey = b.getAttribute("data-mview");
        renderModalContent(true);
      });
    });

    const canvas = MODAL_EL.querySelector(".gkd-ig-mcanvas");
    if (MODAL_STATE.ig) { try { MODAL_STATE.ig.destroy(); } catch {} MODAL_STATE.ig = null; }
    canvas.innerHTML = "";
    const w = 1180;
    const h = computeHeight(MODAL_STATE.viewKey, (ch.items || []).length) + 20;
    const ig = new AntV.Infographic({ container: canvas, width: w, height: h });
    ig.render(buildMainOptions(ch, bookData.palette, MODAL_STATE.viewKey, lang));
    MODAL_STATE.ig = ig;
    requestAnimationFrame(() => {
      reflowSvgTextBoxes(canvas, MODAL_STATE.viewKey);
      if (resetFit) fitModal();
    });
  }

  function openModal(bookKey, chIndex, viewKey) {
    ensureModal();
    MODAL_STATE.open = true;
    MODAL_STATE.bookKey = bookKey;
    MODAL_STATE.chIndex = chIndex;
    MODAL_STATE.viewKey = viewKey || "flow";
    MODAL_STATE.lang = getLang();
    MODAL_EL.classList.add("open");
    document.body.style.overflow = "hidden";
    renderModalContent(true);
  }

  function closeModal() {
    if (!MODAL_EL) return;
    MODAL_STATE.open = false;
    MODAL_EL.classList.remove("open");
    document.body.style.overflow = "";
  }

  function isVisibleAccordion(el) {
    const det = el.closest("details");
    return !det || det.open;
  }

  function scanAndMount(rootEl) {
    injectStyles();
    const scope = rootEl || document;
    const mounts = scope.querySelectorAll(".gkd-ch-infographic-mount");
    mounts.forEach((el) => {
      // If inside a closed <details> accordion, wait until it opens!
      const det = el.closest("details");
      if (det && !det.dataset.gkdIgBound) {
        det.dataset.gkdIgBound = "1";
        det.addEventListener("toggle", () => {
          if (det.open) {
            det.querySelectorAll(".gkd-ch-infographic-mount").forEach((m) => {
              if (!m.dataset.renderedLang || m.dataset.renderedLang !== getLang()) {
                renderMount(m);
              }
            });
          }
        });
      }
      if (isVisibleAccordion(el)) {
        if (!el.dataset.renderedLang || el.dataset.renderedLang !== getLang()) {
          renderMount(el);
        }
      }
    });
  }

  function init() {
    scanAndMount(document);
    window.addEventListener("vwa:lang-changed", () => {
      const lang = getLang();
      document.querySelectorAll(".gkd-ch-infographic-mount").forEach((el) => {
        if (isVisibleAccordion(el) && el.dataset.renderedLang !== lang) {
          renderMount(el);
        }
      });
      if (MODAL_STATE.open && MODAL_STATE.lang !== lang) {
        MODAL_STATE.lang = lang;
        renderModalContent(false);
      }
    });
    const mo = new MutationObserver(() => scanAndMount(document));
    mo.observe(document.documentElement, { attributes: true, attributeFilter: ["data-lang"] });
  }

  window.GKDChapterInfographics = {
    scan: scanAndMount,
    openModal,
    closeModal,
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
