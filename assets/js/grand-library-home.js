/* ==========================================================================
   Guru Kula Desam — Unified Front-Face Engine
   1. Grand Wooden Library Mode (111 Books on 3D Wooden Shelves + Spine Wall,
      10-Sec Family Age Starter, @guru-kula-desam Sacred Media Pavilion)
   2. Netflix-Style Infinite Catalog Mode (Cinematic Billboard, Universal
      Search across Books + Videos + Courses + School Boards, Infinite-Scroll
      Horizontal Swimlanes covering 100% of the entire site)
   3. Universal 86%-Width Near-Fullscreen Stage Popup:
      - Books -> Defaults directly to Live Book Reader Mode (with Web, Audio,
        Video, Chapters & Atlas switcher + "Open Full Book Page" drill-down)
      - Videos / Music / Thala Varalaru / Series -> YouTube-Style Watch
        Theater with scrollable "Up Next" series queue + drill-down
      - Courses / Boards / Portals -> Clean embedded 86% viewer + drill-down
   ========================================================================== */

(function () {
  "use strict";

  const WINGS = [
    {
      id: "kids",
      badge: { en: "Wing 1 · Ages 4–10", ta: "பிரிவு 1 · வயது 4–10", hi: "कक्ष 1 · आयु 4–10", te: "విభాగం 1 · వయస్సు 4–10" },
      title: { en: "Kids & Young Learners Books", ta: "குழந்தைகள் & தொடக்கப் பள்ளி நூல்கள்", hi: "बाल एवं प्राथमिक पुस्तकें", te: "పిల్లలు & ప్రాథమిక పుస్తకాలు" },
      desc: {
        en: "Illustrated picture books, A–Z virtues, letters, numbers, character, karma, dharma & devotion.",
        ta: "படக்கதைப் பாடநூல்கள், அன்பு, எழுத்து, எண், நற்பண்பு, அறம் & பக்திப் பாடங்கள்.",
        hi: "सचित्र कथा पुस्तकें, सद्गुण, अक्षर, संख्या, चरित्र, कर्म, धर्म और भक्ति।",
        te: "సచిత్ర కథా పుస్తకాలు, ప్రేమ, అక్షరాలు, సంఖ్యలు, సత్ప్రవర్తన, ధర్మం & భక్తి."
      },
      keys: new Set(["A", "B", "C", "1", "2", "3", "4", "5", "6", "93", "94"]),
      spinePalette: ["#8B3A1E", "#9C5221", "#6D3B1A", "#2B5B84", "#1F6F54", "#8A4A1C"]
    },
    {
      id: "teens",
      badge: { en: "Wing 2 · Ages 11–18", ta: "பிரிவு 2 · வயது 11–18", hi: "कक्ष 2 · आयु 11–18", te: "విభాగం 2 · వయస్సు 11–18" },
      title: { en: "Teens, Life Skills & Yoga Books", ta: "இளையோர், வாழ்வியல் & யோக நூல்கள்", hi: "किशोर, जीवन-कौशल एवं योग पुस्तकें", te: "కిశోరులు, జీవన నైపుణ్యాలు & యోగ పుస్తకాలు" },
      desc: {
        en: "Art of daily living, honest wealth, emotional joy, truth inquiry, Patanjali yoga, nutrition & applied sciences.",
        ta: "வாழ்வியல் கலை, அறவழிப் பொருள், மன அமைதி, சத்திய ஆய்வு, யோகம் & உணவியல்.",
        hi: "जीवन की कला, धर्मसम्मत अर्थ, आनंद, सत्य-अन्वेषण, योग और सात्त्विक आहार।",
        te: "జీవన కళ, ధర్మబద్ధ సంపద, ఆనందం, సత్య అన్వేషణ, యోగం & ఆహార శాస్త్రం."
      },
      keys: new Set(["7", "8", "9", "10", "11", "12", "22", "38"]),
      spinePalette: ["#1D4E89", "#0F6E52", "#2C5E4F", "#3B4A8C", "#0F766E", "#4A3A7A"]
    },
    {
      id: "epics",
      badge: { en: "Wing 3 · Family Favorites", ta: "பிரிவு 3 · குடும்ப விருப்பம்", hi: "कक्ष 3 · पारिवारिक प्रिय", te: "విభాగం 3 · కుటుంబ ప్రియం" },
      title: { en: "Epics, Saints & Sacred Biographies", ta: "இதிகாசங்கள், புராணங்கள் & மகான்கள் வரலாறு", hi: "महाकाव्य, पुराण एवं संतों की जीवनियाँ", te: "ఇతిహాసాలు, పురాణాలు & మహానుభావుల చరిత్రలు" },
      desc: {
        en: "Ramayana, Mahabharata, Puranas & life stories of Adi Shankaracharya, Maha Periyava, Vallalar, Avvaiyar, Thiruvalluvar & Bharathiyar.",
        ta: "இராமாயணம், மகாபாரதம், புராணங்கள், ஆதி சங்கரர், மகா பெரியவா, வள்ளலார், ஔவையார், திருவள்ளுவர் & பாரதியார்.",
        hi: "रामायण, महाभारत, पुराण तथा आदि शंकराचार्य, महा पेरियावा, वल्लालर, अव्वैयार, तिरुवल्लुवर व भारतियार।",
        te: "రామాయణం, మహాభారతం, పురాణాలు, ఆది శంకరాచార్య, మహా పెరియవా, వల్లలార్, అవ్వయ్యార్ & తిరువళ్లువర్."
      },
      keys: new Set(["15", "16", "23", "46", "47", "53", "68", "73", "99", "100", "101", "102", "103", "104", "105", "106", "107", "108"]),
      spinePalette: ["#7A1F2B", "#8C2F1C", "#5E2346", "#9A4319", "#6B2424", "#4E2A5C"]
    },
    {
      id: "devotion",
      badge: { en: "Wing 4 · Culture & Bhakti", ta: "பிரிவு 4 · பக்தி & கலைகள்", hi: "कक्ष 4 · भक्ति एवं कलाएँ", te: "విభాగం 4 · భక్తి & కళలు" },
      title: { en: "Devotion, Temples & Classical Arts", ta: "பக்தி, ஆலயங்கள் & 64 கலைகள் நூல்கள்", hi: "भक्ति, मंदिर एवं शास्त्रीय कलाएँ", te: "భక్తి, దేవాలయాలు & శాస్త్రీయ కళలు" },
      desc: {
        en: "Sacred music, dance, drama, painting, sculpture, temple architecture, Shaivism, Vaishnavism, Murugan, festivals & Vastu.",
        ta: "இசை, நாட்டியம், நாடகம், ஓவியம், சிற்பம், 28 ஆகமங்கள், சைவம், வைணவம், கௌமாரம், விரதம் & மனையியல்.",
        hi: "संगीत, नृत्य, नाट्य, चित्रकला, शिल्प, मंदिर आगम, शैव, वैष्णव, कौमार, व्रत एवं वास्तु।",
        te: "సంగీతం, నాట్యం, నాటకం, చిత్రలేఖనం, శిల్పం, ఆలయ ఆగమాలు, శైవం, వైష్ణవం, కౌమారం & వాస్తు."
      },
      keys: new Set(["20", "28", "29", "34", "35", "36", "37", "43", "44", "45", "54", "59", "63", "64", "65", "66", "67", "69", "74", "75", "76"]),
      spinePalette: ["#6B1D3A", "#8A4F14", "#4A236B", "#7C2D12", "#1B4965", "#5B2C6F"]
    },
    {
      id: "sciences",
      badge: { en: "Wing 5 · Higher Study", ta: "பிரிவு 5 · அறிவியல் & மரபு", hi: "कक्ष 5 · वैदिक विज्ञान", te: "విభాగం 5 · వైదిక శాస్త్రాలు" },
      title: { en: "Vedic Sciences, Health, Grammar & Heritage", ta: "வேத அறிவியல், மருத்துவம், இலக்கணம் & தத்துவம்", hi: "वैदिक विज्ञान, आयुर्वेद, व्याकरण एवं दर्शन", te: "వైదిక విజ్ఞానం, ఆయుర్వేదం, వ్యాకరణం & తత్వం" },
      desc: {
        en: "Ayurveda, mathematics, astronomy, astrology, Upanishads, Saiva Siddhanta, Tamil grammar, statecraft & philosophy.",
        ta: "மருத்துவம், கணிதம், விண்ணியல், சாதகவியல், உபநிடதங்கள், சித்தாந்தம், ஐந்திலக்கணம் & ஆட்சியியல்.",
        hi: "आयुर्वेद, गणित, खगोलशास्त्र, ज्योतिष, उपनिषद, शैव सिद्धांत, व्याकरण एवं राजनीति शास्त्र।",
        te: "ఆయుర్వేదం, గణితం, ఖగోళశాస్త్రం, జ్యోతిష్యం, ఉపనిషత్తులు, శైవ సిద్ధాంతం, వ్యాకరణం & రాజనీతి."
      },
      keys: new Set(["13", "14", "17", "18", "19", "21", "24", "25", "26", "27", "30", "31", "32", "33", "39", "40", "41", "42", "48", "49", "50", "51", "52", "55", "56", "57", "58", "60", "61", "62", "70", "71", "72", "77", "78", "79"]),
      spinePalette: ["#1E3A5F", "#2D4A3E", "#3D2B56", "#5A3825", "#1F4E5F", "#384B6E"]
    },
    {
      id: "series",
      badge: { en: "Wing 6 · Special Archives", ta: "பிரிவு 6 · சிறப்பு ஆய்வுத் தொடர்", hi: "कक्ष 6 · विशेष शोध संग्रह", te: "విభాగం 6 · ప్రత్యేక పరిశోధన" },
      title: { en: "Vedic Wisdom Series & Special Collections", ta: "வேத ஞானத் தொடர் & சிறப்புத் தொகுப்புகள்", hi: "वैदिक ज्ञान शृंखला एवं विशेष संग्रह", te: "వేద జ్ఞాన శ్రేణి & ప్రత్యేక సంకలనాలు" },
      desc: {
        en: "Deep thematic compendiums: Agamas, Advaita, Thirukkural comparative studies, Arthashastra, Charaka Samhita & modern wisdom.",
        ta: "ஆகமங்கள், அத்வைதம், திருக்குறள் ஒப்பீட்டு ஆய்வு, அர்த்தசாஸ்திரம், சரக சம்ஹிதை & நவீன வாழ்வியல் தொடர்.",
        hi: "आगम, अद्वैत, तिरुक्कुरल तुलनात्मक अध्ययन, अर्थशास्त्र, चरक संहिता एवं आधुनिक जीवन मार्गदर्शन।",
        te: "ఆగమాలు, అద్వైతం, తిరుక్కురళ్ తులనాత్మక అధ్యయనం, అర్థశాస్త్రం, చరక సంహిత & ఆధునిక జ్ఞానం."
      },
      keys: new Set(["80", "81", "82", "83", "84", "85", "86", "87", "88", "89", "90", "91", "92", "95", "96", "97", "98"]),
      spinePalette: ["#2F3E46", "#354F52", "#4A3F55", "#5C3A21", "#283655", "#433A3F"]
    },
    {
      id: "rishis_siddhars",
      badge: { en: "Wing 7 · 40 Sacred Biographies", ta: "பிரிவு 7 · 40 ரிஷிகள் & சித்தர்கள்", hi: "कक्ष 7 · 40 ऋषि व सिद्धर ग्रंथ", te: "విభాగం 7 · 40 ఋషులు & సిద్ధులు" },
      title: { en: "All Rishis, Vedic Rishikas & 18 Tamil Siddhars", ta: "சப்தரிஷிகள், 27 வேத ரிஷிகைகள் & பதினெண் சித்தர்கள்", hi: "सभी ऋषि, 27 वैदिक ऋषिकाएँ एवं 18 तमिल सिद्धर", te: "అన్ని ఋషులు, 27 వైదిక ఋషికలు & 18 తమిళ సిద్ధులు" },
      desc: {
        en: "Individual autobiographies & complete work essences of every Sapta Rishi, Vyasa, Valmiki, Patanjali, 27 Rishikas, Thirumoolar, Bogar, Korakkar, Karuvoorar & all 18 Siddhars.",
        ta: "வசிஷ்டர், விசுவாமித்திரர் முதல் 27 வேத ரிஷிகைகள், திருமூலர், போகர், கோரக்கர், கருவூரார், சிவவாக்கியர் & பட்டினத்தார் வரையிலான 40 தனித்தனி நூல்கள்.",
        hi: "सभी सप्तर्षि, व्यास, वाल्मीकि, पतंजलि, 27 वैदिक ऋषिकाएँ, तिरुमूलर, भोगर एवं सभी 18 सिद्धरों के स्वतंत्र ग्रंथ।",
        te: "సప్తర్షులు, వ్యాస, వాల్మీకి, పతంజలి, 27 వైదిక ఋషికలు, తిరుమూలర్, భోగర్ & 18 తమిళ సిద్ధుల ప్రత్యేక గ్రంథాలు."
      },
      keys: new Set(Array.from({ length: 40 }, (_, i) => String(109 + i))),
      spinePalette: ["#0F766E", "#6D28D9", "#1E40AF", "#047857", "#5B21B6", "#0E7490"]
    },
    {
      id: "mathas_manus_saints",
      badge: { en: "Wing 8 · 58 Sacred Biographies", ta: "பிரிவு 8 · 58 மடங்கள், மனுக்கள் & ஞானியர்", hi: "कक्ष 8 · 58 मठ, मनु व महान संत", te: "విభాగం 8 · 58 మఠాలు, మనువులు & మహానుభావులు" },
      title: { en: "All Indian Mathas, 14 Manus & Great Luminaries", ta: "பாரத மடங்கள், 14 மனுக்கள் & ஆசாரியர்–நாயன்மார்–ஆழ்வார்கள்", hi: "सभी भारतीय मठ, 14 मनु एवं महान आचार्य व संत", te: "భారతీయ మఠాలు, 14 మనువులు & మహా ఆచార్యులు–సంతులు" },
      desc: {
        en: "Sringeri, Kanchi, Tamil Adheenams, Udupi, Mantralayam, all 14 Manus, Manu Neethi Cholan, Ramana, Ramanuja, Madhva, Nalvar, 12 Alwars, Kambar, Vivekananda & Sivananda.",
        ta: "சிருங்கேரி, காஞ்சி, தமிழ் ஆதீனங்கள், உடுப்பி–மந்திராலயம், 14 மனுக்கள், மனுநீதிச் சோழன், ரமணர், இராமானுஜர், நால்வர், 12 ஆழ்வார்கள், கம்பர் & விவேகானந்தர்.",
        hi: "श्रृंगेरी, कांची, तमिल आधीनम, उडुपी, सभी 14 मनु, रमण महर्षि, रामानुज, मध्व, नाल्वर, 12 आझ्वार, कम्बर व विवेकानंद।",
        te: "శృంగేరి, కంచి, తమిళ ఆధీనాలు, ఉడుపి, 14 మనువులు, రమణ, రామానుజ, మధ్వ, నాల్వర్, 12 ఆళ్వార్లు, కంబర్ & వివేకానంద."
      },
      keys: new Set(Array.from({ length: 58 }, (_, i) => String(149 + i))),
      spinePalette: ["#9D174D", "#1D4ED8", "#047857", "#B45309", "#7C2D12", "#312E81"]
    }
  ];

  const SCHOOL_BOARDS = [
    {
      id: "cbse",
      emoji: "📘",
      c1: "#1D4ED8",
      c2: "#0F172A",
      title: { en: "CBSE / NCERT (Classes 1–12)", ta: "சி.பி.எஸ்.இ / NCERT (வகுப்பு 1–12)", hi: "CBSE / NCERT (कक्षा 1–12)", te: "CBSE / NCERT (1–12 తరగతులు)" },
      sub: { en: "Maths, Science, Social & Languages", ta: "கணிதம், அறிவியல், சமூக அறிவியல் & மொழிகள்", hi: "गणित, विज्ञान, सामाजिक व भाषाएँ", te: "గణితం, విజ్ఞానం, సాంఘిక & భాషలు" },
      url: "boards/?board=cbse&class=10"
    },
    {
      id: "tn_samacheer",
      emoji: "🏛️",
      c1: "#B83814",
      c2: "#2A120A",
      title: { en: "Tamil Nadu Samacheer Kalvi", ta: "தமிழ்நாடு சமச்சீர் கல்வி (வகுப்பு 1–12)", hi: "तमिलनाडु समचीर कल्वी (कक्षा 1–12)", te: "తమిళనాడు సమచీర్ కల్వి (1–12)" },
      sub: { en: "Complete TN State Board study guides", ta: "தமிழ்நாடு மாநிலப் பள்ளி முழு வழிகாட்டி", hi: "संपूर्ण तमिलनाडु राज्य बोर्ड गाइड", te: "సంపూర్ణ తమిళనాడు స్టేట్ బోర్డ్ గైడ్" },
      url: "boards/?board=tn_samacheer&class=10"
    },
    {
      id: "icse",
      emoji: "🎓",
      c1: "#6D28D9",
      c2: "#1E1038",
      title: { en: "ICSE / ISC (CISCE) Boards", ta: "ஐ.சி.எஸ்.இ / ஐ.எஸ்.சி (CISCE)", hi: "ICSE / ISC (CISCE) बोर्ड", te: "ICSE / ISC (CISCE) బోర్డులు" },
      sub: { en: "Structured chapter notes & practice", ta: "விரிவான இயல் குறிப்புகள் & பயிற்சி", hi: "विस्तृत अध्याय नोट्स एवं अभ्यास", te: "వివరణాత్మక అధ్యాయ నోట్స్ & అభ్యాసం" },
      url: "boards/?board=icse&class=10"
    },
    {
      id: "south_states",
      emoji: "🌴",
      c1: "#0F6E52",
      c2: "#09251D",
      title: { en: "South Indian State Boards", ta: "தென்னிந்திய மாநில வாரியங்கள்", hi: "दक्षिण भारतीय राज्य बोर्ड", te: "దక్షిణ భారత రాష్ట్ర బోర్డులు" },
      sub: { en: "AP, Telangana, Karnataka & Kerala", ta: "ஆந்திரா, தெலங்கானா, கர்நாடகா & கேரளா", hi: "आंध्र, तेलंगाना, कर्नाटक व केरल", te: "ఆంధ్ర, తెలంగాణ, కర్ణాటక & కేరళ" },
      url: "boards/?board=south_states&class=10"
    },
    {
      id: "pan_india",
      emoji: "🇮🇳",
      c1: "#9A5B13",
      c2: "#261607",
      title: { en: "Pan-India State Boards", ta: "பிற இந்திய மாநில வாரியங்கள்", hi: "अखिल भारतीय राज्य बोर्ड", te: "అఖిల భారత రాష్ట్ర బోర్డులు" },
      sub: { en: "Maharashtra, UP, Gujarat, WB & more", ta: "மகாராஷ்டிரா, உ.பி., குஜராத் & பிற", hi: "महाराष्ट्र, यूपी, गुजरात व अन्य", te: "మహారాష్ట్ర, యూపీ, గుజరాత్ & ఇతరాలు" },
      url: "boards/?board=pan_india&class=10"
    },
    {
      id: "nios",
      emoji: "🌍",
      c1: "#0F766E",
      c2: "#0B2524",
      title: { en: "NIOS & International Bridge", ta: "NIOS & திறந்தநிலை கல்வி", hi: "NIOS एवं अंतरराष्ट्रीय सेतु", te: "NIOS & అంతర్జాతీయ బ్రిడ్జ్" },
      sub: { en: "Open schooling & diaspora bridge", ta: "திறந்தநிலைப் பள்ளி & உலகத் தமிழர் பாலம்", hi: "मुक्त विद्यालय एवं प्रवासी सेतु", te: "ఓపెన్ స్కూలింగ్ & ప్రవాస విద్యార్థుల బ్రిడ్జ్" },
      url: "boards/?board=nios&class=10"
    }
  ];

  const FAMILY_PLANS = {
    kids_4_7: {
      badge: { en: "Ages 4–7 · Little Learner", ta: "வயது 4–7 · மழலையர்", hi: "आयु 4–7 · नन्हा विद्यार्थी", te: "వయస్సు 4–7 · చిన్నారి అభ్యాసకుడు" },
      title: {
        en: "Gentle Storybooks, A–Z Virtues & Good Habits (15 mins/day)",
        ta: "படக்கதை நூல்கள், அன்பு & நற்பழக்கங்கள் (தினமும் 15 நிமிடம்)",
        hi: "सुंदर चित्रकथाएँ, सद्गुण और अच्छी आदतें (रोज़ 15 मिनट)",
        te: "సచిత్ర కథా పుస్తకాలు, ప్రేమ & మంచి అలవాట్లు (రోజుకు 15 నిమిషాలు)"
      },
      desc: {
        en: "Sit together for 15 calm minutes after school or before bedtime. Enjoy colorful flipbook stories, gentle songs, and simple kindness habits.",
        ta: "பள்ளி முடிந்ததும் அல்லது தூங்கும் முன் 15 நிமிடம் ஒன்றாக அமர்ந்து வண்ணப் படக்கதைகள், பாடல்கள் & நற்பழக்கங்களைப் படியுங்கள்.",
        hi: "स्कूल के बाद या सोने से पहले साथ बैठकर 15 मिनट रंगीन चित्रकथाएँ, भजन और अच्छी आदतें सीखें।",
        te: "స్కూల్ తర్వాత లేదా నిద్రకు ముందు 15 నిమిషాలు కలిసి కూర్చుని రంగుల కథలు, పాటలు & మంచి అలవాట్లు నేర్చుకోండి."
      },
      routine: [
        { en: "5 min · Flip through 1 illustrated story page together (Vedic Alphabets or Letters)", ta: "5 நிமிடம் · அறநெறிச்சுவடி அல்லது எழுத்தியல் படக்கதையை ஒன்றாகப் படியுங்கள்", hi: "5 मिनट · नीति वर्णमाला या अक्षर विज्ञान की 1 सचित्र कहानी साथ पढ़ें", te: "5 నిమి · నీతి అక్షరమాల లేదా అక్షర శాస్త్రం నుండి 1 సచిత్ర కథ కలిసి చదవండి" },
        { en: "5 min · Watch 1 short animated lesson with Teacher Lotus", ta: "5 நிமிடம் · ஆசிரியை தாமரையின் எளிய அனிமேஷன் வகுப்பைக் காணுங்கள்", hi: "5 मिनट · आचार्या लोटस का 1 छोटा एनिमेटेड पाठ देखें", te: "5 నిమి · టీచర్ లోటస్ చిన్న యానిమేటెడ్ పాఠం చూడండి" },
        { en: "5 min · Listen to a peaceful morning/evening devotional song", ta: "5 நிமிடம் · அமைதியான பக்திப் பாடலைக் கேளுங்கள்", hi: "5 मिनट · एक शांत भक्ति गीत सुनें", te: "5 నిమి · ప్రశాంతమైన భక్తి పాట వినండి" }
      ],
      bookKeys: ["A", "B", "1"],
      course: {
        slug: "learn-and-earn-respect",
        title: { en: "Learn & Earn Genuine Respect", ta: "மரியாதை கற்று மரியாதை பெறுதல்", hi: "सच्चा सम्मान सीखें और पाएँ", te: "నిజమైన గౌరవం నేర్చుకోండి" },
        sub: { en: "Warm habits of respect for parents, elders & teachers", ta: "பெற்றோர், பெரியோர் & ஆசிரியர் மரியாதை வளர்க்கும் பாடம்", hi: "माता-पिता, बड़ों और शिक्षकों के प्रति स्नेहपूर्ण सम्मान", te: "తల్లిదండ్రులు, పెద్దలు & గురువుల పట్ల గౌరవం" }
      },
      boardUrl: "boards/?board=cbse&class=1",
      boardLabel: { en: "Classes 1–3 School Guides", ta: "வகுப்பு 1–3 பள்ளிப் பாட வழிகாட்டி", hi: "कक्षा 1–3 विद्यालय मार्गदर्शिका", te: "1–3 తరగతుల పాఠశాల గైడ్లు" }
    },
    kids_8_11: {
      badge: { en: "Ages 8–11 · Primary School", ta: "வயது 8–11 · தொடக்கப் பள்ளி", hi: "आयु 8–11 · प्राथमिक विद्यालय", te: "వయస్సు 8–11 · ప్రాథమిక పాఠశాల" },
      title: {
        en: "Focus, Less Screen Time, Character & School Confidence",
        ta: "கவனம், திரைப் பழக்கம் குறைப்பு, நற்பண்பு & பள்ளித் தன்னம்பிக்கை",
        hi: "एकाग्रता, कम स्क्रीन समय, चरित्र और विद्यालय आत्मविश्वास",
        te: "ఏకాగ్రత, తక్కువ స్క్రీన్ సమయం, శీలం & పాఠశాల ఆత్మవిశ్వాసం"
      },
      desc: {
        en: "Perfect for building steady study habits, reducing mobile/gaming pull, learning Ramayana & Karma stories, and getting safe homework help from the AI Teacher.",
        ta: "படிப்பில் கவனம், மொபைல்/கேமிங் ஈர்ப்பைக் குறைத்தல், கன்மம்–அறம் கதைகள் மற்றும் AI ஆசிரியரிடம் பாதுகாப்பாகப் பாட சந்தேகம் கேட்க உதவும்.",
        hi: "पढ़ाई की आदत, मोबाइल/गेमिंग की लत से बचाव, कर्म-धर्म कथाएँ और AI शिक्षक से सुरक्षित होमवर्क सहायता के लिए उत्तम।",
        te: "చదువు అలవాటు, గేమింగ్/మొబైల్ తగ్గింపు, కర్మ-ధర్మ కథలు & AI ఉపాధ్యాయుడి నుండి సురక్షిత హోంవర్క్ సహాయం."
      },
      routine: [
        { en: "6 min · Read 1 lesson from Character, Karma or Dharma with audio read-aloud", ta: "6 நிமிடம் · பண்பியல், கன்மவியல் அல்லது தன்மவியல் 1 பாடம் படியுங்கள்", hi: "6 मिनट · सद्गुण, कर्म या धर्म शास्त्र का 1 पाठ ऑडियो के साथ पढ़ें", te: "6 నిమి · సద్గుణ, కర్మ లేదా ధర్మ శాస్త్రం నుండి 1 పాఠం చదవండి" },
        { en: "5 min · Review school chapter or ask the 24/7 AI Teacher 1 question", ta: "5 நிமிடம் · பள்ளிப் பாடம் பார்க்கவும் அல்லது AI ஆசிரியரிடம் 1 கேள்வி கேட்கவும்", hi: "5 मिनट · स्कूल अध्याय दोहराएँ या AI शिक्षक से 1 प्रश्न पूछें", te: "5 నిమి · స్కూల్ అధ్యాయం చూసి AI ఉపాధ్యాయుడిని 1 ప్రశ్న అడగండి" },
        { en: "4 min · Complete a short reflection & check off today's reading in Student Hub", ta: "4 நிமிடம் · சிறிய வினாடி வினாவை முடித்து இன்றைய படிப்பைக் குறிக்கவும்", hi: "4 मिनट · छोटी प्रश्नोत्तरी पूरी कर आज का अध्ययन चिह्नित करें", te: "4 నిమి · చిన్న క్విజ్ పూర్తి చేసి నేటి అధ్యయనాన్ని గుర్తించండి" }
      ],
      bookKeys: ["1", "3", "6"],
      course: {
        slug: "reduce-gaming-addiction",
        title: { en: "Gaming & Short-Video Balance", ta: "விளையாட்டு & திரைப் பழக்கச் சமநிலை", hi: "गेमिंग और शॉर्ट-वीडियो संतुलन", te: "గేమింగ్ & షార్ట్-వీడియో సమతుల్యత" },
        sub: { en: "Friendly 6-session guide to reclaim deep focus without fights", ta: "சண்டையின்றி ஆழ்ந்த கவனத்தை மீட்கும் 6 எளிய அமர்வுகள்", hi: "बिना तकरार गहरी एकाग्रता लौटाने के 6 सरल सत्र", te: "గొడవ లేకుండా లోతైన ఏకాగ్రత తిరిగి పొందే 6 సెషన్లు" }
      },
      boardUrl: "boards/?board=cbse&class=5",
      boardLabel: { en: "Classes 4–6 CBSE / Samacheer Guides", ta: "வகுப்பு 4–6 CBSE / சமச்சீர் வழிகாட்டி", hi: "कक्षा 4–6 CBSE / राज्य बोर्ड गाइड", te: "4–6 తరగతుల CBSE / స్టేట్ బోర్డ్ గైడ్లు" }
    },
    teens_12_15: {
      badge: { en: "Ages 12–15 · Middle & High School", ta: "வயது 12–15 · நடுநிலை & மேல்நிலை", hi: "आयु 12–15 · माध्यमिक विद्यार्थी", te: "వయస్సు 12–15 · మాధ్యమిక విద్యార్థి" },
      title: {
        en: "Exam Calm, Deep Memory, Yoga & Board Study Mastery",
        ta: "தேர்வு அமைதி, நினைவாற்றல், யோகம் & பள்ளிப் பாடத் தேர்ச்சி",
        hi: "परीक्षा शांति, गहन स्मृति, योग और बोर्ड परीक्षा तैयारी",
        te: "పరీక్ష ప్రశాంతత, జ్ఞాపకశక్తి, యోగం & బోర్డు పరీక్షల సిద్ధత"
      },
      desc: {
        en: "Helps teenagers stay calm under exam pressure, build real self-confidence, handle peer pressure, and use Indian school board study guides alongside life-skills books.",
        ta: "தேர்வு பயம் நீக்கித் தன்னம்பிக்கை வளர்க்க, நண்பர் அழுத்தத்தைச் சமாளிக்க, மற்றும் வகுப்பு 7–10 பள்ளிப் பாட வழிகாட்டிகளுடன் கற்க உதவும்.",
        hi: "परीक्षा तनाव कम करने, आत्मविश्वास बढ़ाने और कक्षा 7–10 के बोर्ड अध्ययन गाइड के साथ जीवन-कौशल सीखने में सहायक।",
        te: "పరీక్ష ఒత్తిడి తగ్గించి ఆత్మవిశ్వాసం పెంచడానికి మరియు 7–10 తరగతుల బోర్డు గైడ్లతో జీవన నైపుణ్యాలు నేర్చుకోవడానికి."
      },
      routine: [
        { en: "6 min · Read Art of Living, Science of Yoga or Economics & Prosperity", ta: "6 நிமிடம் · வாழ்வியல், யோகவியல் அல்லது பொருளியல் 1 இயல் படியுங்கள்", hi: "6 मिनट · जीवन-कला, योग या अर्थशास्त्र का 1 पाठ पढ़ें", te: "6 నిమి · జీవన కళ, యోగ లేదా అర్థశాస్త్రం 1 పాఠం చదవండి" },
        { en: "5 min · Practice 1 Exam Calm / Deep Focus exercise", ta: "5 நிமிடம் · தேர்வு அமைதி & கவனப் பயிற்சியைச் செய்யுங்கள்", hi: "5 मिनट · परीक्षा शांति और एकाग्रता अभ्यास करें", te: "5 నిమి · పరీక్ష ప్రశాంతత & ఏకాగ్రత అభ్యాసం చేయండి" },
        { en: "5 min · Revise Classes 7–10 CBSE / Samacheer / ICSE chapters", ta: "5 நிமிடம் · வகுப்பு 7–10 பள்ளி வாரியப் பாடங்களைத் திருப்புங்கள்", hi: "5 मिनट · कक्षा 7–10 बोर्ड अध्याय दोहराएँ", te: "5 నిమి · 7–10 తరగతుల బోర్డు అధ్యాయాలు రివైజ్ చేయండి" }
      ],
      bookKeys: ["7", "12", "8"],
      course: {
        slug: "overcome-exam-anxiety",
        title: { en: "Overcoming Exam & Study Anxiety", ta: "தேர்வு பயம் & மன அழுத்தம் வெல்லல்", hi: "परीक्षा और अध्ययन तनाव पर विजय", te: "పరీక్ష & చదువు ఆందోళనను జయించండి" },
        sub: { en: "Practical breathing, memory & calm routines before tests", ta: "தேர்வுக்கு முன் அமைதியான மனம் & நினைவாற்றல் பயிற்சிகள்", hi: "परीक्षा से पहले शांत मन व स्मरणशक्ति के व्यावहारिक उपाय", te: "పరీక్షల ముందు ప్రశాంత మనస్సు & జ్ఞాపకశక్తి పద్ధతులు" }
      },
      boardUrl: "boards/?board=cbse&class=10",
      boardLabel: { en: "Classes 7–10 Board Study Guides", ta: "வகுப்பு 7–10 பள்ளி வாரிய வழிகாட்டி", hi: "कक्षा 7–10 बोर्ड अध्ययन गाइड", te: "7–10 తరగతుల బోర్డు అధ్యయన గైడ్లు" }
    },
    youth_16_22: {
      badge: { en: "Ages 16–22 · Senior School & College", ta: "வயது 16–22 · மேல்நிலை & கல்லூரி", hi: "आयु 16–22 · उच्च विद्यालय एवं कॉलेज", te: "వయస్సు 16–22 · ఇంటర్ & కాలేజ్" },
      title: {
        en: "Career Clarity, Unshakeable Focus, Epics & Inner Strength",
        ta: "தொழில் தெளிவு, ஆழ்ந்த கவனம், இதிகாசங்கள் & மன உறுதி",
        hi: "करियर स्पष्टता, अडिग एकाग्रता, महाकाव्य और आत्मबल",
        te: "కెరీర్ స్పష్టత, అచంచల ఏకాగ్రత, ఇతిహాసాలు & మనోబలం"
      },
      desc: {
        en: "Navigate career choices without anxiety, explore Ramayana, Mahabharata, Upanishads & Chanakya strategy, and master study discipline.",
        ta: "தொழில் குழப்பம் நீக்கி, இராமாயணம், மகாபாரதம், உபநிடதங்கள் & சாணக்கிய நீதி வழி ஆழ்ந்த தெளிவும் மன உறுதியும் பெறுங்கள்.",
        hi: "करियर की उलझन दूर करें, रामायण, महाभारत, उपनिषद और चाणक्य नीति से स्पष्टता व आत्मबल पाएँ।",
        te: "కెరీర్ గందరగోళం తొలగించి, రామాయణం, మహాభారతం, ఉపనిషత్తులు & చాణక్య నీతితో స్పష్టత పొందండి."
      },
      routine: [
        { en: "8 min · Dive into Supreme Wisdom, Ramayana or Mahabharata", ta: "8 நிமிடம் · ஞானவியல், இராமாயணவியல் அல்லது பாரதவியல் படியுங்கள்", hi: "8 मिनट · ज्ञान शास्त्र, रामायण या महाभारत पढ़ें", te: "8 నిమి · జ్ఞాన శాస్త్రం, రామాయణం లేదా మహాభారతం చదవండి" },
        { en: "5 min · Explore 1 session of Study Focus or Career Clarity", ta: "5 நிமிடம் · கவன ஒழுக்கம் அல்லது தொழில் தெளிவுப் பாடம் பாருங்கள்", hi: "5 मिनट · एकाग्रता या करियर स्पष्टता का 1 सत्र देखें", te: "5 నిమి · ఏకాగ్రత లేదా కెరీర్ స్పష్టత 1 సెషన్ చూడండి" },
        { en: "4 min · Use the Inner Sanctuary 60-Second Calm Reset before studying", ta: "4 நிமிடம் · படிப்புக்கு முன் 60-விநாடி அமைதிப் பயிற்சி செய்யுங்கள்", hi: "4 मिनट · पढ़ाई से पहले 60-सेकंड शांति अभ्यास करें", te: "4 నిమి · చదువుకు ముందు 60-సెకన్ల ప్రశాంతత అభ్యాసం చేయండి" }
      ],
      bookKeys: ["11", "15", "16"],
      course: {
        slug: "study-focus-discipline",
        title: { en: "Unshakeable Focus & Study Discipline", ta: "ஆழ்ந்த கவனமும் படிப்பு ஒழுக்கமும்", hi: "अडिग एकाग्रता एवं अध्ययन अनुशासन", te: "అచంచల ఏకాగ్రత & అధ్యయన క్రమశిక్షణ" },
        sub: { en: "Beat procrastination & build calm daily momentum", ta: "தள்ளிப்போடுதலை வென்று நிலையான முன்னேற்றம் காணுங்கள்", hi: "टालमटोल छोड़कर शांत दैनिक गति बनाएँ", te: "వాయిదా వేయడం మాని ప్రశాంత దైనందిన వేగం పెంచుకోండి" }
      },
      boardUrl: "boards/?board=cbse&class=12",
      boardLabel: { en: "Classes 11–12 & University Books", ta: "வகுப்பு 11–12 & கல்லூரி நூல்கள்", hi: "कक्षा 11–12 और विश्वविद्यालय पुस्तकें", te: "11–12 తరగతులు & యూనివర్సిటీ పుస్తకాలు" }
    },
    parents_family: {
      badge: { en: "Parents & Adults · Home Peace", ta: "பெற்றோர் & குடும்பம் · இல்லற அமைதி", hi: "अभिभावक एवं परिवार · गृह शांति", te: "తల్లిదండ్రులు & కుటుంబం · గృహ శాంతి" },
      title: {
        en: "Peaceful Parenting, Family Harmony, Saints & Morning Devotion",
        ta: "அமைதியான பெற்றோரியல், குடும்ப ஒற்றுமை, மகான்கள் & காலை வழிபாடு",
        hi: "शांत अभिभावकत्व, पारिवारिक सद्भाव, संत जीवनियाँ और प्रातः भक्ति",
        te: "ప్రశాంత పెంపకం, కుటుంబ సామరస్యం, మహానుభావులు & ఉదయపు భక్తి"
      },
      desc: {
        en: "Made for mothers, fathers, and elders: read sacred biographies, explore practical family & parenting guidance, track your child's progress, and play peaceful morning pooja music.",
        ta: "பெற்றோர் மற்றும் பெரியோருக்காக: மகான்கள் வரலாறு, இல்லற & பெற்றோர் வழிகாட்டல், உங்கள் குழந்தையின் முன்னேற்றம் மற்றும் காலை பக்தி இசை அனைத்தும் ஒரே இடத்தில்.",
        hi: "माता-पिता व बड़ों के लिए: संतों की जीवनियाँ, व्यावहारिक पारिवारिक मार्गदर्शन, बच्चे की प्रगति और प्रातःकालीन भक्ति संगीत।",
        te: "తల్లిదండ్రులు & పెద్దల కోసం: మహానుభావుల చరిత్రలు, కుటుంబ మార్గదర్శనం, పిల్లల పురోగతి & ఉదయపు భక్తి సంగీతం."
      },
      routine: [
        { en: "5 min · Play Morning Pooja songs or 1 Temple History (Thala Varalaru) while starting the day", ta: "5 நிமிடம் · காலை பக்திப் பாடல்கள் அல்லது 1 கோயில் தல வரலாறு கேளுங்கள்", hi: "5 मिनट · दिन की शुरुआत भक्ति गीत या 1 मंदिर कथा के साथ करें", te: "5 నిమి · ఉదయపు భక్తి పాటలు లేదా 1 ఆలయ స్థల పురాణం వినండి" },
        { en: "6 min · Read Kanchi Maha Periyava, Vallalar, or Mindful Parenting notes", ta: "6 நிமிடம் · காஞ்சி மகா பெரியவா, வள்ளலார் அல்லது பெற்றோர் வழிகாட்டி படியுங்கள்", hi: "6 मिनट · कांची महा पेरियावा, वल्लालर या अभिभावक मार्गदर्शन पढ़ें", te: "6 నిమి · కంచి మహా పెరియవా, వల్లలార్ లేదా పేరెంటింగ్ మార్గదర్శి చదవండి" },
        { en: "4 min · Check your child's reading stars & Q&A log in the Parent Console", ta: "4 நிமிடம் · பெற்றோர் பகுதியில் உங்கள் குழந்தையின் கற்றலைப் பாருங்கள்", hi: "4 मिनट · अभिभावक कक्ष में अपने बच्चे की प्रगति देखें", te: "4 నిమి · పేరెంట్ కన్సోల్‌లో మీ పిల్లల ప్రగతిని చూడండి" }
      ],
      bookKeys: ["100", "101", "106"],
      course: {
        slug: "mindful-vedic-parenting",
        title: { en: "Mindful Vedic Parenting & Calm Home", ta: "அமைதியான பெற்றோரியல் & இனிய இல்லம்", hi: "सचेत वैदिक अभिभावकत्व और शांत घर", te: "ప్రశాంత వైదిక పెంపకం & సుఖమయ ఇల్లు" },
        sub: { en: "Guide children with warmth instead of shouting or guilt", ta: "கோபமின்றி அன்புடன் குழந்தைகளை வழிநடத்தும் நடைமுறை வழிகள்", hi: "क्रोध के बिना स्नेहपूर्वक बच्चों का मार्गदर्शन करने के उपाय", te: "కోపం లేకుండా ప్రేమతో పిల్లలను నడిపించే ఆచరణాత్మక మార్గాలు" }
      },
      boardUrl: "parent/",
      boardLabel: { en: "Open Parent Family Console", ta: "பெற்றோர் குடும்பப் பகுதியைத் திற", hi: "अभिभावक परिवार कक्ष खोलें", te: "పేరెంట్ ఫ్యామిలీ కన్సోల్ తెరవండి" }
    }
  };

  function getLang() {
    const l = document.documentElement.dataset.lang || "en";
    return (l === "ta" || l === "hi" || l === "te") ? l : "en";
  }

  function tObj(obj) {
    if (!obj) return "";
    if (typeof obj === "string") return obj;
    const l = getLang();
    return obj[l] || obj.en || "";
  }

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmtDur(sec) {
    const n = parseInt(sec, 10);
    if (!n || n <= 0) return "";
    const h = Math.floor(n / 3600);
    const m = Math.floor((n % 3600) / 60);
    const s = n % 60;
    if (h > 0) return `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
    return `${m}:${String(s).padStart(2, "0")}`;
  }

  function bookTitle(b) {
    const l = getLang();
    if (l === "ta") return b.title_ta || b.title_en;
    if (l === "hi") return b.title_hi || b.title_en;
    if (l === "te") return b.title_te || b.title_en;
    return b.title_en;
  }

  function courseTitle(c) {
    const l = getLang();
    if (l === "ta") return c.title_ta || c.title_en;
    if (l === "hi") return c.title_hi || c.title_en;
    if (l === "te") return c.title_te || c.title_en;
    return c.title_en;
  }

  function courseCat(c) {
    const l = getLang();
    if (l === "ta") return c.category_ta || c.category || "";
    if (l === "hi") return c.category_hi || c.category || "";
    if (l === "te") return c.category_te || c.category || "";
    return c.category || "";
  }

  function bookCover(b, root) {
    const l = getLang();
    const cov = (b.cov && (b.cov[l] || b.cov.en)) || "";
    return cov ? `${root}/${cov}` : `${root}/assets/logo.png`;
  }

  function assignWing(b) {
    const k = String(b.key);
    for (const w of WINGS) {
      if (w.keys.has(k)) return w.id;
    }
    const num = parseInt(k, 10);
    if (!isNaN(num) && num >= 99) return "epics";
    return "series";
  }

  function shortPlLabel(title) {
    return String(title || "").split("|")[0].trim().slice(0, 42);
  }

  function withEmbedParam(url) {
    if (!url) return url;
    if (url.includes("embed=1")) return url;
    return url.includes("?") ? `${url}&embed=1` : `${url}?embed=1`;
  }

  const UI = {
    allWings: { en: "All Books (8 Wings)", ta: "அனைத்து நூல்களும் (8 பிரிவுகள்)", hi: "सभी पुस्तकें (8 कक्ष)", te: "మొత్తం పుస్తకాలు (8 విభాగాలు)" },
    expandShelf: { en: "Show All on Shelf ↓", ta: "அனைத்து நூல்களையும் விரிக்க ↓", hi: "सभी पुस्तकें खोलें ↓", te: "అన్ని పుస్తకాలు చూపించు ↓" },
    collapseShelf: { en: "Compact Row ↑", ta: "சுருக்குக ↑", hi: "संक्षिप्त पंक्ति ↑", te: "కుదించు ↑" },
    booksWord: { en: "Books", ta: "நூல்கள்", hi: "पुस्तकें", te: "పుస్తకాలు" },
    chaptersWord: { en: "Ch", ta: "இயல்", hi: "अध्याय", te: "అధ్యాయాలు" },
    noMatches: {
      en: "No matches found. Try searching 'Ramayana', 'Yoga', 'Murugan', 'Chidambaram', 'Exam', 'Parenting', or clear the filter.",
      ta: "தேடியது கிடைக்கவில்லை. 'இராமாயணம்', 'யோகம்', 'முருகன்', 'சிதம்பரம்', 'தேர்வு' எனத் தேடிப் பாருங்கள்.",
      hi: "कोई परिणाम नहीं मिला। 'रामायण', 'योग', 'मुरुगन', 'परीक्षा' या 'अभिभावक' खोजें।",
      te: "ఫలితాలు లేవు. 'రామాయణం', 'యోగం', 'మురుగన్', 'పరీక్ష' అని వెతకండి."
    },
    readNow: { en: "📖 Read Book", ta: "📖 புத்தகம் படிக்க", hi: "📖 पुस्तक पढ़ें", te: "📖 పుస్తకం చదవండి" },
    watchNow: { en: "▶ Watch Now", ta: "▶ காண்க", hi: "▶ अभी देखें", te: "▶ ఇప్పుడే చూడండి" },
    openCourse: { en: "🪷 Open Course", ta: "🪷 பாடம் திற", hi: "🪷 पाठ्यक्रम खोलें", te: "🪷 కోర్సు తెరవండి" },
    openGuide: { en: "🏫 Open Guide", ta: "🏫 வழிகாட்டி திற", hi: "🏫 गाइड खोलें", te: "🏫 గైడ్ తెరవండి" },
    openOriginal: { en: "Open Original Page ↗", ta: "முழுப் பக்கம் திற ↗", hi: "मूल पृष्ठ खोलें ↗", te: "పూర్తి పేజీ తెరవండి ↗" },
    openBookPage: { en: "Full Book Page ↗", ta: "முழு நூல் பக்கம் ↗", hi: "पूर्ण पुस्तक पृष्ठ ↗", te: "పూర్తి పుస్తక పేజీ ↗" },
    openVideosPage: { en: "Full Video Theater ↗", ta: "முழு காணொளி அரங்கம் ↗", hi: "पूर्ण वीडियो थियेटर ↗", te: "పూర్తి వీడియో థియేటర్ ↗" },
    openAudioPage: { en: "Music Sanctuary ↗", ta: "பக்தி இசை ஆலயம் ↗", hi: "भक्ति संगीत शाला ↗", te: "భక్తి సంగీత నిలయం ↗" },
    openNow: { en: "Read in 86% Reader →", ta: "புத்தகம் படிக்க →", hi: "रीडर में पढ़ें →", te: "రీడర్‌లో చదవండి →" },
    recommendedBooks: { en: "3 Starter Books (Click to Open Book Reader Immediately)", ta: "இப்போதே திறந்து படிக்க 3 தொடக்க நூல்கள்", hi: "अभी पढ़ने योग्य 3 आरंभिक पुस्तकें", te: "ఇప్పుడే చదవడానికి 3 ప్రారంభ పుస్తకాలు" },
    recommendedCourse: { en: "Helpful Guidance Course", ta: "உதவும் வழித்துணைப் பாடம்", hi: "उपयोगी मार्गदर्शन पाठ्यक्रम", te: "ఉపయోగకరమైన మార్గదర్శక కోర్సు" },
    schoolSupport: { en: "School & Family Portal", ta: "பள்ளி & குடும்பப் பகுதி", hi: "विद्यालय एवं परिवार कक्ष", te: "పాఠశాల & కుటుంబ వేదిక" },
    enrollCta: { en: "Open School Division →", ta: "பள்ளிப் பிரிவைத் திற →", hi: "विद्यालय विभाग खोलें →", te: "పాఠశాల విభాగం తెరవండి →" },
    quizCta: { en: "Take 90-Sec Placement Quiz", ta: "90-விநாடி திறன் மதிப்பீடு", hi: "90-सेकंड स्तर मूल्यांकन", te: "90-సెకన్ల స్థాయి అంచనా" },
    sampleClassCta: { en: "▶ Watch 6-Min Sample Class", ta: "▶ 6-நிமிட மாதிரி வகுப்பு காண்க", hi: "▶ 6-मिनट नमूना कक्षा देखें", te: "▶ 6-నిమి నమూనా తరగతి చూడండి" },
    allInTab: { en: "Featured Mix", ta: "சிறப்புத் தொகுப்பு", hi: "प्रमुख चयन", te: "ప్రత్యేక ఎంపిక" },
    loadMoreVideos: { en: "Load More Videos", ta: "மேலும் காணொளிகள் காண்க", hi: "और वीडियो देखें", te: "మరిన్ని వీడియోలు చూడండి" },
    prevEp: { en: "← Previous", ta: "← முந்தையது", hi: "← पिछला", te: "← మునుపటిది" },
    nextEp: { en: "Next Episode →", ta: "அடுத்த காணொளி →", hi: "अगला वीडियो →", te: "తదుపరి వీడియో →" },
    openYoutube: { en: "Watch on YouTube ↗", ta: "YouTube-இல் காண்க ↗", hi: "YouTube पर देखें ↗", te: "YouTube లో చూడండి ↗" },
    upNext: { en: "Up Next in This Series", ta: "இந்தத் தொடரின் அடுத்த காணொளிகள்", hi: "इस शृंखला के अगले वीडियो", te: "ఈ సిరీస్‌లో తదుపరి వీడియోలు" },
    videosCount: { en: "videos", ta: "காணொளிகள்", hi: "वीडियो", te: "వీడియోలు" },
    drillPage: { en: "Open Full Section ↗", ta: "முழுப் பிரிவு திற ↗", hi: "पूरा विभाग खोलें ↗", te: "పూర్తి విభాగం తెరవండి ↗" },
    tabBook: { en: "📖 Book Reader", ta: "📖 புத்தக வாசிப்பு", hi: "📖 बुक रीडर", te: "📖 బుక్ రీడర్" },
    tabWeb: { en: "🌐 Web View", ta: "🌐 வலை வாசிப்பு", hi: "🌐 वेब व्यू", te: "🌐 వెబ్ వ్యూ" },
    tabAudio: { en: "🎧 Audio", ta: "🎧 ஒலி", hi: "🎧 ऑडियो", te: "🎧 ఆడియో" },
    tabVideo: { en: "🎬 Video", ta: "🎬 காணொளி", hi: "🎬 वीडियो", te: "🎬 వీడియో" },
    tabAtlas: { en: "📄 Chapters & Atlas", ta: "📄 இயல் & வரைபடம்", hi: "📄 अध्याय व मानचित्र", te: "📄 అధ్యాయాలు & అట్లాస్" },
    downloadBook: { en: "⬇ Download", ta: "⬇ பதிவிறக்கம்", hi: "⬇ डाउनलोड", te: "⬇ డౌన్‌లోడ్" }
  };

  async function initGrandLibraryHome() {
    const rootShell = document.getElementById("gklFrontRoot");
    if (!rootShell) return;
    if (rootShell.dataset.gklBound === "1") return;
    rootShell.dataset.gklBound = "1";

    const root = (window.VWA_ROOT || ".").replace(/\/+$/, "");

    // Determine initial front mode: default is always "netflix"
    const urlParams = new URLSearchParams(window.location.search);
    const paramMode = urlParams.get("mode");
    const defaultMode = rootShell.dataset.defaultMode || "netflix";
    let activeFrontMode = (paramMode === "netflix" || paramMode === "library")
      ? paramMode
      : defaultMode;
    if (!document.getElementById("gklLibraryPane")) {
      activeFrontMode = "netflix";
    }
    const initialQuery = (urlParams.get("q") || "").trim();

    // Shared Data State
    let allBooks = [];
    let bookByKey = new Map();
    let mediaData = null;
    let allCourses = [];
    let courseById = new Map();

    // Library View State
    let activeWing = "all";
    let shelfViewMode = "shelf"; // "shelf" | "spine"
    let libSearchQuery = "";
    let expandedWings = new Set();
    let activeFamilyKey = "kids_8_11";
    let activeMediaTab = "music";
    let activePlaylistId = "ALL";
    let mediaShownCount = 12;

    // Netflix View State
    let nfActiveCat = "all";
    let nfSearchQuery = initialQuery;
    let nfSpotlightIdx = 0;
    let nfBuiltRows = [];
    let nfRenderedRows = 0;
    const NF_BATCH = 6;
    const NF_RECENT_KEY = "gkd_nf_recent_v1";

    function loadRecentItems() {
      try {
        const raw = localStorage.getItem(NF_RECENT_KEY);
        const arr = raw ? JSON.parse(raw) : [];
        return Array.isArray(arr) ? arr : [];
      } catch {
        return [];
      }
    }

    function recordRecentItem(entry) {
      if (!entry || !entry.id) return;
      try {
        const prev = loadRecentItems().filter((x) => x && x.id !== entry.id);
        prev.unshift({ ...entry, ts: Date.now() });
        localStorage.setItem(NF_RECENT_KEY, JSON.stringify(prev.slice(0, 12)));
      } catch {}
    }

    // DOM Refs — Mode Switcher
    const modeBtns = Array.from(document.querySelectorAll("[data-gkl-front-mode]"));
    const paneLibrary = document.getElementById("gklLibraryPane");
    const paneNetflix = document.getElementById("gklNetflixPane");

    // DOM Refs — Library View
    const libraryMount = document.getElementById("gklBookcaseMount");
    const wingTabsEl = document.getElementById("gklWingTabs");
    const libSearchInput = document.getElementById("gklLibrarySearch");
    const libSearchClear = document.getElementById("gklSearchClear");
    const shelfViewBtns = Array.from(document.querySelectorAll("[data-gkl-view]"));
    const libraryCountEl = document.getElementById("gklLibraryCount");
    const starterMount = document.getElementById("gklStarterMount");
    const agePills = Array.from(document.querySelectorAll("[data-gkl-age]"));
    const mediaTabs = Array.from(document.querySelectorAll("[data-gkl-media-tab]"));
    const subPlBar = document.getElementById("gklSubPlaylistBar");
    const videoGrid = document.getElementById("gklVideoGrid");
    const mediaMoreBtn = document.getElementById("gklMediaMoreBtn");
    const mediaStatusEl = document.getElementById("gklMediaStatus");

    // DOM Refs — Netflix View
    const nfBillboardBg = document.getElementById("gklNfBillboardBg");
    const nfBillboardInfo = document.getElementById("gklNfBillboardInfo");
    const nfSpotlights = document.getElementById("gklNfSpotlights");
    const nfSearchInput = document.getElementById("gklNfSearch");
    const nfSearchClear = document.getElementById("gklNfSearchClear");
    const nfCatBtns = Array.from(document.querySelectorAll("[data-gkl-nf-cat]"));
    const nfRowsMount = document.getElementById("gklNfRowsMount");
    const nfSentinel = document.getElementById("gklNfSentinel");

    // DOM Refs — Universal 86% Stage Popup
    const stageBackdrop = document.getElementById("gklStageBackdrop");
    const stageKind = document.getElementById("gklStageKind");
    const stageTitle = document.getElementById("gklStageTitle");
    const stageTabs = document.getElementById("gklStageTabs");
    const stageDrill = document.getElementById("gklStageDrill");
    const stageClose = document.getElementById("gklStageClose");
    const stageBody = document.getElementById("gklStageBody");
    const stageRight = stageDrill ? stageDrill.parentElement : null;

    function setStageDownloadButton(bookKey, iconOnly) {
      if (!stageRight) return;
      const existing = stageRight.querySelector("#gklStageDlBtn");
      if (existing) existing.remove();
      if (!bookKey) return;
      const dlBtn = document.createElement("button");
      dlBtn.type = "button";
      dlBtn.id = "gklStageDlBtn";
      dlBtn.className = iconOnly ? "gkl-stage-icon-btn" : "gkl-stage-dl-btn";
      dlBtn.setAttribute("data-gkd-dl-trigger", "1");
      const dlLabel = tObj(UI.downloadBook);
      dlBtn.title = dlLabel;
      dlBtn.setAttribute("aria-label", dlLabel);
      dlBtn.textContent = iconOnly ? "⬇" : dlLabel;
      dlBtn.addEventListener("click", (ev) => {
        ev.stopPropagation();
        if (window.GkdBookDownload && window.GkdBookDownload.openMenu) {
          window.GkdBookDownload.openMenu(bookKey, dlBtn);
        }
      });
      stageRight.insertBefore(dlBtn, stageDrill || stageClose);
    }

    // ------------------------------------------------------------------
    // 1. UNIVERSAL 86% NEAR-FULLSCREEN POPUP STAGE ENGINE
    // ------------------------------------------------------------------
    function closeStage() {
      if (!stageBackdrop) return;
      stageBackdrop.classList.remove("open", "is-book-fullscreen", "is-book-minimal");
      if (stageBody) stageBody.innerHTML = "";
      document.body.style.overflow = "";
    }

    function openStageChrome(kindLabel, titleText, drillUrl, drillText, tabsHtml, downloadBookKey, isMinimalBook) {
      if (!stageBackdrop || !stageBody) return;
      setStageDownloadButton(downloadBookKey || "", Boolean(isMinimalBook));
      if (stageKind) {
        stageKind.textContent = kindLabel;
        stageKind.style.display = kindLabel ? "" : "none";
      }
      if (stageTitle) stageTitle.textContent = titleText;
      if (stageTabs) {
        if (tabsHtml) {
          stageTabs.innerHTML = tabsHtml;
          stageTabs.style.display = "inline-flex";
        } else {
          stageTabs.innerHTML = "";
          stageTabs.style.display = "none";
        }
      }
      if (stageDrill) {
        if (drillUrl) {
          stageDrill.href = drillUrl;
          stageDrill.textContent = drillText || tObj(UI.openOriginal);
          stageDrill.style.display = "inline-flex";
        } else {
          stageDrill.style.display = "none";
        }
      }
      stageBackdrop.classList.add("open");
      document.body.style.overflow = "hidden";
    }

    // 1A. BOOK -> PURE ZERO-IFRAME FLOATING 3D BOOK OVERLAY (ZERO WRAPPER, ZERO WHITE BOX)
    function openBookStage(b, initialMode) {
      if (!b) return;
      const mode = initialMode || "book";
      if (mode === "book" && typeof window.GKD_OPEN_FLOATING_BOOK === "function") {
        const title = bookTitle(b);
        recordRecentItem({ id: `book:${b.key}`, kind: "book", bookKey: String(b.key), title, img: bookCover(b, root) });
        window.GKD_OPEN_FLOATING_BOOK(b);
        return;
      }
      const keyEnc = encodeURIComponent(b.key);
      const slugEnc = encodeURIComponent(b.slug);
      const title = bookTitle(b);
      recordRecentItem({ id: `book:${b.key}`, kind: "book", bookKey: String(b.key), title, img: bookCover(b, root) });

      const getEmbedSrc = (m) => {
        if (m === "atlas") return `${root}/books/${slugEnc}/?embed=1&v=41`;
        return `${root}/reader/?book=${keyEnc}&ch=1&view=${encodeURIComponent(m)}&embed=1&v=41`;
      };

      const iconModes = [
        ["book", "📖", tObj(UI.tabBook)],
        ["web", "📄", tObj(UI.tabWeb)],
        ["audio", "🎧", tObj(UI.tabAudio)],
        ["video", "▶", tObj(UI.tabVideo)],
        ["atlas", "🗺", tObj(UI.tabAtlas)],
      ];
      const tabsHtml = iconModes.map(([m, ico, label]) => `
        <button type="button" class="gkl-stage-tab gkl-stage-icon-tab ${mode === m ? "active" : ""}" data-book-mode="${m}" title="${esc(label)}" aria-label="${esc(label)}">${ico}</button>
      `).join("");

      if (stageBackdrop) {
        stageBackdrop.classList.remove("is-book-fullscreen");
        stageBackdrop.classList.add("is-book-minimal");
      }
      openStageChrome(
        "",
        title,
        "",
        "",
        tabsHtml,
        b.key,
        true
      );

      stageBody.innerHTML = `<iframe class="gkl-stage-iframe" src="${esc(getEmbedSrc(mode))}" title="${esc(title)}" allowtransparency="true" allow="autoplay; fullscreen" allowfullscreen></iframe>`;

      if (stageTabs) {
        stageTabs.querySelectorAll("[data-book-mode]").forEach((btn) => {
          btn.addEventListener("click", () => {
            const nextM = btn.dataset.bookMode;
            stageTabs.querySelectorAll("[data-book-mode]").forEach((x) => x.classList.toggle("active", x === btn));
            const ifr = stageBody.querySelector("iframe");
            if (ifr) ifr.src = getEmbedSrc(nextM);
          });
        });
      }
    }

    // 1B. VIDEOS / MUSIC / THALA VARALARU / SERIES -> YOUTUBE-LIKE WATCH THEATER (86% WIDTH)
    function openVideoStage(opts) {
      const { title, playlistTitle, embedUrl, ytUrl, queue, idx, drillUrl, drillText } = opts;
      const list = Array.isArray(queue) && queue.length ? queue : [];
      const curIdx = typeof idx === "number" ? idx : 0;
      const curItem = list[curIdx];
      if (title && embedUrl) {
        recordRecentItem({
          id: `video:${(curItem && curItem.yt_id) || embedUrl}`,
          kind: "video",
          title,
          playlistTitle: playlistTitle || "",
          embedUrl,
          ytUrl: ytUrl || "",
          img: (curItem && (curItem.thumb || (curItem.yt_id ? `https://i.ytimg.com/vi/${encodeURIComponent(curItem.yt_id)}/hqdefault.jpg` : ""))) || "",
          drillUrl: drillUrl || `${root}/videos/`
        });
      }

      openStageChrome(
        playlistTitle ? `▶ ${playlistTitle}` : "▶ Video Theater",
        title || "Guru Kula Desam",
        drillUrl || `${root}/videos/`,
        drillText || tObj(UI.openVideosPage),
        ""
      );

      const hasPrev = list.length > 1 && curIdx > 0;
      const hasNext = list.length > 1 && curIdx >= 0 && curIdx + 1 < list.length;

      const queueHtml = list.length > 1
        ? list.slice(0, 60).map((item, i) => {
            const thumb = item.thumb || (item.yt_id ? `https://i.ytimg.com/vi/${encodeURIComponent(item.yt_id)}/hqdefault.jpg` : `${root}/assets/logo.png`);
            const dur = fmtDur(item.duration_s);
            return `
              <button type="button" class="gkl-yt-q-item ${i === curIdx ? "active" : ""}" data-q-idx="${i}">
                <div class="gkl-yt-q-thumb">
                  <img src="${esc(thumb)}" alt="${esc(item.title)}" loading="lazy">
                </div>
                <div>
                  <div class="gkl-yt-q-title">${esc(item.title)}</div>
                  <div class="gkl-yt-q-sub">${i === curIdx ? "▶ Now Playing" : (dur || `#${i + 1}`)}</div>
                </div>
              </button>
            `;
          }).join("")
        : `<div style="padding:18px;font-size:0.84rem;color:rgba(248,250,252,0.72);">Explore 1,597+ devotional songs, temple histories &amp; sacred series in our full Video Theater or Continuous Music Sanctuary.</div>`;

      const isEmbedDisabled = Boolean(curItem && curItem.embeddable === false);
      const isDirectMp4 = Boolean(embedUrl && /\.mp4(\?|$)/i.test(embedUrl));
      const posterThumb = (curItem && (curItem.thumb || (curItem.yt_id ? `https://i.ytimg.com/vi/${encodeURIComponent(curItem.yt_id)}/hqdefault.jpg` : ""))) || `${root}/assets/logo.png`;
      const playerHtml = isEmbedDisabled && ytUrl
        ? `<div style="position:relative;width:100%;height:100%;display:flex;align-items:center;justify-content:center;background:#070B14;overflow:hidden;">
             <img src="${esc(posterThumb)}" alt="${esc(title || "Video")}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0.42;filter:blur(2px) scale(1.03);">
             <div style="position:relative;z-index:2;text-align:center;padding:28px;max-width:460px;">
               <div style="font-size:0.75rem;font-weight:800;letter-spacing:0.08em;text-transform:uppercase;color:#FDE68A;margin-bottom:10px;">Official YouTube Stream</div>
               <div style="font-size:1.15rem;font-weight:700;color:#FFF;margin-bottom:18px;line-height:1.35;">${esc(title || "Watch Video")}</div>
               <a class="gkl-btn gkl-btn-gold" href="${esc(ytUrl)}" target="_blank" rel="noopener">▶ Watch on YouTube ↗</a>
             </div>
           </div>`
        : isDirectMp4
          ? `<video src="${esc(embedUrl)}" controls autoplay playsinline preload="metadata" style="width:100%;height:100%;background:#000;object-fit:contain;"></video>`
          : `<iframe src="${esc(embedUrl)}" referrerpolicy="strict-origin-when-cross-origin" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; fullscreen" allowfullscreen title="${esc(title || "Video")}"></iframe>`;

      stageBody.innerHTML = `
        <div class="gkl-yt-theater">
          <div class="gkl-yt-main">
            <div class="gkl-yt-player-box">
              ${playerHtml}
            </div>
            <div class="gkl-yt-meta">
              ${playlistTitle ? `<div style="font-size:0.76rem;font-weight:800;color:#F6DF9C;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:6px;">${esc(playlistTitle)}</div>` : ""}
              <h3>${esc(title || "Guru Kula Desam")}</h3>
              <div class="gkl-yt-meta-row">
                <div style="display:flex;flex-wrap:wrap;gap:8px;">
                  ${hasPrev ? `<button type="button" class="gkl-btn gkl-btn-glass gkl-btn-sm" id="gklYtPrevBtn">${esc(tObj(UI.prevEp))}</button>` : ""}
                  ${hasNext ? `<button type="button" class="gkl-btn gkl-btn-gold gkl-btn-sm" id="gklYtNextBtn">${esc(tObj(UI.nextEp))}</button>` : ""}
                </div>
                <div style="display:flex;flex-wrap:wrap;gap:8px;">
                  ${ytUrl ? `<a class="gkl-btn gkl-btn-glass gkl-btn-sm" href="${esc(ytUrl)}" target="_blank" rel="noopener">${esc(tObj(UI.openYoutube))}</a>` : ""}
                  <a class="gkl-btn gkl-btn-glass gkl-btn-sm" href="${root}/audio/">♪ ${esc(tObj(UI.openAudioPage))}</a>
                </div>
              </div>
            </div>
          </div>
          <aside class="gkl-yt-queue">
            <div class="gkl-yt-queue-head">${esc(tObj(UI.upNext))} ${list.length > 1 ? `(${list.length})` : ""}</div>
            <div class="gkl-yt-queue-list">${queueHtml}</div>
          </aside>
        </div>
      `;

      const jumpTo = (targetIdx) => {
        const v = list[targetIdx];
        if (!v) return;
        openVideoStage({
          title: v.title,
          playlistTitle: v._plTitle || playlistTitle,
          embedUrl: v.embedUrl || `https://www.youtube.com/embed/${encodeURIComponent(v.yt_id)}?autoplay=1&rel=0&modestbranding=1`,
          ytUrl: v.yt_id ? `https://www.youtube.com/watch?v=${encodeURIComponent(v.yt_id)}` : "",
          queue: list,
          idx: targetIdx,
          drillUrl,
          drillText
        });
      };

      const prevBtn = document.getElementById("gklYtPrevBtn");
      const nextBtn = document.getElementById("gklYtNextBtn");
      if (prevBtn) prevBtn.addEventListener("click", () => jumpTo(curIdx - 1));
      if (nextBtn) nextBtn.addEventListener("click", () => jumpTo(curIdx + 1));

      stageBody.querySelectorAll("[data-q-idx]").forEach((btn) => {
        btn.addEventListener("click", () => jumpTo(parseInt(btn.dataset.qIdx, 10)));
      });
    }

    // 1C. COURSES / SCHOOL BOARDS / PORTALS -> CLEAN 86% EMBEDDED VIEWER + ORIGINAL PAGE DRILL-DOWN
    function openPageStage(opts) {
      const { kind, title, url, drillText } = opts;
      const fullUrl = url.startsWith("http") || url.startsWith("/") || url.startsWith(".") ? url : `${root}/${url}`;
      openStageChrome(
        kind || "✦ Guru Kula Desam",
        title || "Guru Kula Desam",
        fullUrl,
        drillText || tObj(UI.openOriginal),
        ""
      );
      stageBody.innerHTML = `<iframe class="gkl-stage-iframe" src="${esc(withEmbedParam(fullUrl))}" title="${esc(title)}" allow="autoplay; fullscreen" allowfullscreen></iframe>`;
    }

    if (stageClose) stageClose.addEventListener("click", closeStage);
    window.addEventListener("message", (ev) => {
      if (ev && ev.data && ev.data.type === "gkd-close-stage") closeStage();
    });
    if (stageBackdrop) {
      stageBackdrop.addEventListener("click", (ev) => {
        if (ev.target === stageBackdrop) closeStage();
      });
    }
    document.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape") closeStage();
    });

    // ------------------------------------------------------------------
    // 2. TOP FRONT-PAGE MODE SWITCHER (NETFLIX INFINITE <-> GRAND LIBRARY)
    // ------------------------------------------------------------------
    function applyFrontMode(mode, updateUrl) {
      activeFrontMode = mode === "netflix" ? "netflix" : "library";
      modeBtns.forEach((b) => b.classList.toggle("active", b.dataset.gklFrontMode === activeFrontMode));
      if (paneLibrary) paneLibrary.hidden = activeFrontMode !== "library";
      if (paneNetflix) paneNetflix.hidden = activeFrontMode !== "netflix";
      if (activeFrontMode === "netflix" && nfRenderedRows === 0 && allBooks.length) {
        renderNetflixBillboard();
        rebuildNetflixRows();
      }
      if (updateUrl) {
        try {
          const u = new URL(window.location.href);
          u.searchParams.set("mode", activeFrontMode);
          history.replaceState(null, "", u.toString());
        } catch {}
      }
    }

    modeBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        applyFrontMode(btn.dataset.gklFrontMode, true);
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    });

    // Wire any inline buttons that switch mode or open embedded portals
    document.querySelectorAll("[data-gkl-switch-to]").forEach((el) => {
      el.addEventListener("click", (ev) => {
        ev.preventDefault();
        applyFrontMode(el.dataset.gklSwitchTo, true);
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    });

    // ------------------------------------------------------------------
    // 3. GRAND WOODEN LIBRARY MODE RENDERING
    // ------------------------------------------------------------------
    function renderWingTabs() {
      if (!wingTabsEl) return;
      const counts = { all: allBooks.length };
      for (const w of WINGS) counts[w.id] = 0;
      for (const b of allBooks) counts[b._wing] = (counts[b._wing] || 0) + 1;

      const btns = [
        `<button type="button" class="gkl-wing-tab ${activeWing === "all" ? "active" : ""}" data-wing="all">${esc(tObj(UI.allWings))} <span class="gkl-wing-count">${counts.all}</span></button>`
      ];
      for (const w of WINGS) {
        btns.push(
          `<button type="button" class="gkl-wing-tab ${activeWing === w.id ? "active" : ""}" data-wing="${esc(w.id)}">${esc(tObj(w.title))} <span class="gkl-wing-count">${counts[w.id] || 0}</span></button>`
        );
      }
      wingTabsEl.innerHTML = btns.join("");
      wingTabsEl.querySelectorAll("[data-wing]").forEach((btn) => {
        btn.addEventListener("click", () => {
          activeWing = btn.dataset.wing;
          renderWingTabs();
          renderLibrary();
        });
      });
    }

    function bookVolumeHtml(b) {
      const title = bookTitle(b);
      const cov = bookCover(b, root);
      const rib = b.ribbon && b.ribbon !== "#FFFFFF" ? b.ribbon : "#C68B1B";
      return `
        <div class="gkl-book-vol" role="button" tabindex="0" data-book-key="${esc(b.key)}" aria-label="${esc(title)}">
          <div class="gkl-book-cover-3d" style="--vol-ribbon:${esc(rib)};">
            <img src="${esc(cov)}" alt="${esc(title)}" loading="lazy" decoding="async">
            
            <span class="gkl-book-key-tag">${esc(b.key)}</span>
          </div>
          <div class="gkl-book-caption">
            <div class="gkl-book-caption-title">${esc(title)}</div>
            <div class="gkl-book-caption-meta">${esc(b.tier || "")}${b.chapters ? ` · ${esc(b.chapters)} ${esc(tObj(UI.chaptersWord))}` : ""}</div>
          </div>
        </div>
      `;
    }

    function spineBookHtml(b, idx, wingObj) {
      const title = bookTitle(b);
      const pal = wingObj.spinePalette;
      const bg = pal[idx % pal.length];
      const heights = [184, 198, 208, 190, 204, 186, 212, 194];
      const h = heights[idx % heights.length];
      return `
        <button type="button" class="gkl-spine-book" data-book-key="${esc(b.key)}" style="--spine-bg:${esc(bg)};--spine-h:${h}px;" title="${esc(title)} (Book ${esc(b.key)})" aria-label="${esc(title)}">
          <span class="gkl-spine-num">${esc(b.key)}</span>
          <span class="gkl-spine-title">${esc(title)}</span>
        </button>
      `;
    }

    function chunkArray(arr, size) {
      const out = [];
      for (let i = 0; i < arr.length; i += size) out.push(arr.slice(i, i + size));
      return out;
    }

    function renderLibrary() {
      if (!libraryMount || !allBooks.length) return;
      const q = libSearchQuery.trim().toLowerCase();

      const matching = allBooks.filter((b) => {
        if (activeWing !== "all" && b._wing !== activeWing) return false;
        if (!q) return true;
        const hay = `${b.key} ${b.slug} ${b.title_en} ${b.title_ta} ${b.title_hi || ""} ${b.title_te || ""} ${b.desc_en || ""} ${b.tier || ""} ${b.rank_en || ""}`.toLowerCase();
        return hay.includes(q);
      });

      if (libraryCountEl) {
        libraryCountEl.textContent = `${matching.length} / ${allBooks.length} ${tObj(UI.booksWord)}`;
      }

      if (!matching.length) {
        libraryMount.innerHTML = `<div class="gkl-shelf-unit"><div class="gkl-empty-state">${esc(tObj(UI.noMatches))}</div></div>`;
        return;
      }

      const wingsToShow = activeWing === "all" ? WINGS : WINGS.filter((w) => w.id === activeWing);
      const htmlParts = [];

      for (const w of wingsToShow) {
        const wBooks = matching.filter((b) => b._wing === w.id);
        if (!wBooks.length) continue;

        const isExpanded = activeWing !== "all" || !!q || expandedWings.has(w.id);

        if (shelfViewMode === "spine") {
          const rows = chunkArray(wBooks, 26);
          const rowsHtml = rows.map((row) => `
            <div class="gkl-shelf-row-wrap" style="padding-top:14px;">
              <div class="gkl-spine-shelf">
                ${row.map((b, i) => spineBookHtml(b, i, w)).join("")}
              </div>
              <div class="gkl-wood-plank"></div>
            </div>
          `).join("");

          htmlParts.push(`
            <div class="gkl-shelf-unit">
              <div class="gkl-shelf-plaque">
                <div class="gkl-plaque-left">
                  <span class="gkl-plaque-badge">${esc(tObj(w.badge))}</span>
                  <div>
                    <h3 class="gkl-plaque-title">${esc(tObj(w.title))}</h3>
                    <p class="gkl-plaque-desc">${esc(tObj(w.desc))}</p>
                  </div>
                </div>
                <div class="gkl-plaque-right">
                  <span class="gkl-wing-count" style="background:rgba(0,0,0,0.38);color:#F6DF9C;padding:4px 10px;">${wBooks.length} ${esc(tObj(UI.booksWord))}</span>
                </div>
              </div>
              ${rowsHtml}
            </div>
          `);
        } else {
          let shelvesHtml = "";
          if (!isExpanded && wBooks.length > 8) {
            shelvesHtml = `
              <div class="gkl-shelf-row-wrap">
                <div class="gkl-shelf-row is-scroll-row">
                  ${wBooks.map(bookVolumeHtml).join("")}
                </div>
                <div class="gkl-wood-plank"></div>
              </div>
            `;
          } else {
            const rows = chunkArray(wBooks, 8);
            shelvesHtml = rows.map((row) => `
              <div class="gkl-shelf-row-wrap">
                <div class="gkl-shelf-row">
                  ${row.map(bookVolumeHtml).join("")}
                </div>
                <div class="gkl-wood-plank"></div>
              </div>
            `).join("");
          }

          const showToggle = activeWing === "all" && !q && wBooks.length > 8;
          htmlParts.push(`
            <div class="gkl-shelf-unit">
              <div class="gkl-shelf-plaque">
                <div class="gkl-plaque-left">
                  <span class="gkl-plaque-badge">${esc(tObj(w.badge))}</span>
                  <div>
                    <h3 class="gkl-plaque-title">${esc(tObj(w.title))}</h3>
                    <p class="gkl-plaque-desc">${esc(tObj(w.desc))}</p>
                  </div>
                </div>
                <div class="gkl-plaque-right">
                  <span class="gkl-wing-count" style="background:rgba(0,0,0,0.38);color:#F6DF9C;padding:4px 10px;">${wBooks.length} ${esc(tObj(UI.booksWord))}</span>
                  ${showToggle ? `<button type="button" class="gkl-shelf-toggle-btn" data-toggle-wing="${esc(w.id)}">${esc(isExpanded ? tObj(UI.collapseShelf) : tObj(UI.expandShelf))}</button>` : ""}
                </div>
              </div>
              ${shelvesHtml}
            </div>
          `);
        }
      }

      libraryMount.innerHTML = htmlParts.join("");

      libraryMount.querySelectorAll("[data-book-key]").forEach((btn) => {
        btn.addEventListener("click", (ev) => {
          if (ev.target && ev.target.closest && ev.target.closest("[data-gkd-dl-key]")) return;
          const b = bookByKey.get(String(btn.dataset.bookKey));
          if (b) openBookStage(b, "book");
        });
        btn.addEventListener("keydown", (ev) => {
          if (ev.key === "Enter" || ev.key === " ") {
            ev.preventDefault();
            const b = bookByKey.get(String(btn.dataset.bookKey));
            if (b) openBookStage(b, "book");
          }
        });
      });

      libraryMount.querySelectorAll("[data-gkd-dl-key]").forEach((dlBtn) => {
        dlBtn.addEventListener("click", (ev) => {
          ev.stopPropagation();
          ev.preventDefault();
          if (window.GkdBookDownload && window.GkdBookDownload.openMenu) {
            window.GkdBookDownload.openMenu(dlBtn.dataset.gkdDlKey, dlBtn);
          }
        });
      });

      libraryMount.querySelectorAll("[data-toggle-wing]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const wid = btn.dataset.toggleWing;
          if (expandedWings.has(wid)) expandedWings.delete(wid);
          else expandedWings.add(wid);
          renderLibrary();
        });
      });
    }

    // ------------------------------------------------------------------
    // 4. FAMILY AGE STARTER HELPER (LIBRARY VIEW)
    // ------------------------------------------------------------------
    function renderFamilyStarter() {
      if (!starterMount) return;
      const plan = FAMILY_PLANS[activeFamilyKey] || FAMILY_PLANS.kids_8_11;
      agePills.forEach((p) => p.classList.toggle("active", p.dataset.gklAge === activeFamilyKey));

      const booksHtml = plan.bookKeys.map((k) => {
        const b = bookByKey.get(String(k));
        if (!b) return "";
        const title = bookTitle(b);
        const cov = bookCover(b, root);
        return `
          <button type="button" class="gkl-mini-book" data-starter-book="${esc(b.key)}" style="text-align:left;cursor:pointer;font-family:inherit;">
            <img src="${esc(cov)}" alt="${esc(title)}" loading="lazy">
            <div class="gkl-mini-book-body">
              <strong>${esc(title)}</strong>
              <span>${esc(tObj(UI.openNow))}</span>
            </div>
          </button>
        `;
      }).join("");

      starterMount.innerHTML = `
        <div class="gkl-plan-grid">
          <div class="gkl-plan-summary">
            <span class="gkl-plan-badge">${esc(tObj(plan.badge))}</span>
            <h3>${esc(tObj(plan.title))}</h3>
            <p>${esc(tObj(plan.desc))}</p>
            <ul class="gkl-routine-list">
              ${plan.routine.map((step, i) => `<li><strong>${i + 1}.</strong><span>${esc(tObj(step))}</span></li>`).join("")}
            </ul>
            <div style="display:flex;flex-wrap:wrap;gap:10px;">
              <a class="gkl-btn gkl-btn-crimson gkl-btn-sm" href="${root}/school/">${esc(tObj(UI.enrollCta))}</a>
              <button type="button" class="gkl-btn gkl-btn-outline gkl-btn-sm" id="gklStarterQuizBtn">${esc(tObj(UI.quizCta))}</button>
              <button type="button" class="gkl-btn gkl-btn-outline gkl-btn-sm" id="gklSampleClassBtn">${esc(tObj(UI.sampleClassCta))}</button>
            </div>
          </div>
          <div>
            <div style="font-size:0.78rem;font-weight:800;text-transform:uppercase;letter-spacing:0.08em;color:#7A4A24;margin-bottom:10px;">${esc(tObj(UI.recommendedBooks))}</div>
            <div class="gkl-plan-books-grid">${booksHtml}</div>
            <div class="gkl-plan-extras">
              <button type="button" class="gkl-extra-card" id="gklStarterCourseBtn" style="text-align:left;cursor:pointer;font-family:inherit;">
                <div class="gkl-extra-icon">🪷</div>
                <div>
                  <div style="font-size:0.68rem;font-weight:800;text-transform:uppercase;color:#B83814;">${esc(tObj(UI.recommendedCourse))}</div>
                  <strong>${esc(tObj(plan.course.title))}</strong>
                  <span>${esc(tObj(plan.course.sub))}</span>
                </div>
              </button>
              <button type="button" class="gkl-extra-card" id="gklStarterBoardBtn" style="text-align:left;cursor:pointer;font-family:inherit;">
                <div class="gkl-extra-icon">🏫</div>
                <div>
                  <div style="font-size:0.68rem;font-weight:800;text-transform:uppercase;color:#0F6E52;">${esc(tObj(UI.schoolSupport))}</div>
                  <strong>${esc(tObj(plan.boardLabel))}</strong>
                  <span>CBSE · Samacheer · ICSE · Parent Hub</span>
                </div>
              </button>
            </div>
          </div>
        </div>
      `;

      starterMount.querySelectorAll("[data-starter-book]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const b = bookByKey.get(String(btn.dataset.starterBook));
          if (b) openBookStage(b, "book");
        });
      });

      const sampleBtn = document.getElementById("gklSampleClassBtn");
      if (sampleBtn) {
        sampleBtn.addEventListener("click", () => {
          openVideoStage({
            title: getLang() === "ta" ? "ஆசிரியை தாமரை — மாதிரி வகுப்பு (6:35)" : "Teacher Lotus — Animated Sample Class (6:35)",
            playlistTitle: "Guru Kula Desam Online Classroom",
            embedUrl: "https://media.gurukuladesam.org/assets/videos/academy/GKD_OnlineClass_Animated_v4_LotusCanonical_G06_Ch02_L01.mp4",
            ytUrl: "",
            drillUrl: `${root}/classroom/`
          });
        });
      }

      const quizBtn = document.getElementById("gklStarterQuizBtn");
      if (quizBtn) {
        quizBtn.addEventListener("click", () => {
          openPageStage({
            kind: "🎯 Placement Guide",
            title: tObj(UI.quizCta),
            url: `${root}/assessment/`
          });
        });
      }

      const courseBtn = document.getElementById("gklStarterCourseBtn");
      if (courseBtn) {
        courseBtn.addEventListener("click", () => {
          openPageStage({
            kind: "🪷 Guidance Course",
            title: tObj(plan.course.title),
            url: `${root}/courses/${plan.course.slug}/`
          });
        });
      }

      const boardBtn = document.getElementById("gklStarterBoardBtn");
      if (boardBtn) {
        boardBtn.addEventListener("click", () => {
          openPageStage({
            kind: "🏫 School & Family",
            title: tObj(plan.boardLabel),
            url: `${root}/${plan.boardUrl}`
          });
        });
      }
    }

    // ------------------------------------------------------------------
    // 5. @GURU-KULA-DESAM SACRED MEDIA PAVILION (LIBRARY VIEW)
    // ------------------------------------------------------------------
    const EXCLUDED_PLAYLIST_RE = /chess|magnus|gukesh|sindarov|tax\s*filing|epfo|nifty|sip\b|insurance|upi\s*safety|cyber\s*fraud|banking|aadhaar|passport|gov\s*portals|home\s*loan|consumer\s*rights|salary\s*guide|career\s*capital|vedic\s*money|operating\s*manual/i;

    function isRelevantPlaylist(p) {
      if (!p || !p.items || !p.items.length) return false;
      if (p.channel === "influenzian" || p.category === "operating_manuals") return false;
      if (EXCLUDED_PLAYLIST_RE.test(String(p.title || ""))) return false;
      return true;
    }

    function cleanPlaylistTitle(title) {
      return String(title || "").replace(/\bRecovery\b/gi, "Healing").replace(/மீட்பு/g, "அக நலம்");
    }

    function getPlaylistsForTab(tab) {
      if (!mediaData || !Array.isArray(mediaData.playlists)) return [];
      const pls = mediaData.playlists.filter(isRelevantPlaylist);
      if (tab === "music") {
        const musicPls = pls.filter((p) => p.channel === "gkd" && p.category === "devotional_songs");
        const priority = (t) => {
          if (/Morning Pooja|காலை நேர/i.test(t)) return 1;
          if (/Murugar|திருப்புகழ்/i.test(t)) return 2;
          if (/Shiva|தேவாரம்|சிவனே/i.test(t)) return 3;
          if (/Amman|அம்மன்/i.test(t)) return 4;
          if (/Vishnu|Krishnar|திருப்பாவை/i.test(t)) return 5;
          if (/Vinayagar|கவசம்/i.test(t)) return 6;
          if (/பாரதியார்|தேசப் பற்று|ஐயப்பன்/i.test(t)) return 7;
          if (/Other Songs|Discography|Remix/i.test(t)) return 99;
          return 10;
        };
        return musicPls.slice().sort((a, b) => priority(a.title) - priority(b.title));
      }
      if (tab === "thala") return pls.filter((p) => p.channel === "gkd" && p.category === "thala_varalaru");
      if (tab === "thirukkural") return pls.filter((p) => p.channel === "gkd" && p.category === "thirukkural");
      if (tab === "series") return pls.filter((p) => p.channel === "gkd" && p.category === "tamil_series");
      if (tab === "more") return pls.filter((p) => p.channel === "karmicgenie");
      return [];
    }

    function renderMediaPavilion() {
      if (!videoGrid || !mediaData) return;
      mediaTabs.forEach((btn) => btn.classList.toggle("active", btn.dataset.gklMediaTab === activeMediaTab));

      const pls = getPlaylistsForTab(activeMediaTab);
      if (!pls.length) {
        videoGrid.innerHTML = `<div class="gkl-empty-state">No playlists available in this section.</div>`;
        return;
      }

      if (subPlBar) {
        if (pls.length > 1) {
          subPlBar.style.display = "flex";
          const chips = [
            `<button type="button" class="gkl-pl-chip ${activePlaylistId === "ALL" ? "active" : ""}" data-pl-id="ALL">✦ ${esc(tObj(UI.allInTab))}</button>`
          ];
          for (const p of pls) {
            chips.push(
              `<button type="button" class="gkl-pl-chip ${activePlaylistId === p.id ? "active" : ""}" data-pl-id="${esc(p.id)}">${esc(shortPlLabel(p.title))} (${p.count})</button>`
            );
          }
          subPlBar.innerHTML = chips.join("");
          subPlBar.querySelectorAll("[data-pl-id]").forEach((chip) => {
            chip.addEventListener("click", () => {
              activePlaylistId = chip.dataset.plId;
              mediaShownCount = 12;
              renderMediaPavilion();
            });
          });
        } else {
          subPlBar.style.display = "none";
          subPlBar.innerHTML = "";
        }
      }

      const items = [];
      const seenYt = new Set();
      if (activePlaylistId === "ALL" && pls.length > 1) {
        const nonBulk = pls.filter((p) => !/Discography|Other Songs/i.test(p.title));
        const pool = nonBulk.length ? nonBulk : pls;
        for (let d = 0; d < 16; d++) {
          for (const p of pool) {
            const it = p.items[d];
            if (it && it.yt_id && it.title && String(it.title).trim() && !seenYt.has(it.yt_id)) {
              seenYt.add(it.yt_id);
              items.push({ ...it, _plTitle: shortPlLabel(p.title) });
            }
          }
        }
      } else {
        const target = pls.find((p) => p.id === activePlaylistId) || pls[0];
        for (const it of (target.items || [])) {
          if (it && it.yt_id && it.title && String(it.title).trim() && !seenYt.has(it.yt_id)) {
            seenYt.add(it.yt_id);
            items.push({ ...it, _plTitle: shortPlLabel(target.title) });
          }
        }
      }

      const visible = items.slice(0, mediaShownCount);
      if (mediaStatusEl) mediaStatusEl.textContent = `${visible.length} / ${items.length} ${tObj(UI.videosCount)}`;

      videoGrid.innerHTML = visible.map((v, idx) => {
        const thumb = v.thumb || `https://i.ytimg.com/vi/${encodeURIComponent(v.yt_id)}/hqdefault.jpg`;
        const dur = fmtDur(v.duration_s);
        return `
          <button type="button" class="gkl-video-card" data-vid-idx="${idx}" aria-label="${esc(v.title)}">
            <div class="gkl-video-thumb">
              <img src="${esc(thumb)}" alt="${esc(v.title)}" loading="lazy" decoding="async" onerror="this.onerror=null;this.src='${esc(root)}/assets/img/sample-classroom-v4-poster.jpg';">
              <div class="gkl-video-play"><span class="gkl-video-play-circle">▶</span></div>
              ${dur ? `<span class="gkl-video-dur">${esc(dur)}</span>` : ""}
            </div>
            <div class="gkl-video-body">
              <div class="gkl-video-pl-tag">${esc(v._plTitle)}</div>
              <div class="gkl-video-title">${esc(v.title)}</div>
            </div>
          </button>
        `;
      }).join("");

      videoGrid.querySelectorAll("[data-vid-idx]").forEach((card) => {
        card.addEventListener("click", () => {
          const i = parseInt(card.dataset.vidIdx, 10);
          const v = items[i];
          if (!v) return;
          openVideoStage({
            title: v.title,
            playlistTitle: v._plTitle,
            embedUrl: `https://www.youtube.com/embed/${encodeURIComponent(v.yt_id)}?autoplay=1&rel=0&modestbranding=1`,
            ytUrl: `https://www.youtube.com/watch?v=${encodeURIComponent(v.yt_id)}`,
            queue: items,
            idx: i,
            drillUrl: activeMediaTab === "music" ? `${root}/audio/` : `${root}/videos/`,
            drillText: activeMediaTab === "music" ? tObj(UI.openAudioPage) : tObj(UI.openVideosPage)
          });
        });
      });

      if (mediaMoreBtn) {
        if (visible.length < items.length) {
          mediaMoreBtn.style.display = "inline-flex";
          mediaMoreBtn.textContent = `${tObj(UI.loadMoreVideos)} (${items.length - visible.length}+)`;
        } else {
          mediaMoreBtn.style.display = "none";
        }
      }
    }

    // ------------------------------------------------------------------
    // 6. SEAMLESS 7-THEME SHOWCASE ENGINE (#1 Homepage + #2–#7 Categories)
    // ------------------------------------------------------------------
    const CAT_TO_THEME = {
      all: "1",
      books: "2",
      academics: "3",
      courses: "4",
      epics: "5",
      media: "6",
      saints: "7"
    };

    const nfPaneEl = document.getElementById("gklNetflixPane");
    const themeStageEl = document.getElementById("gklThemeStage");
    const mosaicEl = document.getElementById("gklBillboardMosaic");
    const topSearchBtn = document.getElementById("gklTopSearchBtn");
    const inlineSearchDrawer = document.getElementById("gklInlineSearchDrawer");

    let randomShowcaseBooks = [];
    let billboardTimer = null;

    function getCategoryBookPool(cat) {
      if (!allBooks || !allBooks.length) return [];
      if (cat === "saints") {
        const saints = allBooks.filter((b) => {
          const n = parseInt(b.key, 10);
          return !isNaN(n) && n >= 99 && n <= 206;
        });
        return saints.length ? saints : allBooks;
      }
      if (cat === "academics") {
        const acad = allBooks.filter((b) => /^(Pre-School|School|UG|PG)$/i.test(String(b.tier || "")) || ["A", "1", "3", "6", "7", "12", "15", "22", "71"].includes(String(b.key)));
        return acad.length ? acad : allBooks;
      }
      if (cat === "courses") {
        const life = allBooks.filter((b) => ["A", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"].includes(String(b.key)));
        return life.length ? life : allBooks;
      }
      if (cat === "epics") {
        const ep = allBooks.filter((b) => ["15", "16", "18", "19", "20", "23", "30", "45", "58", "71", "182"].includes(String(b.key)) || b._wing === "epics");
        return ep.length ? ep : allBooks;
      }
      return allBooks;
    }

    function pickRandomShowcaseBooks(count = 5, cat = nfActiveCat) {
      const source = getCategoryBookPool(cat);
      if (!source.length) return [];
      const pool = source.slice();
      for (let i = pool.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        const tmp = pool[i];
        pool[i] = pool[j];
        pool[j] = tmp;
      }
      return pool.slice(0, Math.min(count, pool.length));
    }

    function bookBlurb(b) {
      const l = getLang();
      const raw =
        (l === "ta" && (b.subtitle_ta || b.desc_ta)) ||
        (l === "hi" && (b.subtitle_hi || b.desc_hi)) ||
        (l === "te" && (b.subtitle_te || b.desc_te)) ||
        b.subtitle || b.desc || b.summary || "";
      if (raw) return raw;
      const parts = [];
      if (b.tier) parts.push(b.tier);
      if (b.chapters) parts.push(`${b.chapters} ${tObj(UI.chaptersWord)}`);
      parts.push("4 Languages · Read · Listen · Flipbook");
      return parts.join(" · ");
    }

    function applyCategoryThemeChrome(cat) {
      const themeId = CAT_TO_THEME[cat] || "1";
      if (nfPaneEl) nfPaneEl.setAttribute("data-gkl-theme", themeId);
      document.body.classList.toggle("gkl-theme-light", themeId === "4");
      document.body.classList.toggle("gkl-theme-rail", themeId === "7");
      if (mosaicEl) {
        if (themeId === "2" && allBooks.length) {
          const wall = pickRandomShowcaseBooks(18, "all");
          mosaicEl.innerHTML = wall.map((wb) => `<img src="${esc(bookCover(wb, root))}" alt="" loading="lazy">`).join("");
          mosaicEl.style.display = "grid";
        } else {
          mosaicEl.style.display = "none";
        }
      }
    }

    function scheduleBillboardAutoAdvance() {
      if (billboardTimer) clearInterval(billboardTimer);
      billboardTimer = setInterval(() => {
        if (!randomShowcaseBooks.length) return;
        const bb = document.querySelector(".gkl-nf-billboard");
        if (bb && bb.matches(":hover")) return;
        nfSpotlightIdx = (nfSpotlightIdx + 1) % randomShowcaseBooks.length;
        renderNetflixBillboard();
      }, 9000);
    }

    function bindHeroBookActions(b) {
      const pBtn = document.getElementById("gklNfHeroPrimary");
      const lBtn = document.getElementById("gklNfHeroListen");
      const shBtn = document.getElementById("gklNfHeroShuffle");
      const posterCard = document.getElementById("gklNfHeroPosterCard");
      if (pBtn) pBtn.addEventListener("click", () => openBookStage(b, "book"));
      if (posterCard) posterCard.addEventListener("click", () => openBookStage(b, "book"));
      if (lBtn) lBtn.addEventListener("click", () => openBookStage(b, "audio"));
      if (shBtn) {
        shBtn.addEventListener("click", () => {
          randomShowcaseBooks = pickRandomShowcaseBooks(5, nfActiveCat);
          nfSpotlightIdx = 0;
          applyCategoryThemeChrome(nfActiveCat);
          renderNetflixBillboard();
        });
      }
    }

    function renderNetflixBillboard() {
      if (!themeStageEl) return;
      if (!randomShowcaseBooks.length && allBooks.length) {
        randomShowcaseBooks = pickRandomShowcaseBooks(5, nfActiveCat);
      }
      if (!randomShowcaseBooks.length) return;

      const themeId = CAT_TO_THEME[nfActiveCat] || "1";
      applyCategoryThemeChrome(nfActiveCat);

      const b = randomShowcaseBooks[nfSpotlightIdx % randomShowcaseBooks.length];
      const coverUrl = bookCover(b, root);
      const title = bookTitle(b);
      const blurb = bookBlurb(b);
      const metaBadge = [
        `Book ${b.key}`,
        b.tier || "",
        b.chapters ? `${b.chapters} ${tObj(UI.chaptersWord)}` : ""
      ].filter(Boolean).join(" · ");

      if (nfBillboardBg) {
        nfBillboardBg.style.backgroundImage = `url('${coverUrl}')`;
      }

      if (themeId === "2") {
        // MOCKUP #2 (Books): Netflix Ambient Cover-Wall Canopy
        themeStageEl.innerHTML = `
          <div class="gkl-m2-center">
            <div class="gkl-nf-hero-stage-card" id="gklNfHeroPosterCard" title="${esc(title)}" style="width:245px;flex-shrink:0;">
              <img src="${esc(coverUrl)}" alt="${esc(title)}" class="gkl-nf-hero-poster">
            </div>
            <div class="gkl-m2-copy">
              <div class="gkl-nf-tag">✦ ${esc(metaBadge)}</div>
              <h1 class="gkl-nf-title">${esc(title)}</h1>
              <p class="gkl-nf-desc">${esc(blurb)}</p>
              <div class="gkl-nf-cta-row">
                <button type="button" class="gkl-btn gkl-btn-gold" id="gklNfHeroPrimary">▶ ${esc(tObj(UI.readNow))}</button>
                <button type="button" class="gkl-btn gkl-btn-glass" id="gklNfHeroListen">🎧 ${esc(tObj({ en: "Audio Book", ta: "ஒலி நூல்", hi: "ऑडियो बुक", te: "ఆడియో బుక్" }))}</button>
                <button type="button" class="gkl-btn gkl-btn-glass" id="gklNfHeroShuffle">🔀 ${esc(tObj({ en: "Shuffle Wall", ta: "வேறு நூல்கள்", hi: "नया चयन", te: "కొత్త పుస్తకం" }))}</button>
              </div>
            </div>
          </div>`;
        bindHeroBookActions(b);
      } else if (themeId === "3") {
        // MOCKUP #3 (Academics): Signature Royal Teal->Blue->Violet Seamless Stage with 3-Book Fanned Trio
        const trio = [
          randomShowcaseBooks[1] || bookByKey.get("15") || b,
          b,
          randomShowcaseBooks[2] || bookByKey.get("A") || b
        ];
        themeStageEl.innerHTML = `
          <div class="gkl-theme-stage">
            <div>
              <div class="gkl-nf-tag">✦ ${esc(metaBadge)} · ACADEMICS</div>
              <h1 class="gkl-nf-title">${esc(title)}</h1>
              <p class="gkl-nf-desc">${esc(blurb)}</p>
              <div class="gkl-nf-cta-row">
                <button type="button" class="gkl-btn gkl-btn-gold" id="gklNfHeroPrimary">▶ ${esc(tObj(UI.readNow))}</button>
                <button type="button" class="gkl-btn gkl-btn-glass" id="gklNfHeroListen">🎧 ${esc(tObj({ en: "Listen", ta: "கேட்க", hi: "सुनें", te: "వినండి" }))}</button>
                <button type="button" class="gkl-btn gkl-btn-glass" id="gklNfHeroShuffle">🔀 ${esc(tObj({ en: "Next Trio", ta: "அடுத்த மூவர்", hi: "अगला त्रय", te: "తదుపరి త్రయం" }))}</button>
              </div>
            </div>
            <div class="gkl-m3-fan">
              <div class="gkl-m3-fan-card left" data-trio-idx="0">
                <img src="${esc(bookCover(trio[0], root))}" alt="${esc(bookTitle(trio[0]))}">
                <div class="gkl-m3-fan-label">${esc(bookTitle(trio[0]))}</div>
              </div>
              <div class="gkl-m3-fan-card center" data-trio-idx="1">
                <img src="${esc(bookCover(trio[1], root))}" alt="${esc(bookTitle(trio[1]))}">
                <div class="gkl-m3-fan-label">${esc(bookTitle(trio[1]))}</div>
              </div>
              <div class="gkl-m3-fan-card right" data-trio-idx="2">
                <img src="${esc(bookCover(trio[2], root))}" alt="${esc(bookTitle(trio[2]))}">
                <div class="gkl-m3-fan-label">${esc(bookTitle(trio[2]))}</div>
              </div>
            </div>
          </div>`;
        bindHeroBookActions(b);
        themeStageEl.querySelectorAll("[data-trio-idx]").forEach((card) => {
          card.addEventListener("click", () => openBookStage(trio[parseInt(card.dataset.trioIdx, 10)], "book"));
        });
      } else if (themeId === "4") {
        // MOCKUP #4 (Counseling): Warm Sandalwood & Ivory Daylight Sanctuary
        themeStageEl.innerHTML = `
          <div class="gkl-m4-stage">
            <div class="gkl-m4-sculpture" id="gklNfHeroPosterCard" title="${esc(title)}">
              <img src="${esc(coverUrl)}" alt="${esc(title)}">
            </div>
            <div>
              <div class="gkl-nf-tag">✦ ${esc(metaBadge)} · LIFE &amp; HARMONY</div>
              <h1 class="gkl-nf-title">${esc(title)}</h1>
              <p class="gkl-nf-desc">${esc(blurb)}</p>
              <div class="gkl-nf-cta-row">
                <button type="button" class="gkl-btn gkl-btn-gold" id="gklNfHeroPrimary">▶ ${esc(tObj(UI.readNow))}</button>
                <button type="button" class="gkl-btn gkl-btn-glass" id="gklNfHeroListen">🎧 ${esc(tObj({ en: "Audio Narration", ta: "ஒலி வாசிப்பு", hi: "ऑडियो वाचन", te: "ఆడియో పఠనం" }))}</button>
                <button type="button" class="gkl-btn gkl-btn-glass" id="gklNfHeroShuffle">🔀 ${esc(tObj({ en: "Discover Another", ta: "வேறு நூல்", hi: "अन्य खोजें", te: "మరొకటి చూడండి" }))}</button>
              </div>
            </div>
          </div>`;
        bindHeroBookActions(b);
      } else if (themeId === "5") {
        // MOCKUP #5 (Epics & Puranas): Disney+ Portal Tiles + Spotlight
        themeStageEl.innerHTML = `
          <div class="gkl-m5-spotlight">
            <div class="gkl-m5-spot-bg" style="background-image:url('${esc(coverUrl)}')"></div>
            <div class="gkl-m5-spot-scrim"></div>
            <div style="position:relative;z-index:2;">
              <div class="gkl-nf-tag">✦ EPICS &amp; PURANAS · ${esc(metaBadge)}</div>
              <h1 class="gkl-nf-title">${esc(title)}</h1>
              <p class="gkl-nf-desc">${esc(blurb)}</p>
              <div class="gkl-nf-cta-row">
                <button type="button" class="gkl-btn gkl-btn-gold" id="gklNfHeroPrimary">▶ ${esc(tObj(UI.readNow))}</button>
                <a class="gkl-btn gkl-btn-glass" href="${root}/puranas/">📜 All 18 Mahapuranas</a>
                <button type="button" class="gkl-btn gkl-btn-glass" id="gklNfHeroShuffle">🔀 Shuffle</button>
              </div>
            </div>
            <div class="gkl-nf-hero-stage-card" id="gklNfHeroPosterCard" style="position:relative;z-index:2;width:190px;">
              <img src="${esc(coverUrl)}" alt="${esc(title)}" class="gkl-nf-hero-poster">
            </div>
          </div>
          <div class="gkl-m5-tiles">
            <a class="gkl-m5-tile" href="${root}/puranas/"><span class="gkl-m5-tile-ico">📜</span><strong>18 Mahapuranas</strong><small>965+ Full Stories</small></a>
            <button type="button" class="gkl-m5-tile" data-popup-book="15"><span class="gkl-m5-tile-ico">🏹</span><strong>Ramayana</strong><small>Book 15 · Illustrated</small></button>
            <button type="button" class="gkl-m5-tile" data-popup-book="16"><span class="gkl-m5-tile-ico">☸</span><strong>Mahabharata</strong><small>Book 16 · Dharma</small></button>
            <a class="gkl-m5-tile" href="${root}/thirukkural-classes/"><span class="gkl-m5-tile-ico">🪔</span><strong>Thirukkural</strong><small>133 Adhikarams</small></a>
            <button type="button" class="gkl-m5-tile" data-popup-book="20"><span class="gkl-m5-tile-ico">🛕</span><strong>28 Agamas</strong><small>Temple Sciences</small></button>
            <a class="gkl-m5-tile" href="${root}/sacred-lives/"><span class="gkl-m5-tile-ico">👑</span><strong>108 Sacred Lives</strong><small>Rishis &amp; Saints</small></a>
          </div>`;
        bindHeroBookActions(b);
        themeStageEl.querySelectorAll("[data-popup-book]").forEach((btn) => {
          btn.addEventListener("click", () => {
            const tb = bookByKey.get(btn.dataset.popupBook);
            if (tb) openBookStage(tb, "book");
          });
        });
      } else if (themeId === "6") {
        // MOCKUP #6 (Media): Multi-Category Editorial Bento Showcase
        const bentoBooks = [
          b,
          bookByKey.get("101") || randomShowcaseBooks[1] || b,
          bookByKey.get("12") || randomShowcaseBooks[2] || b,
          bookByKey.get("20") || randomShowcaseBooks[3] || b,
          bookByKey.get("45") || randomShowcaseBooks[4] || b
        ];
        themeStageEl.innerHTML = `
          <div class="gkl-m6-bento">
            <div class="gkl-m6-card lead" data-bento-idx="0">
              <img class="gkl-m6-bg" src="${esc(bookCover(bentoBooks[0], root))}" alt="${esc(bookTitle(bentoBooks[0]))}">
              <div class="gkl-m6-scrim"></div>
              <div class="gkl-m6-body">
                <div class="gkl-m6-kicker">✦ FEATURED · ${esc(bentoBooks[0].tier || "MEDIA")}</div>
                <h2>${esc(bookTitle(bentoBooks[0]))}</h2>
                <p style="margin-bottom:16px;max-width:42ch;">${esc(bookBlurb(bentoBooks[0]))}</p>
                <div class="gkl-nf-cta-row">
                  <button type="button" class="gkl-btn gkl-btn-gold" id="gklNfHeroPrimary" style="padding:10px 18px;font-size:0.84rem;">▶ ${esc(tObj(UI.readNow))}</button>
                  <button type="button" class="gkl-btn gkl-btn-glass" id="gklNfHeroShuffle" style="padding:10px 16px;font-size:0.82rem;">🔀 Shuffle Bento</button>
                </div>
              </div>
            </div>
            <div class="gkl-m6-card" data-bento-idx="1">
              <img class="gkl-m6-bg" src="${esc(bookCover(bentoBooks[1], root))}" alt="${esc(bookTitle(bentoBooks[1]))}">
              <div class="gkl-m6-scrim"></div>
              <div class="gkl-m6-body">
                <div class="gkl-m6-kicker">🪷 SACRED LIVES</div>
                <h4>${esc(bookTitle(bentoBooks[1]))}</h4>
                <p>Illustrated Biography &amp; Audio</p>
              </div>
            </div>
            <div class="gkl-m6-card" data-bento-idx="2">
              <img class="gkl-m6-bg" src="${esc(bookCover(bentoBooks[2], root))}" alt="${esc(bookTitle(bentoBooks[2]))}">
              <div class="gkl-m6-scrim"></div>
              <div class="gkl-m6-body">
                <div class="gkl-m6-kicker">🌱 YOGA &amp; CALM</div>
                <h4>${esc(bookTitle(bentoBooks[2]))}</h4>
                <p>Daily Practice &amp; Reflection</p>
              </div>
            </div>
            <div class="gkl-m6-card" data-bento-idx="3">
              <img class="gkl-m6-bg" src="${esc(bookCover(bentoBooks[3], root))}" alt="${esc(bookTitle(bentoBooks[3]))}">
              <div class="gkl-m6-scrim"></div>
              <div class="gkl-m6-body">
                <div class="gkl-m6-kicker">🛕 TEMPLE &amp; AGAMA</div>
                <h4>${esc(bookTitle(bentoBooks[3]))}</h4>
                <p>36 Temple Histories &amp; Architecture</p>
              </div>
            </div>
            <div class="gkl-m6-card" data-bento-idx="4">
              <img class="gkl-m6-bg" src="${esc(bookCover(bentoBooks[4], root))}" alt="${esc(bookTitle(bentoBooks[4]))}">
              <div class="gkl-m6-scrim"></div>
              <div class="gkl-m6-body">
                <div class="gkl-m6-kicker">🎵 DEVOTIONAL ARTS</div>
                <h4>${esc(bookTitle(bentoBooks[4]))}</h4>
                <p>Sacred Music, Dance &amp; Cinema</p>
              </div>
            </div>
          </div>`;
        bindHeroBookActions(bentoBooks[0]);
        themeStageEl.querySelectorAll("[data-bento-idx]").forEach((card) => {
          card.addEventListener("click", (ev) => {
            if (ev.target.closest("button")) return;
            openBookStage(bentoBooks[parseInt(card.dataset.bentoIdx, 10)], "book");
          });
        });
      } else {
        // MOCKUP #1 (Homepage / All) AND MOCKUP #7 (Sacred Lives Left-Rail TV): Text on Left, Showcase Book on Right
        themeStageEl.innerHTML = `
          <div class="gkl-theme-stage is-book-right">
            <div class="gkl-theme-stage-copy">
              <div class="gkl-nf-tag">✦ ${esc(metaBadge)}</div>
              <h1 class="gkl-nf-title">${esc(title)}</h1>
              <p class="gkl-nf-desc">${esc(blurb)}</p>
              <div class="gkl-nf-cta-row">
                <button type="button" class="gkl-btn gkl-btn-gold" id="gklNfHeroPrimary">▶ ${esc(tObj(UI.readNow))}</button>
                <button type="button" class="gkl-btn gkl-btn-glass" id="gklNfHeroListen">🎧 ${esc(tObj({ en: "Listen", ta: "கேட்க", hi: "सुनें", te: "వినండి" }))}</button>
                <button type="button" class="gkl-btn gkl-btn-glass" id="gklNfHeroShuffle">🔀 ${esc(tObj({ en: "Random Book", ta: "வேறு நூல்", hi: "अन्य पुस्तक", te: "మరో పుస్తకం" }))}</button>
              </div>
            </div>
            <div class="gkl-nf-hero-stage-card" id="gklNfHeroPosterCard" title="${esc(title)}" style="width:236px;">
              <img src="${esc(coverUrl)}" alt="${esc(title)}" class="gkl-nf-hero-poster">
            </div>
          </div>`;
        bindHeroBookActions(b);
      }

      scheduleBillboardAutoAdvance();
    }

    // Card builders for Netflix Swimlanes
    function makeBookCard(b) {
      return {
        type: "book",
        bookKey: String(b.key),
        isPoster: true,
        badge: `Book ${b.key}`,
        img: bookCover(b, root),
        title: bookTitle(b),
        meta: `${b.tier || ""}${b.chapters ? ` · ${b.chapters} ${tObj(UI.chaptersWord)}` : ""}`,
        hoverLabel: tObj(UI.readNow),
        onClick: () => openBookStage(b, "book")
      };
    }

    function makeVideoCard(v, queue, idx, plTitle, isMusic) {
      return {
        type: "video",
        isPoster: false,
        badge: fmtDur(v.duration_s) || "▶ Video",
        img: v.thumb || `https://i.ytimg.com/vi/${encodeURIComponent(v.yt_id)}/hqdefault.jpg`,
        title: v.title,
        meta: plTitle || "",
        hoverLabel: tObj(UI.watchNow),
        onClick: () => openVideoStage({
          title: v.title,
          playlistTitle: plTitle,
          embedUrl: `https://www.youtube.com/embed/${encodeURIComponent(v.yt_id)}?autoplay=1&rel=0`,
          ytUrl: `https://www.youtube.com/watch?v=${encodeURIComponent(v.yt_id)}`,
          queue,
          idx,
          drillUrl: isMusic ? `${root}/audio/` : `${root}/videos/`,
          drillText: isMusic ? tObj(UI.openAudioPage) : tObj(UI.openVideosPage)
        })
      };
    }

    function makeCourseCard(c) {
      return {
        type: "course",
        isPoster: false,
        badge: c.duration || "Course",
        badgeImg: `${root}/assets/badges/${c.id}.png`,
        c1: c.color || "#4F46E5",
        c2: "#0F172A",
        title: courseTitle(c),
        meta: courseCat(c),
        hoverLabel: tObj(UI.openCourse),
        onClick: () => openPageStage({
          kind: `🪷 ${courseCat(c) || "Course"}`,
          title: courseTitle(c),
          url: `${root}/courses/${c.id}/`
        })
      };
    }

    function makeBoardCard(bd) {
      return {
        type: "board",
        isPoster: false,
        badge: "Classes 1–12",
        emoji: bd.emoji,
        c1: bd.c1,
        c2: bd.c2,
        title: tObj(bd.title),
        meta: tObj(bd.sub),
        hoverLabel: tObj(UI.openGuide),
        onClick: () => openPageStage({
          kind: "🏫 School Boards",
          title: tObj(bd.title),
          url: `${root}/${bd.url}`
        })
      };
    }

    function makePortalCard(opts) {
      return {
        type: "portal",
        isPoster: false,
        badge: opts.badge,
        emoji: opts.emoji,
        c1: opts.c1,
        c2: opts.c2,
        title: tObj(opts.title),
        meta: tObj(opts.sub),
        hoverLabel: opts.hover || "Open →",
        onClick: opts.onClick
      };
    }

    function buildPlaylistRow(pl, emoji, drillUrl) {
      if (!isRelevantPlaylist(pl)) return null;
      const plTitle = cleanPlaylistTitle(shortPlLabel(pl.title));
      const q = (pl.items || []).filter((x) => x && x.yt_id && x.title && String(x.title).trim()).map((x) => ({ ...x, _plTitle: plTitle }));
      if (!q.length) return null;
      const isMusic = pl.category === "devotional_songs" || pl.category === "meditation_audio";
      return {
        title: `${emoji} ${plTitle}`,
        sub: `${q.length} ${tObj(UI.videosCount)}`,
        drillUrl: drillUrl || (isMusic ? `${root}/audio/` : `${root}/videos/`),
        items: q.slice(0, 30).map((v, idx) => makeVideoCard(v, q, idx, plTitle, isMusic))
      };
    }

    function buildNetflixCatalogRows() {
      const q = nfSearchQuery.trim().toLowerCase();
      const rows = [];

      // Universal Search Mode across Books + Courses + Videos + School Boards
      if (q) {
        const mBooks = allBooks.filter((b) =>
          `${b.key} ${b.slug} ${b.title_en} ${b.title_ta} ${b.title_hi || ""} ${b.title_te || ""} ${b.desc_en || ""} ${b.tier || ""}`.toLowerCase().includes(q)
        );
        if (mBooks.length) {
          rows.push({
            title: `📚 ${tObj({ en: "Matching Books", ta: "பொருந்தும் நூல்கள்", hi: "मिलती पुस्तकें", te: "సరిపోలే పుస్తకాలు" })}`,
            sub: `${mBooks.length} ${tObj(UI.booksWord)}`,
            drillUrl: `${root}/books/`,
            items: mBooks.map(makeBookCard)
          });
        }

        const mCourses = allCourses.filter((c) =>
          `${c.id} ${c.title_en} ${c.title_ta || ""} ${c.category || ""} ${c.wish_en || ""} ${c.pain_en || ""}`.toLowerCase().includes(q)
        );
        if (mCourses.length) {
          rows.push({
            title: `🪷 ${tObj({ en: "Matching Life & Family Courses", ta: "பொருந்தும் வாழ்வியல் பாடங்கள்", hi: "मिलते पाठ्यक्रम", te: "సరిపోలే కోర్సులు" })}`,
            sub: `${mCourses.length}`,
            drillUrl: `${root}/courses/`,
            items: mCourses.slice(0, 30).map(makeCourseCard)
          });
        }

        const mBoards = SCHOOL_BOARDS.filter((bd) =>
          `${bd.id} ${bd.title.en} ${bd.title.ta} ${bd.sub.en}`.toLowerCase().includes(q)
        );
        if (mBoards.length) {
          rows.push({
            title: `🏫 ${tObj({ en: "Matching Indian School Boards", ta: "பள்ளி வாரியங்கள்", hi: "विद्यालय बोर्ड", te: "పాఠశాల బోర్డులు" })}`,
            sub: `${mBoards.length}`,
            drillUrl: `${root}/boards/`,
            items: mBoards.map(makeBoardCard)
          });
        }

        if (mediaData && mediaData.playlists) {
          const seen = new Set();
          const mVids = [];
          for (const pl of mediaData.playlists.filter(isRelevantPlaylist)) {
            const plLbl = cleanPlaylistTitle(shortPlLabel(pl.title));
            const plMatches = plLbl.toLowerCase().includes(q);
            for (const it of (pl.items || [])) {
              if (!it || !it.yt_id || !it.title || !String(it.title).trim() || seen.has(it.yt_id)) continue;
              if (plMatches || String(it.title || "").toLowerCase().includes(q)) {
                seen.add(it.yt_id);
                mVids.push({ ...it, _plTitle: plLbl, _isMusic: pl.category === "devotional_songs" });
                if (mVids.length >= 48) break;
              }
            }
            if (mVids.length >= 48) break;
          }
          if (mVids.length) {
            rows.push({
              title: `🎬 ${tObj({ en: "Matching Videos, Songs & Temple Histories", ta: "பொருந்தும் காணொளிகள் & பாடல்கள்", hi: "मिलते वीडियो व गीत", te: "సరిపోలే వీడియోలు & పాటలు" })}`,
              sub: `${mVids.length} ${tObj(UI.videosCount)}`,
              drillUrl: `${root}/videos/`,
              items: mVids.map((v, i) => makeVideoCard(v, mVids, i, v._plTitle, v._isMusic))
            });
          }
        }
        return rows;
      }

      const want = (cat) => {
        if (cat === "gurus") return false; // AI Guru is context-sensitive inside every learning book (bottom-left), not a standalone homepage row
        if (nfActiveCat === "all") return true;
        if (nfActiveCat === cat) return true;
        if (nfActiveCat === "academics" && (cat === "boards" || cat === "thirukkural")) return true;
        if (nfActiveCat === "media" && (cat === "music" || cat === "thala" || cat === "series" || cat === "more")) return true;
        if (nfActiveCat === "epics" && (cat === "series" || cat === "books")) return true;
        if (nfActiveCat === "saints" && cat === "books") return true;
        return false;
      };

      // Dedicated Sacred Lives Row first when viewing Sacred Lives (#7)
      if (nfActiveCat === "saints") {
        const saintsBooks = allBooks.filter((b) => {
          const n = parseInt(b.key, 10);
          return !isNaN(n) && n >= 99 && n <= 206;
        });
        if (saintsBooks.length) {
          rows.push({
            title: `👑 ${tObj({ en: "108 Sacred Lives — Saints, Rishis & Siddhars", ta: "108 மகான்கள், ரிஷிகள் & சித்தர்கள்", hi: "108 महापुरुष — संत, ऋषि व सिद्धर", te: "108 మహనీయులు — సంతులు, ఋషులు & సిద్ధులు" })}`,
            sub: `${saintsBooks.length} Volumes`,
            drillUrl: `${root}/sacred-lives/`,
            items: saintsBooks.slice(0, 28).map(makeBookCard)
          });
        }
      }
      const pls = ((mediaData && mediaData.playlists) || []).filter(isRelevantPlaylist);
      const usedPlIds = new Set();
      const findPl = (pred) => {
        const p = pls.find((x) => !usedPlIds.has(x.id) && x.items && x.items.length && pred(x));
        if (p) usedPlIds.add(p.id);
        return p;
      };

      // Row 0 (Returning Visitors Only): Continue Where You Left Off
      if (nfActiveCat === "all") {
        const recentCards = [];
        const seenRecent = new Set();
        for (const r of loadRecentItems()) {
          if (!r || !r.id || seenRecent.has(r.id)) continue;
          seenRecent.add(r.id);
          if (r.kind === "book" && r.bookKey && bookByKey.get(String(r.bookKey))) {
            recentCards.push(makeBookCard(bookByKey.get(String(r.bookKey))));
          } else if (r.kind === "video" && r.embedUrl) {
            recentCards.push({
              type: "video",
              isPoster: false,
              badge: "▶ Resume",
              img: r.img || `${root}/assets/img/sample-classroom-v4-poster.jpg`,
              title: r.title,
              meta: r.playlistTitle || "",
              hoverLabel: tObj(UI.watchNow),
              onClick: () => openVideoStage({
                title: r.title,
                playlistTitle: r.playlistTitle,
                embedUrl: r.embedUrl,
                ytUrl: r.ytUrl,
                drillUrl: r.drillUrl
              })
            });
          }
        }
        try {
          const lp = JSON.parse(localStorage.getItem("gkd_library_progress_v1") || "null");
          if (lp && lp.books) {
            const entries = Object.entries(lp.books)
              .filter(([, v]) => v && v.lastReadAt)
              .sort((a, b) => String(b[1].lastReadAt).localeCompare(String(a[1].lastReadAt)));
            for (const [bk] of entries) {
              if (seenRecent.has(`book:${bk}`)) continue;
              const bObj = bookByKey.get(String(bk));
              if (bObj) {
                seenRecent.add(`book:${bk}`);
                recentCards.push(makeBookCard(bObj));
              }
            }
          }
        } catch {}
        if (recentCards.length) {
          rows.push({
            title: `↺ ${tObj({ en: "Continue Where You Left Off", ta: "விட்ட இடத்திலிருந்து தொடர்க", hi: "जहाँ छोड़ा था वहाँ से जारी रखें", te: "మీరు ఆపిన చోటు నుండి కొనసాగండి" })}`,
            sub: `${recentCards.length}`,
            drillUrl: "",
            items: recentCards.slice(0, 12)
          });
        }
      }

      // Row 1: For Kids & Young Learners (Ages 4-18)
      if (nfActiveCat === "all") {
        const sonItems = [];
        for (const k of ["A", "1", "3", "6", "7", "12"]) {
          if (bookByKey.get(k)) sonItems.push(makeBookCard(bookByKey.get(k)));
        }
        if (courseById.get("reduce-gaming-addiction")) sonItems.push(makeCourseCard(courseById.get("reduce-gaming-addiction")));
        if (courseById.get("overcome-exam-anxiety")) sonItems.push(makeCourseCard(courseById.get("overcome-exam-anxiety")));
        sonItems.push(makeBoardCard(SCHOOL_BOARDS[0]));
        sonItems.push(makePortalCard({
          badge: "6:35 Class",
          emoji: "👩‍🏫",
          c1: "#6D28D9",
          c2: "#1B1035",
          title: { en: "Teacher Lotus Sample Class", ta: "ஆசிரியை தாமரை மாதிரி வகுப்பு", hi: "आचार्या लोटस नमूना कक्षा", te: "టీచర్ లోటస్ నమూనా తరగతి" },
          sub: { en: "Watch how animated lessons work", ta: "அனிமேஷன் வகுப்பு முன்னோட்டம்", hi: "एनिमेटेड पाठ देखें", te: "యానిమేటెడ్ పాఠం చూడండి" },
          hover: "▶ Watch",
          onClick: () => openVideoStage({
            title: "Teacher Lotus — Animated Sample Class (6:35)",
            playlistTitle: "Guru Kula Desam Online Classroom",
            embedUrl: "https://media.gurukuladesam.org/assets/videos/academy/GKD_OnlineClass_Animated_v4_LotusCanonical_G06_Ch02_L01.mp4",
            ytUrl: "",
            drillUrl: `${root}/classroom/`
          })
        }));
        sonItems.push(makePortalCard({
          badge: "90 Seconds",
          emoji: "🎯",
          c1: "#B83814",
          c2: "#2C1208",
          title: { en: "Child Placement Guide", ta: "குழந்தை திறன் மதிப்பீடு", hi: "बाल स्तर मार्गदर्शिका", te: "పిల్లల స్థాయి అంచనా" },
          sub: { en: "Find the right level by age", ta: "வயதுக்கேற்ற பாடத்திட்டம்", hi: "आयु अनुसार योजना पाएँ", te: "వయస్సు ప్రకారం ప్రణాళిక" },
          onClick: () => openPageStage({ kind: "🎯 Placement", title: "Child & Learner Placement Guide", url: `${root}/assessment/` })
        }));
        rows.push({
          title: `🎒 ${tObj({ en: "For Kids & Young Learners (Ages 4–18)", ta: "குழந்தைகள் & மாணவர்களுக்கான பகுதி (வயது 4–18)", hi: "बच्चों व विद्यार्थियों के लिए (आयु 4–18)", te: "పిల్లలు & విద్యార్థుల కోసం (వయస్సు 4–18)" })}`,
          sub: tObj({ en: "Books · Focus · School Help", ta: "நூல்கள் · கவனம் · பள்ளி உதவி", hi: "पुस्तकें · एकाग्रता · स्कूल", te: "పుస్తకాలు · ఏకాగ్రత · స్కూల్" }),
          drillUrl: `${root}/school/`,
          items: sonItems
        });

        // Row 2: For Parents & Peaceful Home
        const parentItems = [];
        for (const cid of ["mindful-vedic-parenting", "marital-harmony-ego-dissolution", "parental-burnout-anger-guilt", "bridging-teen-parent-generation-gap"]) {
          if (courseById.get(cid)) parentItems.push(makeCourseCard(courseById.get(cid)));
        }
        for (const k of ["100", "101", "106", "105"]) {
          if (bookByKey.get(k)) parentItems.push(makeBookCard(bookByKey.get(k)));
        }
        parentItems.push(makePortalCard({
          badge: "Parent Hub",
          emoji: "👨‍👩‍👦",
          c1: "#BE123C",
          c2: "#2B0C16",
          title: { en: "Parent Family Console", ta: "பெற்றோர் குடும்பப் பகுதி", hi: "अभिभावक परिवार कक्ष", te: "పేరెంట్ ఫ్యామిలీ కన్సోల్" },
          sub: { en: "Track child reading & quizzes", ta: "குழந்தை முன்னேற்றக் கண்காணிப்பு", hi: "बच्चे की प्रगति देखें", te: "పిల్లల ప్రగతి చూడండి" },
          onClick: () => openPageStage({ kind: "🏡 Parent Hub", title: "Parent Family Console", url: `${root}/parent/` })
        }));
        parentItems.push(makePortalCard({
          badge: "60-Sec Tool",
          emoji: "🕊️",
          c1: "#0F6E52",
          c2: "#07251C",
          title: { en: "Inner Sanctuary Calm Reset", ta: "60-விநாடி அக அமைதி", hi: "60-सेकंड शांति अभ्यास", te: "60-సెకన్ల ప్రశాంతత" },
          sub: { en: "Instant calm for busy days", ta: "மன அமைதிக்கான எளிய பயிற்சி", hi: "तुरंत मानसिक शांति", te: "తక్షణ మనశ్శాంతి" },
          onClick: () => openPageStage({ kind: "🕊️ Sanctuary", title: "Inner Sanctuary", url: `${root}/sanctuary/` })
        }));
        rows.push({
          title: `🏡 ${tObj({ en: "For Parents & a Peaceful Home", ta: "பெற்றோர் & அமைதியான குடும்ப வாழ்வுக்கு", hi: "अभिभावकों और शांत परिवार के लिए", te: "తల్లిదండ్రులు & ప్రశాంత కుటుంబం కోసం" })}`,
          sub: tObj({ en: "Parenting · Saints · Family Peace", ta: "பெற்றோரியல் · மகான்கள் · இல்லறம்", hi: "अभिभावकत्व · संत · परिवार", te: "పెంపకం · మహానుభావులు · శాంతి" }),
          drillUrl: `${root}/parent/`,
          items: parentItems
        });
      }

      // Row 2B: 18 Live AI Gurus (11 Rishis + 7 Mathas)
      if (want("gurus")) {
        const guruItems = [
          { id: "rishi-gauthamar", badge: "Mathematics", img: `${root}/assets/avatars/sapta_rishi.jpg`, title: "Maharishi Gauthamar", sub: "Step-by-step Math Solver" },
          { id: "rishi-aththiri", badge: "Physics", img: `${root}/assets/avatars/sapta_rishi.jpg`, title: "Maharishi Aththiri", sub: "SI Units & Mechanics" },
          { id: "rishi-kanadhar", badge: "Chemistry", img: `${root}/assets/avatars/sapta_rishi.jpg`, title: "Maharishi Kanadhar", sub: "Equation Balancer & Concepts" },
          { id: "rishi-agaththiyar", badge: "Tamil & Siddha", img: `${root}/assets/avatars/sapta_rishi.jpg`, title: "Maharishi Agaththiyar", sub: "Ilakkanam & Thirumurai" },
          { id: "matha-pirami", badge: "Languages", img: `${root}/assets/avatars/deity_saraswati.jpg`, title: "Annai Pirami", sub: "English, Tamil, Hindi & Arts" },
          { id: "matha-varahi", badge: "Biology & Health", img: `${root}/assets/avatars/deity_saraswati.jpg`, title: "Annai Varahi", sub: "Life Sciences & Ayurveda" },
          { id: "matha-samundi", badge: "Exam Calm", img: `${root}/assets/avatars/deity_abirami.jpg`, title: "Annai Samundi", sub: "Focus, Calm & Confidence" },
          { id: "matha-mahesuwari", badge: "Vedanta", img: `${root}/assets/avatars/deity_saraswati.jpg`, title: "Annai Mahesuwari", sub: "Vedanta & Saiva Siddhanta" }
        ].map((g) => ({
          type: "portal",
          isPoster: false,
          badge: g.badge,
          img: g.img,
          title: g.title,
          meta: g.sub,
          hoverLabel: "💬 Chat →",
          onClick: () => { window.location.href = `${root}/gurus/?guru=${encodeURIComponent(g.id)}`; }
        }));
        rows.push({
          title: `🧘 ${tObj({ en: "18 Live AI Gurus (11 Rishis & 7 Mathas)", ta: "18 நேரலை AI குருக்கள் (11 ரிஷிகள் & 7 மாதர்)", hi: "18 लाइव AI गुरु (11 ऋषि एवं 7 मातर)", te: "18 లైవ్ AI గురువులు (11 ఋషులు & 7 మాతలు)" })}`,
          sub: tObj({ en: "14 Indian Languages · Homework & Wisdom", ta: "14 இந்திய மொழிகள் · பாட உதவி & ஞானம்", hi: "14 भारतीय भाषाएँ · अध्ययन व मार्गदर्शन", te: "14 భారతీయ భాషలు · అధ్యయన సహాయం" }),
          drillUrl: `${root}/gurus/`,
          items: guruItems
        });
      }

      // Row 3: Wing 1 Kids Books
      if (want("books")) {
        const w1 = WINGS[0];
        const b1List = allBooks.filter((b) => b._wing === w1.id);
        rows.push({
          title: `📚 ${tObj(w1.title)}`,
          sub: `${b1List.length} ${tObj(UI.booksWord)} · ${tObj(w1.badge)}`,
          drillUrl: `${root}/books/?filter=foundation`,
          items: b1List.map(makeBookCard)
        });
      }

      // Row 4: Morning Pooja & Top Devotional Music
      if (want("music")) {
        const morning = findPl((p) => p.channel === "gkd" && /Morning Pooja|காலை நேர/i.test(p.title));
        if (morning) rows.push(buildPlaylistRow(morning, "🌅", `${root}/audio/`));
        const murugar = findPl((p) => p.channel === "gkd" && /Murugar/i.test(p.title));
        if (murugar) rows.push(buildPlaylistRow(murugar, "🦚", `${root}/audio/`));
      }

      // Row 5: Thala Varalaru (36 Temples)
      if (want("thala")) {
        const thala = findPl((p) => p.channel === "gkd" && p.category === "thala_varalaru");
        if (thala) rows.push(buildPlaylistRow(thala, "🛕", `${root}/videos/`));
      }

      // Row 6: Wing 2 Teens & Yoga Books
      if (want("books")) {
        const w2 = WINGS[1];
        const b2List = allBooks.filter((b) => b._wing === w2.id);
        rows.push({
          title: `📘 ${tObj(w2.title)}`,
          sub: `${b2List.length} ${tObj(UI.booksWord)} · ${tObj(w2.badge)}`,
          drillUrl: `${root}/books/`,
          items: b2List.map(makeBookCard)
        });
      }

      // Row 7: Student Focus, Exam & Youth Courses
      if (want("courses") && allCourses.length) {
        const studentCourses = allCourses.filter((c) => /Student|Focus|Teen|Core|Respect|Habit|Digital|Exam/i.test(`${c.category} ${c.title_en}`)).slice(0, 20);
        if (studentCourses.length) {
          rows.push({
            title: `🪷 ${tObj({ en: "Student Focus, Habits & Exam Calm Courses", ta: "மாணவர் கவனம், நற்பழக்கம் & தேர்வு அமைதிப் பாடங்கள்", hi: "विद्यार्थी एकाग्रता, आदतें व परीक्षा शांति पाठ", te: "విద్యార్థి ఏకాగ్రత, అలవాట్లు & పరీక్ష ప్రశాంతత కోర్సులు" })}`,
            sub: `${studentCourses.length} courses`,
            drillUrl: `${root}/courses/`,
            items: studentCourses.map(makeCourseCard)
          });
        }
      }

      // Row 8: Thirukkural Series
      if (want("thirukkural")) {
        const tk1 = findPl((p) => p.channel === "gkd" && p.category === "thirukkural" && /அதிகார/.test(p.title));
        if (tk1) rows.push(buildPlaylistRow(tk1, "📜", `${root}/thirukkural-classes/`));
        const tk2 = findPl((p) => p.channel === "gkd" && p.category === "thirukkural");
        if (tk2) rows.push(buildPlaylistRow(tk2, "🎵", `${root}/thirukkural-classes/`));
      }

      // Row 9: Wing 3 Epics, Saints & Biographies
      if (want("books")) {
        const w3 = WINGS[2];
        const b3List = allBooks.filter((b) => b._wing === w3.id);
        rows.push({
          title: `👑 ${tObj(w3.title)}`,
          sub: `${b3List.length} ${tObj(UI.booksWord)}`,
          drillUrl: `${root}/books/`,
          items: b3List.map(makeBookCard)
        });
      }

      // Row 10: Indian School Boards (Classes 1-12)
      if (want("boards")) {
        rows.push({
          title: `🏫 ${tObj({ en: "Indian School Boards (Classes 1–12)", ta: "இந்தியப் பள்ளி வாரியங்கள் (வகுப்பு 1–12)", hi: "भारतीय विद्यालय बोर्ड (कक्षा 1–12)", te: "భారతీయ పాఠశాల బోర్డులు (1–12 తరగతులు)" })}`,
          sub: "CBSE · Samacheer · ICSE · State Boards",
          drillUrl: `${root}/boards/`,
          items: SCHOOL_BOARDS.map(makeBoardCard)
        });
      }

      // Row 11-12: 18 Mahapuranas, Devi Bhagavatam & 63 Nayanmargal
      if (want("series")) {
        const puranaCards = [
          { emoji: "📜", c1: "#991B1B", c2: "#2C0A0A", badge: "24 Epics", title: { en: "All 18 Mahapuranas & 6 Itihasas", ta: "18 மகாபுராணங்கள் & 6 இதிகாசங்கள்", hi: "सभी 18 महापुराण एवं 6 इतिहास", te: "అన్ని 18 మహాపురాణాలు & 6 ఇతిహాసాలు" }, sub: { en: "965+ unabridged stories in 4 languages", ta: "965+ முழுக் கதைகள் · 4 மொழிகள்", hi: "965+ संपूर्ण कथाएँ · 4 भाषाएँ", te: "965+ సంపూర్ణ కథలు · 4 భాషలు" }, url: `${root}/puranas/` },
          { emoji: "🪷", c1: "#B45309", c2: "#291404", badge: "108 Volumes", title: { en: "108 Sacred Lives Encyclopedia", ta: "108 மகான்கள் வரலாற்றுக் களஞ்சியம்", hi: "108 महापुरुष जीवनियाँ", te: "108 మహనీయుల చరిత్రలు" }, sub: { en: "Rishis, Siddhars, Saints & Mathas", ta: "ரிஷிகள், சித்தர்கள், மகான்கள் & மடங்கள்", hi: "ऋषि, सिद्धर, संत एवं मठ", te: "ఋషులు, సిద్ధులు, సంతులు & మఠాలు" }, url: `${root}/sacred-lives/` }
        ].map((p) => makePortalCard({
          badge: p.badge,
          emoji: p.emoji,
          c1: p.c1,
          c2: p.c2,
          title: p.title,
          sub: p.sub,
          hover: "Open →",
          onClick: () => { window.location.href = p.url; }
        }));
        rows.push({
          title: `📜 ${tObj({ en: "18 Mahapuranas, Itihasas & 108 Sacred Lives", ta: "18 மகாபுராணங்கள், இதிகாசங்கள் & 108 மகான்கள்", hi: "18 महापुराण, इतिहास एवं 108 महापुरुष", te: "18 మహాపురాణాలు, ఇతిహాసాలు & 108 మహనీయులు" })}`,
          sub: tObj({ en: "Sacred Libraries & Biographies", ta: "புனிதப் பெருநூல்கள் & வரலாறுகள்", hi: "पावन ग्रंथ व जीवनियाँ", te: "పవిత్ర గ్రంథాలు & చరిత్రలు" }),
          drillUrl: `${root}/puranas/`,
          items: puranaCards
        });
        const devi = findPl((p) => p.channel === "gkd" && /தேவி பாகவதம்/i.test(p.title));
        if (devi) rows.push(buildPlaylistRow(devi, "🌺", `${root}/videos/`));
        const nayan = findPl((p) => p.channel === "gkd" && /நாயன்மார்கள்/i.test(p.title));
        if (nayan) rows.push(buildPlaylistRow(nayan, "🔱", `${root}/videos/`));
      }

      // Row 13-14: Shiva, Amman, Vishnu, Vinayagar, Devaram, Thiruppugazh Music
      if (want("music")) {
        const shiva = findPl((p) => p.channel === "gkd" && /Lord Shiva/i.test(p.title));
        if (shiva) rows.push(buildPlaylistRow(shiva, "🔱", `${root}/audio/`));
        const amman = findPl((p) => p.channel === "gkd" && /Amman/i.test(p.title));
        if (amman) rows.push(buildPlaylistRow(amman, "🌺", `${root}/audio/`));
        const vishnu = findPl((p) => p.channel === "gkd" && /Vishnu/i.test(p.title));
        if (vishnu) rows.push(buildPlaylistRow(vishnu, "🪷", `${root}/audio/`));
        const devaram = findPl((p) => p.channel === "gkd" && /தேவாரம்|திருப்புகழ்/i.test(p.title));
        if (devaram) rows.push(buildPlaylistRow(devaram, "🎵", `${root}/audio/`));
      }

      // Row 15: Wing 4 Devotion, Temples & Classical Arts Books
      if (want("books")) {
        const w4 = WINGS[3];
        const b4List = allBooks.filter((b) => b._wing === w4.id);
        rows.push({
          title: `🏛️ ${tObj(w4.title)}`,
          sub: `${b4List.length} ${tObj(UI.booksWord)}`,
          drillUrl: `${root}/books/`,
          items: b4List.map(makeBookCard)
        });
      }

      // Row 16: Marriage, Family & Emotional Peace Courses
      if (want("courses") && allCourses.length) {
        const famCourses = allCourses.filter((c) => /Marriage|Family|Parent|Emotional|Peace|Healing/i.test(`${c.category} ${c.title_en}`)).slice(0, 24);
        if (famCourses.length) {
          rows.push({
            title: `🏡 ${tObj({ en: "Marriage, Parenting & Emotional Peace Courses", ta: "இல்லறம், பெற்றோரியல் & மன அமைதிப் பாடங்கள்", hi: "विवाह, अभिभावकत्व व मानसिक शांति पाठ", te: "వివాహం, పెంపకం & మనశ్శాంతి కోర్సులు" })}`,
            sub: `${famCourses.length} courses`,
            drillUrl: `${root}/courses/`,
            items: famCourses.map(makeCourseCard)
          });
        }
      }

      // Row 17: Wing 5 Vedic Sciences & Heritage Books
      if (want("books")) {
        const w5 = WINGS[4];
        const b5List = allBooks.filter((b) => b._wing === w5.id);
        rows.push({
          title: `🔬 ${tObj(w5.title)}`,
          sub: `${b5List.length} ${tObj(UI.booksWord)}`,
          drillUrl: `${root}/books/`,
          items: b5List.map(makeBookCard)
        });
      }

      // Row 18: Remaining Purana & Sacred Tamil Series
      if (want("series")) {
        for (const p of pls) {
          if (usedPlIds.has(p.id) || p.channel !== "gkd" || p.category !== "tamil_series" || !p.items?.length) continue;
          usedPlIds.add(p.id);
          const row = buildPlaylistRow(p, "📖", `${root}/videos/`);
          if (row) rows.push(row);
        }
      }

      // Row 19: Wing 6 Special Deep-Study Collections
      if (want("books")) {
        const w6 = WINGS[5];
        const b6List = allBooks.filter((b) => b._wing === w6.id);
        rows.push({
          title: `📜 ${tObj(w6.title)}`,
          sub: `${b6List.length} ${tObj(UI.booksWord)}`,
          drillUrl: `${root}/books/`,
          items: b6List.map(makeBookCard)
        });
      }

      // Row 20+: Remaining Devotional Music Playlists
      if (want("music")) {
        for (const p of pls) {
          if (usedPlIds.has(p.id) || p.channel !== "gkd" || p.category !== "devotional_songs" || !p.items?.length) continue;
          if (/Discography|Other Songs/i.test(p.title) && nfActiveCat === "all") continue;
          usedPlIds.add(p.id);
          const row = buildPlaylistRow(p, "🎵", `${root}/audio/`);
          if (row) rows.push(row);
        }
      }

      // Remaining Courses (all 108 browsable in chunks of 20)
      if (want("courses") && allCourses.length) {
        const shownIds = new Set(rows.flatMap((r) => r.items).filter((it) => it.type === "course").map((it) => it.title));
        const remCourses = allCourses.filter((c) => !shownIds.has(courseTitle(c)));
        const chunks = chunkArray(remCourses, 22);
        chunks.forEach((ch, idx) => {
          rows.push({
            title: `🌟 ${tObj({ en: `Life, Healing & Career Guidance (${idx + 1})`, ta: `வாழ்வியல், அக நலம் & பணி வழிகாட்டல் (${idx + 1})`, hi: `जीवन, आंतरिक शांति व कार्य मार्गदर्शन (${idx + 1})`, te: `జీవన, అంతరంగ స్వస్థత & వృత్తి మార్గదర్శనం (${idx + 1})` })}`,
            sub: `${ch.length} courses`,
            drillUrl: `${root}/courses/`,
            items: ch.map(makeCourseCard)
          });
        });
      }

      // More Wisdom Channels (@karmicgenie — Dharmic Wisdom, Thirumurai, Thiruvarutpa & Meditation)
      if (want("more")) {
        for (const p of pls) {
          if (usedPlIds.has(p.id) || p.channel !== "karmicgenie" || !p.items?.length) continue;
          usedPlIds.add(p.id);
          const row = buildPlaylistRow(p, "✨", `${root}/videos/`);
          if (row) rows.push(row);
        }
      }

      return rows.filter(Boolean);
    }

    function appendNextNetflixBatch() {
      if (!nfRowsMount) return;
      if (nfRenderedRows >= nfBuiltRows.length) {
        if (nfSentinel) {
          nfSentinel.innerHTML = nfBuiltRows.length
            ? `✦ ${esc(tObj({ en: "You've browsed every shelf in this catalog! Switch filters above or open any original page to dive deeper.", ta: "இந்தப் பிரிவின் அனைத்துத் தொகுப்புகளையும் பார்த்துவிட்டீர்கள்! மேலே உள்ள வடிகட்டிகளை மாற்றி மேலும் காணுங்கள்.", hi: "आपने इस संग्रह की सभी पंक्तियाँ देख ली हैं!", te: "ఈ విభాగంలోని అన్ని వరుసలు చూశారు!" }))}`
            : esc(tObj(UI.noMatches));
        }
        return;
      }

      const slice = nfBuiltRows.slice(nfRenderedRows, nfRenderedRows + NF_BATCH);
      slice.forEach((row, offset) => {
        const rowIndex = nfRenderedRows + offset;
        const sec = document.createElement("section");
        sec.className = "gkl-nf-row";

        const cardsHtml = row.items.map((item, idx) => {
          let mediaInner = "";
          if (item.img) {
            mediaInner = `<img src="${esc(item.img)}" alt="${esc(item.title)}" loading="lazy" decoding="async" onerror="this.onerror=null;this.src='${esc(root)}/assets/img/sample-classroom-v4-poster.jpg';">`;
          } else if (item.badgeImg) {
            mediaInner = `
              <div class="gkl-nf-card-art" style="--card-c1:${esc(item.c1)};--card-c2:${esc(item.c2)};">
                <img src="${esc(item.badgeImg)}" alt="${esc(item.title)}" loading="lazy" style="width:74px;height:74px;object-fit:contain;filter:drop-shadow(0 6px 14px rgba(0,0,0,0.45));">
              </div>
            `;
          } else {
            mediaInner = `
              <div class="gkl-nf-card-art" style="--card-c1:${esc(item.c1)};--card-c2:${esc(item.c2)};">
                <div style="font-size:2.3rem;line-height:1;">${esc(item.emoji || "✦")}</div>
              </div>
            `;
          }

          return `
            <div class="gkl-nf-card ${item.isPoster ? "is-poster" : ""}" role="button" tabindex="0" data-nf-row="${rowIndex}" data-nf-item="${idx}" aria-label="${esc(item.title)}">
              <div class="gkl-nf-card-media">
                ${mediaInner}
                ${item.badge ? `<span class="gkl-nf-card-badge">${esc(item.badge)}</span>` : ""}
                
                <div class="gkl-nf-card-hover"><span class="gkl-nf-hover-pill">${esc(item.hoverLabel || "Open")}</span></div>
              </div>
              <div class="gkl-nf-card-body">
                <div class="gkl-nf-card-title">${esc(item.title)}</div>
                <div class="gkl-nf-card-meta">${esc(item.meta || "")}</div>
              </div>
            </div>
          `;
        }).join("");

        sec.innerHTML = `
          <div class="gkl-nf-row-head">
            <h2 class="gkl-nf-row-title">
              <span>${esc(row.title)}</span>
              ${row.sub ? `<span class="gkl-nf-row-sub">${esc(row.sub)}</span>` : ""}
            </h2>
            ${row.items && row.items.length ? `<button type="button" class="gkl-nf-row-drill" data-nf-open-all="1">${esc(tObj(UI.drillPage))}</button>` : ""}
          </div>
          <div class="gkl-nf-rail-wrap">
            <button type="button" class="gkl-nf-arrow prev" aria-label="Scroll left">‹</button>
            <div class="gkl-nf-rail">${cardsHtml}</div>
            <button type="button" class="gkl-nf-arrow next" aria-label="Scroll right">›</button>
          </div>
        `;

        const rail = sec.querySelector(".gkl-nf-rail");
        const prev = sec.querySelector(".gkl-nf-arrow.prev");
        const next = sec.querySelector(".gkl-nf-arrow.next");
        if (prev && rail) prev.addEventListener("click", () => rail.scrollBy({ left: -rail.clientWidth * 0.78, behavior: "smooth" }));
        if (next && rail) next.addEventListener("click", () => rail.scrollBy({ left: rail.clientWidth * 0.78, behavior: "smooth" }));

        sec.querySelectorAll("[data-nf-item]").forEach((btn) => {
          btn.addEventListener("click", (ev) => {
            if (ev.target && ev.target.closest && ev.target.closest("[data-gkd-dl-key]")) return;
            const it = row.items[parseInt(btn.dataset.nfItem, 10)];
            if (it && typeof it.onClick === "function") it.onClick();
          });
          btn.addEventListener("keydown", (ev) => {
            if (ev.key === "Enter" || ev.key === " ") {
              ev.preventDefault();
              const it = row.items[parseInt(btn.dataset.nfItem, 10)];
              if (it && typeof it.onClick === "function") it.onClick();
            }
          });
        });

        sec.querySelectorAll("[data-gkd-dl-key]").forEach((dlBtn) => {
          dlBtn.addEventListener("click", (ev) => {
            ev.stopPropagation();
            ev.preventDefault();
            if (window.GkdBookDownload && window.GkdBookDownload.openMenu) {
              window.GkdBookDownload.openMenu(dlBtn.dataset.gkdDlKey, dlBtn);
            }
          });
        });

        const openAllBtn = sec.querySelector("[data-nf-open-all]");
        if (openAllBtn) {
          openAllBtn.addEventListener("click", (ev) => {
            ev.preventDefault();
            let ov = document.getElementById("gklNfCollectionOverlay");
            if (!ov) {
              ov = document.createElement("div");
              ov.id = "gklNfCollectionOverlay";
              ov.className = "gkl-nf-coll-ov";
              ov.innerHTML = `<div class="gkl-nf-coll-head"><div><h2 class="gkl-nf-coll-title"></h2><div class="gkl-nf-coll-sub"></div></div><button type="button" class="gkl-nf-coll-close" aria-label="Close">✕</button></div><div class="gkl-nf-coll-grid"></div>`;
              document.body.appendChild(ov);
              ov.querySelector(".gkl-nf-coll-close").onclick = () => {
                ov.classList.remove("open");
                document.body.style.overflow = "";
              };
              document.addEventListener("keydown", (ke) => {
                if (ke.key === "Escape" && ov.classList.contains("open")) {
                  ov.classList.remove("open");
                  document.body.style.overflow = "";
                }
              });
            }
            ov.querySelector(".gkl-nf-coll-title").textContent = row.title || "";
            ov.querySelector(".gkl-nf-coll-sub").textContent = `${row.sub ? row.sub + " · " : ""}${row.items.length} items`;
            const grid = ov.querySelector(".gkl-nf-coll-grid");
            grid.innerHTML = cardsHtml;
            grid.querySelectorAll("img").forEach((im) => {
              im.loading = "eager";
              const ds = im.getAttribute("data-src");
              if (ds) im.src = ds;
              else if (im.getAttribute("src")) im.src = im.getAttribute("src");
            });
            grid.querySelectorAll("[data-nf-item]").forEach((card) => {
              card.addEventListener("click", () => {
                const it = row.items[parseInt(card.dataset.nfItem, 10)];
                if (it && typeof it.onClick === "function") it.onClick();
              });
            });
            ov.classList.add("open");
            document.body.style.overflow = "hidden";
          });
        }

        nfRowsMount.appendChild(sec);
      });

      nfRenderedRows += slice.length;
      if (nfSentinel) {
        if (nfRenderedRows < nfBuiltRows.length) {
          nfSentinel.innerHTML = `↓ ${esc(tObj({ en: `Loading more shelves (${nfRenderedRows} of ${nfBuiltRows.length} loaded)…`, ta: `மேலும் தொகுப்புகள் ஏற்றப்படுகின்றன (${nfRenderedRows}/${nfBuiltRows.length})…`, hi: `और श्रेणियाँ लोड हो रही हैं (${nfRenderedRows}/${nfBuiltRows.length})…`, te: `మరిన్ని వరుసలు లోడ్ అవుతున్నాయి (${nfRenderedRows}/${nfBuiltRows.length})…` }))}`;
        } else {
          nfSentinel.innerHTML = `✦ ${esc(tObj({ en: `All ${nfBuiltRows.length} shelves loaded · Click any card for 86% Reader / Theater or use "Open Full Section ↗" to drill down.`, ta: `அனைத்து ${nfBuiltRows.length} தொகுப்புகளும் ஏற்றப்பட்டன · எதையும் தொட்டு 86% முழுத்திரையில் காணலாம்.`, hi: `सभी ${nfBuiltRows.length} श्रेणियाँ लोड हो चुकी हैं।`, te: `మొత్తం ${nfBuiltRows.length} వరుసలు లోడ్ అయ్యాయి.` }))}`;
        }
      }
    }

    function rebuildNetflixRows() {
      if (!nfRowsMount) return;
      nfRowsMount.innerHTML = "";
      nfRenderedRows = 0;
      nfBuiltRows = buildNetflixCatalogRows();
      appendNextNetflixBatch();
    }

    // Infinite scroll observer
    if (nfSentinel && "IntersectionObserver" in window) {
      const io = new IntersectionObserver((entries) => {
        if (activeFrontMode !== "netflix") return;
        for (const entry of entries) {
          if (entry.isIntersecting && nfRenderedRows < nfBuiltRows.length) {
            appendNextNetflixBatch();
          }
        }
      }, { rootMargin: "360px 0px" });
      io.observe(nfSentinel);
    }

    // ------------------------------------------------------------------
    // 7. WIRE ALL CONTROLS & LANGUAGE OBSERVER
    // ------------------------------------------------------------------
    if (libSearchInput) {
      libSearchInput.addEventListener("input", () => {
        libSearchQuery = libSearchInput.value;
        if (libSearchClear) libSearchClear.classList.toggle("visible", libSearchQuery.length > 0);
        renderLibrary();
      });
    }
    if (libSearchClear && libSearchInput) {
      libSearchClear.addEventListener("click", () => {
        libSearchInput.value = "";
        libSearchQuery = "";
        libSearchClear.classList.remove("visible");
        renderLibrary();
        libSearchInput.focus();
      });
    }

    shelfViewBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        shelfViewMode = btn.dataset.gklView;
        shelfViewBtns.forEach((b) => b.classList.toggle("active", b.dataset.gklView === shelfViewMode));
        renderLibrary();
      });
    });

    agePills.forEach((pill) => {
      pill.addEventListener("click", () => {
        activeFamilyKey = pill.dataset.gklAge;
        renderFamilyStarter();
      });
    });

    mediaTabs.forEach((tab) => {
      tab.addEventListener("click", () => {
        activeMediaTab = tab.dataset.gklMediaTab;
        activePlaylistId = "ALL";
        mediaShownCount = 12;
        renderMediaPavilion();
      });
    });

    if (mediaMoreBtn) {
      mediaMoreBtn.addEventListener("click", () => {
        mediaShownCount += 12;
        renderMediaPavilion();
      });
    }

    if (nfSearchInput) {
      if (initialQuery) {
        nfSearchInput.value = initialQuery;
        if (nfSearchClear) nfSearchClear.classList.add("visible");
      }
      nfSearchInput.addEventListener("input", () => {
        nfSearchQuery = nfSearchInput.value;
        if (nfSearchClear) nfSearchClear.classList.toggle("visible", nfSearchQuery.length > 0);
        rebuildNetflixRows();
      });
    }
    if (nfSearchClear && nfSearchInput) {
      nfSearchClear.addEventListener("click", () => {
        nfSearchInput.value = "";
        nfSearchQuery = "";
        nfSearchClear.classList.remove("visible");
        rebuildNetflixRows();
        nfSearchInput.focus();
      });
    }

    if (topSearchBtn && inlineSearchDrawer) {
      topSearchBtn.addEventListener("click", () => {
        const isOpen = inlineSearchDrawer.classList.toggle("open");
        if (isOpen && nfSearchInput) nfSearchInput.focus();
      });
    }

    function setActiveCategory(cat, pushUrl = true) {
      nfActiveCat = CAT_TO_THEME[cat] ? cat : "all";
      nfCatBtns.forEach((b) => b.classList.toggle("active", b.dataset.gklNfCat === nfActiveCat));
      randomShowcaseBooks = pickRandomShowcaseBooks(5, nfActiveCat);
      nfSpotlightIdx = 0;
      applyCategoryThemeChrome(nfActiveCat);
      renderNetflixBillboard();
      rebuildNetflixRows();
      if (pushUrl) {
        try {
          const u = new URL(location.href);
          if (nfActiveCat === "all") u.searchParams.delete("cat");
          else u.searchParams.set("cat", nfActiveCat);
          history.replaceState(null, "", u.toString());
        } catch {}
      }
      window.scrollTo({ top: 0, behavior: "smooth" });
    }

    // Initialize category from ?cat= if provided
    try {
      const initCat = new URLSearchParams(location.search).get("cat");
      if (initCat && CAT_TO_THEME[initCat]) {
        nfActiveCat = initCat;
        nfCatBtns.forEach((b) => b.classList.toggle("active", b.dataset.gklNfCat === nfActiveCat));
        applyCategoryThemeChrome(nfActiveCat);
      }
    } catch {}

    nfCatBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        setActiveCategory(btn.dataset.gklNfCat, true);
      });
    });

    const langObserver = new MutationObserver(() => {
      renderWingTabs();
      renderLibrary();
      renderFamilyStarter();
      if (mediaData) renderMediaPavilion();
      if (activeFrontMode === "netflix") {
        renderNetflixBillboard();
        rebuildNetflixRows();
      }
    });
    langObserver.observe(document.documentElement, { attributes: true, attributeFilter: ["data-lang"] });

    // Apply initial mode immediately
    applyFrontMode(activeFrontMode, false);

    // ------------------------------------------------------------------
    // 8. FETCH ALL 3 DATA CATALOGS IN PARALLEL
    // ------------------------------------------------------------------
    try {
      const [libRes, mediaRes, courseRes] = await Promise.all([
        fetch(`${root}/data/library_index.json`),
        fetch(`${root}/data/media_vault.json`),
        fetch(`${root}/data/character_courses.json`)
      ]);

      if (libRes.ok) {
        const raw = await libRes.json();
        const seen = new Set();
        allBooks = [];
        for (const b of raw) {
          const k = String(b.key);
          if (seen.has(k)) continue;
          seen.add(k);
          b._wing = assignWing(b);
          allBooks.push(b);
          bookByKey.set(k, b);
        }
      }

      if (mediaRes.ok) {
        mediaData = await mediaRes.json();
      }

      if (courseRes.ok) {
        const cc = await courseRes.json();
        allCourses = Array.isArray(cc.courses) ? cc.courses : [];
        allCourses.forEach((c) => courseById.set(c.id, c));
      }

      renderWingTabs();
      renderLibrary();
      renderFamilyStarter();
      if (mediaData) renderMediaPavilion();

      if (activeFrontMode === "netflix") {
        renderNetflixBillboard();
        rebuildNetflixRows();
      }
    } catch (err) {
      console.error("[GKL] Failed to load front catalog:", err);
      if (libraryMount) {
        libraryMount.innerHTML = `<div class="gkl-empty-state">Unable to load bookshelves right now. <a href="${root}/books/" style="color:#F6DF9C;text-decoration:underline;">Open Full Book Directory →</a></div>`;
      }
    }
  }

  window.GKL_INIT_HOME = initGrandLibraryHome;

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initGrandLibraryHome);
  } else {
    initGrandLibraryHome();
  }
})();
