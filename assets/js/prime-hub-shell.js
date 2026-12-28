/**
 * Guru Kula Desam — Prime / Netflix Style Colorful Visual Hub Shell (v1.0)
 * Replaces legacy hover mega-menu dropdowns with direct, colorful, engaging visual pages
 * for every top-navigation pill:
 *   /levels/  (Academics)
 *   /gurus/   (AI Gurus)
 *   /books/   (Library)
 *   /courses/ (Counseling)
 *   /videos/  (Media)
 *   /enroll/  (Admissions)
 *   /about/   (About & Contact)
 *   /contact/ (Contact)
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
      gradient: "linear-gradient(125deg, #1E1B4B 0%, #312E81 48%, #9A3412 100%)",
      badge: { en: "Academics · Free Gurukulam & Indian Boards", ta: "கல்வி · இலவச குருகுலம் & இந்தியப் பள்ளி வாரியங்கள்", hi: "शिक्षा · निःशुल्क गुरुकुल एवं भारतीय बोर्ड", te: "విద్య · ఉచిత గురుకులం & భారతీయ బోర్డులు" },
      title: { en: "Learn at Your Own Pace — Pre-KG to PhD", ta: "உங்கள் வேகத்தில் கற்க — மழலையர் முதல் முனைவர் வரை", hi: "अपनी गति से सीखें — प्री-केजी से पीएचडी तक", te: "మీ వేగంతో నేర్చుకోండి — ప్రీ-కేజీ నుండి పీహెచ్‌డీ వరకు" },
      sub: { en: "Walk the 7-Level Vedic Gurukulam Path, study CBSE / Tamil Nadu Samacheer / ICSE chapters with live AI Gurus, or join weekly Thirukkural classes.", ta: "7-நிலை வேத குருகுலப் பாதை, CBSE / சமச்சீர் கல்வி / ICSE பாடங்கள் மற்றும் திருக்குறள் இணைய வகுப்புகள் அனைத்தும் இலவசமாக.", hi: "7-स्तरीय वैदिक गुरुकुल पथ, CBSE / समचीर / ICSE अध्याय और साप्ताहिक तिरुक्कुरल कक्षाएँ निःशुल्क।", te: "7-స్థాయిల వైదిక గురుకుల మార్గం, CBSE / సమచీర్ / ICSE పాఠాలు మరియు తిరుక్కురళ్ తరగతులు ఉచితంగా." },
      spotlightImg: "assets/chapters/disciples_under_sacred_tree.jpg",
      spotlightCap: { en: "7-Level Maturation Path · Duty. Dignity. Discipline. Divinity.", ta: "7-நிலை குருகுலப் பயணம் · கடமை. கண்ணியம். கட்டுப்பாடு. தெய்வீகம்." },
      ctas: [
        { href: "boards/", primary: true, label: { en: "🏫 Indian School Boards (1–12)", ta: "🏫 இந்தியப் பள்ளி வாரியங்கள் (1–12)", hi: "🏫 भारतीय स्कूल बोर्ड (1–12)", te: "🏫 భారతీయ పాఠశాల బోర్డులు (1–12)" } },
        { href: "thirukkural-classes/", label: { en: "📜 Thirukkural Online Classes", ta: "📜 திருக்குறள் இணைய வகுப்புகள்", hi: "📜 तिरुक्कुरल ऑनलाइन कक्षाएं", te: "📜 తిరుక్కురళ్ ఆన్‌లైన్ తరగతులు" } },
        { href: "assessment/", label: { en: "✨ Placement Guide", ta: "✨ திறன் வழிகாட்டி", hi: "✨ स्तर मार्गदर्शिका", te: "✨ స్థాయి మార్గదర్శి" } },
      ],
      rowTitle: { en: "Explore Academic Channels", ta: "கல்விப் பிரிவுகளைத் தேர்ந்தெடுக்க" },
      tiles: [
        { href: "boards/?board=cbse&class=10", tag: "Classes 1–12", title: { en: "Indian School Boards", ta: "இந்தியப் பள்ளி வாரியங்கள்" }, desc: { en: "CBSE, Samacheer Kalvi, ICSE & NIOS chapters", ta: "CBSE, சமச்சீர் கல்வி, ICSE & NIOS பாடங்கள்" }, img: "assets/chapters/dharma_17_learning_scriptures_olai_chuvadi.jpg", tint: "linear-gradient(135deg,#2563EB,#1E3A8A)" },
        { href: "thirukkural-classes/", tag: "133 Chapters", title: { en: "Thirukkural Classes", ta: "திருக்குறள் வகுப்புகள்" }, desc: { en: "266 living stories, songs & weekly circles", ta: "266 வாழ்வியல் கதைகள் & இசை அதிகாரங்கள்" }, img: "assets/chapters/gentle_justice_governance.jpg", tint: "linear-gradient(135deg,#D97706,#9A3412)" },
        { href: "classroom/", tag: "Live Circles", title: { en: "Classes & Live Q&A", ta: "நேரலை வகுப்புகள் & கேள்வி-பதில்" }, desc: { en: "Interactive teacher-led weekly sessions", ta: "வாராந்திர நேரலை ஆசிரியர் வகுப்புகள்" }, img: "assets/chapters/dharma_09_guru_dakshina_reverence.jpg", tint: "linear-gradient(135deg,#0D9488,#065F46)" },
        { href: "school/", tag: "Pre-KG – Gr 12", title: { en: "School Division", ta: "பள்ளிப் பிரிவு" }, desc: { en: "Character, Bhakti, Yoga & daily habits", ta: "நற்பண்பு, பக்தி, யோகம் & நல்ல பழக்கம்" }, img: "assets/chapters/children_feeding_creatures.jpg", tint: "linear-gradient(135deg,#EA580C,#991B1B)" },
        { href: "college/", tag: "Undergraduate", title: { en: "College Division", ta: "கல்லூரிப் பிரிவு" }, desc: { en: "Logic, Vedangas, Ramayana & Mahabharata", ta: "தர்க்கம், வேதாங்கம், இதிகாசப் படிப்புகள்" }, img: "assets/chapters/grade11_pancha_koshas.jpg", tint: "linear-gradient(135deg,#7C3AED,#4C1D95)" },
        { href: "university/", tag: "PG & PhD", title: { en: "University & Research", ta: "பல்கலை & ஆராய்ச்சி" }, desc: { en: "Agamas, Siddhanta, Upanishads & classics", ta: "ஆகமம், சித்தாந்தம், உபநிடதம் & ஆய்வுகள்" }, img: "assets/chapters/grade12_grihastha_nirvana.jpg", tint: "linear-gradient(135deg,#BE123C,#881337)" },
        { href: "study-plan/", tag: "Personalized", title: { en: "Personal Study Plan", ta: "தனிப்பயன் பாடத்திட்டம்" }, desc: { en: "Build a calm 15-min daily family routine", ta: "அமைதியான 15 நிமிட அன்றாடக் கற்றல் திட்டம்" }, img: "assets/chapters/dharma_05_sandhyavandanam_riverbank.jpg", tint: "linear-gradient(135deg,#0284C7,#0C4A6E)" },
      ],
    },

    gurus: {
      gradient: "linear-gradient(125deg, #042F2E 0%, #0F766E 46%, #1E3A8A 100%)",
      badge: { en: "18 Live AI Gurus · 14 Indian Languages · 100% Free", ta: "18 நேரலை AI குருக்கள் · 14 இந்திய மொழிகள் · 100% இலவசம்" },
      title: { en: "Your Personal Rishis & Mathas — Always Ready", ta: "உங்கள் 11 ரிஷிகள் & 7 மாதர் — எப்போதும் துணையாய்" },
      sub: { en: "Ask homework doubts, math steps, science concepts, Tamil grammar, exam calm, or deep Vedanta — instantly in your own language.", ta: "பள்ளிப் பாட சந்தேகங்கள், கணிதம், அறிவியல், தமிழ் இலக்கணம், தேர்வு அமைதி அல்லது வேதாந்தம் — உடனே உங்கள் மொழியில் கேளுங்கள்." },
      spotlightImg: "assets/avatars/sapta_rishi.jpg",
      spotlightCap: { en: "11 Rishis (Buddhi) + 7 Annai Saptha Mathar (Heart & Clarity)", ta: "11 ரிஷிகள் (அறிவு மனம்) + 7 அன்னை சப்த மாதர் (உணர்வு மனம்)" },
      ctas: [
        { href: "#gkdQuickAskForm", primary: true, label: { en: "💬 Start Chatting Now", ta: "💬 இப்போதே உரையாடுக" } },
        { href: "boards/", label: { en: "🏫 Board Chapter Gurus", ta: "🏫 பள்ளி வாரிய குருக்கள்" } },
        { href: "books/", label: { en: "📚 214-Book Library", ta: "📚 214 நூல்கள் நூலகம்" } },
      ],
      rowTitle: { en: "Jump Straight Into a Guru Circle", ta: "விருப்பமான குரு பிரிவைத் தேர்ந்தெடுக்க" },
      tiles: [
        { href: "gurus/?mind=intelligent", tag: "11 Rishis", title: { en: "STEM, Logic & Tamil", ta: "கணிதம், அறிவியல் & தமிழ்" }, desc: { en: "Math, Physics, Chemistry, CS & Ilakkanam", ta: "கணிதம், இயற்பியல், வேதியியல் & தமிழ்" }, img: "assets/avatars/sapta_rishi.jpg", tint: "linear-gradient(135deg,#1D4ED8,#1E3A8A)" },
        { href: "gurus/?mind=emotional", tag: "7 Mathas", title: { en: "Languages, Calm & Vedanta", ta: "மொழிகள், மன அமைதி & வேதாந்தம்" }, desc: { en: "English, Biology, Parenting & Life Clarity", ta: "மொழிகள், உயிரியல், பெற்றோரியல் & ஞானம்" }, img: "assets/avatars/deity_saraswati.jpg", tint: "linear-gradient(135deg,#BE185D,#831843)" },
        { href: "gurus/?guru=matha-samundi", tag: "Exam Calm", title: { en: "Annai Samundi", ta: "அன்னை சாமுண்டி" }, desc: { en: "Stress relief, focus & exam confidence", ta: "தேர்வு பயம் நீக்கி மன அமைதி & தன்னம்பிக்கை" }, img: "assets/avatars/deity_abirami.jpg", tint: "linear-gradient(135deg,#9333EA,#581C87)" },
        { href: "boards/", tag: "Classes 1–12", title: { en: "School Board Gurus", ta: "பள்ளி வாரிய குருக்கள்" }, desc: { en: "Chapter-by-chapter CBSE & Samacheer help", ta: "CBSE & சமச்சீர் இயல் வாரியான உதவி" }, img: "assets/chapters/dharma_17_learning_scriptures_olai_chuvadi.jpg", tint: "linear-gradient(135deg,#0D9488,#115E59)" },
        { href: "sacred-lives/", tag: "108 Biographies", title: { en: "108 Sacred Lives", ta: "108 மகான்கள் வரலாறு" }, desc: { en: "Rishis, Siddhars, Saints & Mathas", ta: "ரிஷிகள், சித்தர்கள், நாயன்மார் & மகான்கள்" }, img: "assets/chapters/grade10_arunagirinathar_murugan_grace.jpg", tint: "linear-gradient(135deg,#D97706,#92400E)" },
      ],
    },

    books: {
      gradient: "linear-gradient(125deg, #3B0A18 0%, #7F1D1D 48%, #9A3412 100%)",
      badge: { en: "The Grand Library · 214 Illustrated Books · 4 Languages", ta: "குருகுலப் பெருநூலகம் · 214 படக்கதை நூல்கள் · 4 மொழிகள்" },
      title: { en: "Open Any Book in 3D — Free Forever", ta: "எந்த நூலையும் 3D புத்தகமாகப் படியுங்கள் — எப்போதும் இலவசம்" },
      sub: { en: "Explore 214 illustrated books from Pre-KG to PhD, the 108 Sacred Lives Encyclopedia, and all 18 Unabridged Mahapuranas & Itihasas.", ta: "மழலையர் முதல் முனைவர் வரை 214 படக்கதைப் பாடநூல்கள், 108 மகான்கள் வரலாறு மற்றும் 18 மகாபுராணங்கள் & இதிகாசங்கள்." },
      spotlightImg: "assets/chapters/dharma_17_learning_scriptures_olai_chuvadi.jpg",
      spotlightCap: { en: "3D Open Book Reader + Single-Column Web Reader · EN · தமிழ் · हिन्दी · తెలుగు", ta: "3D புத்தக வாசிப்பு + எளிய வலை வாசிப்பு · 4 மொழிகள்" },
      ctas: [
        { href: "reader/?book=1&ch=1&view=book", primary: true, label: { en: "📚 Open 3D Book Reader", ta: "📚 3D புத்தக வாசிப்பு" } },
        { href: "sacred-lives/", label: { en: "🪷 108 Sacred Lives", ta: "🪷 108 மகான்கள் வரலாறு" } },
        { href: "puranas/", label: { en: "📜 18 Mahapuranas & Itihasas", ta: "📜 18 மகாபுராணங்கள் & இதிகாசங்கள்" } },
      ],
      rowTitle: { en: "Browse Library Collections", ta: "நூலகத் தொகுப்புகளைக் காண்க" },
      tiles: [
        { href: "reader/?book=1&ch=1&view=book", tag: "3D Flipbook", title: { en: "3D Book Reader", ta: "3D புத்தக வாசிப்பகம்" }, desc: { en: "Click pages to turn with glassy mandala edges", ta: "பக்கத்தைத் தொட்டுத் திருப்பும் 3D புத்தகம்" }, img: "assets/covers/en/book_1_en.jpg", tint: "linear-gradient(135deg,#0F766E,#134E4A)" },
        { href: "sacred-lives/", tag: "108 Volumes", title: { en: "108 Sacred Lives", ta: "108 மகான்கள் தன்வரலாறு" }, desc: { en: "Rishis, Siddhars, Saints & Mathas encyclopedia", ta: "ரிஷிகள், சித்தர்கள், மகான்கள் முழுத் தொகுப்பு" }, img: "assets/chapters/grade10_arunagirinathar_murugan_grace.jpg", tint: "linear-gradient(135deg,#D97706,#92400E)" },
        { href: "puranas/", tag: "965+ Stories", title: { en: "18 Mahapuranas & Epics", ta: "18 மகாபுராணங்கள் & இதிகாசங்கள்" }, desc: { en: "Ramayana, Mahabharata, Shiva & Bhagavata", ta: "இராமாயணம், மகாபாரதம், சிவ & பாகவதம்" }, img: "assets/chapters/grade10_temple_chariot_festival.jpg", tint: "linear-gradient(135deg,#BE123C,#7F1D1D)" },
        { href: "books/?filter=foundation", tag: "Ages 4–17", title: { en: "School & Foundation", ta: "அடிப்படை & பள்ளி நூல்கள்" }, desc: { en: "Pre-KG through Grade 12 illustrated books", ta: "மழலையர் முதல் 12-ஆம் வகுப்பு வரை" }, img: "assets/chapters/children_feeding_creatures.jpg", tint: "linear-gradient(135deg,#2563EB,#1E3A8A)" },
        { href: "books/?filter=mastery", tag: "UG · PG · PhD", title: { en: "Higher & Classical Works", ta: "உயர்நிலை & மரபியல் நூல்கள்" }, desc: { en: "28 Agamas, Saiva Siddhanta, Music & Ayurveda", ta: "28 ஆகமங்கள், சித்தாந்தம், இசை & ஆயுர்வேதம்" }, img: "assets/chapters/grade11_pancha_koshas.jpg", tint: "linear-gradient(135deg,#7C3AED,#4C1D95)" },
        { href: "reader/?book=1&ch=1&view=web", tag: "Clean Reading", title: { en: "Web Reader", ta: "வலை வாசிப்பகம்" }, desc: { en: "Wide single-column sheet + right chapter rail", ta: "அகலமான எளிய வாசிப்பு + வலது இயல் பட்டியல்" }, img: "assets/chapters/dharma_05_sandhyavandanam_riverbank.jpg", tint: "linear-gradient(135deg,#059669,#064E3B)" },
      ],
    },

    courses: {
      gradient: "linear-gradient(125deg, #3B0764 0%, #831843 50%, #B45309 100%)",
      badge: { en: "Counseling & Life Mastery · 108 Gentle Courses · Free", ta: "வழித்துணை & அக நலம் · 108 வாழ்வியல் பாடங்கள் · இலவசம்" },
      title: { en: "Calm Minds, Stronger Habits & Peaceful Homes", ta: "அமைதியான மனம், நல்ல பழக்கம் & மகிழ்ச்சியான இல்லறம்" },
      sub: { en: "Practical 1–3 month self-paced mini-books for student focus, exam calm, screen habits, parenting, marital harmony, and dignified recovery.", ta: "மாணவர் கவனம், தேர்வு அமைதி, பெற்றோரியல், குடும்ப நல்லிணக்கம் மற்றும் பழக்க மீட்புக்கான 108 எளிய பாடங்கள்." },
      spotlightImg: "assets/chapters/dharma_01_morning_parent_reverence.jpg",
      spotlightCap: { en: "108 Structured Mini-Books · Private, Compassionate & 100% Free", ta: "108 வாழ்வியல் சிற்றேடுகள் · தனிப்பட்டதும் முழு இலவசமும்" },
      ctas: [
        { href: "sanctuary/", primary: true, label: { en: "🪷 Enter Inner Sanctuary", ta: "🪷 அக அமைதி ஆலயம்" } },
        { href: "gurus/?guru=matha-samundi", label: { en: "🧘 Talk to Annai Samundi (Free)", ta: "🧘 அன்னை சாமுண்டியுடன் பேசுக" } },
      ],
      rowTitle: { en: "Choose Your Healing & Growth Track", ta: "உங்களுக்கு ஏற்ற வழித்துணைப் பிரிவு" },
      tiles: [
        { href: "courses/#youth", tag: "Students", title: { en: "Focus, Memory & Exam Calm", ta: "கவனம், நினைவாற்றல் & தேர்வு அமைதி" }, desc: { en: "Overcome distractions & build study rhythm", ta: "கவனச்சிதறலை நீக்கித் தெளிவாகப் படிக்க" }, img: "assets/chapters/disciples_under_sacred_tree.jpg", tint: "linear-gradient(135deg,#2563EB,#1E40AF)" },
        { href: "courses/#family", tag: "Parents & Home", title: { en: "Parenting & Family Harmony", ta: "பெற்றோரியல் & குடும்ப அமைதி" }, desc: { en: "Gentle discipline, respect & warm dialogue", ta: "அன்பான வளர்ப்பு, மரியாதை & குடும்பப் பிணைப்பு" }, img: "assets/chapters/dharma_07_joint_family_evening_thevaram.jpg", tint: "linear-gradient(135deg,#D97706,#9A3412)" },
        { href: "courses/#recovery", tag: "Recovery", title: { en: "Habit & Addiction Recovery", ta: "பழக்க மாற்றம் & மீட்பு" }, desc: { en: "Dignified Vedic & clinical recovery steps", ta: "கண்ணியமான மனவுறுதி & மீட்பு வழிகள்" }, img: "assets/chapters/dharma_05_sandhyavandanam_riverbank.jpg", tint: "linear-gradient(135deg,#0F766E,#115E59)" },
        { href: "sanctuary/", tag: "Daily Calm", title: { en: "Inner Sanctuary", ta: "அக அமைதி ஆலயம்" }, desc: { en: "Quiet breathing, reflection & daily sankalpa", ta: "அமைதியான மூச்சுப்பயிற்சி & அன்றாடச் சிந்தனை" }, img: "assets/chapters/animals_peaceful_sanctuary.jpg", tint: "linear-gradient(135deg,#7C3AED,#4C1D95)" },
        { href: "gurus/?guru=matha-samundi", tag: "24/7 Free AI", title: { en: "Live AI Counseling", ta: "நேரலை AI வழித்துணை" }, desc: { en: "Compassionate guidance in 14 Indian languages", ta: "14 மொழிகளில் உடனடி அமைதி வழிகாட்டல்" }, img: "assets/avatars/deity_abirami.jpg", tint: "linear-gradient(135deg,#BE185D,#831843)" },
      ],
    },

    videos: {
      gradient: "linear-gradient(125deg, #0B1120 0%, #1E3A8A 50%, #9F1239 100%)",
      badge: { en: "Media Pavilion · Videos, Devotional Music & Live Circles", ta: "காணொளி & இசை அரங்கம் · பக்திப் பாடல்கள் & நேரலை" },
      title: { en: "Watch Sacred Series, Temple Histories & Music", ta: "பக்தித் தொடர்கள், கோயில் தல வரலாறு & இசைக் கருவூலம்" },
      sub: { en: "Stream curated @guru-kula-desam devotional playlists, 36 temple Thala Varalaru films, 125 musical Thirukkural chapters, and live weekly gatherings.", ta: "@guru-kula-desam பக்திப் பாடல்கள், 36 கோயில் தல வரலாறுகள், 125 திருக்குறள் இசை அதிகாரங்கள் மற்றும் வாராந்திர நேரலை." },
      spotlightImg: "assets/chapters/grade10_temple_chariot_festival.jpg",
      spotlightCap: { en: "Devotional Cinema · 36 Temples · 125 Musical Thirukkural Chapters", ta: "பக்தித் திரை · 36 கோயில்கள் · 125 திருக்குறள் இசை அதிகாரங்கள்" },
      ctas: [
        { href: "audio/", primary: true, label: { en: "🎵 Sacred Music Sanctuary", ta: "🎵 பக்தி இசை ஆலயம்" } },
        { href: "thirukkural-classes/", label: { en: "📜 Thirukkural Video Classes", ta: "📜 திருக்குறள் காணொளி வகுப்புகள்" } },
      ],
      rowTitle: { en: "Media Channels & Sanctuaries", ta: "காணொளி & இசைப் பிரிவுகள்" },
      tiles: [
        { href: "videos/", tag: "Cinema", title: { en: "Video Theater & Series", ta: "காணொளி அரங்கம் & தொடர்கள்" }, desc: { en: "Purana series, stories & playlists", ta: "புராணத் தொடர்கள் & முழுத் தொகுப்புகள்" }, img: "assets/chapters/grade10_temple_chariot_festival.jpg", tint: "linear-gradient(135deg,#E11D48,#881337)" },
        { href: "audio/", tag: "125+ Albums", title: { en: "Sacred Music Sanctuary", ta: "பக்தி இசை ஆலயம்" }, desc: { en: "125 Musical Thirukkural & devotional songs", ta: "125 திருக்குறள் இசை & பக்திப் பாடல்கள்" }, img: "assets/chapters/dharma_07_joint_family_evening_thevaram.jpg", tint: "linear-gradient(135deg,#D97706,#92400E)" },
        { href: "thirukkural-classes/", tag: "Live + Video", title: { en: "Thirukkural Classes", ta: "திருக்குறள் வகுப்புகள்" }, desc: { en: "133 chapters with stories & video lessons", ta: "133 அதிகாரக் கதைகள் & காணொளிப் பாடங்கள்" }, img: "assets/chapters/gentle_justice_governance.jpg", tint: "linear-gradient(135deg,#0F766E,#115E59)" },
        { href: "classroom/", tag: "Weekly Live", title: { en: "Live Q&A Gatherings", ta: "வாராந்திர நேரலைச் சபைகள்" }, desc: { en: "Join global family circles every week", ta: "உலகளாவிய குடும்ப நேரலை வகுப்புகள்" }, img: "assets/chapters/dharma_09_guru_dakshina_reverence.jpg", tint: "linear-gradient(135deg,#4F46E5,#312E81)" },
      ],
    },

    enroll: {
      gradient: "linear-gradient(125deg, #064E3B 0%, #0F766E 48%, #4C1D95 100%)",
      badge: { en: "Admissions · 100% Free Open Gurukulam · Voluntary Guru Dakshina", ta: "சேர்க்கை · 100% இலவச திறந்த குருகுலம்" },
      title: { en: "Join Free — Portals for Students, Parents & Teachers", ta: "இலவசமாக இணையுங்கள் — மாணவர், பெற்றோர் & ஆசிரியர் பகுதிகள்" },
      sub: { en: "Browse everything openly without signing up, or create a free Learner ID to save bookmarks, track quiz progress, and build a family study plan.", ta: "கணக்கு இன்றியும் அனைத்தையும் இலவசமாகப் படிக்கலாம்; முன்னேற்றத்தைப் பதிவு செய்ய விருப்ப மாணவர் கணக்கைத் தொடங்கலாம்." },
      spotlightImg: "assets/chapters/dharma_09_guru_dakshina_reverence.jpg",
      spotlightCap: { en: "Open to Every Family Worldwide · Zero Fees, Zero Barriers", ta: "உலகெங்கும் உள்ள அனைத்துக் குடும்பங்களுக்கும் இலவசம்" },
      ctas: [
        { href: "#vwaFreeEnrollForm", primary: true, label: { en: "✨ Create Free Learner ID", ta: "✨ இலவச மாணவர் கணக்கு" } },
        { href: "student/", label: { en: "🎒 Student Hub", ta: "🎒 மாணவர் பிரிவு" } },
        { href: "parent/", label: { en: "🏡 Parent Dashboard", ta: "🏡 பெற்றோர் பகுதி" } },
      ],
      rowTitle: { en: "Role Portals & Learning Dashboards", ta: "கற்றல் & குடும்பப் பகுதிகள்" },
      tiles: [
        { href: "student/", tag: "Self-Study", title: { en: "Student Mode Hub", ta: "மாணவர் பிரிவு" }, desc: { en: "Your books, streaks, lessons & daily focus", ta: "உங்கள் நூல்கள், பாடங்கள் & அன்றாட இலக்கு" }, img: "assets/chapters/children_feeding_creatures.jpg", tint: "linear-gradient(135deg,#0D9488,#065F46)" },
        { href: "parent/", tag: "Family", title: { en: "Parent Dashboard", ta: "பெற்றோர் பகுதி" }, desc: { en: "Guide your child's 15-min daily study calmly", ta: "குழந்தையின் அன்றாடப் படிப்பை அன்புடன் வழிநடத்த" }, img: "assets/chapters/dharma_01_morning_parent_reverence.jpg", tint: "linear-gradient(135deg,#D97706,#9A3412)" },
        { href: "teacher/", tag: "Faculty", title: { en: "Teacher Portal", ta: "ஆசிரியர் பகுதி" }, desc: { en: "Lesson outlines, class tools & syllabus links", ta: "வகுப்பு வழிகாட்டி & பாடத்திட்டக் கருவிகள்" }, img: "assets/chapters/disciples_under_sacred_tree.jpg", tint: "linear-gradient(135deg,#4F46E5,#312E81)" },
        { href: "my-learning/", tag: "Progress", title: { en: "My Learning & Quizzes", ta: "எனது கற்றல் & தேர்வுகள்" }, desc: { en: "Review completed chapters & practice quizzes", ta: "முடித்த இயல்கள் & பயிற்சித் தேர்வுகள்" }, img: "assets/chapters/dharma_17_learning_scriptures_olai_chuvadi.jpg", tint: "linear-gradient(135deg,#7C3AED,#581C87)" },
        { href: "assessment/", tag: "Start Here", title: { en: "Placement Guide", ta: "திறன் வழிகாட்டி" }, desc: { en: "Find the ideal level & starter books in 60s", ta: "சரியான நிலை & தொடக்க நூல்களை 1 நிமிடத்தில் அறிக" }, img: "assets/chapters/dharma_05_sandhyavandanam_riverbank.jpg", tint: "linear-gradient(135deg,#BE123C,#881337)" },
      ],
    },

    about: {
      gradient: "linear-gradient(125deg, #1E1B4B 0%, #7C2D12 52%, #B45309 100%)",
      badge: { en: "Guru Kula Desam · Duty. Dignity. Discipline. Divinity.", ta: "குரு குல தேசம் · கடமை. கண்ணியம். கட்டுப்பாடு. தெய்வீகம்." },
      title: { en: "Timeless Vedic Clarity for Every Generation", ta: "ஒவ்வொரு தலைமுறைக்குமான காலத்தால் அழியாத வேதத் தெளிவு" },
      sub: { en: "Rooted in Kovaipudur, Coimbatore — building an open, joyful, multilingual Gurukulam for families, children, and lifelong seekers worldwide.", ta: "கோவைப்புதூர், கோயம்புத்தூரில் வேரூன்றி — உலகெங்கும் உள்ள குடும்பங்கள், குழந்தைகள் & ஆர்வலர்களுக்கான திறந்த குருகுலம்." },
      spotlightImg: "assets/chapters/dharma_06_cow_veneration_kamadhenu.jpg",
      spotlightCap: { en: "Kovaipudur, Coimbatore · Tamil · English · Hindi · Telugu", ta: "கோவைப்புதூர், கோயம்புத்தூர் · தமிழ் · ஆங்கிலம் · இந்தி · தெலுங்கு" },
      ctas: [
        { href: "contact/", primary: true, label: { en: "✉️ Contact & Direct Desks", ta: "✉️ தொடர்பு & மின்னஞ்சல்" } },
        { href: "settings/", label: { en: "⚙️ Language & Theme Settings", ta: "⚙️ மொழி & தோற்ற அமைப்புகள்" } },
      ],
      rowTitle: { en: "About, Contact & Personalization", ta: "அறிக, தொடர்பு & அமைப்புகள்" },
      tiles: [
        { href: "about/#our-story", tag: "Mission", title: { en: "Our Story & 4D Vision", ta: "எமது தோற்றம் & 4D நோக்கம்" }, desc: { en: "Duty, Dignity, Discipline & Divinity in daily life", ta: "கடமை, கண்ணியம், கட்டுப்பாடு & தெய்வீகம்" }, img: "assets/chapters/dharma_06_cow_veneration_kamadhenu.jpg", tint: "linear-gradient(135deg,#B45309,#7C2D12)" },
        { href: "contact/", tag: "Reach Us", title: { en: "Contact Guru Kula Desam", ta: "தொடர்பு கொள்ள" }, desc: { en: "Inquiry, support & family guidance desks", ta: "விசாரணை, உதவி & வழிகாட்டுதல் பிரிவுகள்" }, img: "assets/chapters/dharma_04_feeding_hungry_guest.jpg", tint: "linear-gradient(135deg,#0F766E,#115E59)" },
        { href: "settings/", tag: "4 Languages", title: { en: "Language & Display Settings", ta: "மொழி & அமைப்புகள்" }, desc: { en: "Switch English, Tamil, Hindi or Telugu anytime", ta: "தமிழ், ஆங்கிலம், இந்தி, தெலுங்கு மாற்றம்" }, img: "assets/chapters/dharma_02_kolam_courtyard_sanctity.jpg", tint: "linear-gradient(135deg,#4F46E5,#312E81)" },
        { href: "enroll/", tag: "Free Access", title: { en: "Open Enrollment", ta: "இலவசச் சேர்க்கை" }, desc: { en: "100% open library with optional learner tracking", ta: "100% திறந்த நூலகம் & விருப்பப் பதிவு" }, img: "assets/chapters/dharma_09_guru_dakshina_reverence.jpg", tint: "linear-gradient(135deg,#BE123C,#881337)" },
      ],
    },
  };
  HUBS.contact = Object.assign({}, HUBS.about, {
    badge: { en: "Contact · Direct Desks · Kovaipudur, Coimbatore", ta: "தொடர்பு · நேரடிப் பிரிவுகள் · கோவைப்புதூர், கோயம்புத்தூர்" },
    title: { en: "We Are Here to Help Your Family", ta: "உங்கள் குடும்பத்திற்கு உதவ எப்போதும் தயார்" },
    ctas: [
      { href: "mailto:inquiry@gurukuladesam.org", primary: true, label: { en: "✉️ inquiry@gurukuladesam.org", ta: "✉️ inquiry@gurukuladesam.org" } },
      { href: "about/", label: { en: "🏛️ About Guru Kula Desam", ta: "🏛️ குரு குல தேசம் அறிக" } },
    ],
  });

  function detectHubKey() {
    const m = window.location.pathname.match(/\/(levels|gurus|books|courses|videos|enroll|about|contact)\/?$/i);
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

    // Remove previous hub if re-rendering on language switch
    const existing = document.getElementById("gkdPrimeHubSection");
    if (existing) existing.remove();

    // On pages with a bland legacy hero (not /gurus/ or pages with forms/filters in first section), hide legacy hero cleanly
    if (key !== "gurus") {
      const firstSec = main.querySelector(":scope > section");
      if (firstSec && !firstSec.dataset.gkdLegacyHidden && firstSec.querySelector("h1") && !firstSec.querySelector("form, input, select")) {
        firstSec.dataset.gkdLegacyHidden = "1";
        firstSec.style.display = "none";
      }
    }

    const sec = document.createElement("section");
    sec.id = "gkdPrimeHubSection";
    sec.className = "gkd-prime-hub no-print";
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

    sec.innerHTML = `
      <div class="vwa-container">
        <div class="gkd-prime-hero-grid">
          <div>
            <div class="gkd-prime-badge">✦ ${esc(pick(cfg.badge))}</div>
            <h1 class="gkd-prime-title">${esc(pick(cfg.title))}</h1>
            <p class="gkd-prime-sub">${esc(pick(cfg.sub))}</p>
            <div class="gkd-prime-ctas">${ctasHtml}</div>
          </div>
          <div class="gkd-prime-spotlight">
            <img src="${esc(`${root}/${cfg.spotlightImg}`)}" alt="${esc(pick(cfg.title))}" loading="eager">
            <div class="gkd-prime-spotlight-cap">${esc(pick(cfg.spotlightCap))}</div>
          </div>
        </div>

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
