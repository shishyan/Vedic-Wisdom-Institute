/* ==========================================================================
   Guru Kula Desam — Scalable Library Reading Progress & 7-Role Engine (v27.0)
   Designed to scale cleanly from 233+ books today to 1,00,000+ (lakhs of) books:
     - Pluggable catalog shard adapter + IndexedDB-ready schema
     - Unified per-book reading progress (chapters, pages, %, status, bookmarks, notes)
     - Strict 3-Collection Taxonomy (NEVER mixed up):
         1. vedic-wisdom     — Vedic Wisdom Books
         2. indian-boards    — Indian Board Academic Books
         3. religious-sacred — Religious & Sacred Books
     - 7 Canonical User Roles, each with dedicated Progress Hub & Library View:
         1. student    (/student/)
         2. reader     (/reader-hub/)
         3. researcher (/researcher/)
         4. seeker     (/seeker/)
         5. teacher    (/teacher/)
         6. parent     (/parent/)
         7. counselor  (/counselor/)
   ========================================================================== */
(function () {
  "use strict";
  if (window.GKD_PROGRESS && window.GKD_ROLES) return;

  const PROGRESS_KEY = "gkd_library_progress_v1";
  const ROLE_DATA_KEY = "gkd_role_tracker_v1";
  const ACTIVE_ROLE_KEY = "gkd_active_role_v27";

  const COLLECTIONS = {
    "vedic-wisdom": {
      id: "vedic-wisdom",
      icon: "🪷",
      accent: "#0F766E",
      en: "Vedic Wisdom Books",
      ta: "வேத ஞான நூல்கள்",
      hi: "वैदिक ज्ञान पुस्तकें",
      te: "వేద జ్ఞాన పుస్తకాలు",
      descEn: "Character, philosophy, yoga, 108 Sacred Lives, classical arts & sciences, and practical life wisdom.",
      descTa: "நற்பண்பு, தத்துவம், யோகம், 108 மகான்கள் வரலாறு, கலைகள் & வாழ்வியல் ஞானம்.",
      descHi: "चरित्र, दर्शन, योग, 108 महापुरुषों की जीवनियाँ, शास्त्रीय कलाएँ एवं व्यावहारिक जीवन-ज्ञान।",
      descTe: "సత్ప్రవర్తన, తత్వశాస్త్రం, యోగం, 108 మహనీయుల చరిత్రలు, శాస్త్రీయ కళలు & జీవన జ్ఞానం."
    },
    "indian-boards": {
      id: "indian-boards",
      icon: "🏫",
      accent: "#1D4ED8",
      en: "Indian Board Academic Books",
      ta: "இந்தியப் பள்ளி வாரியப் பாடநூல்கள்",
      hi: "भारतीय विद्यालय बोर्ड पाठ्यपुस्तकें",
      te: "భారతీయ పాఠశాల బోర్డ్ పాఠ్యపుస్తకాలు",
      descEn: "CBSE / NCERT, Tamil Nadu Samacheer Kalvi, ICSE / ISC, NIOS & State Board textbooks (Classes 1–12).",
      descTa: "CBSE / NCERT, தமிழ்நாடு சமச்சீர் கல்வி, ICSE / ISC, NIOS & மாநில வாரியப் பாடநூல்கள் (வகுப்பு 1–12).",
      descHi: "CBSE / NCERT, तमिलनाडु समचीर कल्वी, ICSE / ISC, NIOS एवं राज्य बोर्ड पाठ्यपुस्तकें (कक्षा 1–12)।",
      descTe: "CBSE / NCERT, తమిళనాడు సమచీర్ కల్వి, ICSE / ISC, NIOS & రాష్ట్ర బోర్డు పాఠ్యపుస్తకాలు (1–12 తరగతులు)."
    },
    "religious-sacred": {
      id: "religious-sacred",
      icon: "🛕",
      accent: "#B83814",
      en: "Religious & Sacred Books",
      ta: "சமய & புனிதப் பெருநூல்கள்",
      hi: "धार्मिक एवं पावन शास्त्र ग्रंथ",
      te: "ధార్మిక & పవిత్ర గ్రంథాలు",
      descEn: "The 18 Mahapuranas, Valmiki & Kamba Ramayana, Vyasa Mahabharata, 28 Agamas, Sampradayas & Temple Chronicles.",
      descTa: "18 மகாபுராணங்கள், இராமாயணம், மகாபாரதம், 28 ஆகமங்கள், சமய மரபுகள் & தல புராணங்கள்.",
      descHi: "18 महापुराण, वाल्मीकि एवं कम्ब रामायण, व्यास महाभारत, 28 आगम, संप्रदाय एवं तीर्थ ग्रंथ।",
      descTe: "18 మహాపురాణాలు, రామాయణం, మహాభారతం, 28 ఆగమాలు, సంప్రదాయాలు & స్థల పురాణాలు."
    }
  };

  // Canonical 7 User Roles (each has its own Progress Hub + tailored Library Books View)
  const SEVEN_ROLES = [
    {
      id: "student",
      num: 1,
      icon: "🎓",
      color: "#1D4ED8",
      bg: "#EFF6FF",
      path: "/student/",
      defaultCollection: "indian-boards",
      en: "Student",
      ta: "மாணவர்",
      hi: "विद्यार्थी",
      te: "విద్యార్థి",
      taglineEn: "K-12 & Indian School Board Learner",
      taglineTa: "பள்ளி & இந்திய வாரிய மாணவர்",
      taglineHi: "विद्यालय एवं भारतीय बोर्ड शिक्षार्थी",
      taglineTe: "పాఠశాల & భారతీయ బోర్డ్ విద్యార్థి",
      descEn: "Track school board chapters (CBSE, Samacheer, ICSE), K-12 Vedic foundation books, daily study streaks, and chapter quizzes.",
      descTa: "பள்ளி வாரியப் பாடங்கள், குருகுல அடிப்படை நூல்கள், தினசரி படிப்பு & தேர்வு முன்னேற்றம்.",
      descHi: "स्कूल बोर्ड अध्याय (CBSE, समचीर, ICSE), वैदिक आधार पुस्तकें, दैनिक अध्ययन और प्रश्नोत्तरी प्रगति ट्रैक करें।",
      descTe: "స్కూల్ బోర్డ్ అధ్యాయాలు, వేద ప్రాథమిక పుస్తకాలు, దైనందిన అధ్యయనం & క్విజ్ పురోగతిని ట్రాక్ చేయండి.",
      booksViewHintEn: "Prioritizes Indian Board Academic Books (Classes 1–12) & K-12 Vedic Foundation textbooks.",
      booksViewHintTa: "இந்தியப் பள்ளி வாரியப் பாடநூல்கள் (1–12) & குருகுல அடிப்படை நூல்கள் முன்னுரிமை.",
      booksViewHintHi: "भारतीय बोर्ड पाठ्यपुस्तकों (कक्षा 1–12) एवं वैदिक आधार पुस्तकों को प्राथमिकता।",
      booksViewHintTe: "భారతీయ బోర్డ్ పాఠ్యపుస్తకాలు (1–12) & వేద ప్రాథమిక పుస్తకాలకు ప్రాధాన్యత."
    },
    {
      id: "reader",
      num: 2,
      icon: "📖",
      color: "#0F766E",
      bg: "#F0FDFA",
      path: "/reader-hub/",
      defaultCollection: "vedic-wisdom",
      en: "Book Reader",
      ta: "நூல் வாசகர்",
      hi: "पुस्तक पाठक",
      te: "పుస్తక పాఠకుడు",
      taglineEn: "Lifelong Library Reader & Explorer",
      taglineTa: "நூலக வாசகர் & அறிவுத் தேடலர்",
      taglineHi: "आजीवन पुस्तकालय पाठक एवं अन्वेषक",
      taglineTe: "జీవితకాల గ్రంథాలయ పాఠకుడు",
      descEn: "Read cleanly across wooden library shelves, set yearly reading goals, track books in progress, bookmark chapters, and ask AI Gurus anytime.",
      descTa: "மர நூலக அலமாரிகளில் அமைதியாகப் படித்து, ஆண்டு வாசிப்பு இலக்கு, விருப்பப் பட்டியல் & முன்னேற்றத்தைப் பதிவு செய்க.",
      descHi: "पुस्तकालय अलमारियों में शांत पठन, वार्षिक पठन लक्ष्य, पठन सूची, बुकमार्क और प्रगति ट्रैकिंग।",
      descTe: "గ్రంథాలయ అరలలో ప్రశాంతంగా చదవండి, వార్షిక పఠన లక్ష్యం, బుక్‌మార్క్‌లు & పురోగతిని ట్రాక్ చేయండి.",
      booksViewHintEn: "Clean reading-first shelves: Continue Reading, 108 Sacred Lives, Epics & Vedic Wisdom Series.",
      booksViewHintTa: "தொடர் வாசிப்பு, 108 மகான்கள், இதிகாசங்கள் & வேத ஞானத் தொடர் வாசிப்பு அலமாரிகள்.",
      booksViewHintHi: "पठन-प्रथम अलमारियाँ: पठन जारी रखें, 108 महापुरुष, महाकाव्य एवं वैदिक ज्ञान शृंखला।",
      booksViewHintTe: "పఠన-ప్రధాన అరలు: చదవడం కొనసాగించండి, 108 మహనీయులు, ఇతిహాసాలు & వేద జ్ఞాన శ్రేణి."
    },
    {
      id: "researcher",
      num: 3,
      icon: "🔬",
      color: "#6D28D9",
      bg: "#F5F3FF",
      path: "/researcher/",
      defaultCollection: "vedic-wisdom",
      en: "Researcher",
      ta: "ஆராய்ச்சியாளர்",
      hi: "शोधकर्ता",
      te: "పరిశోధకుడు",
      taglineEn: "Scholar, Philologist & Comparative Analyst",
      taglineTa: "அறிஞர் & ஒப்பீட்டு ஆய்வாளர்",
      taglineHi: "विद्वान, भाषाविद् एवं तुलनात्मक शोधार्थी",
      taglineTe: "పండితుడు & తులనాత్మక పరిశోధకుడు",
      descEn: "Organize research dossiers, log primary-text citations across Agamas, Bhashyas, Puranas & manuscripts, and export bibliographies.",
      descTa: "ஆகமம், பாஷ்யம், சுவடியியல் & ஒப்பீட்டு நூல் மேற்கோள்கள், ஆய்வுக் குறிப்புகள் & நூற்பட்டியல் பதிவு.",
      descHi: "आगम, भाष्य, पांडुलिपि व तुलनात्मक ग्रंथों के शोध नोट्स, उद्धरण लॉग और ग्रंथ-सूची निर्यात।",
      descTe: "ఆగమాలు, భాష్యాలు, తాళపత్రాలు & తులనాత్మక గ్రంథాల పరిశోధన నోట్స్ & రిఫరెన్సులు ట్రాక్ చేయండి.",
      booksViewHintEn: "Surfaces Research Monographs, 28 Agamas, Bhashyas, Manuscriptology, Classical Sciences & Comparative volumes.",
      booksViewHintTa: "ஆராய்ச்சி நூல்கள், 28 ஆகமங்கள், பாஷ்யம், சுவடியியல், அறிவியல் & ஒப்பீட்டு நூல்கள் முன்னுரிமை.",
      booksViewHintHi: "शोध ग्रंथ, 28 आगम, भाष्य, पांडुलिपि विज्ञान, शास्त्रीय विज्ञान एवं तुलनात्मक ग्रंथ प्राथमिकता।",
      booksViewHintTe: "పరిశోధన గ్రంథాలు, 28 ఆగమాలు, భాష్యాలు, శాస్త్రీయ విజ్ఞానం & తులనాత్మక గ్రంథాలకు ప్రాధాన్యత."
    },
    {
      id: "seeker",
      num: 4,
      icon: "🪔",
      color: "#B83814",
      bg: "#FFF7ED",
      path: "/seeker/",
      defaultCollection: "religious-sacred",
      en: "Spiritual Seeker",
      ta: "ஆன்ம சாதகர்",
      hi: "आध्यात्मिक साधक",
      te: "ఆధ్యాత్మిక సాధకుడు",
      taglineEn: "Sadhaka, Devotee & Daily Parayana Reader",
      taglineTa: "சாதகர், பக்தர் & தினசரி பாராயண வாசகர்",
      taglineHi: "साधक, भक्त एवं दैनिक पारायण पाठक",
      taglineTe: "సాధకుడు, భక్తుడు & నిత్య పారాయణ పాఠకుడు",
      descEn: "Track sacred Parayana (Ramayana, Mahabharata, 18 Mahapuranas, Agamas), daily contemplation streaks, and saintly biographies.",
      descTa: "இராமாயணம், மகாபாரதம், 18 மகாபுராணங்கள், திருமுறை பாராயணம் & அன்றாட சாதனா முன்னேற்றம்.",
      descHi: "रामायण, महाभारत, 18 महापुराण, आगम पारायण, दैनिक साधना और संत चरित्र प्रगति ट्रैक करें।",
      descTe: "రామాయణం, మహాభారతం, 18 మహాపురాణాలు, ఆగమాల పారాయణం & నిత్య సాధన పురోగతిని ట్రాక్ చేయండి.",
      booksViewHintEn: "Opens directly to Religious & Sacred Books: Supreme Itihasas, 18 Mahapuranas, Agamas & Devotional Canons.",
      booksViewHintTa: "சமய & புனித நூல்கள் முன்னுரிமை: இதிகாசங்கள், 18 மகாபுராணங்கள், ஆகமங்கள் & பக்தி நூல்கள்.",
      booksViewHintHi: "धार्मिक एवं पावन ग्रंथ प्राथमिकता: रामायण, महाभारत, 18 महापुराण, आगम एवं भक्ति शास्त्र।",
      booksViewHintTe: "ధార్మిక & పవిత్ర గ్రంథాలకు ప్రాధాన్యత: ఇతిహాసాలు, 18 మహాపురాణాలు, ఆగమాలు & భక్తి గ్రంథాలు."
    },
    {
      id: "teacher",
      num: 5,
      icon: "ॐ",
      color: "#0D9488",
      bg: "#ECFDF5",
      path: "/teacher/",
      defaultCollection: "indian-boards",
      en: "Teacher / Acharya",
      ta: "ஆசிரியர் / ஆசாரியர்",
      hi: "शिक्षक / आचार्य",
      te: "ఉపాధ్యాయుడు / ఆచార్యుడు",
      taglineEn: "Educator, Class Guide & Mentor",
      taglineTa: "ஆசிரியர் & வகுப்பு வழிகாட்டி",
      taglineHi: "शिक्षक, कक्षा मार्गदर्शक एवं आचार्य",
      taglineTe: "ఉపాధ్యాయుడు & తరగతి మార్గదర్శి",
      descEn: "Manage cohorts, assign Board & Gurukulam chapters, track lessons delivered, and prepare live Q&A reading circles.",
      descTa: "மாணவர் வகுப்புகள், பாடப் பணிகள், கற்பித்த பாடங்கள் & நேரலை கேள்வி–பதில் வகுப்பு பதிவு.",
      descHi: "कक्षा समूह प्रबंधन, बोर्ड एवं गुरुकुल अध्याय कार्य, पढ़ाए गए पाठ और लाइव सत्र प्रगति।",
      descTe: "తరగతి బృందాలు, బోర్డ్ & గురుకుల అధ్యాయాల అసైన్‌మెంట్లు, బోధించిన పాఠాల పురోగతి.",
      booksViewHintEn: "Curates Indian Board Textbooks, K-12 Gurukulam Curriculum & Commentary Reference shelves for teaching.",
      booksViewHintTa: "கற்பித்தலுக்கான இந்திய வாரியப் பாடநூல்கள், K-12 குருகுல நூல்கள் & உரைநூல் அலமாரிகள்.",
      booksViewHintHi: "शिक्षण हेतु भारतीय बोर्ड पाठ्यपुस्तकें, K-12 गुरुकुल ग्रंथ एवं भाष्य संदर्भ अलमारियाँ।",
      booksViewHintTe: "బోధన కోసం భారతీయ బోర్డ్ పుస్తకాలు, K-12 గురుకుల పాఠ్యపుస్తకాలు & వ్యాఖ్యాన అరలు."
    },
    {
      id: "parent",
      num: 6,
      icon: "🏡",
      color: "#BE123C",
      bg: "#FFF1F2",
      path: "/parent/",
      defaultCollection: "vedic-wisdom",
      en: "Parent / Guardian",
      ta: "பெற்றோர்",
      hi: "अभिभावक",
      te: "తల్లిదండ్రులు",
      taglineEn: "Family Guide & Home Storyteller",
      taglineTa: "குடும்ப வழிகாட்டி & இல்லற ஆசிரியர்",
      taglineHi: "परिवार मार्गदर्शक एवं गृह कथावाचक",
      taglineTe: "కుటుంబ మార్గదర్శి & గృహ కథకుడు",
      descEn: "Follow children's reading & school milestones, log family bedtime story circles, and explore calm parenting wisdom.",
      descTa: "குழந்தைகளின் வாசிப்பு & பள்ளி முன்னேற்றம், குடும்பக் கதை நேரங்கள் & பெற்றோர் வழிகாட்டல் பதிவு.",
      descHi: "बच्चों की पठन व विद्यालय प्रगति, पारिवारिक कथा सत्र और शांत अभिभावकत्व मार्गदर्शन ट्रैक करें।",
      descTe: "పిల్లల పఠన & పాఠశాల పురోగతి, కుటుంబ కథా సమయాలు & పెంపకం మార్గదర్శకత్వాన్ని ట్రాక్ చేయండి.",
      booksViewHintEn: "Highlights Kids Picture Books (Ages 4–10), Family Bedtime Epics, Youth Character & Parenting shelves.",
      booksViewHintTa: "குழந்தைகள் படநூல்கள் (4–10), குடும்ப இதிகாசக் கதைகள் & நற்பண்பு நூல்கள் முன்னுரிமை.",
      booksViewHintHi: "बाल चित्र-पुस्तकें (4–10), पारिवारिक महाकाव्य कथाएँ एवं चरित्र-निर्माण अलमारियाँ।",
      booksViewHintTe: "పిల్లల చిత్ర పుస్తకాలు (4–10), కుటుంబ ఇతిహాస కథలు & సత్ప్రవర్తన అరలు."
    },
    {
      id: "counselor",
      num: 7,
      icon: "🌿",
      color: "#047857",
      bg: "#ECFDF5",
      path: "/counselor/",
      defaultCollection: "vedic-wisdom",
      en: "Counselor / Life Guide",
      ta: "வாழ்வியல் ஆலோசகர்",
      hi: "जीवन परामर्शदाता",
      te: "జీవన సలహాదారు",
      taglineEn: "Dharmic Wellness, Habit & Family Mentor",
      taglineTa: "அக நலம், நற்பழக்கம் & குடும்ப வழிகாட்டி",
      taglineHi: "धार्मिक कल्याण, सद्अभ्यास एवं परिवार मार्गदर्शक",
      taglineTe: "ధార్మిక ఆరోగ్యం, సదలవాట్లు & కుటుంబ సలహాదారు",
      descEn: "Track mastery across 108 life-coaching & recovery mini-books, curate seeker reading prescriptions, and maintain L1–L4 care notes.",
      descTa: "108 வாழ்வியல் & மீட்பு சிறுநூல் தேர்ச்சி, பரிந்துரைப் பட்டியல்கள் & L1–L4 வழிகாட்டல் பதிவு.",
      descHi: "108 जीवन-परामर्श व सद्अभ्यास लघु-पुस्तकों की प्रगति, पठन अनुशंसाएँ एवं L1–L4 मार्गदर्शन नोट्स।",
      descTe: "108 జీవన కౌన్సెలింగ్ మినీ-పుస్తకాల పురోగతి, పఠన సూచనలు & L1–L4 మార్గదర్శక నోట్స్.",
      booksViewHintEn: "Focuses on Dharmic Counseling, Emotional Resilience, Ayurveda/Yoga, Thirukkural & Gita Wisdom shelves.",
      booksViewHintTa: "வாழ்வியல் ஆலோசனை, மன உறுதி, ஆயுர்வேதம்/யோகம், திருக்குறள் & கீதை ஞான அலமாரிகள்.",
      booksViewHintHi: "जीवन परामर्श, मानसिक दृढ़ता, आयुर्वेद/योग, तिरुक्कुरल एवं गीता ज्ञान अलमारियाँ।",
      booksViewHintTe: "జీవన కౌన్సెలింగ్, మానసిక స్థైర్యం, ఆయుర్వేదం/యోగం, తిరుక్కురళ్ & గీతా జ్ఞాన అరలు."
    }
  ];

  const ROLE_BY_ID = {};
  SEVEN_ROLES.forEach((r) => { ROLE_BY_ID[r.id] = r; });

  // Strict 3-Collection Book Classifier (ZERO mix-up between Vedic Wisdom, Indian Boards, and Religious Books)
  const RELIGIOUS_KEYS = new Set([
    "15", "16", "19", "20", "23", "28", "29", "46", "47", "53", "54", "59", "60",
    "63", "64", "65", "66", "67", "69", "75", "76",
    "211", "212", "213", "214", "215", "216", "217", "218", "219", "220", "221", "222",
    "223", "224", "225", "226", "227", "228", "229", "230", "231", "232", "233", "234"
  ]);
  const BOARD_BRIDGE_KEYS = new Set(["93", "94"]);

  function classifyBook(b) {
    if (!b) return "vedic-wisdom";
    if (b.collection && COLLECTIONS[b.collection]) return b.collection;
    if (b.isBoardBook || b.boardId) return "indian-boards";
    const key = String(b.key || "").trim();
    const slug = String(b.slug || "").toLowerCase();
    const series = String(b.series || "").toLowerCase();
    if (BOARD_BRIDGE_KEYS.has(key) || slug.startsWith("indian-language-bridge")) {
      return "indian-boards";
    }
    const numKey = parseInt(key, 10);
    if (
      RELIGIOUS_KEYS.has(key) ||
      (!isNaN(numKey) && numKey >= 211 && numKey <= 234) ||
      series.includes("mahapurana") ||
      series.includes("itihasa") ||
      series.includes("purana") ||
      slug.includes("mahapurana") ||
      slug.includes("ramayana") ||
      slug.includes("mahabharata") ||
      slug.includes("harivamsa") ||
      slug.includes("agamaviyal") ||
      slug.includes("periya-puranam")
    ) {
      return "religious-sacred";
    }
    return "vedic-wisdom";
  }

  function loadJson(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch {
      return fallback;
    }
  }
  function saveJson(key, val) {
    try {
      localStorage.setItem(key, JSON.stringify(val));
    } catch {}
  }

  function getStore() {
    const s = loadJson(PROGRESS_KEY, null);
    if (s && typeof s === "object" && s.books) return s;
    return { version: 1, books: {}, stats: { totalMinutes: 0, streakDays: 0, lastActiveDate: "" } };
  }

  function saveStore(store) {
    saveJson(PROGRESS_KEY, store);
    window.dispatchEvent(new CustomEvent("gkd:progress-changed", { detail: store }));
  }

  function updateStreak(store) {
    const today = new Date().toISOString().slice(0, 10);
    const last = store.stats.lastActiveDate || "";
    if (last === today) return;
    if (last) {
      const d1 = new Date(last + "T00:00:00Z");
      const d2 = new Date(today + "T00:00:00Z");
      const diff = Math.round((d2 - d1) / 86400000);
      store.stats.streakDays = diff === 1 ? (store.stats.streakDays || 0) + 1 : 1;
    } else {
      store.stats.streakDays = 1;
    }
    store.stats.lastActiveDate = today;
  }

  function recordProgress(entry) {
    if (!entry || !entry.bookKey) return null;
    const key = String(entry.bookKey);
    const store = getStore();
    const prev = store.books[key] || {};
    const totalCh = Math.max(1, Number(entry.totalChapters || prev.totalChapters || 1));
    const curCh = Math.max(1, Math.min(totalCh, Number(entry.currentChapter || prev.currentChapter || 1)));
    const totalPg = Number(entry.totalPages || prev.totalPages || 0);
    const curPg = Number(entry.currentPage || prev.currentPage || 0);
    let pct = typeof entry.percent === "number"
      ? Math.max(0, Math.min(100, Math.round(entry.percent)))
      : (totalPg > 0 && curPg > 0
        ? Math.min(100, Math.round((curPg / totalPg) * 100))
        : Math.min(100, Math.round((curCh / totalCh) * 100)));
    if (prev.status === "completed") pct = 100;
    const status = prev.status === "completed" || pct >= 100 ? "completed" : "reading";

    const next = {
      ...prev,
      bookKey: key,
      slug: entry.slug || prev.slug || "",
      title: entry.title || prev.title || `Book ${key}`,
      collection: entry.collection || prev.collection || classifyBook({ key, slug: entry.slug || prev.slug }),
      status,
      percent: Math.max(prev.percent || 0, pct),
      currentChapter: curCh,
      totalChapters: totalCh,
      currentPage: curPg,
      totalPages: totalPg,
      url: entry.url || prev.url || "",
      saved: Boolean(prev.saved),
      lastReadAt: new Date().toISOString(),
      opens: (prev.opens || 0) + 1
    };
    store.books[key] = next;
    store.stats.totalMinutes = (store.stats.totalMinutes || 0) + 1;
    updateStreak(store);
    saveStore(store);
    return next;
  }

  function markCompleted(bookKey, meta) {
    const key = String(bookKey);
    const store = getStore();
    const prev = store.books[key] || {};
    store.books[key] = {
      ...prev,
      ...(meta || {}),
      bookKey: key,
      collection: (meta && meta.collection) || prev.collection || classifyBook({ key, slug: (meta && meta.slug) || prev.slug }),
      status: "completed",
      percent: 100,
      completedAt: new Date().toISOString(),
      lastReadAt: new Date().toISOString()
    };
    updateStreak(store);
    saveStore(store);
    return store.books[key];
  }

  function toggleSaved(bookKey, meta) {
    const key = String(bookKey);
    const store = getStore();
    const prev = store.books[key] || { bookKey: key, status: "saved", percent: 0 };
    const nextSaved = !prev.saved;
    store.books[key] = {
      ...prev,
      ...(meta || {}),
      bookKey: key,
      collection: (meta && meta.collection) || prev.collection || classifyBook({ key, slug: (meta && meta.slug) || prev.slug }),
      saved: nextSaved,
      savedAt: nextSaved ? new Date().toISOString() : prev.savedAt
    };
    saveStore(store);
    return nextSaved;
  }

  function getBookProgress(bookKey) {
    const store = getStore();
    return store.books[String(bookKey)] || null;
  }

  function isBookCompleted(bookKey) {
    const p = getBookProgress(bookKey);
    return Boolean(p && (p.status === "completed" || p.percent >= 100));
  }

  function getSummary() {
    const store = getStore();
    const list = Object.values(store.books || {});
    const reading = list.filter((b) => b.status === "reading" && b.percent < 100).sort((a, b) => (b.lastReadAt || "").localeCompare(a.lastReadAt || ""));
    const completed = list.filter((b) => b.status === "completed" || b.percent >= 100).sort((a, b) => (b.completedAt || b.lastReadAt || "").localeCompare(a.completedAt || a.lastReadAt || ""));
    const saved = list.filter((b) => b.saved).sort((a, b) => (b.savedAt || "").localeCompare(a.savedAt || ""));
    const byCollection = { "vedic-wisdom": 0, "indian-boards": 0, "religious-sacred": 0 };
    list.forEach((b) => {
      const c = b.collection || classifyBook({ key: b.bookKey, slug: b.slug });
      if (byCollection[c] != null && (b.status === "reading" || b.status === "completed")) byCollection[c]++;
    });
    return {
      reading,
      completed,
      saved,
      totalStarted: reading.length + completed.length,
      streakDays: (store.stats && store.stats.streakDays) || 0,
      totalMinutes: (store.stats && store.stats.totalMinutes) || 0,
      byCollection
    };
  }

  function getRoleData(roleId) {
    const all = loadJson(ROLE_DATA_KEY, {});
    return all[roleId] || {};
  }

  function saveRoleData(roleId, patch) {
    const all = loadJson(ROLE_DATA_KEY, {});
    all[roleId] = { ...(all[roleId] || {}), ...patch, updatedAt: new Date().toISOString() };
    saveJson(ROLE_DATA_KEY, all);
    window.dispatchEvent(new CustomEvent("gkd:role-data-changed", { detail: { roleId, data: all[roleId] } }));
    return all[roleId];
  }

  function getActiveRole() {
    const urlRole = new URLSearchParams(location.search).get("role");
    if (urlRole && ROLE_BY_ID[urlRole]) return urlRole;
    try {
      const saved = localStorage.getItem(ACTIVE_ROLE_KEY);
      if (saved && ROLE_BY_ID[saved]) return saved;
      const sess = JSON.parse(localStorage.getItem("gkd_auth_session_v1") || "null");
      if (sess && sess.role && ROLE_BY_ID[sess.role]) return sess.role;
    } catch {}
    return "reader";
  }

  function setActiveRole(roleId) {
    if (!ROLE_BY_ID[roleId]) return;
    try {
      localStorage.setItem(ACTIVE_ROLE_KEY, roleId);
      const sess = JSON.parse(localStorage.getItem("gkd_auth_session_v1") || "null");
      if (sess) {
        sess.role = roleId;
        localStorage.setItem("gkd_auth_session_v1", JSON.stringify(sess));
      }
      document.documentElement.dataset.role = roleId;
    } catch {}
    window.dispatchEvent(new CustomEvent("gkd:role-changed", { detail: { role: roleId } }));
  }

  function exportAllProgress() {
    return JSON.stringify({
      exportedAt: new Date().toISOString(),
      source: "https://gurukuladesam.org",
      activeRole: getActiveRole(),
      libraryProgress: getStore(),
      roleTrackers: loadJson(ROLE_DATA_KEY, {})
    }, null, 2);
  }

  function importAllProgress(jsonStr) {
    const parsed = JSON.parse(jsonStr);
    if (parsed && parsed.libraryProgress && parsed.libraryProgress.books) {
      saveStore(parsed.libraryProgress);
    }
    if (parsed && parsed.roleTrackers && typeof parsed.roleTrackers === "object") {
      saveJson(ROLE_DATA_KEY, parsed.roleTrackers);
    }
    if (parsed && parsed.activeRole && ROLE_BY_ID[parsed.activeRole]) {
      setActiveRole(parsed.activeRole);
    }
    return true;
  }

  window.GKD_COLLECTIONS = COLLECTIONS;
  window.GKD_ROLES = {
    list: SEVEN_ROLES,
    byId: ROLE_BY_ID,
    getActive: getActiveRole,
    setActive: setActiveRole,
    getRoleData,
    saveRoleData
  };
  window.GKD_PROGRESS = {
    classifyBook,
    getStore,
    recordProgress,
    markCompleted,
    toggleSaved,
    getBookProgress,
    isBookCompleted,
    getSummary,
    exportAllProgress,
    importAllProgress
  };
})();
