/**
 * Guru Kula Desam — Clean Netflix-Style Visual Hub Shell (v2.0)
 * Mounts an uncluttered, content-first visual navigation rail tailored to each
 * primary content menu:
 *   /levels/  (Academics)
 *   /gurus/   (AI Gurus — compact channel rail above live chat)
 *   /books/   (Library)
 *   /courses/ (Counseling)
 *   /videos/  (Media)
 *
 * Intentionally NOT mounted on /enroll/ (Join), /about/, or /contact/ so those
 * pages remain quiet, direct, and free of promotional banners.
 */
(() => {
  "use strict";

  function getLang() {
    const l = document.documentElement.dataset.lang || "en";
    return (l === "ta" || l === "hi" || l === "te") ? l : "en";
  }

  function pick(obj) {
    if (!obj) return "";
    if (typeof obj === "string") return obj;
    const l = getLang();
    return obj[l] || obj.en || "";
  }

  function esc(s) {
    return String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function getRoot() {
    return (window.VWA_ROOT || "..").replace(/\/+$/, "");
  }

  const HUBS = {
    levels: {
      gradient: "linear-gradient(125deg, #0D111C 0%, #1E1B4B 52%, #431407 100%)",
      badge: { en: "Academics · Pre-KG to PhD & Indian Boards", ta: "கல்வி · மழலையர் முதல் முனைவர் & இந்தியப் பள்ளி வாரியங்கள்", hi: "शिक्षा · प्री-केजी से पीएचडी एवं भारतीय बोर्ड", te: "విద్య · ప్రీ-కేజీ నుండి పీహెచ్‌డీ & భారతీయ బోర్డులు" },
      title: { en: "Learn at Your Own Pace", ta: "உங்கள் வேகத்தில் கற்க", hi: "अपनी गति से सीखें", te: "మీ వేగంతో నేర్చుకోండి" },
      sub: { en: "7-Level Vedic Gurukulam Path, CBSE / Samacheer Kalvi / ICSE chapters, and weekly Thirukkural classes.", ta: "7-நிலை வேத குருகுலப் பாதை, CBSE / சமச்சீர் கல்வி / ICSE பாடங்கள் மற்றும் திருக்குறள் இணைய வகுப்புகள்.", hi: "7-स्तरीय वैदिक गुरुकुल पथ, CBSE / समचीर / ICSE अध्याय और साप्ताहिक तिरुक्कुरल कक्षाएँ।", te: "7-స్థాయిల వైదిక గురుకుల మార్గం, CBSE / సమచీర్ / ICSE పాఠాలు మరియు తిరుక్కురళ్ తరగతులు." },
      ctas: [
        { href: "boards/", primary: true, label: { en: "🏫 Indian School Boards (1–12)", ta: "🏫 இந்தியப் பள்ளி வாரியங்கள் (1–12)", hi: "🏫 भारतीय स्कूल बोर्ड (1–12)", te: "🏫 భారతీయ పాఠశాల బోర్డులు (1–12)" } },
        { href: "thirukkural-classes/", label: { en: "📜 Thirukkural Classes", ta: "📜 திருக்குறள் வகுப்புகள்", hi: "📜 तिरुक्कुरल कक्षाएं", te: "📜 తిరుక్కురళ్ తరగతులు" } },
        { href: "assessment/", label: { en: "🎯 Placement Guide", ta: "🎯 திறன் வழிகாட்டி", hi: "🎯 स्तर मार्गदर्शिका", te: "🎯 స్థాయి మార్గదర్శి" } },
      ],
      rowTitle: { en: "Academic Channels", ta: "கல்விப் பிரிவுகள்", hi: "शैक्षणिक विभाग", te: "విద్యా విభాగాలు" },
      tiles: [
        { href: "boards/?board=cbse&class=10", tag: "Classes 1–12", title: { en: "Indian School Boards", ta: "இந்தியப் பள்ளி வாரியங்கள்" }, desc: { en: "CBSE, Samacheer Kalvi, ICSE & NIOS", ta: "CBSE, சமச்சீர் கல்வி, ICSE & NIOS" }, img: "assets/chapters/dharma_17_learning_scriptures_olai_chuvadi.jpg", tint: "linear-gradient(135deg,#2563EB,#1E3A8A)" },
        { href: "thirukkural-classes/", tag: "133 Chapters", title: { en: "Thirukkural Classes", ta: "திருக்குறள் வகுப்புகள்" }, desc: { en: "266 living stories, songs & circles", ta: "266 வாழ்வியல் கதைகள் & இசை" }, img: "assets/chapters/gentle_justice_governance.jpg", tint: "linear-gradient(135deg,#D97706,#9A3412)" },
        { href: "classroom/", tag: "Live Circles", title: { en: "Classes & Live Q&A", ta: "நேரலை வகுப்புகள் & கேள்வி-பதில்" }, desc: { en: "Teacher-led weekly sessions", ta: "வாராந்திர நேரலை வகுப்புகள்" }, img: "assets/chapters/dharma_09_guru_dakshina_reverence.jpg", tint: "linear-gradient(135deg,#0D9488,#065F46)" },
        { href: "school/", tag: "Pre-KG – Gr 12", title: { en: "School Division", ta: "பள்ளிப் பிரிவு" }, desc: { en: "Character, Bhakti, Yoga & habits", ta: "நற்பண்பு, பக்தி, யோகம் & பழக்கம்" }, img: "assets/chapters/children_feeding_creatures.jpg", tint: "linear-gradient(135deg,#EA580C,#991B1B)" },
        { href: "college/", tag: "Undergraduate", title: { en: "College Division", ta: "கல்லூரிப் பிரிவு" }, desc: { en: "Logic, Vedangas, Ramayana & Mahabharata", ta: "தர்க்கம், வேதாங்கம், இதிகாசங்கள்" }, img: "assets/chapters/grade11_pancha_koshas.jpg", tint: "linear-gradient(135deg,#7C3AED,#4C1D95)" },
        { href: "university/", tag: "PG & PhD", title: { en: "University & Research", ta: "பல்கலை & ஆராய்ச்சி" }, desc: { en: "Agamas, Siddhanta & Upanishads", ta: "ஆகமம், சித்தாந்தம் & உபநிடதம்" }, img: "assets/chapters/grade12_grihastha_nirvana.jpg", tint: "linear-gradient(135deg,#BE123C,#881337)" },
        { href: "study-plan/", tag: "Routine", title: { en: "Personal Study Plan", ta: "தனிப்பயன் பாடத்திட்டம்" }, desc: { en: "15-min daily study routine", ta: "15 நிமிட அன்றாடக் கற்றல் திட்டம்" }, img: "assets/chapters/dharma_05_sandhyavandanam_riverbank.jpg", tint: "linear-gradient(135deg,#0284C7,#0C4A6E)" },
      ],
    },

    gurus: {
      compact: true,
      gradient: "linear-gradient(125deg, #09111B 0%, #063A37 52%, #172554 100%)",
      rowTitle: { en: "Choose a Guru Circle · 11 Rishis & 7 Mathas", ta: "விருப்பமான குரு பிரிவு · 11 ரிஷிகள் & 7 மாதர்", hi: "गुरु मंडल चुनें · 11 ऋषि एवं 7 मातर", te: "గురు విభాగం ఎంచుకోండి · 11 ఋషులు & 7 మాతలు" },
      tiles: [
        { href: "gurus/?mind=intelligent", tag: "11 Rishis", title: { en: "STEM, Logic & Tamil", ta: "கணிதம், அறிவியல் & தமிழ்" }, desc: { en: "Math, Physics, Chemistry, CS & Ilakkanam", ta: "கணிதம், இயற்பியல், வேதியியல் & தமிழ்" }, img: "assets/avatars/sapta_rishi.jpg", tint: "linear-gradient(135deg,#1D4ED8,#1E3A8A)" },
        { href: "gurus/?mind=emotional", tag: "7 Mathas", title: { en: "Languages, Calm & Vedanta", ta: "மொழிகள், மன அமைதி & வேதாந்தம்" }, desc: { en: "English, Biology, Parenting & Clarity", ta: "மொழிகள், உயிரியல், பெற்றோரியல் & ஞானம்" }, img: "assets/avatars/deity_saraswati.jpg", tint: "linear-gradient(135deg,#BE185D,#831843)" },
        { href: "gurus/?guru=matha-samundi", tag: "Exam Calm", title: { en: "Annai Samundi", ta: "அன்னை சாமுண்டி" }, desc: { en: "Focus, calm & exam confidence", ta: "தேர்வு அமைதி & தன்னம்பிக்கை" }, img: "assets/avatars/deity_abirami.jpg", tint: "linear-gradient(135deg,#9333EA,#581C87)" },
        { href: "boards/", tag: "Classes 1–12", title: { en: "School Board Gurus", ta: "பள்ளி வாரிய குருக்கள்" }, desc: { en: "Chapter-by-chapter CBSE & Samacheer", ta: "CBSE & சமச்சீர் இயல் வாரியான உதவி" }, img: "assets/chapters/dharma_17_learning_scriptures_olai_chuvadi.jpg", tint: "linear-gradient(135deg,#0D9488,#115E59)" },
        { href: "sacred-lives/", tag: "108 Biographies", title: { en: "108 Sacred Lives", ta: "108 மகான்கள் வரலாறு" }, desc: { en: "Rishis, Siddhars, Saints & Mathas", ta: "ரிஷிகள், சித்தர்கள், நாயன்மார் & மகான்கள்" }, img: "assets/chapters/grade10_arunagirinathar_murugan_grace.jpg", tint: "linear-gradient(135deg,#D97706,#92400E)" },
      ],
    },

    books: {
      gradient: "linear-gradient(125deg, #0D111C 0%, #450A0A 52%, #7C2D12 100%)",
      badge: { en: "The Library · 214 Illustrated Books · 4 Languages", ta: "குருகுல நூலகம் · 214 படக்கதை நூல்கள் · 4 மொழிகள்", hi: "पुस्तकालय · 214 सचित्र पुस्तकें · 4 भाषाएँ", te: "గ్రంథాలయం · 214 సచిత్ర పుస్తకాలు · 4 భాషలు" },
      title: { en: "Read Any Book in 3D or Web View", ta: "எந்த நூலையும் 3D அல்லது வலை வடிவில் படியுங்கள்", hi: "किसी भी पुस्तक को 3D या वेब रूप में पढ़ें", te: "ఏ పుస్తకాన్నైనా 3D లేదా వెబ్ రూపంలో చదవండి" },
      sub: { en: "214 illustrated books from Pre-KG to PhD, the 108 Sacred Lives Encyclopedia, and all 18 Unabridged Mahapuranas & Itihasas.", ta: "மழலையர் முதல் முனைவர் வரை 214 படக்கதைப் பாடநூல்கள், 108 மகான்கள் வரலாறு மற்றும் 18 மகாபுராணங்கள் & இதிகாசங்கள்.", hi: "प्री-केजी से पीएचडी तक 214 सचित्र पुस्तकें, 108 महापुरुष जीवनियाँ और 18 महापुराण एवं इतिहास।", te: "ప్రీ-కేజీ నుండి పీహెచ్‌డీ వరకు 214 సచిత్ర పుస్తకాలు, 108 మహనీయుల చరిత్రలు మరియు 18 మహాపురాణాలు." },
      ctas: [
        { href: "reader/?book=1&ch=1&view=book", primary: true, label: { en: "📚 3D Book Reader", ta: "📚 3D புத்தக வாசிப்பு", hi: "📚 3D पुस्तक रीडर", te: "📚 3D పుస్తక రీడర్" } },
        { href: "sacred-lives/", label: { en: "🪷 108 Sacred Lives", ta: "🪷 108 மகான்கள் வரலாறு", hi: "🪷 108 महापुरुष जीवनियाँ", te: "🪷 108 మహనీయుల చరిత్ర" } },
        { href: "puranas/", label: { en: "📜 18 Mahapuranas & Itihasas", ta: "📜 18 மகாபுராணங்கள் & இதிகாசங்கள்", hi: "📜 18 महापुराण एवं इतिहास", te: "📜 18 మహాపురాణాలు & ఇతిహాసాలు" } },
      ],
      rowTitle: { en: "Library Collections", ta: "நூலகத் தொகுப்புகள்", hi: "पुस्तकालय संग्रह", te: "గ్రంథాలయ విభాగాలు" },
      tiles: [
        { href: "reader/?book=1&ch=1&view=book", tag: "3D Flipbook", title: { en: "3D Book Reader", ta: "3D புத்தக வாசிப்பகம்" }, desc: { en: "Page-turning book reader", ta: "பக்கத்தைத் தொட்டுத் திருப்பும் 3D புத்தகம்" }, img: "assets/covers/en/book_1_en.jpg", tint: "linear-gradient(135deg,#0F766E,#134E4A)" },
        { href: "sacred-lives/", tag: "108 Volumes", title: { en: "108 Sacred Lives", ta: "108 மகான்கள் தன்வரலாறு" }, desc: { en: "Rishis, Siddhars, Saints & Mathas", ta: "ரிஷிகள், சித்தர்கள், மகான்கள் தொகுப்பு" }, img: "assets/chapters/grade10_arunagirinathar_murugan_grace.jpg", tint: "linear-gradient(135deg,#D97706,#92400E)" },
        { href: "puranas/", tag: "965+ Stories", title: { en: "18 Mahapuranas & Epics", ta: "18 மகாபுராணங்கள் & இதிகாசங்கள்" }, desc: { en: "Ramayana, Mahabharata, Shiva & Bhagavata", ta: "இராமாயணம், மகாபாரதம், சிவ & பாகவதம்" }, img: "assets/chapters/grade10_temple_chariot_festival.jpg", tint: "linear-gradient(135deg,#BE123C,#7F1D1D)" },
        { href: "books/?filter=foundation", tag: "Ages 4–17", title: { en: "School & Foundation", ta: "அடிப்படை & பள்ளி நூல்கள்" }, desc: { en: "Pre-KG through Grade 12 books", ta: "மழலையர் முதல் 12-ஆம் வகுப்பு வரை" }, img: "assets/chapters/children_feeding_creatures.jpg", tint: "linear-gradient(135deg,#2563EB,#1E3A8A)" },
        { href: "books/?filter=mastery", tag: "UG · PG · PhD", title: { en: "Higher & Classical Works", ta: "உயர்நிலை & மரபியல் நூல்கள்" }, desc: { en: "28 Agamas, Saiva Siddhanta & Ayurveda", ta: "28 ஆகமங்கள், சித்தாந்தம் & ஆயுர்வேதம்" }, img: "assets/chapters/grade11_pancha_koshas.jpg", tint: "linear-gradient(135deg,#7C3AED,#4C1D95)" },
        { href: "reader/?book=1&ch=1&view=web", tag: "Clean Reading", title: { en: "Web Reader", ta: "வலை வாசிப்பகம்" }, desc: { en: "Single-column reader & chapter rail", ta: "அகலமான எளிய வாசிப்பு & இயல் பட்டியல்" }, img: "assets/chapters/dharma_05_sandhyavandanam_riverbank.jpg", tint: "linear-gradient(135deg,#059669,#064E3B)" },
      ],
    },

    courses: {
      gradient: "linear-gradient(125deg, #0D111C 0%, #3B0764 52%, #7C2D12 100%)",
      badge: { en: "Counseling & Life Guidance · 108 Courses", ta: "வழித்துணை & அக நலம் · 108 வாழ்வியல் பாடங்கள்", hi: "मार्गदर्शन एवं जीवन कौशल · 108 पाठ", te: "మార్గదర్శనం & జీవన నైపుణ్యాలు · 108 కోర్సులు" },
      title: { en: "Calm Minds, Steady Habits & Peaceful Homes", ta: "அமைதியான மனம், நல்ல பழக்கம் & மகிழ்ச்சியான இல்லறம்", hi: "शांत मन, अच्छी आदतें और सुखद गृहस्थ जीवन", te: "ప్రశాంత మనస్సు, మంచి అలవాట్లు & కుటుంబ శాంతి" },
      sub: { en: "Practical self-paced mini-books for student focus, exam calm, screen balance, parenting, marital harmony, and dignified recovery.", ta: "மாணவர் கவனம், தேர்வு அமைதி, பெற்றோரியல், குடும்ப நல்லிணக்கம் மற்றும் பழக்க மீட்புக்கான 108 எளிய பாடங்கள்.", hi: "विद्यार्थी एकाग्रता, परीक्षा शांति, अभिभावकत्व, गृहस्थ सद्भाव और व्यसन-मुक्ति के 108 व्यावहारिक पाठ।", te: "విద్యార్థి ఏకాగ్రత, పరీక్ష ప్రశాంతత, పెంపకం, కుటుంబ సామరస్యం & అలవాట్ల మార్పు కోసం 108 పాఠాలు." },
      ctas: [
        { href: "sanctuary/", primary: true, label: { en: "🪷 Inner Sanctuary", ta: "🪷 அக அமைதி ஆலயம்", hi: "🪷 शांति गृह", te: "🪷 శాంతి నిలయం" } },
        { href: "gurus/?guru=matha-samundi", label: { en: "🧘 Talk to Annai Samundi", ta: "🧘 அன்னை சாமுண்டியுடன் பேசுக", hi: "🧘 अन्नै चामुंडी से संवाद", te: "🧘 అన్నై చాముండితో సంభాషణ" } },
      ],
      rowTitle: { en: "Guidance Tracks", ta: "வழித்துணைப் பிரிவுகள்", hi: "मार्गदर्शन श्रेणियाँ", te: "మార్గదర్శక విభాగాలు" },
      tiles: [
        { href: "courses/#youth", tag: "Students", title: { en: "Focus, Memory & Exam Calm", ta: "கவனம், நினைவாற்றல் & தேர்வு அமைதி" }, desc: { en: "Clear study rhythm & distraction balance", ta: "கவனச்சிதறலை நீக்கித் தெளிவாகப் படிக்க" }, img: "assets/chapters/disciples_under_sacred_tree.jpg", tint: "linear-gradient(135deg,#2563EB,#1E40AF)" },
        { href: "courses/#family", tag: "Parents & Home", title: { en: "Parenting & Family Harmony", ta: "பெற்றோரியல் & குடும்ப அமைதி" }, desc: { en: "Gentle discipline, respect & warm dialogue", ta: "அன்பான வளர்ப்பு, மரியாதை & குடும்பப் பிணைப்பு" }, img: "assets/chapters/dharma_07_joint_family_evening_thevaram.jpg", tint: "linear-gradient(135deg,#D97706,#9A3412)" },
        { href: "courses/#recovery", tag: "Recovery", title: { en: "Habit & Addiction Recovery", ta: "பழக்க மாற்றம் & மீட்பு" }, desc: { en: "Dignified Vedic & clinical recovery steps", ta: "கண்ணியமான மனவுறுதி & மீட்பு வழிகள்" }, img: "assets/chapters/dharma_05_sandhyavandanam_riverbank.jpg", tint: "linear-gradient(135deg,#0F766E,#115E59)" },
        { href: "sanctuary/", tag: "Daily Calm", title: { en: "Inner Sanctuary", ta: "அக அமைதி ஆலயம்" }, desc: { en: "Quiet breathing & daily reflection", ta: "அமைதியான மூச்சுப்பயிற்சி & சிந்தனை" }, img: "assets/chapters/animals_peaceful_sanctuary.jpg", tint: "linear-gradient(135deg,#7C3AED,#4C1D95)" },
        { href: "gurus/?guru=matha-samundi", tag: "AI Guidance", title: { en: "Live AI Counseling", ta: "நேரலை AI வழித்துணை" }, desc: { en: "Compassionate guidance in 14 Indian languages", ta: "14 மொழிகளில் அமைதி வழிகாட்டல்" }, img: "assets/avatars/deity_abirami.jpg", tint: "linear-gradient(135deg,#BE185D,#831843)" },
      ],
    },

    videos: {
      gradient: "linear-gradient(125deg, #0A0D16 0%, #1E3A8A 52%, #7F1D1D 100%)",
      badge: { en: "Media · Videos, Devotional Music & Live Circles", ta: "காணொளி & இசை · பக்திப் பாடல்கள் & நேரலை", hi: "मीडिया · वीडियो, भक्ति संगीत व सत्र", te: "మీడియా · వీడియోలు, భక్తి సంగీతం & సభలు" },
      title: { en: "Sacred Series, Temple Histories & Music", ta: "பக்தித் தொடர்கள், கோயில் தல வரலாறு & இசை", hi: "भक्ति शृंखलाएँ, मंदिर इतिहास व संगीत", te: "భక్తి ధారావాహికలు, ఆలయ చరిత్రలు & సంగీతం" },
      sub: { en: "Curated @guru-kula-desam devotional playlists, 36 temple Thala Varalaru films, 125 musical Thirukkural chapters, and weekly circles.", ta: "@guru-kula-desam பக்திப் பாடல்கள், 36 கோயில் தல வரலாறுகள், 125 திருக்குறள் இசை அதிகாரங்கள் மற்றும் வாராந்திர நேரலை.", hi: "@guru-kula-desam भक्ति गीत, 36 मंदिर इतिहास, 125 संगीतमय तिरुक्कुरल अध्याय और साप्ताहिक सत्र।", te: "@guru-kula-desam భక్తి పాటలు, 36 ఆలయ చరిత్రలు, 125 తిరుక్కురళ్ సంగీత అధ్యాయాలు." },
      ctas: [
        { href: "audio/", primary: true, label: { en: "🎵 Sacred Music Sanctuary", ta: "🎵 பக்தி இசை ஆலயம்", hi: "🎵 भक्ति संगीत शाला", te: "🎵 భక్తి సంగీత నిలయం" } },
        { href: "thirukkural-classes/", label: { en: "📜 Thirukkural Video Classes", ta: "📜 திருக்குறள் காணொளி வகுப்புகள்", hi: "📜 तिरुक्कुरल वीडियो कक्षाएं", te: "📜 తిరుక్కురళ్ వీడియో తరగతులు" } },
      ],
      rowTitle: { en: "Media Channels", ta: "காணொளி & இசைப் பிரிவுகள்", hi: "मीडिया चैनल", te: "మీడియా విభాగాలు" },
      tiles: [
        { href: "videos/", tag: "Cinema", title: { en: "Video Theater & Series", ta: "காணொளி அரங்கம் & தொடர்கள்" }, desc: { en: "Purana series, stories & playlists", ta: "புராணத் தொடர்கள் & முழுத் தொகுப்புகள்" }, img: "assets/chapters/grade10_temple_chariot_festival.jpg", tint: "linear-gradient(135deg,#E11D48,#881337)" },
        { href: "audio/", tag: "125+ Albums", title: { en: "Sacred Music Sanctuary", ta: "பக்தி இசை ஆலயம்" }, desc: { en: "125 Musical Thirukkural & devotional songs", ta: "125 திருக்குறள் இசை & பக்திப் பாடல்கள்" }, img: "assets/chapters/dharma_07_joint_family_evening_thevaram.jpg", tint: "linear-gradient(135deg,#D97706,#92400E)" },
        { href: "thirukkural-classes/", tag: "Live + Video", title: { en: "Thirukkural Classes", ta: "திருக்குறள் வகுப்புகள்" }, desc: { en: "133 chapters with stories & video lessons", ta: "133 அதிகாரக் கதைகள் & காணொளிப் பாடங்கள்" }, img: "assets/chapters/gentle_justice_governance.jpg", tint: "linear-gradient(135deg,#0F766E,#115E59)" },
        { href: "classroom/", tag: "Weekly Live", title: { en: "Live Q&A Gatherings", ta: "வாராந்திர நேரலைச் சபைகள்" }, desc: { en: "Weekly interactive study circles", ta: "வாராந்திர நேரலை வகுப்புகள்" }, img: "assets/chapters/dharma_09_guru_dakshina_reverence.jpg", tint: "linear-gradient(135deg,#4F46E5,#312E81)" },
      ],
    },
  };

  function detectHubKey() {
    const m = window.location.pathname.match(/\/(levels|gurus|books|courses|videos)\/?$/i);
    return m ? m[1].toLowerCase() : null;
  }

  function resolveHref(href, root) {
    if (!href) return "#";
    if (href.startsWith("#") || href.startsWith("mailto:") || href.startsWith("http")) return href;
    return `${root}/${href.replace(/^\/+/, "")}`;
  }

  function mountPrimeHub() {
    const key = detectHubKey();
    if (!key || !HUBS[key]) return;
    const cfg = HUBS[key];
    const main = document.querySelector("main");
    if (!main) return;
    const root = getRoot();

    const existing = document.getElementById("gkdPrimeHubSection");
    if (existing) existing.remove();

    // Hide redundant legacy top hero on pages where the Netflix hub strip replaces it cleanly
    if (!cfg.compact) {
      const firstSec = main.querySelector(":scope > section");
      if (firstSec && !firstSec.dataset.gkdLegacyHidden && firstSec.querySelector("h1") && !firstSec.querySelector("form, input, select")) {
        firstSec.dataset.gkdLegacyHidden = "1";
        firstSec.style.display = "none";
      }
    }

    const sec = document.createElement("section");
    sec.id = "gkdPrimeHubSection";
    sec.className = `gkd-prime-hub${cfg.compact ? " gkd-prime-hub-compact" : ""} no-print`;
    sec.style.background = cfg.gradient;

    const ctasHtml = (cfg.ctas || []).map((c) => `
      <a class="${c.primary ? "gkd-prime-cta-primary" : "gkd-prime-cta-glass"}" href="${esc(resolveHref(c.href, root))}">
        ${esc(pick(c.label))}
      </a>`).join("");

    const tilesHtml = (cfg.tiles || []).map((t) => `
      <a class="gkd-prime-tile" href="${esc(resolveHref(t.href, root))}">
        <div class="gkd-prime-tile-media">
          <img src="${esc(`${root}/${t.img}`)}" alt="${esc(pick(t.title))}" loading="eager" onerror="this.style.display='none'">
          <div class="gkd-prime-tile-scrim" style="background:${t.tint};"></div>
          <span class="gkd-prime-tile-pill">${esc(t.tag)}</span>
        </div>
        <div class="gkd-prime-tile-body" style="background:${t.tint};">
          <div class="gkd-prime-tile-title">${esc(pick(t.title))}</div>
          <div class="gkd-prime-tile-desc">${esc(pick(t.desc))}</div>
        </div>
      </a>`).join("");

    const headerHtml = cfg.compact ? "" : `
      <div class="gkd-prime-hero-clean">
        <div class="gkd-prime-badge">✦ ${esc(pick(cfg.badge))}</div>
        <h1 class="gkd-prime-title">${esc(pick(cfg.title))}</h1>
        <p class="gkd-prime-sub">${esc(pick(cfg.sub))}</p>
        <div class="gkd-prime-ctas">${ctasHtml}</div>
      </div>`;

    sec.innerHTML = `
      <div class="vwa-container">
        ${headerHtml}
        <div class="gkd-prime-row-head">
          <div class="gkd-prime-row-title">${esc(pick(cfg.rowTitle))}</div>
          <div class="gkd-prime-rail-arrows">
            <button type="button" class="gkd-prime-arrow" id="gkdPrimePrev" aria-label="Scroll left">‹</button>
            <button type="button" class="gkd-prime-arrow" id="gkdPrimeNext" aria-label="Scroll right">›</button>
          </div>
        </div>
        <div class="gkd-prime-rail" id="gkdPrimeRail">${tilesHtml}</div>
      </div>`;

    main.prepend(sec);

    const rail = sec.querySelector("#gkdPrimeRail");
    const prevBtn = sec.querySelector("#gkdPrimePrev");
    const nextBtn = sec.querySelector("#gkdPrimeNext");
    if (rail && prevBtn && nextBtn) {
      prevBtn.onclick = () => rail.scrollBy({ left: -320, behavior: "smooth" });
      nextBtn.onclick = () => rail.scrollBy({ left: 320, behavior: "smooth" });
    }
  }

  window.GKD_MOUNT_PRIME_HUB = mountPrimeHub;
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mountPrimeHub);
  } else {
    mountPrimeHub();
  }
  window.addEventListener("vwa:lang-changed", mountPrimeHub);
})();
