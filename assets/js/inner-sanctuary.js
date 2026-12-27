/**
 * Guru Kula Desam — Inner Sanctuary (Soul-Centered AI Tools, v23.0)
 * 1. 60-Second Calm Reset (Sankata Mode): Pranayama breath ring + grounding verse + voice read-aloud
 * 2. Private Evening Conscience Mirror (Atma-Vichara Journal): 100% local-only browser storage + optional Acharya reflection
 * 3. Dharma Dilemma Companion (Dharma-Sankata): Structured Gita / Thirukkural / Vidura Niti reflection
 */
(() => {
  "use strict";

  const mount = document.getElementById("gkdSanctuaryApp");
  if (!mount) return;

  const AI_ENDPOINT = "https://ai.gurukuladesam.org/api/chat";
  const TTS_ENDPOINT = "https://ai.gurukuladesam.org/api/tts";
  const JOURNAL_KEY = "gkd_sanctuary_journal_v1";

  const lang = () => document.documentElement.dataset.lang || "en";
  const isTa = () => lang() === "ta";
  const t = (en, ta, hi, te) => {
    const l = lang();
    if (l === "ta" && ta) return ta;
    if (l === "hi" && hi) return hi;
    if (l === "te" && te) return te;
    if (window.VWA_TR) return window.VWA_TR(en, ta, hi, te);
    return en;
  };
  const esc = (s) =>
    String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");

  /* ---- 1. 60-SECOND CALM RESET DATA (4 Languages: EN | தமிழ் | हिन्दी | తెలుగు) ---- */
  const CALM_STATES = [
    {
      id: "anger",
      labelEn: "Anger or Reactivity",
      labelTa: "கோபம் / உணர்ச்சிவசம்",
      labelHi: "क्रोध या आवेग",
      labelTe: "కోపం / ఆవేశం",
      verseTa: "தன்னைத்தான் காக்கின் சினங்காக்க காவாக்கால்\nதன்னையே கொல்லுஞ் சினம். (திருக்குறள் 305)",
      verseEn: "Guard yourself by guarding against anger; unguarded anger burns the very heart that carries it. (Thirukkural 305)",
      verseHi: "यदि स्वयं की रक्षा करनी हो तो क्रोध पर संयम रखें; अनियंत्रित क्रोध सबसे पहले उसी हृदय को जलाता है जो उसे धारण करता है। (तिरुक्कुरल 305)",
      verseTe: "నిన్ను నీవు రక్షించుకోవాలంటే కోపాన్ని అదుపులో ఉంచుకో; అదుపులేని కోపం ముందుగా దానిని మోస్తున్న హృదయాన్నే దహిస్తుంది. (తిరుక్కురళ్ 305)",
      stepEn: "Wait 10 minutes before replying or speaking. Drink a glass of cool water, relax your jaw and shoulders, and ask: 'Will this sentence still feel noble tomorrow morning?'",
      stepTa: "பதில் சொல்வதற்கு முன் 10 நிமிடங்கள் காத்திருங்கள். ஒரு குவளை குளிர்ந்த நீர் அருந்தி, தோள்களைத் தளர்த்தி, 'நாளை காலை இந்த வார்த்தை என்னை மகிழ்விக்குமா?' என அமைதியாகக் கேளுங்கள்.",
      stepHi: "उत्तर देने या बोलने से पहले 10 मिनट प्रतीक्षा करें। एक गिलास ठंडा जल पिएँ, जबड़े और कंधों को ढीला छोड़ें, और पूछें: 'क्या कल सुबह भी यह वाक्य मुझे गरिमापूर्ण लगेगा?'",
      stepTe: "సమాధానం చెప్పే ముందు 10 నిమిషాలు ఆగండి. ఒక గ్లాసు చల్లని నీరు తాగి, భుజాలను సడలించి, 'రేపు ఉదయం కూడా ఈ మాట గౌరవప్రదంగా అనిపిస్తుందా?' అని ప్రశాంతంగా ప్రశ్నించుకోండి.",
    },
    {
      id: "anxiety",
      labelEn: "Fear or Anxiety",
      labelTa: "பயம் / மனப் பதற்றம்",
      labelHi: "भय या चिंता",
      labelTe: "భయం / ఆందోళన",
      verseTa: "கர்மண்யேவாதிகாரஸ்தே மா பலேஷு கதாசன — உன் நேர்மையான கடமையில் மட்டுமே உன் உரிமை; விளைவு இறைவனின் கையில். (பகவத் கீதை 2.47)",
      verseEn: "Your quiet duty belongs to your hands; the outcome belongs to the Divine. Release the burden of controlling tomorrow. (Bhagavad Gita 2.47)",
      verseHi: "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन — आपका अधिकार केवल अपने ईमानदार कर्तव्य पर है; फल ईश्वर के हाथ में है। कल को नियंत्रित करने का भार छोड़ दें। (भगवद्गीता 2.47)",
      verseTe: "కర్మణ్యేవాధికారస్తే మా ఫలేషు కదాచన — నీ నిజాయితీగల కర్తవ్యంపై మాత్రమే నీకు అధికారం; ఫలితం భగవంతుని చేతిలో ఉంది. రేపటి భారాన్ని వదిలివేయండి. (భగవద్గీత 2.47)",
      stepEn: "Write down the ONE honest action you can take in the next 15 minutes. Hand everything beyond today back to stillness.",
      stepTa: "அடுத்த 15 நிமிடங்களில் உங்களால் செய்ய முடிந்த ஒரே ஒரு நேர்மையான செயலை மட்டும் எழுதுங்கள். இன்றைக்கு அப்பாற்பட்ட கவலைகளை அமைதியிடம் ஒப்படையுங்கள்.",
      stepHi: "अगले 15 मिनट में आप जो एक ईमानदार कदम उठा सकते हैं, केवल उसे लिखें। आज से परे की सारी चिंता शांति को सौंप दें।",
      stepTe: "తర్వాతి 15 నిమిషాల్లో మీరు చేయగలిగే ఒక్క నిజాయితీగల పనిని మాత్రమే వ్రాయండి. ఈరోజుకు మించిన ఆందోళనలన్నింటినీ ప్రశాంతతకు అప్పగించండి.",
    },
    {
      id: "grief",
      labelEn: "Grief or Heavy Heart",
      labelTa: "துயரம் / பாரமான உள்ளம்",
      labelHi: "शोक या भारी मन",
      labelTe: "దుఃఖం / భారమైన మనస్సు",
      verseTa: "இடும்பைக்கு இடும்பை படுப்பர் இடும்பைக்கு\nஇடும்பை படாஅ தவர். (திருக்குறள் 623)",
      verseEn: "Those who meet sorrow without collapsing inside it quietly outlast sorrow itself. (Thirukkural 623)",
      verseHi: "जो दुख के सामने भीतर से टूटते नहीं, वे शांत धैर्य से स्वयं दुख को भी परास्त कर देते हैं। (तिरुक्कुरल 623)",
      verseTe: "దుఃఖాన్ని చూసి లోపల కుంగిపోని వారు, తమ ప్రశాంత సహనంతో దుఃఖాన్నే జయిస్తారు. (తిరుక్కురళ్ 623)",
      stepEn: "Do not force cheerfulness right now. Sit gently for 2 minutes with a hand over your heart, remember one person or blessing you love, and allow sorrow to breathe without rushing.",
      stepTa: "இப்போது கட்டாயமாகச் சிரிக்க முயலாதீர்கள். இரு நிமிடங்கள் நெஞ்சில் கை வைத்து அமைதியாக அமர்ந்து, அன்பான ஒரு நினைவை மனதில் கொண்டு துயரம் ஆற இடம் கொடுங்கள்.",
      stepHi: "अभी जबरदस्ती मुस्कुराने का प्रयास न करें। 2 मिनट हृदय पर हाथ रखकर शांत बैठें, किसी प्रिय व्यक्ति या आशीर्वाद का स्मरण करें और शोक को धीरे-धीरे शांत होने दें।",
      stepTe: "ఇప్పుడు బలవంతంగా నవ్వడానికి ప్రయత్నించకండి. 2 నిమిషాలు గుండెపై చేయి ఉంచి ప్రశాంతంగా కూర్చుని, మీకు ఇష్టమైన ఒక వ్యక్తిని లేదా ఆశీర్వాదాన్ని గుర్తుచేసుకుని దుఃఖం నెమ్మదిగా తగ్గడానికి సమయం ఇవ్వండి.",
    },
    {
      id: "impulse",
      labelEn: "Temptation or Habit Urge",
      labelTa: "தீய பழக்க உந்துதல்",
      labelHi: "प्रलोभन या आदत का आवेग",
      labelTe: "చెడు అలవాటు ప్రేరణ",
      verseTa: "யதாக்ரமம் — அலையைப் போல வரும் உந்துதல் 90 விநாடிகள் அமைதியாகப் பார்த்தால் தானே அடங்கும். (யோக வாசிஷ்டம்)",
      verseEn: "Every craving rises like a wave and dissolves on its own when witnessed calmly for 90 seconds without obeying it. (Yoga Vasishtha)",
      verseHi: "प्रत्येक वासना एक लहर की तरह उठती है और यदि 90 सेकंड तक उसका पालन किए बिना शांत भाव से देखा जाए, तो वह स्वयं शांत हो जाती है। (योग वासिष्ठ)",
      verseTe: "ప్రతి కోరిక ఒక అలలాగా లేస్తుంది; దానికి లోబడకుండా 90 సెకన్ల పాటు ప్రశాంతంగా గమనిస్తే అది తనంతట తానే తగ్గిపోతుంది. (యోగ వాసిష్ఠం)",
      stepEn: "Stand up immediately, leave the screen or room for 3 minutes, wash your face with cool water, and take one step toward a living duty.",
      stepTa: "உடனே எழுந்து, 3 நிமிடங்கள் திரை அல்லது அறையை விட்டு வெளியே நடந்து, குளிர்ந்த நீரால் முகம் கழுவி, ஒரு நற்செயலில் ஈடுபடுங்கள்.",
      stepHi: "तुरंत खड़े हो जाएँ, 3 मिनट के लिए स्क्रीन या कमरे से बाहर निकलें, ठंडे पानी से मुख धोएँ और किसी सार्थक कर्तव्य की ओर एक कदम बढ़ाएँ।",
      stepTe: "వెంటనే లేచి, 3 నిమిషాలు స్క్రీన్ లేదా గది నుండి బయటకు నడిచి, చల్లని నీటితో ముఖం కడుక్కొని ఒక మంచి కర్తవ్యం వైపు అడుగు వేయండి.",
    },
    {
      id: "lonely",
      labelEn: "Loneliness or Exhaustion",
      labelTa: "தனிமை / மனச்சோர்வு",
      labelHi: "एकाकीपन या थकान",
      labelTe: "ఒంటరితనం / అలసట",
      verseTa: "தன்னெஞ்சே தன்னைச் சுடும் — ஆனால் தூய மனசாட்சியுடன் நடப்பவர் ஒருபோதும் தனிமையில் இல்லை.",
      verseEn: "The Divine light within your own heart walks beside you in every quiet season. Rest is not weakness; it is renewal.",
      verseHi: "आपके अपने हृदय के भीतर स्थित दिव्य प्रकाश हर शांत घड़ी में आपके साथ चलता है। विश्राम कमज़ोरी नहीं, नवजीवन है।",
      verseTe: "మీ హృదయంలోని దివ్య జ్యోతి ప్రతి నిశ్శబ్ద సమయంలోనూ మీతోనే నడుస్తుంది. విశ్రాంతి బలహీనత కాదు; అది పునరుజ్జీవనం.",
      stepEn: "Step away from noise for 10 minutes, send one brief warm message to a parent, elder, or trusted friend, and rest without guilt.",
      stepTa: "10 நிமிடங்கள் சத்தத்திலிருந்து விலகி, பெற்றோர், பெரியோர் அல்லது அன்பான நண்பருக்கு ஒரு சிறிய நலம் விசாரிப்புச் செய்தி அனுப்பி அமைதியாக ஓய்வெடுங்கள்.",
      stepHi: "10 मिनट के लिए शोर से दूर हटें, माता-पिता, किसी बड़े या विश्वस्त मित्र को एक छोटा स्नेहपूर्ण संदेश भेजें, और बिना अपराधबोध के विश्राम करें।",
      stepTe: "10 నిమిషాలు శబ్దానికి దూరంగా ఉండి, తల్లిదండ్రులు, పెద్దలు లేదా నమ్మకమైన స్నేహితునికి ఒక చిన్న ఆప్యాయమైన సందేశం పంపి, అపరాధభావం లేకుండా విశ్రాంతి తీసుకోండి.",
    },
  ];

  /* ---- STATE ---- */
  let activeTab = "calm";
  let selectedCalm = CALM_STATES[0].id;
  let breathTimer = null;
  let breathSec = 0;
  let bellEnabled = false;
  let audioCtx = null;
  let currentAudio = null;

  function loadJournal() {
    try {
      const rows = JSON.parse(localStorage.getItem(JOURNAL_KEY) || "[]");
      return Array.isArray(rows) ? rows : [];
    } catch {
      return [];
    }
  }
  function saveJournal(rows) {
    try {
      localStorage.setItem(JOURNAL_KEY, JSON.stringify(rows.slice(0, 90)));
    } catch {}
  }

  function playSoftBell() {
    if (!bellEnabled) return;
    try {
      audioCtx = audioCtx || new (window.AudioContext || window.webkitAudioContext)();
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = "sine";
      osc.frequency.value = 432;
      gain.gain.setValueAtTime(0.001, audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.08, audioCtx.currentTime + 0.08);
      gain.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + 1.4);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start();
      osc.stop(audioCtx.currentTime + 1.45);
    } catch {}
  }

  function stopVoice() {
    if (currentAudio) {
      try { currentAudio.pause(); } catch {}
      currentAudio = null;
    }
    if ("speechSynthesis" in window) {
      try { window.speechSynthesis.cancel(); } catch {}
    }
  }

  async function speakText(text) {
    stopVoice();
    const clean = String(text || "").trim();
    if (!clean) return;
    try {
      const resp = await fetch(TTS_ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: clean.slice(0, 600), lang: lang() }),
      });
      if (resp.ok) {
        const ct = resp.headers.get("content-type") || "";
        if (ct.includes("audio")) {
          const blob = await resp.blob();
          const url = URL.createObjectURL(blob);
          currentAudio = new Audio(url);
          currentAudio.onended = () => URL.revokeObjectURL(url);
          await currentAudio.play();
          return;
        }
      }
    } catch {}
    if ("speechSynthesis" in window) {
      const u = new SpeechSynthesisUtterance(clean);
      const l = lang();
      u.lang = l === "ta" ? "ta-IN" : l === "hi" ? "hi-IN" : l === "te" ? "te-IN" : "en-IN";
      u.rate = 0.90;
      window.speechSynthesis.speak(u);
    }
  }

  async function askSanctuaryAI(promptText, agentId = "auto") {
    try {
      const resp = await fetch(AI_ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: promptText,
          agentId,
          lang: lang(),
          pageTitle: "Inner Sanctuary — Guru Kula Desam",
        }),
      });
      if (resp.ok) {
        const data = await resp.json();
        const reply = data.reply || data.answer || data.text || "";
        if (reply.trim()) return reply.trim();
      }
    } catch {}
    return null;
  }

  function stopBreath() {
    if (breathTimer) {
      clearInterval(breathTimer);
      breathTimer = null;
    }
  }

  function updateBreathVisual() {
    const ring = document.getElementById("gkdBreathRing");
    const phaseEl = document.getElementById("gkdBreathPhase");
    const secEl = document.getElementById("gkdBreathTimer");
    if (!ring || !phaseEl || !secEl) return;

    const cyclePos = breathSec % 16; // 4s Inhale, 4s Hold, 6s Exhale, 2s Rest
    let phaseEn = "Inhale Slowly", phaseTa = "மெதுவாக மூச்சை உள்ளிழுக்கவும்", phaseHi = "धीरे श्वास अंदर लें", phaseTe = "నెమ్మదిగా శ్వాస తీసుకోండి", scale = 1.24;
    if (cyclePos < 4) {
      phaseEn = "Inhale Slowly (4s)"; phaseTa = "மெதுவாக உள்ளிழுக்கவும் (4 விநாடி)"; phaseHi = "धीरे श्वास अंदर लें (4 सेकंड)"; phaseTe = "నెమ్మదిగా శ్వాస తీసుకోండి (4 సె.)"; scale = 1.24;
      if (cyclePos === 0) playSoftBell();
    } else if (cyclePos < 8) {
      phaseEn = "Hold Gently (4s)"; phaseTa = "அமைதியாக நிறுத்தவும் (4 விநாடி)"; phaseHi = "सहजता से रोकें (4 सेकंड)"; phaseTe = "ప్రశాంతంగా నిలపండి (4 సె.)"; scale = 1.24;
    } else if (cyclePos < 14) {
      phaseEn = "Exhale Completely (6s)"; phaseTa = "முழுமையாக வெளிவிடவும் (6 விநாடி)"; phaseHi = "पूर्णतः श्वास छोड़ें (6 सेकंड)"; phaseTe = "పూర్తిగా శ్వాస వదలండి (6 సె.)"; scale = 0.92;
      if (cyclePos === 8) playSoftBell();
    } else {
      phaseEn = "Rest in Stillness (2s)"; phaseTa = "அமைதியில் ஓய்வெடுக்கவும் (2 விநாடி)"; phaseHi = "शांति में विश्राम (2 सेकंड)"; phaseTe = "నిశ్శబ్దంలో విశ్రాంతి (2 సె.)"; scale = 0.92;
    }
    const remaining = Math.max(0, 60 - breathSec);
    ring.style.transform = `scale(${scale})`;
    phaseEl.textContent = t(phaseEn, phaseTa, phaseHi, phaseTe);
    secEl.textContent = remaining > 0 ? `${remaining}s` : t("Complete · Peace", "நிறைவு · அமைதி", "पूर्ण · शांति", "పూర్తయింది · శాంతి");
  }

  function startBreath60() {
    stopBreath();
    breathSec = 0;
    updateBreathVisual();
    breathTimer = setInterval(() => {
      breathSec += 1;
      updateBreathVisual();
      if (breathSec >= 60) {
        stopBreath();
        playSoftBell();
      }
    }, 1000);
  }

  function computeLocalPatterns(entries) {
    if (entries.length < 2) return "";
    const recent = entries.slice(0, 7);
    const counts = {};
    recent.forEach((e) => {
      const m = e.mood || "Peaceful";
      counts[m] = (counts[m] || 0) + 1;
    });
    const top = Object.entries(counts).sort((a, b) => b[1] - a[1])[0];
    return t(
      `Last ${recent.length} evenings saved privately on this device · Most frequent inner state: ${top[0]} (${top[1]}×).`,
      `இச்சாதனத்தில் மட்டும் சேமிக்கப்பட்ட கடந்த ${recent.length} மாலைப் பதிவுகள் · அதிகம் தோன்றிய மனநிலை: ${top[0]} (${top[1]} முறை).`,
      `इस उपकरण पर निजी रूप से सहेजी गई पिछली ${recent.length} संध्याएँ · प्रमुख भाव: ${top[0]} (${top[1]} बार)।`,
      `ఈ పరికరంలో వ్యక్తిగతంగా సేవ్ చేసిన గత ${recent.length} సాయంత్రాలు · ఎక్కువగా కనిపించిన మనస్థితి: ${top[0]} (${top[1]} సార్లు).`
    );
  }

  function renderCalmTab() {
    const st = CALM_STATES.find((c) => c.id === selectedCalm) || CALM_STATES[0];
    const versePrimary = t(st.verseTa, st.verseTa, st.verseHi, st.verseTe);
    const verseSub = lang() === "en" ? st.verseEn : (lang() === "ta" ? st.verseEn : st.verseTa);
    return `
      <div class="gkd-sanc-grid">
        <div class="vwa-card" style="padding:26px;">
          <div class="vwa-eyebrow" style="margin-bottom:6px;">${t("Step 1 · Name What You Carry", "படி 1 · மனநிலையைத் தேர்ந்தெடுக்கவும்", "चरण 1 · अपने भाव को पहचानें", "దశ 1 · మీ మనస్థితిని ఎంచుకోండి")}</div>
          <h2 class="vwa-h3" style="margin:0 0 14px;">${t("60-Second Calm Reset (Sankata Mode)", "60-விநாடி அமைதி மீட்பு", "60-सेकंड शांति अभ्यास (संकट शांति)", "60-సెకన్ల ప్రశాంతత పునరుద్ధరణ")}</h2>
          <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:20px;">
            ${CALM_STATES.map((c) => `
              <button type="button" class="vwa-pill${c.id === st.id ? " active" : ""}" data-calm-state="${c.id}">
                ${esc(t(c.labelEn, c.labelTa, c.labelHi, c.labelTe))}
              </button>
            `).join("")}
          </div>

          <div style="padding:18px 20px;border-radius:14px;background:linear-gradient(135deg,#F8FAFC 0%,#EEF2FF 100%);border:1px solid #CBD5E1;border-left:4px solid #1D4ED8;margin-bottom:16px;">
            <div style="font-size:1.02rem;line-height:1.75;color:#1E1B4B;white-space:pre-line;font-weight:700;">${esc(versePrimary)}</div>
            <div style="margin-top:8px;font-size:0.90rem;color:#334155;line-height:1.6;">${esc(verseSub)}</div>
          </div>

          <div style="padding:16px 18px;border-radius:12px;background:#FFFFFF;border:1px solid #E2E8F0;margin-bottom:18px;">
            <div style="font-size:0.74rem;font-weight:800;text-transform:uppercase;letter-spacing:0.08em;color:#4A1D96;margin-bottom:6px;">${t("One Dignified Next Step", "அடுத்த அமைதியான படி", "एक गरिमापूर्ण अगला कदम", "తర్వాతి ప్రశాంతమైన అడుగు")}</div>
            <p style="margin:0;color:#1E293B;font-size:0.94rem;line-height:1.68;">${esc(t(st.stepEn, st.stepTa, st.stepHi, st.stepTe))}</p>
          </div>

          <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;">
            <button type="button" id="gkdCalmSpeakBtn" class="vwa-btn vwa-btn-primary vwa-btn-sm">🔊 ${t("Speak Calm Verse & Guidance", "அமைதி உரையைக் கேளுங்கள்", "शांति श्लोक एवं मार्गदर्शन सुनें", "శాంతి శ్లోకం & మార్గదర్శనం వినండి")}</button>
            <button type="button" id="gkdCalmStopVoice" class="vwa-btn vwa-btn-outline vwa-btn-sm">${t("Stop Audio", "நிறுத்து", "ऑडियो रोकें", "ఆడియో ఆపండి")}</button>
          </div>
        </div>

        <div class="vwa-card" style="padding:26px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;">
          <div class="vwa-eyebrow" style="margin-bottom:6px;">${t("Step 2 · 4 Slow Pranayama Cycles", "படி 2 · 4 மெதுவான மூச்சுச் சுழற்சிகள்", "चरण 2 · 4 शांत प्राणायाम चक्र", "దశ 2 · 4 నెమ్మదైన ప్రాణాయామ చక్రాలు")}</div>
          <div style="margin:22px 0;position:relative;width:210px;height:210px;display:flex;align-items:center;justify-content:center;">
            <div id="gkdBreathRing" style="width:154px;height:154px;border-radius:50%;background:radial-gradient(circle at 35% 30%, #60A5FA 0%, #3730A3 62%, #1E1B4B 100%);box-shadow:0 16px 40px rgba(37,99,235,0.28);display:flex;flex-direction:column;align-items:center;justify-content:center;color:#FFFFFF;transition:transform 3.6s ease-in-out;">
              <div id="gkdBreathTimer" style="font-size:1.8rem;font-weight:800;line-height:1;">60s</div>
              <div id="gkdBreathPhase" style="font-size:0.74rem;font-weight:700;margin-top:6px;padding:0 10px;color:#FDE68A;">${t("Tap Start Below", "கீழே தொடங்குக", "नीचे प्रारंभ दबाएँ", "క్రింద ప్రారంభించండి")}</div>
            </div>
          </div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center;margin-bottom:12px;">
            <button type="button" id="gkdBreathStart" class="vwa-btn vwa-btn-crimson">${t("Start 60-Second Reset", "60-விநாடி பயிற்சி தொடங்கு", "60-सेकंड अभ्यास प्रारंभ करें", "60-సెకన్ల అభ్యాసం ప్రారంభించండి")}</button>
            <button type="button" id="gkdBreathStop" class="vwa-btn vwa-btn-outline">${t("Pause", "நிறுத்து", "विराम", "ఆపండి")}</button>
          </div>
          <label style="display:inline-flex;align-items:center;gap:7px;font-size:0.82rem;color:#475569;cursor:pointer;">
            <input type="checkbox" id="gkdBellToggle" ${bellEnabled ? "checked" : ""}>
            <span>${t("Gentle 432 Hz transition chime", "மென்மையான 432 Hz அமைதி மணி ஒலி", "सौम्य 432 Hz शांति ध्वनि", "సున్నితమైన 432 Hz శాంతి ఘంటా నాదం")}</span>
          </label>
        </div>
      </div>
    `;
  }

  function renderMirrorTab() {
    const entries = loadJournal();
    const patternNote = computeLocalPatterns(entries);
    return `
      <div class="gkd-sanc-grid">
        <div class="vwa-card" style="padding:26px;">
          <div class="vwa-eyebrow" style="margin-bottom:6px;">${t("100% Private · Stored Only On Your Device", "100% தனிப்பட்டது · உங்கள் சாதனத்தில் மட்டுமே சேமிப்பு", "100% निजी · केवल आपके उपकरण में सहेजा गया", "100% వ్యక్తిగతం · మీ పరికరంలో మాత్రమే నిల్వ")}</div>
          <h2 class="vwa-h3" style="margin:0 0 8px;">${t("Evening Conscience Mirror (Atma-Vichara)", "அந்திக் கண்ணாடி (ஆன்ம சுயவிசாரம்)", "संध्या अंतरात्मा दर्पण (आत्म-विचार)", "సాయంత్రపు అంతరాత్మ అద్దం (ఆత్మవిచారం)")}</h2>
          <p style="margin:0 0 16px;font-size:0.88rem;color:#475569;line-height:1.6;">
            ${t("Take 3 quiet minutes each evening. Nothing written here is uploaded to any server unless you explicitly click 'Reflect With Acharya'.", "தினமும் மாலை 3 நிமிடங்கள் அமைதியாக எழுதுங்கள். நீங்கள் விரும்பி 'குரு சிந்தனை' என்பதைத் தட்டினால் மட்டுமே பகுப்பாய்வுக்குப் பயன்படும்.", "प्रतिदिन संध्या 3 शांत मिनट लिखें। यहाँ लिखा कुछ भी किसी सर्वर पर नहीं भेजा जाता, जब तक आप स्वयं 'महर्षि वसिष्ठ से चिंतन' न चुनें।", "ప్రతి సాయంత్రం 3 నిమిషాలు ప్రశాంతంగా వ్రాయండి. మీరు స్వయంగా 'మహర్షి వశిష్ఠుని చింతన' ఎంచుకుంటే తప్ప ఇక్కడ వ్రాసినది ఏ సర్వర్‌కూ పంపబడదు.")}
          </p>
          <form id="gkdMirrorForm" style="display:flex;flex-direction:column;gap:12px;">
            <div class="vwa-field">
              <label for="gkdJMood">${t("Today's Inner Climate", "இன்றைய மனநிலை", "आज की आंतरिक स्थिति", "ఈరోజు అంతరంగ స్థితి")}</label>
              <select id="gkdJMood">
                <option value="Peaceful">${t("Peaceful & Steady", "அமைதியும் தெளிவும்", "शांत एवं स्थिर", "ప్రశాంతం & స్థిరం")}</option>
                <option value="Grateful">${t("Grateful", "நன்றியுணர்வு", "कृतज्ञ", "కృతజ్ఞత")}</option>
                <option value="Tested">${t("Tested by Impatience or Stress", "அவசரம் / அழுத்த சோதனை", "अधीरता या तनाव की परीक्षा", "అసహనం / ఒత్తిడి పరీక్ష")}</option>
                <option value="Restless">${t("Restless or Distracted", "கவனச் சிதறல்", "अशांत या विचलित", "అశాంతి / ఏకాగ్రత లోపం")}</option>
                <option value="Heavy">${t("Heavy or Tired", "மனச்சோர்வு / களைப்பு", "भारी या थका हुआ", "భారమైన / అలసిన మనస్సు")}</option>
              </select>
            </div>
            <div class="vwa-field">
              <label for="gkdJQ1">${t("1. Where did my conscience gently nudge me today?", "1. இன்று என் மனசாட்சி என்னை எங்கே மென்மையாக உணர்த்தியது?", "1. आज मेरी अंतरात्मा ने मुझे कहाँ धीरे से सचेत किया?", "1. ఈరోజు నా అంతరాత్మ నన్ను ఎక్కడ సున్నితంగా హెచ్చరించింది?")}</label>
              <textarea id="gkdJQ1" rows="2" required placeholder="${t("An honest moment from today...", "இன்றைய ஒரு நேர்மையான அனுபவம்...", "आज का एक ईमानदार क्षण...", "ఈరోజు ఒక నిజాయితీగల అనుభవం...")}"></textarea>
            </div>
            <div class="vwa-field">
              <label for="gkdJQ2">${t("2. Where did I rush past someone who needed patience or kindness?", "2. பொறுமையோ அன்போ தேவைப்பட்ட இடத்தில் நான் எங்கே அவசரப்பட்டேன்?", "2. जहाँ धैर्य या करुणा की आवश्यकता थी, वहाँ मैं कहाँ जल्दबाज़ी कर गया?", "2. ఓర్పు లేదా దయ అవసరమైన చోట నేను ఎక్కడ తొందరపడ్డాను?")}</label>
              <textarea id="gkdJQ2" rows="2" placeholder="${t("Optional honest note...", "விருப்பமான சுயமதிப்பீட்டுக் குறிப்பு...", "वैकल्पिक ईमानदार टिप्पणी...", "ఐచ్ఛిక నిజాయితీ గమనిక...")}"></textarea>
            </div>
            <div class="vwa-field">
              <label for="gkdJQ3">${t("3. One quiet duty or gratitude I carry into tomorrow:", "3. நாளைக்கு எடுத்துச் செல்லும் ஒரு கடமை அல்லது நன்றி:", "3. एक शांत कर्तव्य या कृतज्ञता जिसे मैं कल के लिए साथ ले जाता हूँ:", "3. రేపటి కోసం నేను తీసుకెళ్లే ఒక కర్తవ్యం లేదా కృతజ్ఞత:")}</label>
              <input id="gkdJQ3" type="text" placeholder="${t("One simple intention for tomorrow...", "நாளைக்கான ஒரு எளிய நல் எண்ணம்...", "कल के लिए एक सरल शुभ संकल्प...", "రేపటి కోసం ఒక సాధారణ శుభ సంకల్పం...")}">
            </div>
            <div style="display:flex;gap:10px;flex-wrap:wrap;">
              <button type="submit" class="vwa-btn vwa-btn-crimson">${t("Save Privately to This Device", "இச்சாதனத்தில் சேமி", "इस उपकरण में निजी रूप से सहेजें", "ఈ పరికరంలో వ్యక్తిగతంగా సేవ్ చేయండి")}</button>
              <button type="button" id="gkdMirrorReflectBtn" class="vwa-btn vwa-btn-primary">${t("Reflect With Maharishi Vasishtar", "மகரிஷி வசிஷ்டர் சிந்தனை பெறுக", "महर्षि वसिष्ठ से चिंतन प्राप्त करें", "మహర్షి వశిష్ఠుని చింతన పొందండి")}</button>
            </div>
          </form>
          <div id="gkdMirrorAiOut" style="display:none;margin-top:16px;padding:16px;border-radius:12px;background:#F8FAFC;border:1px solid #CBD5E1;border-left:4px solid #4A1D96;font-size:0.91rem;line-height:1.7;color:#1E293B;white-space:pre-line;"></div>
        </div>

        <div class="vwa-card" style="padding:26px;">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:10px;">
            <h3 class="vwa-h3" style="margin:0;">${t("Your Private Reflections", "உங்கள் தனிப்பட்ட பதிவுகள்", "आपके निजी चिंतन", "మీ వ్యక్తిగత నమోదులు")} (${entries.length})</h3>
            <div style="display:flex;gap:6px;">
              <button type="button" id="gkdExportJournal" class="vwa-btn vwa-btn-outline vwa-btn-sm">${t("Export", "சேமி", "निर्यात", "ఎగుమతి")}</button>
              <button type="button" id="gkdClearJournal" class="vwa-btn vwa-btn-outline vwa-btn-sm">${t("Clear", "அழி", "मिटाएँ", "తొలగించు")}</button>
            </div>
          </div>
          ${patternNote ? `<div style="padding:10px 12px;border-radius:10px;background:#EEF2FF;color:#312E81;font-size:0.82rem;font-weight:700;margin-bottom:12px;">✦ ${esc(patternNote)}</div>` : ""}
          <div style="display:flex;flex-direction:column;gap:10px;max-height:460px;overflow-y:auto;">
            ${entries.length ? entries.map((e) => `
              <div style="padding:12px 14px;border-radius:10px;border:1px solid #E2E8F0;background:#FFFFFF;font-size:0.86rem;">
                <div style="display:flex;justify-content:space-between;color:#64748B;font-size:0.75rem;margin-bottom:5px;">
                  <strong>${esc(e.date)}</strong>
                  <span>${esc(e.mood)}</span>
                </div>
                <div style="color:#0F172A;line-height:1.55;">${esc(e.q1)}</div>
                ${e.q2 ? `<div style="color:#475569;margin-top:4px;"><em>${esc(e.q2)}</em></div>` : ""}
                ${e.q3 ? `<div style="color:#1D4ED8;margin-top:4px;font-weight:600;">→ ${esc(e.q3)}</div>` : ""}
              </div>
            `).join("") : `<p style="color:#64748B;font-size:0.88rem;">${t("No entries saved yet. Your evening reflections stay privately inside this browser.", "இன்னும் பதிவுகள் இல்லை. உங்கள் மாலைச் சிந்தனைகள் இச்சாதனத்தில் மட்டுமே பாதுகாப்பாக இருக்கும்.", "अभी तक कोई प्रविष्टि नहीं है। आपके संध्या चिंतन केवल इसी ब्राउज़र में निजी रहते हैं।", "ఇంకా ఏ నమోదులు లేవు. మీ సాయంత్రపు చింతనలు ఈ బ్రౌజర్‌లో మాత్రమే సురక్షితంగా ఉంటాయి.")}</p>`}
          </div>
        </div>
      </div>
    `;
  }

  function renderDilemmaTab() {
    return `
      <div class="vwa-card" style="padding:28px;max-width:940px;margin:0 auto;">
        <div class="vwa-eyebrow" style="margin-bottom:6px;">${t("Bhagavad Gita · Vidura Niti · Thirukkural", "பகவத் கீதை · விதுர நீதி · திருக்குறள்", "भगवद्गीता · विदुर नीति · तिरुक्कुरल", "భగవద్గీత · విదుర నీతి · తిరుక్కురళ్")}</div>
        <h2 class="vwa-h3" style="margin:0 0 8px;">${t("Dharma Dilemma Companion (Dharma-Sankata)", "தர்ம சங்கடம் — தெளிவான முடிவு வழிகாட்டி", "धर्म-संकट मार्गदर्शक (स्पष्ट निर्णय)", "ధర్మ సందేహ మార్గదర్శి (స్పష్టమైన నిర్ణయం)")}</h2>
        <p style="margin:0 0 18px;font-size:0.91rem;color:#475569;line-height:1.65;">
          ${t("When two duties seem to pull in opposite directions, describe the situation calmly below. Receive a structured reflection separating fear or ego from clear duty so you can hear your own conscience.", "இரு கடமைகள் எதிரெதிராகத் தோன்றும்போது உங்கள் சூழலை அமைதியாக எழுதுங்கள். பயம் மற்றும் அகங்காரத்திலிருந்து தூய கடமையைப் பிரித்து அறியும் வழிகாட்டல் கிடைக்கும்.", "जब दो कर्तव्य विपरीत दिशाओं में खींचते प्रतीत हों, तो नीचे शांति से परिस्थिति लिखें। भय या अहंकार से शुद्ध कर्तव्य को अलग कर स्पष्ट मार्गदर्शन प्राप्त करें।", "రెండు కర్తవ్యాలు వ్యతిరేక దిశల్లో లాగుతున్నట్లు అనిపించినప్పుడు, క్రింద పరిస్థితిని ప్రశాంతంగా వ్రాయండి. భయం లేదా అహంకారం నుండి స్పష్టమైన ధర్మాన్ని వేరుచేసే మార్గదర్శనం పొందండి.")}
        </p>
        <form id="gkdDilemmaForm" style="display:flex;flex-direction:column;gap:14px;">
          <div class="vwa-field">
            <label for="gkdDTension">${t("Core Tension", "முக்கியச் சிக்கல்", "मुख्य द्वंद्व", "ప్రధాన సంఘర్షణ")}</label>
            <select id="gkdDTension">
              <option value="Family Duty vs Work/Career">${t("Family Care vs Work / Career", "குடும்பக் கடமை vs பணி / தொழில்", "पारिवारिक कर्तव्य बनाम कार्य / करियर", "కుటుంబ కర్తవ్యం vs ఉద్యోగం / వృత్తి")}</option>
              <option value="Speaking Truth vs Keeping Harmony">${t("Speaking Truth vs Keeping Harmony", "உண்மை பேசுதல் vs அமைதி காத்தல்", "सत्य बोलना बनाम सद्भाव रखना", "సత్యం మాట్లాడటం vs సామరస్యం కాపాడటం")}</option>
              <option value="Setting Boundaries With Respect">${t("Setting Boundaries Without Disrespect", "மரியாதையுடன் எல்லை வகுத்தல்", "सम्मान के साथ सीमा तय करना", "గౌరవంతో హద్దులు నిర్ణయించడం")}</option>
              <option value="Integrity Under Pressure">${t("Honesty & Integrity Under Pressure", "அழுத்தத்திலும் நேர்மை காத்தல்", "दबाव में ईमानदारी और सत्यनिष्ठा", "ఒత్తిడిలో నిజాయితీ & సమగ్రత")}</option>
              <option value="Letting Go vs Holding On">${t("Letting Go vs Continuing Effort", "விடுத்து அமைதியடைதல் vs தொடர்ந்து முயலல்", "त्याग कर शांत होना बनाम प्रयास जारी रखना", "వదిలి శాంతించడం vs ప్రయత్నం కొనసాగించడం")}</option>
            </select>
          </div>
          <div class="vwa-field">
            <label for="gkdDText">${t("Describe Your Dilemma (keep names private)", "உங்கள் சூழலை எழுதுங்கள் (பெயர்கள் தேவையில்லை)", "अपनी दुविधा लिखें (नाम गुप्त रखें)", "మీ సందేహాన్ని వివరించండి (పేర్లు అవసరం లేదు)")}</label>
            <textarea id="gkdDText" rows="4" required placeholder="${t("Briefly describe the choice weighing on your heart...", "உங்கள் மனதில் உள்ள இருவழிச் சூழலைச் சுருக்கமாக எழுதுங்கள்...", "अपने मन पर भारी निर्णय को संक्षेप में लिखें...", "మీ మనస్సును ఆలోచింపజేస్తున్న నిర్ణయాన్ని సంక్షిప్తంగా వ్రాయండి...")}"></textarea>
          </div>
          <button type="submit" id="gkdDilemmaBtn" class="vwa-btn vwa-btn-crimson" style="align-self:flex-start;">${t("Reflect Through Dharma Lenses", "தர்மப் பார்வையில் தெளிவு பெறுக", "धर्म-दृष्टि से चिंतन करें", "ధర్మ దృష్టితో ఆలోచించండి")}</button>
        </form>
        <div id="gkdDilemmaOut" style="display:none;margin-top:20px;padding:20px 22px;border-radius:14px;background:#F8FAFC;border:1px solid #CBD5E1;border-left:4px solid #1D4ED8;font-size:0.93rem;line-height:1.75;color:#1E293B;white-space:pre-line;"></div>
      </div>
    `;
  }

  function render() {
    stopBreath();
    stopVoice();
    mount.innerHTML = `
      <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:24px;">
        <button type="button" class="vwa-pill${activeTab === "calm" ? " active" : ""}" data-sanc-tab="calm">🪷 ${t("60-Second Calm Reset", "60-விநாடி அமைதி மீட்பு", "60-सेकंड शांति अभ्यास", "60-సెకన్ల ప్రశాంతత పునరుద్ధరణ")}</button>
        <button type="button" class="vwa-pill${activeTab === "mirror" ? " active" : ""}" data-sanc-tab="mirror">🕯 ${t("Evening Conscience Mirror", "அந்திக் கண்ணாடி", "संध्या अंतरात्मा दर्पण", "సాయంత్రపు అంతరాత్మ అద్దం")}</button>
        <button type="button" class="vwa-pill${activeTab === "dilemma" ? " active" : ""}" data-sanc-tab="dilemma">⚖ ${t("Dharma Dilemma Companion", "தர்ம சங்கட வழிகாட்டி", "धर्म-संकट मार्गदर्शक", "ధర్మ సందేహ మార్గదర్శి")}</button>
      </div>
      ${activeTab === "calm" ? renderCalmTab() : activeTab === "mirror" ? renderMirrorTab() : renderDilemmaTab()}
    `;
    bind();
  }

  function bind() {
    mount.querySelectorAll("[data-sanc-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeTab = btn.dataset.sancTab;
        render();
      });
    });

    mount.querySelectorAll("[data-calm-state]").forEach((btn) => {
      btn.addEventListener("click", () => {
        selectedCalm = btn.dataset.calmState;
        render();
      });
    });

    const startBtn = document.getElementById("gkdBreathStart");
    if (startBtn) startBtn.addEventListener("click", startBreath60);
    const stopBtn = document.getElementById("gkdBreathStop");
    if (stopBtn) stopBtn.addEventListener("click", stopBreath);
    const bellBox = document.getElementById("gkdBellToggle");
    if (bellBox) bellBox.addEventListener("change", () => { bellEnabled = bellBox.checked; });

    const speakBtn = document.getElementById("gkdCalmSpeakBtn");
    if (speakBtn) {
      speakBtn.addEventListener("click", () => {
        const st = CALM_STATES.find((c) => c.id === selectedCalm) || CALM_STATES[0];
        const v = t(st.verseEn, st.verseTa, st.verseHi, st.verseTe);
        const s = t(st.stepEn, st.stepTa, st.stepHi, st.stepTe);
        speakText(`${v} ${s}`);
      });
    }
    const stopVoiceBtn = document.getElementById("gkdCalmStopVoice");
    if (stopVoiceBtn) stopVoiceBtn.addEventListener("click", stopVoice);

    const mirrorForm = document.getElementById("gkdMirrorForm");
    if (mirrorForm) {
      mirrorForm.addEventListener("submit", (ev) => {
        ev.preventDefault();
        const q1 = (document.getElementById("gkdJQ1").value || "").trim();
        const q2 = (document.getElementById("gkdJQ2").value || "").trim();
        const q3 = (document.getElementById("gkdJQ3").value || "").trim();
        const mood = document.getElementById("gkdJMood").value || "Peaceful";
        if (!q1) return;
        const rows = loadJournal();
        rows.unshift({ date: new Date().toLocaleDateString(), mood, q1, q2, q3 });
        saveJournal(rows);
        render();
      });
    }

    const reflectBtn = document.getElementById("gkdMirrorReflectBtn");
    if (reflectBtn) {
      reflectBtn.addEventListener("click", async () => {
        const q1 = (document.getElementById("gkdJQ1").value || "").trim();
        const q2 = (document.getElementById("gkdJQ2").value || "").trim();
        const q3 = (document.getElementById("gkdJQ3").value || "").trim();
        const out = document.getElementById("gkdMirrorAiOut");
        if (!q1 && !q2) {
          out.style.display = "block";
          out.textContent = t("Please write a brief reflection first.", "முதலில் உங்கள் சிந்தனையைச் சுருக்கமாக எழுதுங்கள்.", "कृपया पहले संक्षिप्त चिंतन लिखें।", "దయచేసి ముందుగా సంక్షిప్తంగా వ్రాయండి.");
          return;
        }
        out.style.display = "block";
        out.textContent = t("Reflecting quietly...", "அமைதியாகச் சிந்திக்கப்படுகிறது...", "शांति से चिंतन हो रहा है...", "ప్రశాంతంగా ఆలోచిస్తోంది...");
        const prompt = `Evening conscience reflection (Duty, Dignity, Discipline). Respond warmly, briefly (under 140 words), non-judgmentally, with 1 relevant Thirukkural or Bhagavad Gita verse and 1 gentle encouragement for tomorrow:\nConscience nudge: ${q1}\nPatience missed: ${q2}\nTomorrow's intention: ${q3}`;
        const aiReply = await askSanctuaryAI(prompt, "auto");
        out.textContent = aiReply || t(
          "Noticing your own thoughts honestly at the end of the day is already half of inner growth. As Thirukkural 293 reminds us: 'Speak and live nothing that your own heart knows to be false.' Rest calmly tonight, and carry your one quiet intention into tomorrow morning.",
          "நாளின் இறுதியில் நம் உள்ளத்தை நேர்மையாகப் பார்ப்பதே அக வளர்ச்சியின் முதல் வெற்றி. 'தன்நெஞ் சறிவது பொய்யற்க' (திருக்குறள் 293) என்றபடி இன்று உணர்ந்த தெளிவை நாளை அமைதியாக வாழ்வில் கடைப்பிடியுங்கள்.",
          "दिन के अंत में अपने मन को ईमानदारी से देखना ही आंतरिक उन्नति की पहली विजय है। तिरुक्कुरल 293 स्मरण दिलाता है: 'ऐसा कुछ न बोलें जिसे आपका अपना हृदय असत्य जानता हो।' आज रात शांति से विश्राम करें और अपने शुभ संकल्प को कल प्रातः साथ ले चलें।",
          "రోజు చివరలో మన మనస్సును నిజాయితీగా గమనించడమే అంతర్గత ఎదుగుదలలో సగం విజయం. తిరుక్కురళ్ 293 గుర్తుచేసినట్లుగా: 'నీ అంతరాత్మకు అబద్ధమని తెలిసినదానిని ఎన్నడూ పలకకు.' ఈ రాత్రి ప్రశాంతంగా విశ్రమించి, రేపు ఉదయం మీ శుభ సంకల్పాన్ని ఆచరించండి."
        );
      });
    }

    const expBtn = document.getElementById("gkdExportJournal");
    if (expBtn) {
      expBtn.addEventListener("click", () => {
        const blob = new Blob([JSON.stringify(loadJournal(), null, 2)], { type: "application/json" });
        const a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = "guru-kula-desam-evening-mirror.json";
        a.click();
      });
    }
    const clrBtn = document.getElementById("gkdClearJournal");
    if (clrBtn) {
      clrBtn.addEventListener("click", () => {
        if (confirm(t("Clear all locally saved evening reflections from this browser?", "இச்சாதனத்தில் சேமிக்கப்பட்ட அனைத்துப் பதிவுகளையும் அழிக்கவா?", "क्या इस ब्राउज़र में सहेजे गए सभी संध्या चिंतन मिटा दें?", "ఈ బ్రౌజర్‌లో సేవ్ చేసిన అన్ని సాయంత్రపు నమోదులను తొలగించాలా?"))) {
          saveJournal([]);
          render();
        }
      });
    }

    const dForm = document.getElementById("gkdDilemmaForm");
    if (dForm) {
      dForm.addEventListener("submit", async (ev) => {
        ev.preventDefault();
        const tension = document.getElementById("gkdDTension").value;
        const text = (document.getElementById("gkdDText").value || "").trim();
        const out = document.getElementById("gkdDilemmaOut");
        const btn = document.getElementById("gkdDilemmaBtn");
        if (!text) return;
        btn.disabled = true;
        out.style.display = "block";
        out.textContent = t("Weighing through Dharma lenses...", "தர்மப் பார்வையில் ஆராயப்படுகிறது...", "धर्म की दृष्टि से विचार हो रहा है...", "ధర్మ దృష్టితో విశ్లేషిస్తోంది...");
        const prompt = `A sincere seeker faces a Dharma dilemma (${tension}): "${text}". Guide them humbly (under 200 words) using three clear lenses: (1) Sattva vs Rajas/Tamas check (what comes from clarity vs fear/ego), (2) Relevant insight from Bhagavad Gita, Vidura Niti, or Thirukkural, and (3) One calm, dignified next conversation or step. Do not preach.`;
        const aiReply = await askSanctuaryAI(prompt, "l2");
        out.textContent = aiReply || t(
          "1. Clarity vs Pressure (Sattva Check): Pause and ask which option protects long-term dignity and harms the fewest hearts, rather than merely ending today's discomfort.\n\n2. Scriptural Compass (Vidura Niti & Thirukkural 461): Weigh the cost, the fruit, and the inner peace after acting before deciding. Truth spoken with gentleness (Priya-Satyam) heals without breaking respect.\n\n3. One Dignified Next Step: Sleep one night before committing, then have a calm, honest 5-minute conversation stating your duty and care clearly without blame.",
          "1. தெளிவு vs அழுத்தம் (சத்துவப் பார்வை): உடனடி சிரமத்தைத் தப்பிக்க அல்லாமல், நீண்ட காலக் கண்ணியமும் உள்ள அமைதியும் தரும் வழி எது என அமைதியாகக் கேளுங்கள்.\n\n2. சாத்திர வழிகாட்டி (திருக்குறள் 461): 'அழிவதூஉம் ஆவதூஉம் ஆகி வழிபயக்கும் ஊதியமும் சூழ்ந்து செயல்' — செயலின் விளைவை அமைதியாக எண்ணி, அன்புடன் கூடிய உண்மையைப் பேசுங்கள்.\n\n3. அடுத்த அமைதியான படி: அவசரப்படாமல் ஒரு இரவு அமைதியாகச் சிந்தித்து, குற்றஞ்சாட்டாமல் உங்கள் கடமையையும் அக்கறையையும் தெளிவாகப் பகிர்ந்து கொள்ளுங்கள்.",
          "1. स्पष्टता बनाम दबाव (सत्त्व परीक्षण): रुककर पूछें कि कौन-सा विकल्प दीर्घकालिक गरिमा की रक्षा करता है और सबसे कम हृदयों को आहत करता है।\n\n2. शास्त्र मार्गदर्शन (विदुर नीति व तिरुक्कुरल 461): निर्णय से पूर्व कर्म के परिणाम और उसके बाद की आंतरिक शांति का विचार करें। मधुरता के साथ कहा गया सत्य (प्रिय-सत्यम्) सम्मान को बनाए रखते हुए उपचार करता है।\n\n3. अगला गरिमापूर्ण कदम: एक रात शांत चिंतन करें, फिर बिना दोषारोपण किए 5 मिनट का विनम्र और स्पष्ट संवाद करें।",
          "1. స్పష్టత vs ఒత్తిడి (సత్త్వ పరీక్ష): ఈరోజు అసౌకర్యాన్ని తప్పించుకోవడం కాకుండా, దీర్ఘకాలిక గౌరవాన్ని కాపాడే మరియు ఎవరినీ బాధించని మార్గం ఏదో ప్రశాంతంగా ప్రశ్నించుకోండి.\n\n2. శాస్త్ర దిక్సూచి (విదుర నీతి & తిరుక్కురళ్ 461): నిర్ణయం తీసుకునే ముందు ఫలితాన్ని మరియు అనంతర మనశ్శాంతిని తూకం వేయండి. సౌమ్యంగా చెప్పే సత్యం (ప్రియ-సత్యం) గౌరవాన్ని నిలుపుతుంది.\n\n3. తర్వాతి గౌరవప్రదమైన అడుగు: తొందరపడకుండా ఒక రాత్రి ప్రశాంతంగా ఆలోచించి, నిందలు వేయకుండా మీ కర్తవ్యాన్ని, ఆప్యాయతను స్పష్టంగా తెలియజేయండి."
        );
        btn.disabled = false;
      });
    }
  }

  // Deep-link tab (?tab=mirror or ?tab=dilemma)
  const qpTab = new URLSearchParams(window.location.search).get("tab");
  if (qpTab === "calm" || qpTab === "mirror" || qpTab === "dilemma") activeTab = qpTab;

  new MutationObserver(() => render()).observe(document.documentElement, {
    attributes: true,
    attributeFilter: ["data-lang"],
  });
  render();
})();
