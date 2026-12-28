/* Guru Kula Desam — 108-Book Sacred Autobiographies & Complete Essence Pavilion (/sacred-lives/) */
(function () {
  "use strict";

  const mount = document.getElementById("gkdSacredLivesMount");
  if (!mount) return;

  const root = (window.VWA_ROOT || "..").replace(/\/+$/, "");

  const WAVES = [
    {
      id: "all",
      badge: { en: "All 108 Books", ta: "அனைத்து 108 நூல்கள்", hi: "सभी 108 पुस्तकें", te: "మొత్తం 108 పుస్తకాలు" },
      desc: {
        en: "Complete 108-Volume Sacred Autobiographies & Essence Encyclopedia — 756 chapters, 5,292 lessons, 4 languages, Scroll Atlases & Print PDFs.",
        ta: "108 மகான்கள் தன்வரலாறு & முழு நூல்சாரப் பேரகராதி — 756 இயல்கள், 5,292 பாடங்கள், 4 மொழிகள், ஞான வரைபடங்கள் & அச்சு PDF-கள்.",
        hi: "108 पावन आत्मकथा एवं सम्पूर्ण ग्रंथसार विश्वकोश — 756 अध्याय, 5,292 पाठ, 4 भाषाएँ, स्क्रॉल एटलस व प्रिंट PDF।",
        te: "108 పవిత్ర ఆత్మకథలు & సంపూర్ణ గ్రంథసార విశ్వకోశం — 756 అధ్యాయాలు, 5,292 పాఠాలు, 4 భాషలు & ప్రింట్ PDFs."
      }
    },
    {
      id: "1",
      badge: { en: "Wave 1 · 10 Named Masters (99–108)", ta: "தொகுதி 1 · 10 வழிகாட்டி ஞானியர் (99–108)", hi: "भाग 1 · 10 प्रमुख महापुरुष (99–108)", te: "భాగం 1 · 10 ప్రధాన మహనీయులు (99–108)" },
      desc: {
        en: "Adi Shankaracharya, Kanchi Maha Periyava, Vallalar, Agaththiyar, Bhrigu, Bharathiyar, Avvaiyar, Thiruvalluvar, Sekkizhar & Nakkeerar.",
        ta: "ஆதி சங்கரர், காஞ்சி மகா பெரியவா, வள்ளலார், அகத்தியர், பிருகு, பாரதியார், ஔவையார், திருவள்ளுவர், சேக்கிழார் & நக்கீரர்.",
        hi: "आदि शंकराचार्य, कांची महापेरियवा, वल्लालार, अगस्त्य, भृगु, भारती, अव्वैयार, तिरुवल्लुवर, शेक्किझार व नक्कीरर।",
        te: "ఆది శంకరాచార్య, కంచి మహాపెరియవా, వల్లలార్, అగస్త్య, భృగు, భారతి, అవ్వైయార్, తిరువళ్ళువర్, శేక్కిళార్ & నక్కీరర్."
      }
    },
    {
      id: "2",
      badge: { en: "Wave 2 · 20 Rishis & Rishikas (109–128)", ta: "தொகுதி 2 · 20 ரிஷிகள் & ரிஷிகைகள் (109–128)", hi: "भाग 2 · 20 ऋषि व ऋषिकाएँ (109–128)", te: "భాగం 2 · 20 ఋషులు & ఋషికలు (109–128)" },
      desc: {
        en: "Every Sapta Rishi individually, Veda Vyasa, Valmiki, Patanjali, Narada, Yajnavalkya, Darshana & Scientist Rishis, Little-Known Rishis & All 27 Vedic Rishikas.",
        ta: "சப்தரிஷிகள் தனித்தனியே, வேத வியாசர், வால்மீகி, பதஞ்சலி, நாரதர், யாக்ஞவல்கியர், அறிவியல் & அறியப்படாத ரிஷிகள் மற்றும் 27 வேத ரிஷிகைகள்.",
        hi: "सभी सप्तर्षि, वेद व्यास, वाल्मीकि, पतंजलि, नारद, याज्ञवल्क्य, वैज्ञानिक व अल्पज्ञात ऋषि तथा 27 वैदिक ऋषिकाएँ।",
        te: "సప్తర్షులు, వేద వ్యాస, వాల్మీకి, పతంజలి, నారద, యాజ్ఞవల్క్య, అల్పజ్ఞాత ఋషులు & 27 వైదిక ఋషికలు."
      }
    },
    {
      id: "3",
      badge: { en: "Wave 3 · 20 Tamil Siddhars (129–148)", ta: "தொகுதி 3 · 20 சித்தர்கள் (129–148)", hi: "भाग 3 · 20 तमिल सिद्धर (129–148)", te: "భాగం 3 · 20 తమిళ సిద్ధులు (129–148)" },
      desc: {
        en: "All 18 Canonical Tamil Siddhars (Thirumoolar, Bogar, Korakkar, Konganar, Karuvoorar, Pambatti, Kuthambai, Idaikkadar...) plus Folk & Modern Siddhars.",
        ta: "திருமூலர், போகர், கோரக்கர், கொங்கணர், கருவூரார், பாம்பாட்டி, குதம்பை, இடைக்காடர் முதலிய பதினெண் சித்தர்கள், சிவவாக்கியர், பட்டினத்தார் & நவீன சித்தர்கள்.",
        hi: "तिरुमूलर, भोगर, कोरक्कर, कोंगणर, करुवूरार, पांबाट्टि आदि 18 सिद्धर एवं लोक व आधुनिक तमिल सिद्धर।",
        te: "తిరుమూలర్, భోగర్, కోరక్కర్, కొంగణర్, కరువూరార్, పాంబాట్టి తదితర 18 సిద్ధులు & ఆధునిక సిద్ధులు."
      }
    },
    {
      id: "4",
      badge: { en: "Wave 4 · 18 Mathas & Adheenams (149–166)", ta: "தொகுதி 4 · 18 மடங்கள் & ஆதீனங்கள் (149–166)", hi: "भाग 4 · 18 मठ व आधीनम (149–166)", te: "భాగం 4 · 18 మఠాలు & ఆధీనాలు (149–166)" },
      desc: {
        en: "Sringeri, Kanchi, Dwarka/Puri/Jyotirmath, Tamil Saiva Adheenams, Sri Vaishnava, Udupi Ashta & Mantralayam, Virashaiva, Shakta, Natha, Ramakrishna & Sivananda.",
        ta: "சிருங்கேரி, காஞ்சி, துவாரகை–பூரி–ஜோதிர்மடம், தமிழ் சைவ ஆதீனங்கள், ஸ்ரீ வைணவ, உடுப்பி–மந்திராலய, வீரசைவ, சாக்த, நாத, ராமகிருஷ்ண & சிவானந்த மடங்கள்.",
        hi: "श्रृंगेरी, कांची, चार आम्नाय पीठ, तमिल शैव आधीनम, श्री वैष्णव, उडुपी अष्ट मठ, वीरशैव, नाथ, रामकृष्ण एवं शिवानंद मठ।",
        te: "శృంగేరి, కంచి, చతురామ్నాయ పీఠాలు, తమిళ శైవ ఆధీనాలు, శ్రీవైష్ణవ, ఉడుపి అష్టమఠాలు, వీరశైవ, నాథ, రామకృష్ణ & శివానంద మఠాలు."
      }
    },
    {
      id: "5",
      badge: { en: "Wave 5 · 16 Manus & Kings (167–182)", ta: "தொகுதி 5 · 16 மனுக்கள் & மன்னர்கள் (167–182)", hi: "भाग 5 · 16 मनु व धर्मराज (167–182)", te: "భాగం 5 · 16 మనువులు & ధర్మరాజులు (167–182)" },
      desc: {
        en: "Every single one of the 14 Manus of the Kalpa (Swayambhuva to Indra-Savarni), plus Manu Neethi Cholan & Immortal Suryavansha Dharmic Kings.",
        ta: "சுயம்புவ மனு முதல் இந்திர-சாவர்ணி மனு வரையிலான 14 மனுக்களும் தனித்தனி நூல்களாக, மேலும் மனுநீதிச் சோழன் & சூரிய குல அறவழி மன்னர்கள்.",
        hi: "स्वायंभुव से इंद्र-सावर्णि तक सभी 14 मनुओं के स्वतंत्र ग्रंथ, मनुनीति चोल एवं सूर्यवंशी अमर धर्मराज।",
        te: "స్వాయంభువ నుండి ఇంద్ర-సావర్ణి వరకు 14 మనువుల ప్రత్యేక గ్రంథాలు, మనునీతి చోళుడు & సూర్యవంశ ధర్మరాజులు."
      }
    },
    {
      id: "6",
      badge: { en: "Wave 6 · 24 Great Luminaries (183–206)", ta: "தொகுதி 6 · 24 பாரத ஞானியர் (183–206)", hi: "भाग 6 · 24 महान विभूतियाँ (183–206)", te: "భాగం 6 · 24 మహానుభావులు (183–206)" },
      desc: {
        en: "Ramana Maharshi, Ramanuja, Madhva, Vedanta Desika, Nalvar, Andal & 12 Alwars, Arunagirinathar, Kambar, Tolkappiyar, Vivekananda, Sivananda, Aurobindo, Chanakya, Bhakti Sants & Eelam Guardians.",
        ta: "ரமணர், இராமானுஜர், மத்வர், தேசிகன், நால்வர், ஆண்டாள் & 12 ஆழ்வார்கள், அருணகிரிநாதர், கம்பர், தொல்காப்பியர், விவேகானந்தர், சிவானந்தர், அரவிந்தர், சாணக்கியர், பக்தி சந்த்கள் & ஈழக் காவலர்கள்.",
        hi: "रमण महर्षि, रामानुज, मध्व, देशिक, नाल्वर, आंडाल व 12 आझ्वार, कम्बर, विवेकानंद, शिवानंद, अरविंद, चाणक्य, संत कवि एवं ईलम रक्षक।",
        te: "రమణ మహర్షి, రామానుజ, మధ్వ, దేశికులు, నాల్వర్, ఆండాళ్ & 12 ఆళ్వార్లు, కంబర్, వివేకానంద, శివానంద, అరవింద, చాణక్య, భక్తి సంతులు & ఈలం రక్షకులు."
      }
    }
  ];

  const UI = {
    readBook: { en: "📖 Read Book", ta: "📖 வாசிக்க", hi: "📖 पढ़ें", te: "📖 చదవండి" },
    overview: { en: "🏛️ Atlas & Guide", ta: "🏛️ நூல் & வரைபடம்", hi: "🏛️ एटलस व परिचय", te: "🏛️ అట్లాస్ & పరిచయం" },
    colorPdf: { en: "Color PDF", ta: "வண்ண PDF", hi: "रंगीन PDF", te: "కలర్ PDF" },
    bwPdf: { en: "B&W Print", ta: "அச்சு B&W", hi: "प्रिंट B&W", te: "ప్రింట్ B&W" },
    searchPh: {
      en: "Search any Master, Rishi, Siddhar, Matha, Manu, or scripture (e.g. Shankara, Bhrigu, Bogar, Sringeri, Vaivasvata, Ramana, Vallalar)...",
      ta: "மகான், ரிஷி, சித்தர், மடம், மனு அல்லது நூல் பெயரைத் தேடுக (எ.கா. சங்கரர், பிருகு, போகர், வள்ளலார், நக்கீரர்)...",
      hi: "किसी भी महापुरुष, ऋषि, सिद्धर, मठ, मनु या ग्रंथ का नाम खोजें...",
      te: "ఏ మహనీయుడు, ఋషి, సిద్ధుడు, మఠం, మనువు లేదా గ్రంథాన్ని అయినా శోధించండి..."
    },
    showing: (n, tot) => ({
      en: `Showing ${n} of ${tot} books · Click "Read Book" for instant 4-language chapter reading or "Atlas & Guide" for Scroll Atlas & Infographics`,
      ta: `${tot} நூல்களில் ${n} காண்பிக்கப்படுகின்றன · "வாசிக்க" பொத்தானால் 4 மொழிகளிலும் உடனடியாகப் படிக்கலாம்`,
      hi: `${tot} में से ${n} पुस्तकें दिख रही हैं · 4 भाषाओं में पढ़ने के लिए "पढ़ें" दबाएँ`,
      te: `${tot} పుస్తకాలలో ${n} కనిపిస్తున్నాయి · 4 భాషలలో చదవడానికి "చదవండి" నొక్కండి`
    })
  };

  function getLang() {
    const l = document.documentElement.dataset.lang || "en";
    return (l === "ta" || l === "hi" || l === "te") ? l : "en";
  }
  function t(obj) {
    const l = getLang();
    return (obj && (obj[l] || obj.en)) || "";
  }
  function esc(s) {
    return String(s || "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }
  function bookTitle(b) {
    const l = getLang();
    if (l === "ta") return b.title_ta;
    if (l === "hi") return b.title_hi || b.title_en;
    if (l === "te") return b.title_te || b.title_en;
    return b.title_en;
  }
  function bookSub(b) {
    return getLang() === "ta" ? (b.subtitle_ta || b.subtitle_en) : (b.subtitle_en || b.subtitle_ta);
  }
  function coverUrl(k) {
    const l = getLang();
    return `${root}/assets/covers/${l}/book_${encodeURIComponent(k)}_${l}.jpg?v=15.0`;
  }

  let books = [];
  let catByKey = {};
  let activeWave = "all";
  let query = "";

  function initFromParams() {
    const p = new URLSearchParams(window.location.search);
    if (p.get("wave") && WAVES.some((w) => w.id === p.get("wave"))) activeWave = p.get("wave");
    if (p.get("q")) query = p.get("q").trim();
  }

  function render() {
    const q = query.trim().toLowerCase();
    const filtered = books.filter((b) => {
      if (activeWave !== "all" && String(b.wave) !== activeWave) return false;
      if (!q) return true;
      const hay = `${b.key} ${b.slug} ${b.short_en} ${b.title_en} ${b.title_ta} ${b.title_hi} ${b.title_te} ${b.subtitle_en} ${b.subtitle_ta} ${b.sources_line} ${b.series_en} ${b.series_ta}`.toLowerCase();
      return hay.includes(q);
    });

    const waveMeta = WAVES.find((w) => w.id === activeWave) || WAVES[0];

    const pillsHtml = WAVES.map((w) => {
      const act = w.id === activeWave ? " active" : "";
      return `<button type="button" class="vwa-pill${act}" data-sl-wave="${esc(w.id)}">${esc(t(w.badge))}</button>`;
    }).join("");

    const cardsHtml = filtered.map((b) => {
      const cat = catByKey[String(b.key)] || {};
      const colorUrl = cat.color_pdf_url || "";
      const bwUrl = cat.bw_pdf_url || "";
      const pages = cat.pages_color ? `${cat.pages_color}p` : "7 Ch · 49 Lessons";
      return `
        <article class="sl-card">
          <a class="sl-cover-link" href="${root}/reader/?book=${encodeURIComponent(b.key)}" aria-label="${esc(bookTitle(b))}">
            <img loading="lazy" src="${coverUrl(b.key)}" alt="${esc(bookTitle(b))}" onerror="this.src='${root}/assets/covers/en/book_${esc(b.key)}_en.jpg'">
            <span class="sl-badge" style="background:${esc(b.ribbon || '#B45309')};">Book ${esc(b.key)} · ${esc(pages)}</span>
          </a>
          <div class="sl-body">
            <h3 class="sl-title"><a href="${root}/reader/?book=${encodeURIComponent(b.key)}">${esc(bookTitle(b))}</a></h3>
            <p class="sl-sub">${esc(bookSub(b))}</p>
            <div class="sl-actions">
              <a class="sl-btn sl-btn-primary" href="${root}/reader/?book=${encodeURIComponent(b.key)}">${esc(t(UI.readBook))}</a>
              <a class="sl-btn sl-btn-outline" href="${root}/books/${encodeURIComponent(b.slug)}/">${esc(t(UI.overview))}</a>
            </div>
            ${(colorUrl || bwUrl) ? `
            <div class="sl-pdfs">
              ${colorUrl ? `<a class="sl-pdf-link" href="${esc(colorUrl)}" target="_blank" rel="noopener">⬇ ${esc(t(UI.colorPdf))}</a>` : ""}
              ${bwUrl ? `<a class="sl-pdf-link" href="${esc(bwUrl)}" target="_blank" rel="noopener">🖨 ${esc(t(UI.bwPdf))}</a>` : ""}
            </div>` : ""}
          </div>
        </article>`;
    }).join("");

    mount.innerHTML = `
      <div class="sl-controls">
        <div class="sl-search-row">
          <input id="slSearchInput" class="sl-search-input" type="search" value="${esc(query)}" placeholder="${esc(t(UI.searchPh))}" aria-label="Search 108 Sacred Lives books">
          ${query ? `<button type="button" id="slClearSearch" class="vwa-btn vwa-btn-outline vwa-btn-sm">✕</button>` : ""}
        </div>
        <div class="vwa-pills sl-wave-pills">${pillsHtml}</div>
        <p class="sl-wave-desc">${esc(t(waveMeta.desc))}</p>
        <div class="sl-count">${esc(t(UI.showing(filtered.length, books.length)))}</div>
      </div>
      <div class="sl-grid">
        ${cardsHtml || `<div class="vwa-empty-state" style="grid-column:1/-1;"><p>No matching books found. Clear your search or switch wave tabs above.</p></div>`}
      </div>
    `;

    mount.querySelectorAll("[data-sl-wave]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeWave = btn.dataset.slWave;
        render();
      });
    });

    const inp = document.getElementById("slSearchInput");
    if (inp) {
      inp.addEventListener("input", () => {
        const pos = inp.selectionStart;
        query = inp.value;
        render();
        const inp2 = document.getElementById("slSearchInput");
        if (inp2) {
          inp2.focus();
          try { inp2.setSelectionRange(pos, pos); } catch (_) {}
        }
      });
    }
    const clr = document.getElementById("slClearSearch");
    if (clr) {
      clr.addEventListener("click", () => {
        query = "";
        render();
      });
    }
  }

  initFromParams();
  Promise.all([
    fetch(`${root}/data/sacred_lives_108_manifest.json?v=1.0`).then((r) => r.json()),
    fetch(`${root}/data/catalog.json?v=15.0`).then((r) => r.json())
  ]).then(([manifest, catalog]) => {
    books = manifest.books || [];
    (catalog.books || []).forEach((b) => { catByKey[String(b.key)] = b; });
    render();
    new MutationObserver(() => render()).observe(document.documentElement, { attributes: true, attributeFilter: ["data-lang"] });
  }).catch((err) => {
    mount.innerHTML = `<div class="vwa-card" style="padding:24px;color:#991b1b;">Unable to load the 108 Sacred Lives catalog: ${esc(err.message)}</div>`;
  });
})();
