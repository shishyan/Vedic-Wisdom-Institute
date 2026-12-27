/* Guru Kula Desam — 4-Language Lazy Overlay Engine for Deep Study Notebooks (/notebooks/<slug>/) */
(function () {
  "use strict";

  const CACHE = {};
  const PROMISES = {};

  function curLang() {
    const l = document.documentElement.dataset.lang || "en";
    return l === "ta" || l === "hi" || l === "te" ? l : "en";
  }

  function rootBase() {
    return (window.VWA_ROOT || "../..").replace(/\/+$/, "");
  }

  function ensureDict(lang) {
    if (lang === "en") return Promise.resolve({});
    if (CACHE[lang]) return Promise.resolve(CACHE[lang]);
    if (PROMISES[lang]) return PROMISES[lang];
    PROMISES[lang] = fetch(`${rootBase()}/data/notebooks/i18n_${lang}.json?v=24.0`)
      .then((r) => (r.ok ? r.json() : {}))
      .then((d) => {
        CACHE[lang] = d || {};
        return CACHE[lang];
      })
      .catch(() => {
        CACHE[lang] = {};
        return {};
      });
    return PROMISES[lang];
  }

  function normalizeText(s) {
    return String(s || "").replace(/\s+/g, " ").trim();
  }

  const NB_TPL = {
    ta: {
      lead: (n, g) => `${n} மூல ஆவண PDF(கள்) தொகுக்கப்பட்ட NotebookLM ஆய்வு அறை — பக்க மேற்கோள்கள், கட்டமைப்பு, வினா-விடை மற்றும் ${g} அவர்களின் நேரடி வழிகாட்டலுடன்.`,
      askNb: (g) => `இந்த ஆய்வேட்டைப் பற்றி ${g} அவர்களிடம் கேளுங்கள் →`,
      askSrc: (g) => `இந்த மூலத்தைப் பற்றி ${g} அவர்களிடம் கேளுங்கள் →`,
      compiled: "கட்டமைக்கப்பட்ட ஆய்வேடுகளாகத் தொகுக்கப்பட்டது",
      indexed: "துல்லிய பக்க மேற்கோள்களுடன் அட்டவணை",
      excerpts: "ஆதாரப்பூர்வ NotebookLM பகுதிகள்",
      detected: "கண்டறியப்பட்ட மூல மொழிகள்",
    },
    hi: {
      lead: (n, g) => `${n} दुर्लभ PDF स्रोतों से संकलित समर्पित NotebookLM अध्ययन कक्ष — पृष्ठ-उद्धृत मुख्य अंश, संरचित रूपरेखा, सूत्र, प्रश्नोत्तर और ${g} के प्रत्यक्ष मार्गदर्शन के साथ।`,
      askNb: (g) => `इस नोटबुक के बारे में ${g} से पूछें →`,
      askSrc: (g) => `इस स्रोत के बारे में ${g} से पूछें →`,
      compiled: "संरचित नोटबुक्स में संकलित",
      indexed: "सटीक पृष्ठ उद्धरणों के साथ अनुक्रमित",
      excerpts: "प्रामाणिक NotebookLM अंश",
      detected: "पहचानी गई स्रोत भाषाएँ",
    },
    te: {
      lead: (n, g) => `${n} అరుదైన PDF మూలాల నుండి సంకలనం చేసిన ప్రత్యేక NotebookLM అధ్యయన గది — పేజీ ఉల్లేఖనాలు, క్రమబద్ధమైన రూపురేఖలు, ప్రశ్నోత్తరాలు మరియు ${g} ప్రత్యక్ష మార్గదర్శకత్వంతో.`,
      askNb: (g) => `ఈ నోట్‌బుక్ గురించి ${g}ని అడగండి →`,
      askSrc: (g) => `ఈ మూలం గురించి ${g}ని అడగండి →`,
      compiled: "క్రమబద్ధమైన నోట్‌బుక్స్‌గా సంకలనం",
      indexed: "ఖచ్చితమైన పేజీ ఉల్లేఖనాలతో సూచిక",
      excerpts: "ప్రామాణిక NotebookLM భాగాలు",
      detected: "గుర్తించిన మూల భాషలు",
    },
  };

  function applyNotebookLang(lang) {
    const main = document.querySelector("main");
    if (!main) return;
    const nodes = main.querySelectorAll("h1, h2, h3, h4, p, li, summary, td, th, blockquote, button.gkd-ask-notebook-guru, .vwa-hero-meta span");
    const dict = lang === "en" ? null : CACHE[lang] || {};
    const tpl = NB_TPL[lang];
    nodes.forEach((el) => {
      // Skip elements that already use 4-lang spans or contain nested block elements
      if (el.querySelector(".t-en, .t-ta, .t-hi, .t-te")) return;
      if (el.querySelector("h1, h2, h3, h4, p, ul, ol, table, div, article, section")) return;
      if (!el.dataset.nbOrigHtml) {
        const plain = normalizeText(el.textContent);
        if (plain.length < 4 || !/[A-Za-z]{3,}/.test(plain)) return;
        el.dataset.nbOrigHtml = el.innerHTML;
        el.dataset.nbOrigKey = plain;
      }
      if (lang === "en") {
        if (el.dataset.nbAppliedLang && el.dataset.nbAppliedLang !== "en") {
          el.innerHTML = el.dataset.nbOrigHtml;
          el.dataset.nbAppliedLang = "en";
        }
        return;
      }
      const key = el.dataset.nbOrigKey;
      let tr = dict && dict[key];
      if (!tr && tpl) {
        let m = key.match(/^Dedicated NotebookLM-style study room compiled from (\d+) unique archival PDF source\(s\).*guidance from (.+?)\.?$/);
        if (m) tr = tpl.lead(m[1], m[2]);
        else if ((m = key.match(/^Ask (.+?) About This Notebook/))) tr = tpl.askNb(m[1]);
        else if ((m = key.match(/^Ask (.+?) About This Source/))) tr = tpl.askSrc(m[1]);
        else if (key === "Compiled into Structured Notebooks") tr = tpl.compiled;
        else if (key === "Indexed with Exact Page Citations") tr = tpl.indexed;
        else if (key === "Grounded NotebookLM Excerpts") tr = tpl.excerpts;
        else if (key === "Detected Source Languages") tr = tpl.detected;
      }
      if (tr) {
        el.textContent = tr;
        el.dataset.nbAppliedLang = lang;
      }
    });
  }

  function sync() {
    const l = curLang();
    if (l === "en") {
      applyNotebookLang("en");
    } else {
      ensureDict(l).then(() => {
        if (curLang() === l) applyNotebookLang(l);
      });
    }
  }

  window.addEventListener("vwa:lang-changed", sync);
  document.addEventListener("DOMContentLoaded", sync);
  if (document.readyState !== "loading") sync();
})();
