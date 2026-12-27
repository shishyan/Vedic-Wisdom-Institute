/* ==========================================================================
   Vedic Wisdom Institute — Recovery Cinema Engine (v2.0)
   Paragraph-Synced Emotional Documentary Engine
   Transforms the 16:9 Hero of every /courses/<id>/ counseling course into an
   interactive, narrated 10–12+ beat emotional documentary film with:
     - Paragraph-by-paragraph & step-by-step emotional visual matching across
       the 37-image Nano3 documentary library with ZERO adjacent repeats
     - Dual crossfading Nano3 image layers + 10 bespoke 2.5D Ken Burns camera
       trajectories + 60fps HTML5 <canvas> golden dawn motes & sunrise aura
     - Dedicated beats: Opening Reflection · Sacred Wisdom Anchor (floating
       golden Verse Card) · Every Counseling Paragraph · Every Practice Step
       (Action Pill) · 60-Second Grace Reset (animated Breathing Ring) ·
       Counseling Milestone & 3D Crest Reveal
     - Rock-solid audible narration via POST https://ai.gurukuladesam.org/api/tts
       (Deepgram Aura-2 + Google Free TTS with warm male pitch richness on
       google-free-tts-en fallback), clean Web Speech API fallback, Mute/Unmute
       toggle + Volume slider (default 100%), live sound status, and zero-gap
       next-chunk & next-beat prefetching
     - Non-overlapping center overlay geometry strictly above lower-third
       captions on both 1440px desktop and mobile viewports
   ========================================================================== */
(function () {
  "use strict";

  const TTS_ENDPOINT = "https://ai.gurukuladesam.org/api/tts";
  const STYLE_ID = "gkd-recovery-cinema-css";

  const MALE_SPEAKERS = ["orion", "zeus", "apollo", "arcas"];
  const FEMALE_SPEAKERS = ["athena", "helena", "hera", "thalia"];
  const SPEED_OPTIONS = [0.9, 1.0, 1.15];

  const SPEAKER_LABELS = {
    orion: "Orion",
    zeus: "Zeus",
    apollo: "Apollo",
    arcas: "Arcas",
    athena: "Athena",
    helena: "Helena",
    hera: "Hera",
    thalia: "Thalia",
  };

  // 10 Bespoke 2.5D Ken Burns camera trajectories cycled across beats
  const CAMERA_PRESETS = [
    { s0: 1.04, s1: 1.14, x0: -1.8, x1: 1.8, y0: 0.6, y1: -0.8, dur: 24 },  // Slow push-in + drift right
    { s0: 1.14, s1: 1.05, x0: 1.6, x1: -1.6, y0: -0.5, y1: 0.7, dur: 26 },  // Slow pull-out + drift left
    { s0: 1.05, s1: 1.14, x0: 0.4, x1: -0.6, y0: 2.0, y1: -1.8, dur: 25 },  // Gentle upward dawn tilt
    { s0: 1.06, s1: 1.13, x0: -1.5, x1: 1.5, y0: 1.3, y1: -1.3, dur: 26 },  // Warm diagonal sweep
    { s0: 1.15, s1: 1.04, x0: -0.8, x1: 0.8, y0: -1.2, y1: 0.8, dur: 28 },  // Serene pull-back reveal
    { s0: 1.05, s1: 1.13, x0: 1.9, x1: -1.7, y0: 0.4, y1: -0.4, dur: 25 },  // Documentary horizon pan left
    { s0: 1.03, s1: 1.14, x0: 0.0, x1: 0.0, y0: 1.2, y1: -1.4, dur: 24 },   // Contemplative center push
    { s0: 1.13, s1: 1.04, x0: -1.6, x1: 1.4, y0: -1.1, y1: 1.2, dur: 27 },  // Soft diagonal pull-out
    { s0: 1.05, s1: 1.15, x0: -2.0, x1: 1.6, y0: -0.4, y1: 0.5, dur: 26 },  // Golden-hour sweep right
    { s0: 1.12, s1: 1.04, x0: 1.0, x1: -1.0, y0: 1.4, y1: -1.2, dur: 28 },  // Calm horizon settle
  ];

  // Semantic fallback cousin map if any newly added Nano3 image is still syncing
  const IMAGE_FALLBACK_MAP = {
    "scene_mirror_self_compassion.jpg": "recovery_inner_flame.jpg",
    "scene_lonely_city_dusk.jpg": "arc_late_night_weight.jpg",
    "scene_deep_focus_study.jpg": "arc_honest_journal_dawn.jpg",
    "scene_team_trust_circle.jpg": "recovery_family_embrace.jpg",
    "scene_courage_standing_tall.jpg": "arc_sunlit_walk_freedom.jpg",
    "scene_hands_in_seva.jpg": "arc_temple_courtyard_peace.jpg",
  };

  // Complete 37-Image Nano3 Documentary Library with Emotional/Thematic Matching Rules
  const EMOTIONAL_IMAGE_LIBRARY = [
    {
      file: "scene_scroll_trap_glow.jpg",
      themeEn: "Breaking the Screen Pull",
      themeTa: "திரை ஈர்ப்பைக் கடத்தல்",
      roles: ["opening", "paragraph", "practice"],
      patterns: [
        [/\b(phone|scroll|scrolling|feed|short video|reels|social media|screen|gaming|game|controller|console|pixel|pixels|notification|notifications|rank|lootbox|app|apps|icon|stream|streams|controller|gambling|betting)\b/gi, 4.5],
        [/\b(glowing|flashing|virtual|digital|dopamine|click|tap|device|devices|online|folder|blocker)\b/gi, 3.0],
        [/\b(detour|distraction|habit|temptation|addiction|compulsive)\b/gi, 1.5],
      ],
    },
    {
      file: "arc_late_night_weight.jpg",
      themeEn: "Weight of Late Nights",
      themeTa: "இரவு நேரச் சோர்வு",
      roles: ["opening", "paragraph"],
      patterns: [
        [/\b(midnight|late night|late-evening|insomnia|sleepless|sleep|tired|exhausted|fatigue|heavy|ache|aching|dark|bedtime|night|evening|restless|restlessness)\b/gi, 4.0],
        [/\b(craving|binge|sneak|sneaking|hollow|empty|burnout|weight|clock|hours vanish)\b/gi, 2.8],
      ],
    },
    {
      file: "scene_empty_desk_overwhelm.jpg",
      themeEn: "Facing Overwhelm",
      themeTa: "மன அழுத்தத்தை எதிர்கொள்ளல்",
      roles: ["opening", "paragraph", "practice"],
      patterns: [
        [/\b(anxiety|anxious|exam|exams|test|desk|overthinking|overwhelm|overwhelmed|assignment|homework|unfinished|deadline|pressure|worry|panic|stress|stressed|foggy|postpone|avoid|avoiding|procrastin)\b/gi, 4.5],
        [/\b(fear|uncertain|imperfection|mistake|fail|failure|school|class|grade)\b/gi, 2.5],
      ],
    },
    {
      file: "scene_storm_clearing.jpg",
      themeEn: "Weathering the Urge",
      themeTa: "ஏக்க அலையைத் தாங்குதல்",
      roles: ["opening", "paragraph"],
      patterns: [
        [/\b(anger|angry|storm|craving|cravings|urge|urges|temper|flares|rage|impulse|impulsive|monsoon|gust|wave|irritation|snappy|shout|conflict|argument|arguments|battle|fire|heat)\b/gi, 4.5],
        [/\b(discomfort|ache|pain|ordeal|hardship|struggle|endure|enduring|tolerance|unbearable)\b/gi, 2.8],
      ],
    },
    {
      file: "scene_forest_stream_clarity.jpg",
      themeEn: "Flowing Into Clarity",
      themeTa: "தெளிவான மன ஓட்டம்",
      roles: ["paragraph", "practice", "grace"],
      patterns: [
        [/\b(clarity|clear|clean|cool water|water|stream|river|flow|forest|nature|subside|subsides|calms|refresh|reset|pure|purity|release|letting go)\b/gi, 4.2],
        [/\b(craving|urge|anger|heat|wash|rinse|quiet truth|soothe|gentle)\b/gi, 2.4],
      ],
    },
    {
      file: "arc_quiet_breath_pause.jpg",
      themeEn: "Quiet Breath & Stillness",
      themeTa: "அமைதி மூச்சும் நிதானமும்",
      roles: ["opening", "paragraph", "practice", "grace"],
      patterns: [
        [/\b(breath|breathe|breathing|exhale|inhale|pause|stillness|meditation|meditate|silence|silent|calm|calmly|quiet|serene|serenity|tortoise|inward|senses|sit straight|palms|eyes closed)\b/gi, 4.5],
        [/\b(wait|waiting|patience|patient|impatience|nervous system|sovereign|steady|ground)\b/gi, 2.6],
      ],
    },
    {
      file: "scene_mirror_self_compassion.jpg",
      themeEn: "Dignity & Self-Compassion",
      themeTa: "தன்னம்பிக்கையும் சுய கருணையும்",
      roles: ["opening", "paragraph"],
      patterns: [
        [/\b(mirror|body|shame|self-worth|self-pity|guilt|guilty|ego|vanity|comparison|fomo|appearance|broken|weak|weakness|dignity|dignified|diamond|craftsman|polish|polishing|rough edge|rough edges|identity)\b/gi, 4.5],
        [/\b(forgive yourself|inner|worth|validation|pride|humility|honest|authentic)\b/gi, 2.8],
      ],
    },
    {
      file: "scene_lonely_city_dusk.jpg",
      themeEn: "Beyond Isolation",
      themeTa: "தனிமையைக் கடத்தல்",
      roles: ["opening", "paragraph"],
      patterns: [
        [/\b(loneliness|lonely|city|isolation|isolated|alone|alienation|despair|emptiness|hollow|midlife|void|dusk|drift|drifting|disconnected|nobody|unseen|misunderstood)\b/gi, 4.6],
        [/\b(secrecy|secret|hiding|hide|double life|lying)\b/gi, 2.6],
      ],
    },
    {
      file: "scene_empty_wallet_calm.jpg",
      themeEn: "Peaceful Stewardship",
      themeTa: "பொருளாதார அமைதி",
      roles: ["opening", "paragraph", "practice"],
      patterns: [
        [/\b(money|debt|ledger|wealth|wallet|financial|finance|greed|budget|spending|spend|loan|income|salary|stewardship|gambling|betting|bank|savings|bill|bills|material|entitlement)\b/gi, 5.0],
        [/\b(price|cost|trade|value|worth|treasure|enough|contentment)\b/gi, 2.2],
      ],
    },
    {
      file: "scene_broken_trust_healing.jpg",
      themeEn: "Mending Broken Trust",
      themeTa: "நம்பிக்கையைப் புதுப்பித்தல்",
      roles: ["opening", "paragraph", "practice"],
      patterns: [
        [/\b(marriage|marital|trust|forgiveness|forgive|betrayal|betrayed|spouse|husband|wife|partner|lying|lie|lies|secrecy|honesty|repair|apology|apologize|reconcile|double life|cheating|cheat)\b/gi, 4.8],
        [/\b(speech|words|listen|listening|hurt|wound|healing|mend|bridge)\b/gi, 2.5],
      ],
    },
    {
      file: "recovery_family_embrace.jpg",
      themeEn: "Warmth of Family",
      themeTa: "குடும்ப அரவணைப்பு",
      roles: ["paragraph", "practice", "crest"],
      patterns: [
        [/\b(family|loved ones|embrace|hug|home|warmth|harmony|relatives|in-laws|sibling|siblings|togetherness|support|love|loving|compassion|care|caring)\b/gi, 4.2],
        [/\b(peace at home|household|parents|relationship|bond)\b/gi, 2.8],
      ],
    },
    {
      file: "recovery_parent_child_bridge.jpg",
      themeEn: "Parent & Youth Bridge",
      themeTa: "பெற்றோர்-பிள்ளை பிணைப்பு",
      roles: ["opening", "paragraph", "practice"],
      patterns: [
        [/\b(parent|parents|teen|teenager|child|children|son|daughter|generation|mentor|father|mother|youth|my child|parenting|guidance|talk openly|speak openly)\b/gi, 4.5],
        [/\b(listen|conversation|respect|bridge|family member|accountability)\b/gi, 2.4],
      ],
    },
    {
      file: "scene_single_parent_strength.jpg",
      themeEn: "Steady Parental Strength",
      themeTa: "பெற்றோர் மனவுறுதி",
      roles: ["opening", "paragraph", "practice"],
      patterns: [
        [/\b(single parent|parental|burnout|exhausted parent|raising|motherhood|fatherhood|caregiver|responsibility|shoulder|shoulders|carrying|endurance|steadfast)\b/gi, 4.4],
        [/\b(home|duty|sacrific|strength|calm parent)\b/gi, 2.2],
      ],
    },
    {
      file: "scene_child_wonder_garden.jpg",
      themeEn: "Joy & Real-World Wonder",
      themeTa: "இயற்கை வியப்பும் மகிழ்ச்சியும்",
      roles: ["paragraph", "practice", "crest"],
      patterns: [
        [/\b(wonder|garden|childhood|curiosity|adventure|play|joy|earned joy|bloom|plant|tree|sunlight|sky|stars|cosmos|creative|creativity|alive|fresh)\b/gi, 4.2],
        [/\b(virtue|virtues|innocence|smile|gratitude|thankful)\b/gi, 2.5],
      ],
    },
    {
      file: "recovery_elderly_reverence.jpg",
      themeEn: "Reverence for Elders",
      themeTa: "முதியோர் போற்றுதல்",
      roles: ["opening", "paragraph", "practice"],
      patterns: [
        [/\b(elderly|elders|aging|grandparent|grandparents|pithru|pithru seva|ancestors|aging parents|reverence|blessings|generations|diaspora|heritage|roots)\b/gi, 4.8],
        [/\b(respect|honor|honoring|wisdom|gratitude)\b/gi, 2.0],
      ],
    },
    {
      file: "scene_grief_candle_shelter.jpg",
      themeEn: "Shelter in Grief & Loss",
      themeTa: "துயரத்தில் அமைதி விளக்கு",
      roles: ["opening", "paragraph", "grace"],
      patterns: [
        [/\b(grief|loss|mourning|bereavement|sorrow|tears|crisis|tragedy|candle|shelter|comfort|gentle|fragile|suffering|pain|consolation)\b/gi, 4.8],
        [/\b(darkness|lamp|lantern|warmth|endure|heal)\b/gi, 2.4],
      ],
    },
    {
      file: "scene_deep_focus_study.jpg",
      themeEn: "Deep Undivided Focus",
      themeTa: "ஆழ்ந்த ஒருமுகக் கவனம்",
      roles: ["paragraph", "practice"],
      patterns: [
        [/\b(study|studies|focus|focused|reading|read|book|notebook|concentration|concentrate|discipline|mastery|skill|craft|learn|learning|scholar|work|task|timer|kitchen timer|undivided)\b/gi, 4.4],
        [/\b(attention|mind|sharp|effort|growth|real-world)\b/gi, 2.6],
      ],
    },
    {
      file: "scene_mindful_kitchen_dawn.jpg",
      themeEn: "Mindful Nourishment",
      themeTa: "நிறைவான உணவு & ஆரோக்கியம்",
      roles: ["opening", "paragraph", "practice"],
      patterns: [
        [/\b(food|kitchen|health|healthy|sugar|junk food|bingeing|eat|eating|meal|dinner table|dining table|body|nutrition|drink|water|tea|morning routine|acara|bedroom|sanctuary)\b/gi, 4.6],
        [/\b(alcohol|vaping|smoking|substance|craving|cleanse|prana|vitality)\b/gi, 2.8],
      ],
    },
    {
      file: "recovery_founder_serenity.jpg",
      themeEn: "Calm Leadership",
      themeTa: "அமைதியான தலைமைத்துவம்",
      roles: ["opening", "paragraph", "practice", "crest"],
      patterns: [
        [/\b(founder|entrepreneur|leadership|leader|executive|decision|strategy|ethical wealth|enterprise|steward|purpose|mission|vision|sovereign|steering wheel|driver)\b/gi, 4.5],
        [/\b(calm|steady|maturity|clarity|dharma|responsibility)\b/gi, 2.2],
      ],
    },
    {
      file: "scene_quiet_office_release.jpg",
      themeEn: "Releasing Work Strain",
      themeTa: "பணிச்சுமையிலிருந்து விடுபடல்",
      roles: ["opening", "paragraph", "practice"],
      patterns: [
        [/\b(office|workaholism|workplace|career|job|colleague|laptop|burnout|overwork|clocking off|shutdown|shut down|boundary|boundaries|step away|log off|logging off)\b/gi, 4.5],
        [/\b(work|pressure|stress|release|evening|rest)\b/gi, 2.3],
      ],
    },
    {
      file: "scene_team_trust_circle.jpg",
      themeEn: "Circle of Trust",
      themeTa: "நம்பிக்கைக் குழு",
      roles: ["paragraph", "practice"],
      patterns: [
        [/\b(team|teamwork|circle|community|friends|companions|mentors|group|together|collaboration|trusted|accountability|peer|fellowship|shared|supportive)\b/gi, 4.4],
        [/\b(honest|openly|aloud|speak|listen|respect)\b/gi, 2.4],
      ],
    },
    {
      file: "scene_courage_standing_tall.jpg",
      themeEn: "Courage & Inner Fortress",
      themeTa: "துணிவும் அகக் கோட்டையும்",
      roles: ["paragraph", "practice"],
      patterns: [
        [/\b(courage|brave|fearless|peer pressure|bullying|stand tall|fortress|strong|strength|willpower|will|say no|boundary|firm|refuse|conquer|unshakable|hero|noble|endeavor)\b/gi, 4.5],
        [/\b(smile|examiner|graduate|victory|mastery|self-governed)\b/gi, 2.6],
      ],
    },
    {
      file: "scene_hands_in_seva.jpg",
      themeEn: "Purposeful Service (Seva)",
      themeTa: "பயனுள்ள தொண்டு (சேவை)",
      roles: ["paragraph", "practice", "crest"],
      patterns: [
        [/\b(seva|service|generosity|giving|serve|serving|useful|usefulness|help|helping|charity|duty|contribution|offer|offering|gratitude|kindness|hands|purpose)\b/gi, 4.6],
        [/\b(real-world|karma|debt|clear|earth|human birth|meaningful)\b/gi, 2.5],
      ],
    },
    {
      file: "arc_honest_journal_dawn.jpg",
      themeEn: "Honest Self-Witness",
      themeTa: "நேர்மையான சுய சாட்சி",
      roles: ["paragraph", "practice"],
      patterns: [
        [/\b(journal|write|written|log|paper|record|notebook|pen|diary|track|tracking|vow|sentence|tape|witness|map|mapping|count|minute|audit|reflect|reflection)\b/gi, 4.8],
        [/\b(honest|honestly|truth|truthful|clear sight|observe|notice|noticing|awareness)\b/gi, 2.6],
      ],
    },
    {
      file: "arc_sunlit_walk_freedom.jpg",
      themeEn: "Walking Into Freedom",
      themeTa: "விடுதலையின் காலை நடை",
      roles: ["opening", "paragraph", "practice", "crest"],
      patterns: [
        [/\b(walk|walking|sunlight|sunlit|freedom|free|morning|highway|road|path|step outside|outside|daylight|stretch|shoulders|physical|exercise|open air|move|movement)\b/gi, 4.4],
        [/\b(traveler|journey|forward|home|returning|return)\b/gi, 2.6],
      ],
    },
    {
      file: "scene_sunrise_ocean_horizon.jpg",
      themeEn: "Sunrise Over Calm Horizons",
      themeTa: "அமைதிக் கடல் விடியல்",
      roles: ["paragraph", "grace", "crest"],
      patterns: [
        [/\b(sunrise|ocean|horizon|dawn|expanse|vast|grace|renewal|fresh start|new day|bright|shining|peaceful|light|awakening|awaken|higher consciousness)\b/gi, 4.2],
        [/\b(breathe|calm|still|quiet|promise|hope)\b/gi, 2.4],
      ],
    },
    {
      file: "arc_family_dinner_warmth.jpg",
      themeEn: "Warmth Around the Table",
      themeTa: "குடும்ப உணவுப் பகிர்வு",
      roles: ["paragraph", "practice"],
      patterns: [
        [/\b(dinner|dining|table|supper|evening|sunset|living room|nearest room|family member|home peace|shared meal|gather|laughter|presence|conversation)\b/gi, 4.5],
        [/\b(family|parent|parents|warmth|screen-free zone|aloud)\b/gi, 2.5],
      ],
    },
    {
      file: "scene_empty_nest_verandah.jpg",
      themeEn: "Quiet Porch Contemplation",
      themeTa: "அமைதித் திண்ணை சிந்தனை",
      roles: ["opening", "paragraph", "grace"],
      patterns: [
        [/\b(verandah|porch|empty nest|quiet home|sunset|twilight|pause|contemplation|sit beside|quiet moment|window|still afternoon|transition|season of life)\b/gi, 4.4],
        [/\b(alone|quiet|gentle|memories|acceptance|peace)\b/gi, 2.2],
      ],
    },
    {
      file: "recovery_sacred_mantra.jpg",
      themeEn: "Sacred Wisdom & Mantra",
      themeTa: "மறைமொழி & தியானம்",
      roles: ["anchor", "paragraph", "grace"],
      patterns: [
        [/\b(sacred|mantra|chant|prayer|vedic|scripture|thirukkural|gita|upanishad|verse|anchor|divine|almighty|lord|god|whisper|surrender|lamp|diya|flame|soul)\b/gi, 4.8],
        [/\b(wisdom|dharma|karma|spiritual|blessing|grace)\b/gi, 2.6],
      ],
    },
    {
      file: "arc_temple_courtyard_peace.jpg",
      themeEn: "Sanctuary of Peace",
      themeTa: "ஆலய முற்ற அமைதி",
      roles: ["anchor", "paragraph", "grace", "crest"],
      patterns: [
        [/\b(temple|courtyard|sanctuary|sacred ground|calm ground|worship|devotion|bhakti|pilgrim|pillared|morning bell|holy|reverence|surrender|divine presence)\b/gi, 4.6],
        [/\b(peace|sacred|dharma|wisdom|almighty|calm)\b/gi, 2.4],
      ],
    },
    {
      file: "scene_ancient_banyan_wisdom.jpg",
      themeEn: "Timeless Guru Wisdom",
      themeTa: "ஆலமரக் குரு ஞானம்",
      roles: ["opening", "anchor", "paragraph"],
      patterns: [
        [/\b(banyan|guru|acharya|teacher|sage|master|coachability|ancient|timeless|roots|shade|disciple|counsel|counseling|guidance|wisdom|knowledge|discriminating)\b/gi, 4.6],
        [/\b(vedic|thirukkural|lesson|exam|soul|test plan|truth)\b/gi, 2.5],
      ],
    },
    {
      file: "recovery_calm_waters.jpg",
      themeEn: "Still Waters of Grace",
      themeTa: "அமைதி நீரின் அருள்",
      roles: ["paragraph", "grace", "crest"],
      patterns: [
        [/\b(calm waters|lake|still water|reflection|tranquil|tranquility|serene|grace|reset|peaceful|gentle|breath|balance|equipoise|steady)\b/gi, 4.2],
        [/\b(rest|stillness|cool|soothe|quiet)\b/gi, 2.4],
      ],
    },
    {
      file: "recovery_digital_dawn.jpg",
      themeEn: "Dawn Beyond the Screen",
      themeTa: "திரையைத் தாண்டிய விடியல்",
      roles: ["opening", "paragraph", "practice", "crest"],
      patterns: [
        [/\b(digital|screen-free|unplug|unplugged|device|phone down|controller|morning light|reclaim|steering wheel|focus crest|clarity|attention|balanced tech)\b/gi, 4.3],
        [/\b(dawn|morning|new habit|freedom|focus)\b/gi, 2.4],
      ],
    },
    {
      file: "recovery_inner_flame.jpg",
      themeEn: "Sacred Inner Flame",
      themeTa: "உள்ளொளிச் சுடர்",
      roles: ["anchor", "paragraph", "crest"],
      patterns: [
        [/\b(flame|lamp|lantern|fire|sacred fire|spark|light|brahmacharya|ojas|vitality|energy|goldsmith|pure|radiance|brilliance|inner light|awakened)\b/gi, 4.4],
        [/\b(soul|spirit|purpose|strength|noble|transform)\b/gi, 2.4],
      ],
    },
    {
      file: "recovery_pure_prana.jpg",
      themeEn: "Vitality & Pure Prana",
      themeTa: "தூய பிராண ஆற்றல்",
      roles: ["paragraph", "practice", "grace"],
      patterns: [
        [/\b(prana|breathwork|lungs|air|vitality|health|substance|vaping|smoking|alcohol|clean|body|nervous system|exhale|inhale|energy|awake)\b/gi, 4.4],
        [/\b(calm|steady|reset|morning|nature)\b/gi, 2.2],
      ],
    },
    {
      file: "recovery_cosmic_wonder.jpg",
      themeEn: "Higher Perspective",
      themeTa: "பேரண்டப் பார்வை",
      roles: ["anchor", "paragraph", "crest"],
      patterns: [
        [/\b(cosmos|universe|stars|galaxy|infinite|eternal|ages|lifetimes|consciousness|higher|destiny|karmic|karma|birth|human birth|soul's|grand|vast)\b/gi, 4.4],
        [/\b(wonder|awe|perspective|sky|almighty|divine)\b/gi, 2.5],
      ],
    },
    {
      file: "hero_sanctuary_dawn.jpg",
      themeEn: "Homeward Dawn Sanctuary",
      themeTa: "விடியல் சரணாலயம்",
      roles: ["opening", "grace", "crest"],
      patterns: [
        [/\b(sanctuary|dawn|home|highway home|welcome|milestone|complete|completion|crest|victory|golden|horizon|sunrise|peaceful|graduation)\b/gi, 4.0],
        [/\b(journey|traveler|road|path|grace|light)\b/gi, 2.2],
      ],
    },
  ];

  const IMAGE_BY_FILE = new Map(EMOTIONAL_IMAGE_LIBRARY.map((item) => [item.file, item]));

  // Crisp inline SVG icons
  const SVG_PLAY =
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true"><polygon points="6 4 20 12 6 20 6 4"/></svg>';
  const SVG_PLAY_LG =
    '<svg viewBox="0 0 24 24" width="26" height="26" fill="currentColor" aria-hidden="true"><polygon points="7 4 20 12 7 20 7 4"/></svg>';
  const SVG_PAUSE =
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true"><rect x="6" y="4.5" width="4.2" height="15" rx="1.2"/><rect x="13.8" y="4.5" width="4.2" height="15" rx="1.2"/></svg>';
  const SVG_RESTART =
    '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/></svg>';
  const SVG_VOICE =
    '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="22"/></svg>';
  const SVG_VOL_HIGH =
    '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>';
  const SVG_VOL_LOW =
    '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/></svg>';
  const SVG_VOL_MUTE =
    '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><line x1="22" y1="9" x2="16" y2="15"/><line x1="16" y1="9" x2="22" y2="15"/></svg>';
  const SVG_FULLSCREEN =
    '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/></svg>';
  const SVG_EXIT_FS =
    '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="4 14 10 14 10 20"/><polyline points="20 10 14 10 14 4"/><line x1="14" y1="10" x2="21" y2="3"/><line x1="3" y1="21" x2="10" y2="14"/></svg>';
  const SVG_CHECK =
    '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"/></svg>';

  let activeInstance = null;

  /* =====================================================================
     HELPERS
     ===================================================================== */
  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function cleanText(raw) {
    return String(raw == null ? "" : raw)
      .replace(/<[^>]+>/g, " ")
      .replace(/[*_~`#]/g, "")
      .replace(/\s+/g, " ")
      .trim();
  }

  function hashString(str) {
    const s = String(str || "");
    let h = 2166136261;
    for (let i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  function normalizeImageFile(entry) {
    let val = "";
    if (typeof entry === "string") {
      val = entry.trim();
    } else if (entry && typeof entry === "object") {
      val = String(entry.image || entry.src || entry.file || entry.url || "").trim();
    }
    if (!val) return "";
    const parts = val.split("/");
    return parts[parts.length - 1].split("?")[0];
  }

  function resolveRecoveryImage(base, entry) {
    const cleanBase = String(base || "../..").replace(/\/$/, "");
    const fallback = `${cleanBase}/assets/recovery/recovery_calm_waters.jpg`;
    let val = "";
    if (typeof entry === "string") {
      val = entry.trim();
    } else if (entry && typeof entry === "object") {
      val = String(entry.image || entry.src || entry.file || entry.url || "").trim();
    }
    if (!val) return fallback;
    if (/^(https?:\/\/|data:|\/|\.\.?\/)/i.test(val)) return val;
    if (val.startsWith("assets/")) return `${cleanBase}/${val}`;
    return `${cleanBase}/assets/recovery/${val}`;
  }

  function truncateLabel(text, maxChars) {
    const clean = cleanText(text);
    if (!clean) return "";
    if (clean.length <= maxChars) return clean;
    const cut = clean.lastIndexOf(" ", maxChars);
    return (cut > Math.floor(maxChars * 0.5) ? clean.slice(0, cut) : clean.slice(0, maxChars)).replace(/[,;:.-]+$/, "") + "…";
  }

  function chunkNarration(rawText, maxLen) {
    const limit = maxLen || 600;
    const clean = cleanText(rawText);
    if (!clean) return [];
    const sentences = clean.split(/(?<=[.!?।])\s+/);
    const chunks = [];
    let buf = "";

    for (let i = 0; i < sentences.length; i++) {
      const s = sentences[i].trim();
      if (!s) continue;
      if (buf && buf.length + 1 + s.length > limit) {
        chunks.push(buf);
        buf = s;
      } else {
        buf = buf ? `${buf} ${s}` : s;
      }
      while (buf.length > limit) {
        let cut = buf.lastIndexOf(". ", limit);
        if (cut < Math.floor(limit * 0.45)) cut = buf.lastIndexOf(", ", limit);
        if (cut < Math.floor(limit * 0.45)) cut = buf.lastIndexOf(" ", limit);
        const idx = cut > 80 ? cut + (buf[cut] === " " ? 0 : 1) : limit;
        chunks.push(buf.slice(0, idx).trim());
        buf = buf.slice(idx).trim();
      }
    }
    if (buf) chunks.push(buf);
    return chunks.filter(Boolean);
  }

  function capitalize(s) {
    const str = String(s || "");
    return str ? str.charAt(0).toUpperCase() + str.slice(1) : "";
  }

  /* =====================================================================
     EMOTIONAL PHOTO MATCHER (37-Image Library, Zero Adjacent Duplicates)
     ===================================================================== */
  function pickEmotionalImage(opts) {
    const text = cleanText(opts.text || "").toLowerCase();
    const role = opts.role || "paragraph";
    const allowedFiles = Array.isArray(opts.preferredFiles) ? opts.preferredFiles : null;
    const prevFile = opts.prevFile || "";
    const usedCounts = opts.usedCounts || new Map();
    const seed = Number(opts.seed || 0);
    const contextBoostText = cleanText(opts.contextText || "").toLowerCase();

    let bestItem = null;
    let bestScore = -Infinity;

    for (let i = 0; i < EMOTIONAL_IMAGE_LIBRARY.length; i++) {
      const item = EMOTIONAL_IMAGE_LIBRARY[i];
      // HARD INVARIANT: never allow consecutive duplicate image!
      if (item.file === prevFile) continue;

      let score = 0;

      // 1. Primary text keyword scoring
      for (let p = 0; p < item.patterns.length; p++) {
        const [regex, weight] = item.patterns[p];
        regex.lastIndex = 0;
        const matches = text.match(regex);
        if (matches && matches.length) {
          // Diminishing returns so multiple distinct keywords outrank one repeated word
          score += weight * (1 + Math.min(2.2, (matches.length - 1) * 0.42));
        }
        if (contextBoostText) {
          regex.lastIndex = 0;
          const ctxMatches = contextBoostText.match(regex);
          if (ctxMatches && ctxMatches.length) {
            score += weight * 0.22;
          }
        }
      }

      // 2. Role affinity bonus
      if (item.roles.includes(role)) {
        score += 2.4;
      }

      // 3. Explicit role pool preference (e.g. sacred anchor / grace reset / crest)
      if (allowedFiles && allowedFiles.length) {
        const prefIdx = allowedFiles.indexOf(item.file);
        if (prefIdx !== -1) {
          score += 8.0 - prefIdx * 0.35;
        }
      }

      // 4. Strong session-wide anti-repetition penalty so 10-12 beats stay diverse
      const timesUsed = usedCounts.get(item.file) || 0;
      if (timesUsed > 0) {
        score -= timesUsed * 48;
      }

      // 5. Deterministic tie-breaker per (book, session, beat) for rich session variety
      const jitter = ((hashString(`${seed}:${item.file}`) % 1000) / 1000) * 0.85;
      score += jitter;

      if (score > bestScore) {
        bestScore = score;
        bestItem = item;
      }
    }

    if (!bestItem) {
      bestItem =
        EMOTIONAL_IMAGE_LIBRARY.find((it) => it.file !== prevFile) || EMOTIONAL_IMAGE_LIBRARY[0];
    }

    usedCounts.set(bestItem.file, (usedCounts.get(bestItem.file) || 0) + 1);
    return bestItem;
  }

  /* =====================================================================
     STYLESHEET INJECTION (Self-Contained, Scoped .gkd-cin-*)
     ===================================================================== */
  function injectStyles() {
    if (document.getElementById(STYLE_ID)) return;
    const style = document.createElement("style");
    style.id = STYLE_ID;
    style.textContent = `
      .gkd-cin-stage {
        position: relative;
        width: 100%;
        aspect-ratio: 16 / 9;
        min-height: 390px;
        max-height: 540px;
        border-radius: 20px;
        overflow: hidden;
        background: #07090F;
        color: #FFFFFF;
        box-shadow: 0 22px 54px rgba(7, 9, 15, 0.34), 0 0 0 1px rgba(255, 255, 255, 0.08);
        font-family: var(--font-sans, 'Plus Jakarta Sans', 'Noto Sans Tamil', system-ui, -apple-system, sans-serif);
        user-select: none;
        -webkit-user-select: none;
        isolation: isolate;
      }
      .gkd-cin-stage:focus {
        outline: 2px solid rgba(251, 191, 36, 0.65);
        outline-offset: 2px;
      }
      .gkd-cin-stage:fullscreen,
      .gkd-cin-stage:-webkit-full-screen {
        max-height: none;
        min-height: 100vh;
        height: 100vh;
        border-radius: 0;
        aspect-ratio: auto;
      }

      /* Dual Crossfading Nano3 Image Layers */
      .gkd-cin-backdrop {
        position: absolute;
        inset: 0;
        overflow: hidden;
        background: #07090F;
        z-index: 1;
      }
      .gkd-cin-layer {
        position: absolute;
        inset: 0;
        opacity: 0;
        transition: opacity 1.35s cubic-bezier(0.4, 0, 0.2, 1);
        will-change: opacity;
        pointer-events: none;
      }
      .gkd-cin-layer.is-visible {
        opacity: 1;
      }
      .gkd-cin-layer img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
        transform-origin: center center;
        will-change: transform;
        filter: saturate(1.06) contrast(1.03) brightness(0.86);
      }

      /* Atmospheric 60fps Canvas Overlay */
      .gkd-cin-canvas {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        z-index: 2;
        pointer-events: none;
      }

      /* Cinematic Scrim for Effortless Legibility */
      .gkd-cin-scrim {
        position: absolute;
        inset: 0;
        z-index: 3;
        pointer-events: none;
        background:
          linear-gradient(180deg,
            rgba(7, 9, 15, 0.62) 0%,
            rgba(7, 9, 15, 0.12) 22%,
            rgba(7, 9, 15, 0.16) 56%,
            rgba(7, 9, 15, 0.9) 100%);
      }

      /* Top Translucent Glass Bar */
      .gkd-cin-topbar {
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        z-index: 6;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        padding: 12px 18px;
        background: linear-gradient(180deg, rgba(7, 9, 15, 0.68) 0%, rgba(7, 9, 15, 0) 100%);
        transition: opacity 0.45s ease, transform 0.45s ease;
      }
      .gkd-cin-stage.is-playing.is-dimmed .gkd-cin-topbar {
        opacity: 0.38;
      }
      .gkd-cin-stage:hover .gkd-cin-topbar,
      .gkd-cin-stage:focus-within .gkd-cin-topbar {
        opacity: 1;
      }
      .gkd-cin-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        min-width: 0;
        flex: 1;
      }
      .gkd-cin-mini-crest {
        width: 36px;
        height: 36px;
        border-radius: 50%;
        padding: 3px;
        flex-shrink: 0;
        background: radial-gradient(circle, rgba(254, 243, 199, 0.25) 0%, rgba(15, 23, 42, 0.6) 100%);
        border: 1.5px solid rgba(253, 230, 138, 0.58);
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35);
      }
      .gkd-cin-mini-crest img {
        width: 100%;
        height: 100%;
        object-fit: contain;
        display: block;
      }
      .gkd-cin-meta {
        min-width: 0;
      }
      .gkd-cin-course-title {
        font-family: var(--font-display, 'Fraunces', Georgia, serif);
        font-size: clamp(0.84rem, 1.35vw, 1.02rem);
        font-weight: 700;
        color: #FFFFFF;
        line-height: 1.2;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        text-shadow: 0 2px 10px rgba(0, 0, 0, 0.55);
      }
      .gkd-cin-session-sub {
        font-size: 0.72rem;
        font-weight: 600;
        color: rgba(253, 230, 138, 0.92);
        letter-spacing: 0.03em;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        margin-top: 2px;
      }
      .gkd-cin-top-pills {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-shrink: 0;
      }
      .gkd-cin-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 11px;
        border-radius: 999px;
        background: rgba(15, 23, 42, 0.58);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        color: #F8FAFC;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.04em;
        white-space: nowrap;
      }
      .gkd-cin-pill.is-earned {
        background: rgba(4, 120, 87, 0.8);
        border-color: rgba(110, 231, 183, 0.72);
        color: #ECFDF5;
      }

      /* Interactive Click Hit-Area for Stage Play/Pause */
      .gkd-cin-hitarea {
        position: absolute;
        inset: 54px 0 88px 0;
        z-index: 4;
        cursor: pointer;
      }

      /* Center Scene Storyboard Overlays — Strictly Cleared ABOVE Lower-Third Captions */
      .gkd-cin-center-slot {
        position: absolute;
        top: 56px;
        left: 22px;
        right: 22px;
        bottom: 148px;
        padding-bottom: 6px;
        z-index: 5;
        display: flex;
        align-items: center;
        justify-content: center;
        pointer-events: none;
      }
      .gkd-cin-card {
        max-width: min(640px, 94%);
        max-height: 100%;
        overflow: hidden;
        opacity: 0;
        transform: translateY(14px) scale(0.975);
        transition: opacity 0.65s cubic-bezier(0.22, 1, 0.36, 1), transform 0.65s cubic-bezier(0.22, 1, 0.36, 1);
        pointer-events: none;
      }
      .gkd-cin-card.is-active {
        opacity: 1;
        transform: translateY(0) scale(1);
      }

      /* Beat 0: Editorial Opening Slate */
      .gkd-cin-opening-slate {
        text-align: center;
        padding: 16px 24px;
        border-radius: 18px;
        background: linear-gradient(155deg, rgba(10, 14, 26, 0.68) 0%, rgba(15, 23, 42, 0.46) 100%);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(253, 230, 138, 0.3);
        box-shadow: 0 18px 46px rgba(0, 0, 0, 0.42);
      }
      .gkd-cin-eyebrow {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 10.5px;
        font-weight: 800;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #FDE68A;
        margin-bottom: 6px;
      }
      .gkd-cin-slate-title {
        margin: 0;
        font-family: var(--font-display, 'Fraunces', Georgia, serif);
        font-size: clamp(1.1rem, 2.15vw, 1.58rem);
        font-weight: 800;
        line-height: 1.24;
        color: #FFFFFF;
        text-shadow: 0 2px 16px rgba(0, 0, 0, 0.48);
      }
      .gkd-cin-slate-phase {
        margin: 6px 0 0;
        font-size: 0.82rem;
        color: rgba(226, 232, 240, 0.9);
        line-height: 1.4;
      }

      /* Beat 1: Floating Golden Sacred Verse Card (Compact, Zero Caption Overlap) */
      .gkd-cin-verse-card {
        padding: 14px 22px;
        border-radius: 16px;
        background: linear-gradient(145deg, rgba(22, 16, 8, 0.84) 0%, rgba(12, 14, 24, 0.8) 100%);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1.5px solid rgba(251, 191, 36, 0.58);
        box-shadow:
          0 18px 46px rgba(0, 0, 0, 0.52),
          inset 0 1px 0 rgba(254, 243, 199, 0.24),
          0 0 32px rgba(245, 158, 11, 0.16);
        text-align: center;
      }
      .gkd-cin-verse-source {
        font-size: 10.5px;
        font-weight: 800;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #FCD34D;
        margin-bottom: 7px;
      }
      .gkd-cin-verse-primary {
        font-family: var(--font-display, 'Fraunces', 'Noto Sans Tamil', Georgia, serif);
        font-size: clamp(0.92rem, 1.6vw, 1.16rem);
        font-weight: 700;
        line-height: 1.44;
        color: #FFFBEB;
        white-space: pre-line;
        margin-bottom: 5px;
        text-shadow: 0 2px 12px rgba(0, 0, 0, 0.45);
      }
      .gkd-cin-verse-translit {
        font-size: 0.76rem;
        font-style: italic;
        color: rgba(253, 230, 138, 0.84);
        white-space: pre-line;
        margin-bottom: 8px;
        line-height: 1.35;
      }
      .gkd-cin-verse-meaning {
        font-size: clamp(0.76rem, 1.15vw, 0.86rem);
        line-height: 1.44;
        color: rgba(241, 245, 249, 0.94);
        border-top: 1px solid rgba(251, 191, 36, 0.24);
        padding-top: 8px;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
      }

      /* Paragraph Beats: Minimal Floating Documentary Theme Pill (Lets Photo Breathe!) */
      .gkd-cin-chapter-badge {
        align-self: flex-start;
        margin-top: 6px;
        padding: 8px 16px;
        border-radius: 999px;
        background: rgba(10, 14, 24, 0.64);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(253, 230, 138, 0.28);
        color: #F8FAFC;
        font-size: 0.79rem;
        font-weight: 700;
        letter-spacing: 0.025em;
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
        display: inline-flex;
        align-items: center;
        gap: 7px;
      }
      .gkd-cin-chapter-badge span {
        color: #FDE68A;
      }

      /* Practice Step Beats: Crisp Floating Practice Action Pill Card */
      .gkd-cin-practice-pill {
        width: min(580px, 94%);
        padding: 13px 18px;
        border-radius: 16px;
        background: linear-gradient(145deg, rgba(6, 22, 24, 0.82) 0%, rgba(9, 14, 26, 0.8) 100%);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid rgba(110, 231, 183, 0.44);
        box-shadow: 0 16px 42px rgba(0, 0, 0, 0.48), 0 0 28px rgba(16, 185, 129, 0.12);
      }
      .gkd-cin-practice-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        margin-bottom: 8px;
      }
      .gkd-cin-practice-kicker {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        font-size: 10.5px;
        font-weight: 800;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #6EE7B7;
      }
      .gkd-cin-step-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 3px 9px;
        border-radius: 999px;
        background: rgba(16, 185, 129, 0.24);
        border: 1px solid rgba(110, 231, 183, 0.55);
        color: #A7F3D0;
        font-size: 10.5px;
        font-weight: 800;
      }
      .gkd-cin-practice-body {
        font-size: clamp(0.82rem, 1.25vw, 0.94rem);
        line-height: 1.48;
        color: #F8FAFC;
        font-weight: 500;
        display: -webkit-box;
        -webkit-line-clamp: 3;
        -webkit-box-orient: vertical;
        overflow: hidden;
      }

      /* Grace Reset Beat: Serene Animated Breathing Ring */
      .gkd-cin-breath-card {
        display: flex;
        flex-direction: column;
        align-items: center;
        text-align: center;
        padding: 14px 24px 16px;
        border-radius: 20px;
        background: radial-gradient(circle at 50% 40%, rgba(20, 184, 166, 0.18) 0%, rgba(8, 13, 24, 0.78) 72%);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1.5px solid rgba(94, 234, 212, 0.42);
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5);
      }
      .gkd-cin-breath-ring-shell {
        position: relative;
        width: 96px;
        height: 96px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 4px 0 10px;
      }
      .gkd-cin-breath-ring-outer {
        position: absolute;
        inset: 0;
        border-radius: 50%;
        border: 2px solid rgba(94, 234, 212, 0.55);
        background: radial-gradient(circle, rgba(45, 212, 191, 0.24) 0%, rgba(251, 191, 36, 0.08) 65%, transparent 100%);
        animation: gkdCinBreathOuter 8s ease-in-out infinite;
      }
      .gkd-cin-breath-ring-mid {
        position: absolute;
        inset: 14px;
        border-radius: 50%;
        border: 1.5px solid rgba(253, 230, 138, 0.65);
        background: radial-gradient(circle, rgba(253, 230, 138, 0.24) 0%, rgba(15, 23, 42, 0.3) 100%);
        animation: gkdCinBreathInner 8s ease-in-out infinite;
      }
      .gkd-cin-breath-core {
        position: relative;
        z-index: 2;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #FEF3C7;
        text-shadow: 0 2px 8px rgba(0, 0, 0, 0.6);
      }
      @keyframes gkdCinBreathOuter {
        0%, 100% { transform: scale(0.76); opacity: 0.55; }
        45%, 55% { transform: scale(1.08); opacity: 1; }
      }
      @keyframes gkdCinBreathInner {
        0%, 100% { transform: scale(0.82); opacity: 0.68; }
        45%, 55% { transform: scale(1.04); opacity: 1; }
      }
      .gkd-cin-breath-cue {
        font-family: var(--font-display, 'Fraunces', Georgia, serif);
        font-size: clamp(0.92rem, 1.5vw, 1.1rem);
        font-weight: 700;
        color: #ECFDF5;
        margin: 0;
      }
      .gkd-cin-breath-sub {
        font-size: 0.76rem;
        color: rgba(204, 251, 241, 0.88);
        margin: 4px 0 0;
      }

      /* Final Beat: 3D Counseling Crest Medallion Reveal */
      .gkd-cin-crest-reveal {
        display: flex;
        flex-direction: column;
        align-items: center;
        text-align: center;
        padding: 14px 24px;
        border-radius: 20px;
        background: radial-gradient(circle at 50% 35%, rgba(251, 191, 36, 0.16) 0%, rgba(10, 14, 26, 0.8) 70%);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1.5px solid rgba(251, 191, 36, 0.48);
        box-shadow: 0 22px 54px rgba(0, 0, 0, 0.52);
        pointer-events: auto;
      }
      .gkd-cin-medallion-shell {
        position: relative;
        width: 98px;
        height: 98px;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 8px;
        perspective: 680px;
      }
      .gkd-cin-medallion-halo {
        position: absolute;
        inset: -7px;
        border-radius: 50%;
        background: conic-gradient(from 0deg, rgba(251, 191, 36, 0.05), rgba(253, 230, 138, 0.85), rgba(245, 158, 11, 0.15), rgba(253, 230, 138, 0.75), rgba(251, 191, 36, 0.05));
        filter: blur(4px);
        animation: gkdCinHaloSpin 9s linear infinite;
      }
      .gkd-cin-medallion-disc {
        position: relative;
        width: 90px;
        height: 90px;
        border-radius: 50%;
        padding: 6px;
        background: radial-gradient(circle at 30% 25%, rgba(254, 243, 199, 0.34), rgba(15, 23, 42, 0.86));
        border: 2px solid rgba(251, 191, 36, 0.85);
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.55), 0 0 26px rgba(251, 191, 36, 0.38);
        animation: gkdCinMedallion3d 5.4s ease-in-out infinite;
      }
      .gkd-cin-medallion-disc img {
        width: 100%;
        height: 100%;
        object-fit: contain;
        display: block;
        filter: drop-shadow(0 6px 14px rgba(0, 0, 0, 0.45));
      }
      @keyframes gkdCinHaloSpin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
      }
      @keyframes gkdCinMedallion3d {
        0%, 100% { transform: translateY(0px) rotateY(-10deg) rotateX(4deg); }
        50% { transform: translateY(-5px) rotateY(10deg) rotateX(-3deg); }
      }
      .gkd-cin-crest-name {
        font-family: var(--font-display, 'Fraunces', Georgia, serif);
        font-size: clamp(0.96rem, 1.6vw, 1.2rem);
        font-weight: 800;
        color: #FEF3C7;
        margin: 0;
      }
      .gkd-cin-crest-sub {
        font-size: 0.76rem;
        color: rgba(226, 232, 240, 0.9);
        margin: 4px 0 0;
      }
      .gkd-cin-complete-btn {
        margin-top: 9px;
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 7px 14px;
        border-radius: 999px;
        border: 1px solid rgba(110, 231, 183, 0.65);
        background: linear-gradient(135deg, #059669 0%, #047857 100%);
        color: #FFFFFF;
        font-size: 12px;
        font-weight: 700;
        cursor: pointer;
        box-shadow: 0 8px 20px rgba(4, 120, 87, 0.42);
        transition: transform 0.16s ease, filter 0.16s ease;
      }
      .gkd-cin-complete-btn:hover {
        transform: translateY(-1px);
        filter: brightness(1.08);
      }

      /* Inviting Glass Center Play CTA Overlay */
      .gkd-cin-play-overlay {
        position: absolute;
        inset: 0;
        z-index: 7;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 12px;
        padding: 20px;
        background: radial-gradient(circle at 50% 50%, rgba(7, 9, 15, 0.22) 0%, rgba(7, 9, 15, 0.56) 100%);
        transition: opacity 0.35s ease, visibility 0.35s ease;
        cursor: pointer;
      }
      .gkd-cin-play-overlay.is-hidden {
        opacity: 0;
        visibility: hidden;
        pointer-events: none;
      }
      .gkd-cin-center-slot.is-obscured {
        opacity: 0;
        transition: opacity 0.28s ease;
      }
      .gkd-cin-play-hero-btn {
        display: inline-flex;
        align-items: center;
        gap: 14px;
        padding: 13px 22px 13px 15px;
        border-radius: 999px;
        border: 1.5px solid rgba(253, 230, 138, 0.58);
        background: rgba(11, 15, 28, 0.78);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        color: #FFFFFF;
        cursor: pointer;
        box-shadow: 0 18px 44px rgba(0, 0, 0, 0.52), 0 0 0 6px rgba(251, 191, 36, 0.12);
        transition: transform 0.18s ease, box-shadow 0.18s ease, background 0.18s ease;
        text-align: left;
        max-width: 92%;
      }
      .gkd-cin-play-hero-btn:hover {
        transform: scale(1.03);
        background: rgba(15, 23, 42, 0.9);
        box-shadow: 0 22px 52px rgba(0, 0, 0, 0.6), 0 0 0 8px rgba(251, 191, 36, 0.22);
      }
      .gkd-cin-play-orb {
        width: 50px;
        height: 50px;
        border-radius: 50%;
        flex-shrink: 0;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(135deg, #D97706 0%, #9F1239 100%);
        color: #FFFFFF;
        box-shadow: 0 8px 22px rgba(159, 18, 57, 0.5);
        padding-left: 2px;
      }
      .gkd-cin-play-copy-main {
        font-family: var(--font-display, 'Fraunces', Georgia, serif);
        font-size: clamp(0.92rem, 1.5vw, 1.08rem);
        font-weight: 700;
        color: #FFFFFF;
        line-height: 1.2;
      }
      .gkd-cin-play-copy-sub {
        font-size: 0.76rem;
        color: #FDE68A;
        margin-top: 3px;
        font-weight: 600;
      }

      /* Live Lower-Third Glass Subtitle Bar (Strictly Below Center Slot) */
      .gkd-cin-subtitle-wrap {
        position: absolute;
        left: 18px;
        right: 18px;
        bottom: 76px;
        z-index: 6;
        display: flex;
        justify-content: center;
        pointer-events: none;
        transition: opacity 0.28s ease, transform 0.28s ease;
      }
      .gkd-cin-subtitle-wrap.is-hidden {
        opacity: 0;
        transform: translateY(8px);
      }
      .gkd-cin-subtitle-box {
        max-width: min(780px, 100%);
        padding: 7px 15px 8px;
        border-radius: 12px;
        background: rgba(7, 10, 18, 0.8);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-top: 1px solid rgba(253, 230, 138, 0.38);
        box-shadow: 0 10px 26px rgba(0, 0, 0, 0.45);
        text-align: center;
      }
      .gkd-cin-sub-tag {
        display: inline-block;
        font-size: 9.5px;
        font-weight: 800;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: #FCD34D;
        margin-bottom: 2px;
      }
      .gkd-cin-sub-text {
        font-size: clamp(0.78rem, 1.18vw, 0.9rem);
        line-height: 1.4;
        color: #F8FAFC;
        font-weight: 500;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
      }

      /* Bottom MasterClass Cinema Control Deck */
      .gkd-cin-controls {
        position: absolute;
        left: 0;
        right: 0;
        bottom: 0;
        z-index: 8;
        padding: 8px 14px 10px;
        background: linear-gradient(180deg, rgba(7, 9, 15, 0) 0%, rgba(7, 9, 15, 0.86) 34%, rgba(7, 9, 15, 0.97) 100%);
      }

      /* Multi-Beat Interactive Documentary Timeline Bar (10–12+ Clickable Segments) */
      .gkd-cin-segments {
        display: grid;
        grid-template-columns: repeat(10, minmax(0, 1fr));
        gap: 4px;
        margin-bottom: 8px;
      }
      .gkd-cin-seg {
        position: relative;
        padding: 5px 0;
        background: transparent;
        border: none;
        cursor: pointer;
        text-align: left;
      }
      .gkd-cin-seg-track {
        height: 4px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.22);
        overflow: hidden;
        transition: height 0.16s ease, background 0.16s ease;
      }
      .gkd-cin-seg:hover .gkd-cin-seg-track,
      .gkd-cin-seg.is-current .gkd-cin-seg-track {
        height: 6px;
        background: rgba(255, 255, 255, 0.34);
      }
      .gkd-cin-seg-fill {
        height: 100%;
        width: 0%;
        border-radius: 999px;
        background: linear-gradient(90deg, #F59E0B 0%, #FDE68A 100%);
        transition: width 0.2s linear;
      }
      .gkd-cin-seg.is-done .gkd-cin-seg-fill {
        width: 100%;
        background: linear-gradient(90deg, #10B981 0%, #F59E0B 100%);
      }
      .gkd-cin-seg-tip {
        position: absolute;
        left: 50%;
        bottom: 16px;
        transform: translateX(-50%) translateY(4px);
        padding: 4px 9px;
        border-radius: 7px;
        background: rgba(15, 23, 42, 0.96);
        border: 1px solid rgba(253, 230, 138, 0.28);
        color: #F8FAFC;
        font-size: 10.5px;
        font-weight: 600;
        white-space: nowrap;
        opacity: 0;
        pointer-events: none;
        transition: opacity 0.16s ease, transform 0.16s ease;
        z-index: 12;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.45);
      }
      .gkd-cin-seg.tip-left .gkd-cin-seg-tip {
        left: 0;
        transform: translateY(4px);
      }
      .gkd-cin-seg.tip-right .gkd-cin-seg-tip {
        left: auto;
        right: 0;
        transform: translateY(4px);
      }
      .gkd-cin-seg:hover .gkd-cin-seg-tip {
        opacity: 1;
        transform: translateX(-50%) translateY(0);
      }
      .gkd-cin-seg.tip-left:hover .gkd-cin-seg-tip,
      .gkd-cin-seg.tip-right:hover .gkd-cin-seg-tip {
        transform: translateY(0);
      }

      /* Controls Bar Row */
      .gkd-cin-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        flex-wrap: wrap;
      }
      .gkd-cin-bar-left,
      .gkd-cin-bar-right {
        display: flex;
        align-items: center;
        gap: 6px;
        flex-wrap: wrap;
      }
      .gkd-cin-btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 5px;
        height: 31px;
        padding: 0 9px;
        border-radius: 9px;
        border: 1px solid rgba(255, 255, 255, 0.16);
        background: rgba(255, 255, 255, 0.09);
        color: #F8FAFC;
        font-family: inherit;
        font-size: 11.2px;
        font-weight: 700;
        cursor: pointer;
        transition: background 0.14s ease, border-color 0.14s ease, transform 0.14s ease;
        white-space: nowrap;
      }
      .gkd-cin-btn:hover {
        background: rgba(255, 255, 255, 0.2);
        border-color: rgba(255, 255, 255, 0.34);
      }
      .gkd-cin-btn.is-primary {
        width: 34px;
        height: 34px;
        padding: 0;
        border-radius: 50%;
        border: none;
        background: linear-gradient(135deg, #D97706 0%, #9F1239 100%);
        color: #FFFFFF;
        box-shadow: 0 6px 18px rgba(159, 18, 57, 0.45);
      }
      .gkd-cin-btn.is-primary:hover {
        transform: scale(1.06);
        filter: brightness(1.08);
      }
      .gkd-cin-btn.is-active {
        background: rgba(251, 191, 36, 0.22);
        border-color: rgba(251, 191, 36, 0.65);
        color: #FEF3C7;
      }
      .gkd-cin-btn.is-muted {
        background: rgba(225, 29, 72, 0.28);
        border-color: rgba(251, 113, 133, 0.65);
        color: #FFE4E6;
      }
      .gkd-cin-btn.is-voice {
        background: rgba(15, 23, 42, 0.72);
        border-color: rgba(253, 230, 138, 0.38);
        color: #FEF3C7;
        padding: 0 10px;
      }
      .gkd-cin-btn.is-icon {
        width: 31px;
        padding: 0;
      }

      /* Volume Control Group (Mute Toggle + Slider) */
      .gkd-cin-vol-group {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 0 8px 0 3px;
        height: 31px;
        border-radius: 9px;
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.16);
      }
      .gkd-cin-vol-group .gkd-cin-btn.is-icon {
        width: 26px;
        height: 26px;
        border: none;
        background: transparent;
      }
      .gkd-cin-vol-group .gkd-cin-btn.is-icon.is-muted {
        background: rgba(225, 29, 72, 0.32);
      }
      .gkd-cin-vol-slider {
        -webkit-appearance: none;
        appearance: none;
        width: 64px;
        height: 4px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.28);
        outline: none;
        cursor: pointer;
      }
      .gkd-cin-vol-slider::-webkit-slider-thumb {
        -webkit-appearance: none;
        appearance: none;
        width: 12px;
        height: 12px;
        border-radius: 50%;
        background: #FDE68A;
        border: 1.5px solid #92400E;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.5);
        cursor: pointer;
      }
      .gkd-cin-vol-slider::-moz-range-thumb {
        width: 12px;
        height: 12px;
        border-radius: 50%;
        background: #FDE68A;
        border: 1.5px solid #92400E;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.5);
        cursor: pointer;
      }

      /* Mini Audio Equalizer & Live Sound Status */
      .gkd-cin-status {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 11.2px;
        font-weight: 600;
        color: rgba(241, 245, 249, 0.94);
        padding-left: 3px;
        min-width: 0;
      }
      .gkd-cin-sound-status {
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        max-width: 250px;
      }
      .gkd-cin-sound-status.is-warn {
        color: #FDA4AF;
      }
      .gkd-cin-sound-status.is-cta {
        color: #FDE68A;
      }
      .gkd-cin-eq {
        display: inline-flex;
        align-items: flex-end;
        gap: 2px;
        height: 13px;
        flex-shrink: 0;
      }
      .gkd-cin-eq i {
        display: block;
        width: 2.5px;
        height: 3.5px;
        border-radius: 2px;
        background: #FBBF24;
        transition: height 0.2s ease;
      }
      .gkd-cin-eq.is-live i {
        animation: gkdCinEq 0.72s ease-in-out infinite alternate;
      }
      .gkd-cin-eq.is-live i:nth-child(2) { animation-delay: 0.16s; }
      .gkd-cin-eq.is-live i:nth-child(3) { animation-delay: 0.34s; }
      .gkd-cin-eq.is-live i:nth-child(4) { animation-delay: 0.48s; }
      @keyframes gkdCinEq {
        from { height: 3px; }
        to { height: 13px; }
      }

      /* Loading Spinner */
      .gkd-cin-spin {
        width: 16px;
        height: 16px;
        border: 2px solid rgba(255, 255, 255, 0.32);
        border-top-color: #FFFFFF;
        border-radius: 50%;
        animation: gkdCinSpin 0.75s linear infinite;
      }
      @keyframes gkdCinSpin {
        to { transform: rotate(360deg); }
      }

      @media (max-width: 720px) {
        .gkd-cin-stage {
          min-height: 410px;
          aspect-ratio: auto;
          height: 460px;
        }
        .gkd-cin-topbar {
          padding: 9px 11px;
        }
        .gkd-cin-mini-crest {
          width: 30px;
          height: 30px;
        }
        .gkd-cin-center-slot {
          top: 50px;
          left: 11px;
          right: 11px;
          bottom: 148px;
        }
        .gkd-cin-verse-card,
        .gkd-cin-opening-slate,
        .gkd-cin-practice-pill,
        .gkd-cin-breath-card,
        .gkd-cin-crest-reveal {
          padding: 11px 13px;
        }
        .gkd-cin-breath-ring-shell {
          width: 74px;
          height: 74px;
          margin: 2px 0 6px;
        }
        .gkd-cin-medallion-shell {
          width: 74px;
          height: 74px;
          margin-bottom: 5px;
        }
        .gkd-cin-medallion-disc {
          width: 68px;
          height: 68px;
        }
        .gkd-cin-subtitle-wrap {
          left: 10px;
          right: 10px;
          bottom: 84px;
        }
        .gkd-cin-controls {
          padding: 6px 9px 8px;
        }
        .gkd-cin-vol-slider {
          width: 46px;
        }
        .gkd-cin-sound-status {
          max-width: 140px;
          font-size: 10.5px;
        }
      }
    `;
    document.head.appendChild(style);
  }

  /* =====================================================================
     PARAGRAPH-SYNCED EMOTIONAL DOCUMENTARY STORYBOARD BUILDER (10–12+ BEATS)
     ===================================================================== */
  function buildStoryboard(base, book, session) {
    const sNum = (session && session.session_num) || 1;
    const bookId = (book && book.id) || "counseling";
    const baseSeed = hashString(`${bookId}:s${sNum}`);
    const bookContext = [
      book && book.id,
      book && book.book_title_en,
      book && book.subtitle_en,
      session && session.phase_en,
      session && session.title_en,
    ]
      .filter(Boolean)
      .join(" ");

    const usedCounts = new Map();
    let prevFile = "";

    const selectPhoto = (role, text, preferredFiles, beatIndex) => {
      const matched = pickEmotionalImage({
        role,
        text,
        contextText: bookContext,
        preferredFiles,
        prevFile,
        usedCounts,
        seed: baseSeed + beatIndex * 97,
      });
      prevFile = matched.file;
      return {
        file: matched.file,
        image: resolveRecoveryImage(base, matched.file),
        themeEn: matched.themeEn,
        themeTa: matched.themeTa,
      };
    };

    const titleEn = (session && session.title_en) || (book && book.book_title_en) || "Counseling Session";
    const titleTa = (session && session.title_ta) || (book && book.book_title_ta) || titleEn;
    const phaseEn = (session && session.phase_en) || "Guided Reflection";
    const phaseTa = (session && session.phase_ta) || phaseEn;
    const badgeEn = (book && book.badge_en) || "Counseling Crest";
    const badgeTa = (book && book.badge_ta) || badgeEn;

    const anchor = (session && session.sacred_anchor) || {};
    const parasEn = Array.isArray(session && session.counseling_paragraphs_en)
      ? session.counseling_paragraphs_en.map(cleanText).filter(Boolean)
      : [];
    const parasTa = Array.isArray(session && session.counseling_paragraphs_ta)
      ? session.counseling_paragraphs_ta.map(cleanText).filter(Boolean)
      : [];
    const stepsEn = Array.isArray(session && session.practice_protocol_en)
      ? session.practice_protocol_en.map(cleanText).filter(Boolean)
      : [];
    const stepsTa = Array.isArray(session && session.practice_protocol_ta)
      ? session.practice_protocol_ta.map(cleanText).filter(Boolean)
      : [];

    const beats = [];

    // ---------------------------------------------------------------------
    // BEAT 0: Opening Reflection
    // ---------------------------------------------------------------------
    const openEn = cleanText(
      `Session ${sNum}: ${titleEn}. ${(session && session.opening_dialogue_en) || ""}`
    );
    const openTa = cleanText(
      `அமர்வு ${sNum}: ${titleTa}. ${(session && session.opening_dialogue_ta) || (session && session.opening_dialogue_en) || ""}`
    );
    const openPhoto = selectPhoto(
      "opening",
      `${titleEn} ${phaseEn} ${(session && session.opening_dialogue_en) || ""}`,
      null,
      beats.length
    );
    beats.push({
      id: "opening",
      kind: "opening",
      index: beats.length,
      imageFile: openPhoto.file,
      image: openPhoto.image,
      themeEn: openPhoto.themeEn,
      themeTa: openPhoto.themeTa,
      shortEn: `1. Opening · ${truncateLabel(titleEn, 26)}`,
      shortTa: `1. தொடக்கம் · ${truncateLabel(titleTa, 24)}`,
      tagEn: `Session ${sNum} · Opening Reflection`,
      tagTa: `அமர்வு ${sNum} · தொடக்க உரையாடல்`,
      titleEn,
      titleTa,
      phaseEn,
      phaseTa,
      textEn: openEn || titleEn,
      textTa: openTa || titleTa,
    });

    // ---------------------------------------------------------------------
    // BEAT 1: Sacred Wisdom Anchor (Floating Golden Verse Card)
    // ---------------------------------------------------------------------
    const anchorSourceEn = anchor.source_en || "Vedic Wisdom";
    const anchorSourceTa = anchor.source_ta || anchorSourceEn;
    const verseSpokenEn = anchor.meaning_en
      ? `Sacred Wisdom Anchor from ${anchorSourceEn}. ${anchor.meaning_en}`
      : (book && book.karmic_test_summary_en) || titleEn;
    const verseSpokenTa =
      anchor.meaning_ta || anchor.verse_ta
        ? `மறைமொழி நங்கூரம்: ${anchorSourceTa}. ${anchor.verse_ta || ""} இதன் பொருள்: ${anchor.meaning_ta || anchor.meaning_en || ""}`
        : verseSpokenEn;
    const anchorPhoto = selectPhoto(
      "anchor",
      `${anchorSourceEn} ${anchor.meaning_en || ""} sacred mantra temple banyan wisdom lamp`,
      [
        "recovery_sacred_mantra.jpg",
        "arc_temple_courtyard_peace.jpg",
        "scene_ancient_banyan_wisdom.jpg",
        "recovery_inner_flame.jpg",
        "recovery_cosmic_wonder.jpg",
      ],
      beats.length
    );
    beats.push({
      id: "anchor",
      kind: "anchor",
      index: beats.length,
      imageFile: anchorPhoto.file,
      image: anchorPhoto.image,
      themeEn: anchorPhoto.themeEn,
      themeTa: anchorPhoto.themeTa,
      shortEn: `${beats.length + 1}. Sacred Anchor · ${truncateLabel(anchorSourceEn, 24)}`,
      shortTa: `${beats.length + 1}. மறைமொழி · ${truncateLabel(anchorSourceTa, 22)}`,
      tagEn: `Session ${sNum} · Sacred Wisdom Anchor`,
      tagTa: `அமர்வு ${sNum} · மறைமொழி நங்கூரம்`,
      anchor,
      textEn: cleanText(verseSpokenEn),
      textTa: cleanText(verseSpokenTa),
    });

    // ---------------------------------------------------------------------
    // BEATS 2..N: ONE DEDICATED BEAT FOR EVERY COUNSELING PARAGRAPH
    // ---------------------------------------------------------------------
    const paraCount = Math.max(parasEn.length, parasTa.length, 1);
    for (let i = 0; i < paraCount; i++) {
      const pEn =
        parasEn[i] ||
        (i === 0 ? cleanText((book && book.karmic_test_summary_en) || titleEn) : "");
      const pTa =
        parasTa[i] ||
        (i === 0 ? cleanText((book && book.karmic_test_summary_ta) || pEn) : pEn);
      if (!pEn && !pTa) continue;

      const paraPhoto = selectPhoto("paragraph", pEn || pTa, null, beats.length);
      const beatNum = beats.length + 1;
      const paraNum = i + 1;

      beats.push({
        id: `paragraph_${paraNum}`,
        kind: "paragraph",
        index: beats.length,
        paraNum,
        paraTotal: paraCount,
        imageFile: paraPhoto.file,
        image: paraPhoto.image,
        themeEn: paraPhoto.themeEn,
        themeTa: paraPhoto.themeTa,
        shortEn: `${beatNum}. Paragraph ${paraNum} · ${paraPhoto.themeEn}`,
        shortTa: `${beatNum}. பத்தி ${paraNum} · ${paraPhoto.themeTa}`,
        tagEn: `Paragraph ${paraNum} of ${paraCount} · ${paraPhoto.themeEn}`,
        tagTa: `பத்தி ${paraNum} / ${paraCount} · ${paraPhoto.themeTa}`,
        textEn: pEn || pTa,
        textTa: pTa || pEn,
      });
    }

    // ---------------------------------------------------------------------
    // NEXT BEATS: ONE DEDICATED BEAT FOR EVERY PRACTICE STEP
    // ---------------------------------------------------------------------
    const stepCount = Math.max(stepsEn.length, stepsTa.length);
    for (let i = 0; i < stepCount; i++) {
      const stEn = stepsEn[i] || stepsTa[i] || "";
      const stTa = stepsTa[i] || stEn;
      if (!stEn && !stTa) continue;

      const stepPhoto = selectPhoto("practice", stEn, null, beats.length);
      const beatNum = beats.length + 1;
      const stepNum = i + 1;
      const prefixEn = stepNum === 1 ? `Today's honest practice. Step 1: ` : `Practice Step ${stepNum}: `;
      const prefixTa = stepNum === 1 ? `இன்றைய நேர்மையான பயிற்சி. படி 1: ` : `பயிற்சி படி ${stepNum}: `;

      beats.push({
        id: `practice_${stepNum}`,
        kind: "practice_step",
        index: beats.length,
        stepNum,
        stepTotal: stepCount,
        stepTextEn: stEn,
        stepTextTa: stTa,
        imageFile: stepPhoto.file,
        image: stepPhoto.image,
        themeEn: stepPhoto.themeEn,
        themeTa: stepPhoto.themeTa,
        shortEn: `${beatNum}. Practice Step ${stepNum} · ${stepPhoto.themeEn}`,
        shortTa: `${beatNum}. பயிற்சி ${stepNum} · ${stepPhoto.themeTa}`,
        tagEn: `Daily Practice · Step ${stepNum} of ${stepCount}`,
        tagTa: `தினசரி பயிற்சி · படி ${stepNum} / ${stepCount}`,
        textEn: cleanText(`${prefixEn}${stEn}`),
        textTa: cleanText(`${prefixTa}${stTa}`),
      });
    }

    // ---------------------------------------------------------------------
    // NEXT BEAT: 60-Second Emergency Grace Reset (Animated Breathing Ring)
    // ---------------------------------------------------------------------
    const rawGraceEn = cleanText((session && session.grace_reset_en) || "");
    const rawGraceTa = cleanText((session && session.grace_reset_ta) || rawGraceEn);
    const graceTextEn = rawGraceEn
      ? `Sixty-second Emergency Grace Reset. ${rawGraceEn}`
      : `Sixty-second Emergency Grace Reset. Pause, breathe in slowly, soften your shoulders, and exhale gently with trust in Divine grace.`;
    const graceTextTa = rawGraceTa
      ? `அறுபது விநாடி அவசர அமைதி மீட்பு. ${rawGraceTa}`
      : `அறுபது விநாடி அவசர அமைதி மீட்பு. அமைதியாக மூச்சிழுத்து, தோள்களைத் தளர்த்தி, இறை அருளில் மெதுவாக மூச்சு விடுங்கள்.`;

    const gracePhoto = selectPhoto(
      "grace",
      `${rawGraceEn} calm waters quiet breath sunrise ocean peace`,
      [
        "recovery_calm_waters.jpg",
        "scene_sunrise_ocean_horizon.jpg",
        "arc_quiet_breath_pause.jpg",
        "scene_forest_stream_clarity.jpg",
        "recovery_pure_prana.jpg",
      ],
      beats.length
    );
    beats.push({
      id: "grace",
      kind: "grace",
      index: beats.length,
      imageFile: gracePhoto.file,
      image: gracePhoto.image,
      themeEn: gracePhoto.themeEn,
      themeTa: gracePhoto.themeTa,
      shortEn: `${beats.length + 1}. Grace Reset · 60-Sec Breath`,
      shortTa: `${beats.length + 1}. அமைதி மீட்பு · 60-விநாடி மூச்சு`,
      tagEn: `Session ${sNum} · 60-Second Grace Reset`,
      tagTa: `அமர்வு ${sNum} · 60-விநாடி அமைதி மீட்பு`,
      textEn: cleanText(graceTextEn),
      textTa: cleanText(graceTextTa),
    });

    // ---------------------------------------------------------------------
    // FINAL BEAT: Counseling Milestone & 3D Crest Reveal
    // ---------------------------------------------------------------------
    const bookRecImg = normalizeImageFile(book && book.recovery_image);
    const crestPrefs = [];
    if (bookRecImg && IMAGE_BY_FILE.has(bookRecImg) && bookRecImg !== prevFile) {
      crestPrefs.push(bookRecImg);
    }
    crestPrefs.push(
      "hero_sanctuary_dawn.jpg",
      "scene_sunrise_ocean_horizon.jpg",
      "arc_sunlit_walk_freedom.jpg",
      "recovery_founder_serenity.jpg",
      "recovery_digital_dawn.jpg"
    );

    const crestPhoto = selectPhoto(
      "crest",
      `${badgeEn} sunrise dawn milestone sanctuary horizon freedom`,
      crestPrefs,
      beats.length
    );
    const crestTextEn = `You have completed the guided reflection for Session ${sNum}. Carry this steady awareness into your day as you earn your ${badgeEn}.`;
    const crestTextTa = `அமர்வு ${sNum} வழிகாட்டப்பட்ட சிந்தனையை நிறைவு செய்துவிட்டீர்கள். இந்தத் தெளிவான விழிப்புணர்வோடு உங்கள் ${badgeTa} பயணத்தை உறுதியாகத் தொடருங்கள்.`;

    beats.push({
      id: "crest",
      kind: "crest",
      index: beats.length,
      imageFile: crestPhoto.file,
      image: crestPhoto.image,
      themeEn: crestPhoto.themeEn,
      themeTa: crestPhoto.themeTa,
      shortEn: `${beats.length + 1}. Milestone · ${truncateLabel(badgeEn, 24)}`,
      shortTa: `${beats.length + 1}. மைல்கல் · ${truncateLabel(badgeTa, 22)}`,
      tagEn: `Session ${sNum} · Counseling Milestone`,
      tagTa: `அமர்வு ${sNum} · ஆலோசனை மைல்கல்`,
      badgeEn,
      badgeTa,
      textEn: cleanText(crestTextEn),
      textTa: cleanText(crestTextTa),
    });

    return beats;
  }

  /* =====================================================================
     CINEMA CONTROLLER INSTANCE
     ===================================================================== */
  function createCinemaInstance(hostEl, opts) {
    const options = opts || {};
    const base = String(options.base || window.VWA_ROOT || "../..").replace(/\/$/, "");
    const book = options.book || {};
    const session = options.session || (Array.isArray(book.sessions) && book.sessions[0]) || {};
    const initialTa = Boolean(options.isTa);
    const unlocked = Boolean(options.unlocked);
    const completedCount = Number(options.completedCount || 0);
    const totalSessions = Number(
      options.totalSessions || (Array.isArray(book.sessions) && book.sessions.length) || 6
    );
    const studentName = cleanText(options.studentName || "");
    const onCompleteSession =
      typeof options.onCompleteSession === "function" ? options.onCompleteSession : null;

    // Resolve default male & female Deepgram Aura-2 speakers from book metadata
    const bookSpeaker = String(book.voice_speaker || book.speaker || "").toLowerCase().trim();
    const bookGender = String(book.voice_gender || book.gender || "").toLowerCase().trim();
    const maleSpeaker = MALE_SPEAKERS.includes(bookSpeaker) ? bookSpeaker : "orion";
    const femaleSpeaker = FEMALE_SPEAKERS.includes(bookSpeaker) ? bookSpeaker : "athena";

    // Default narrator mode
    let voiceMode = initialTa
      ? "tamil"
      : bookGender === "female" || FEMALE_SPEAKERS.includes(bookSpeaker)
      ? "female"
      : "male";

    let speedIdx = 1; // 1.0x
    let playbackRate = SPEED_OPTIONS[speedIdx];
    let captionsOn = true;

    // Rock-solid explicit audio volume & mute controls (default 100%, unmuted)
    let volume = 1.0;
    let lastNonZeroVolume = 1.0;
    let isMuted = false;
    let autoplayBlocked = false;
    let audioStatusNote = ""; // e.g., "retry" | "speech" | "captions" | ""
    let currentAudioModel = "";

    const scenes = buildStoryboard(base, book, session);
    const badgeUrl = `${base}/assets/badges/${encodeURIComponent(book.id || "pure-prana")}.png?v=8.0`;
    const fallbackImgUrl = `${base}/assets/recovery/recovery_calm_waters.jpg`;

    // Preload storyboard Nano3 images silently
    if (typeof Image !== "undefined") {
      scenes.forEach((sc) => {
        const pre = new Image();
        pre.src = sc.image;
      });
    }

    // Runtime state
    let destroyed = false;
    let currentSceneIdx = 0;
    let currentChunkIdx = 0;
    let currentSceneProgress = 0;
    let isPlaying = false;
    let isPaused = false;
    let isLoadingAudio = false;
    let hasStartedOnce = false;
    let activeLayer = "A"; // Alternates A <-> B for 1.35s crossfades
    let sceneStartedAt = performance.now();
    let playbackSeq = 0;

    // Audio, speechSynthesis, fetch & timer resource tracking for leak-free destroy()
    let currentAudio = null;
    let currentUtterance = null;
    let fallbackTimer = null;
    let dimTimer = null;
    const activeObjectUrls = new Set();
    const activeControllers = new Set();
    const ttsCache = new Map(); // cacheKey -> Promise<{ blob, ttsModel } | null>

    // Canvas / Animation state
    let rafId = null;
    let resizeObs = null;
    let motes = [];
    let canvasW = 960;
    let canvasH = 540;
    let lastFrameTime = performance.now();
    let auraEnergy = 0.25;
    let targetAuraEnergy = 0.25;

    function useTamilContent() {
      return voiceMode === "tamil";
    }

    function uiTa() {
      return initialTa || voiceMode === "tamil";
    }

    function t(en, ta, hi, te) {
      if (uiTa()) return ta || en;
      const l = document.documentElement.dataset.lang || "en";
      if (l === "hi") return hi || (window.VWA_TR ? window.VWA_TR(en, ta, hi, te) : en);
      if (l === "te") return te || (window.VWA_TR ? window.VWA_TR(en, ta, hi, te) : en);
      return en || ta;
    }

    function getSceneChunks(sceneIdx) {
      const sc = scenes[sceneIdx];
      if (!sc) return [];
      const isTamilVoice = useTamilContent();
      const text = isTamilVoice ? sc.textTa || sc.textEn : sc.textEn || sc.textTa;
      const limit = isTamilVoice ? 520 : 600;
      return chunkNarration(text, limit);
    }

    function getVoiceBadgeLabel() {
      if (voiceMode === "male") return `Male · ${SPEAKER_LABELS[maleSpeaker] || capitalize(maleSpeaker)}`;
      if (voiceMode === "female") return `Female · ${SPEAKER_LABELS[femaleSpeaker] || capitalize(femaleSpeaker)}`;
      return "தமிழ் · Neural Voice";
    }

    function getVoiceShortLabel() {
      if (voiceMode === "male") return "Deep Male";
      if (voiceMode === "female") return "Warm Female";
      return "தமிழ் குரல்";
    }

    function getPlayOverlaySubtitle() {
      const beatCount = scenes.length;
      if (autoplayBlocked) {
        return t(
          `Tap ▶ to begin with sound · ${beatCount}-Scene Documentary`,
          `ஒலியுடன் தொடங்க ▶ அழுத்தவும் · ${beatCount}-காட்சி ஆவணப்படம்`
        );
      }
      if (voiceMode === "male") {
        return `Deep Male Voice (${SPEAKER_LABELS[maleSpeaker] || "Orion"}) · ${beatCount}-Scene Documentary`;
      }
      if (voiceMode === "female") {
        return `Warm Female Voice (${SPEAKER_LABELS[femaleSpeaker] || "Athena"}) · ${beatCount}-Scene Documentary`;
      }
      return `தமிழ் குரல் வழிகாட்டல் · ${beatCount}-காட்சி ஆவணப்படம்`;
    }

    function getVolumeIconSvg() {
      if (isMuted || volume <= 0.001) return SVG_VOL_MUTE;
      if (volume < 0.5) return SVG_VOL_LOW;
      return SVG_VOL_HIGH;
    }

    function applyAudioSettings(audio, ttsModel) {
      if (!audio) return;
      audio.volume = Math.max(0, Math.min(1, volume));
      audio.muted = Boolean(isMuted);

      const modelStr = String(ttsModel || "").toLowerCase();
      const isDeepgram = modelStr.includes("deepgram");
      const isGoogleEnFallback =
        !isDeepgram &&
        (modelStr.includes("google-free-tts-en") ||
          (modelStr.includes("google") && voiceMode !== "tamil"));

      if (voiceMode === "male" && isGoogleEnFallback) {
        try {
          audio.preservesPitch = false;
          if ("mozPreservesPitch" in audio) audio.mozPreservesPitch = false;
          if ("webkitPreservesPitch" in audio) audio.webkitPreservesPitch = false;
        } catch {}
        audio.playbackRate = Number((playbackRate * 0.93).toFixed(3));
      } else {
        try {
          audio.preservesPitch = true;
          if ("mozPreservesPitch" in audio) audio.mozPreservesPitch = true;
          if ("webkitPreservesPitch" in audio) audio.webkitPreservesPitch = true;
        } catch {}
        audio.playbackRate = playbackRate;
      }
    }

    /* =====================================================================
       DOM CONSTRUCTION
       ===================================================================== */
    injectStyles();

    const sNum = session.session_num || 1;
    const courseTitle = initialTa
      ? book.book_title_ta || book.book_title_en || "Counseling Sanctuary"
      : book.book_title_en || book.book_title_ta || "Counseling Sanctuary";
    const sessionHeading = initialTa
      ? session.title_ta || session.title_en || ""
      : session.title_en || session.title_ta || "";

    hostEl.innerHTML = `
      <div class="gkd-cin-stage" tabindex="0" role="region" aria-label="${esc(courseTitle)} Narrated Documentary Cinema">
        <!-- Dual Crossfading Nano3 Image Layers -->
        <div class="gkd-cin-backdrop">
          <div class="gkd-cin-layer is-visible" data-layer="A">
            <img src="${esc(scenes[0].image)}" data-file="${esc(scenes[0].imageFile || "")}" alt="${esc(courseTitle)}" decoding="async">
          </div>
          <div class="gkd-cin-layer" data-layer="B">
            <img src="${esc(scenes[1] ? scenes[1].image : scenes[0].image)}" data-file="${esc(scenes[1] ? scenes[1].imageFile || "" : scenes[0].imageFile || "")}" alt="" decoding="async">
          </div>
        </div>

        <!-- 60fps Atmospheric Golden Dawn Canvas -->
        <canvas class="gkd-cin-canvas" aria-hidden="true"></canvas>

        <!-- Minimal Film Scrim -->
        <div class="gkd-cin-scrim" aria-hidden="true"></div>

        <!-- Top Translucent Glass Bar -->
        <div class="gkd-cin-topbar">
          <div class="gkd-cin-brand">
            <div class="gkd-cin-mini-crest">
              <img src="${esc(badgeUrl)}" alt="${esc(book.badge_en || "Counseling Crest")}" loading="lazy">
            </div>
            <div class="gkd-cin-meta">
              <div class="gkd-cin-course-title">${esc(courseTitle)}</div>
              <div class="gkd-cin-session-sub" data-el="sessionSub">
                ${esc(t(`Session ${sNum}/${totalSessions} · ${sessionHeading}`, `அமர்வு ${sNum}/${totalSessions} · ${sessionHeading}`))}
              </div>
            </div>
          </div>
          <div class="gkd-cin-top-pills">
            <span class="gkd-cin-pill ${unlocked ? "is-earned" : ""}">
              ${unlocked
                ? `★ ${esc(t("Crest Earned", "பதக்கம் பெற்றது"))}`
                : `${completedCount}/${totalSessions} ${esc(t("Sessions", "அமர்வுகள்"))}`}
            </span>
          </div>
        </div>

        <!-- Clickable Stage Body -->
        <div class="gkd-cin-hitarea" data-el="hitArea" title="${esc(t("Click to Play / Pause", "இயக்க / நிறுத்த கிளிக் செய்க"))}"></div>

        <!-- Center Dynamic Storyboard Card Slot (Strictly Above Subtitle Bar) -->
        <div class="gkd-cin-center-slot" data-el="centerSlot"></div>

        <!-- Inviting Center Play CTA Overlay -->
        <div class="gkd-cin-play-overlay" data-el="playOverlay">
          <button type="button" class="gkd-cin-play-hero-btn" data-el="heroPlayBtn">
            <span class="gkd-cin-play-orb">${SVG_PLAY_LG}</span>
            <span>
              <span class="gkd-cin-play-copy-main" style="display:block;" data-el="heroPlayTitle">
                ${esc(t(`Play Narrated Session ${sNum}`, `அமர்வு ${sNum} குரல் படத்தை இயக்கு`))}
              </span>
              <span class="gkd-cin-play-copy-sub" style="display:block;" data-el="heroPlaySub">
                ${esc(getPlayOverlaySubtitle())}
              </span>
            </span>
          </button>
        </div>

        <!-- Live Lower-Third Glass Subtitle Bar -->
        <div class="gkd-cin-subtitle-wrap is-hidden" data-el="subtitleWrap" aria-live="polite">
          <div class="gkd-cin-subtitle-box">
            <div class="gkd-cin-sub-tag" data-el="subTag"></div>
            <div class="gkd-cin-sub-text" data-el="subText"></div>
          </div>
        </div>

        <!-- Bottom MasterClass Cinema Control Deck -->
        <div class="gkd-cin-controls" data-el="controls">
          <div class="gkd-cin-segments" style="grid-template-columns: repeat(${scenes.length}, minmax(0, 1fr));" role="tablist" aria-label="Documentary Storyboard Beats" data-el="segments">
            ${scenes
              .map((sc, idx) => {
                const tipAlign = idx <= 1 ? "tip-left" : idx >= scenes.length - 2 ? "tip-right" : "";
                return `
              <button type="button" class="gkd-cin-seg ${tipAlign} ${idx === 0 ? "is-current" : ""}" data-scene-idx="${idx}" aria-label="${esc(t(sc.shortEn, sc.shortTa))}">
                <span class="gkd-cin-seg-tip" data-seg-tip="${idx}">${esc(t(sc.shortEn, sc.shortTa))}</span>
                <div class="gkd-cin-seg-track"><div class="gkd-cin-seg-fill" data-seg-fill="${idx}"></div></div>
              </button>`;
              })
              .join("")}
          </div>

          <div class="gkd-cin-bar">
            <div class="gkd-cin-bar-left">
              <button type="button" class="gkd-cin-btn is-primary" data-el="playBtn" aria-label="Play or Pause">
                ${SVG_PLAY}
              </button>
              <button type="button" class="gkd-cin-btn is-icon" data-el="restartBtn" title="${esc(t("Restart Session Film", "மீண்டும் தொடக்கத்திலிருந்து இயக்கு"))}" aria-label="Restart">
                ${SVG_RESTART}
              </button>
              <div class="gkd-cin-vol-group" title="${esc(t("Volume & Mute", "ஒலி அளவு & நிறுத்தம்"))}">
                <button type="button" class="gkd-cin-btn is-icon" data-el="muteBtn" aria-label="Mute or Unmute">
                  ${SVG_VOL_HIGH}
                </button>
                <input type="range" class="gkd-cin-vol-slider" data-el="volSlider" min="0" max="100" step="1" value="100" aria-label="Narration Volume">
              </div>
              <div class="gkd-cin-status">
                <span class="gkd-cin-eq" data-el="eqBars"><i></i><i></i><i></i><i></i></span>
                <span class="gkd-cin-sound-status" data-el="soundStatus">🔊 ${esc(getVoiceShortLabel())} · 1/${scenes.length}</span>
              </div>
            </div>

            <div class="gkd-cin-bar-right">
              <button type="button" class="gkd-cin-btn is-voice" data-el="voiceBtn" title="${esc(t("Switch Narrator Voice (Male / Female / Tamil)", "குரலை மாற்று (ஆண் / பெண் / தமிழ்)"))}">
                ${SVG_VOICE}
                <span data-el="voiceLabel">${esc(getVoiceBadgeLabel())}</span>
              </button>
              <button type="button" class="gkd-cin-btn" data-el="speedBtn" title="${esc(t("Narration Speed", "வேகம்"))}">
                1.0x
              </button>
              <button type="button" class="gkd-cin-btn is-active" data-el="ccBtn" title="${esc(t("Toggle Captions", "துணை எழுத்து"))}">
                CC
              </button>
              <button type="button" class="gkd-cin-btn is-icon" data-el="fsBtn" title="${esc(t("Fullscreen", "முழுத்திரை"))}" aria-label="Fullscreen">
                ${SVG_FULLSCREEN}
              </button>
            </div>
          </div>
        </div>
      </div>
    `;

    // Element handles
    const stageEl = hostEl.querySelector(".gkd-cin-stage");
    const layerAEl = stageEl.querySelector('[data-layer="A"]');
    const layerBEl = stageEl.querySelector('[data-layer="B"]');
    const imgAEl = layerAEl.querySelector("img");
    const imgBEl = layerBEl.querySelector("img");
    const canvasEl = stageEl.querySelector(".gkd-cin-canvas");
    const ctx = canvasEl && canvasEl.getContext ? canvasEl.getContext("2d") : null;
    const hitAreaEl = stageEl.querySelector('[data-el="hitArea"]');
    const centerSlotEl = stageEl.querySelector('[data-el="centerSlot"]');
    const playOverlayEl = stageEl.querySelector('[data-el="playOverlay"]');
    const heroPlayBtn = stageEl.querySelector('[data-el="heroPlayBtn"]');
    const heroPlaySub = stageEl.querySelector('[data-el="heroPlaySub"]');
    const subtitleWrapEl = stageEl.querySelector('[data-el="subtitleWrap"]');
    const subTagEl = stageEl.querySelector('[data-el="subTag"]');
    const subTextEl = stageEl.querySelector('[data-el="subText"]');
    const playBtn = stageEl.querySelector('[data-el="playBtn"]');
    const restartBtn = stageEl.querySelector('[data-el="restartBtn"]');
    const muteBtn = stageEl.querySelector('[data-el="muteBtn"]');
    const volSlider = stageEl.querySelector('[data-el="volSlider"]');
    const eqBarsEl = stageEl.querySelector('[data-el="eqBars"]');
    const soundStatusEl = stageEl.querySelector('[data-el="soundStatus"]');
    const voiceBtn = stageEl.querySelector('[data-el="voiceBtn"]');
    const voiceLabelEl = stageEl.querySelector('[data-el="voiceLabel"]');
    const speedBtn = stageEl.querySelector('[data-el="speedBtn"]');
    const ccBtn = stageEl.querySelector('[data-el="ccBtn"]');
    const fsBtn = stageEl.querySelector('[data-el="fsBtn"]');
    const segButtons = Array.from(stageEl.querySelectorAll(".gkd-cin-seg"));
    const segFills = Array.from(stageEl.querySelectorAll("[data-seg-fill]"));
    const segTips = Array.from(stageEl.querySelectorAll("[data-seg-tip]"));

    // Smart two-tier resilient image fallback handlers (semantic cousin -> recovery_calm_waters.jpg)
    const attachImgFallback = (img) => {
      img.onerror = () => {
        const tier = Number(img.dataset.fallbackTier || 0);
        if (tier >= 2) return;
        const origFile = img.dataset.file || "";
        const cousin = IMAGE_FALLBACK_MAP[origFile];
        if (tier === 0 && cousin) {
          img.dataset.fallbackTier = "1";
          img.src = resolveRecoveryImage(base, cousin);
          return;
        }
        img.dataset.fallbackTier = "2";
        img.src = fallbackImgUrl;
      };
    };
    attachImgFallback(imgAEl);
    attachImgFallback(imgBEl);

    /* =====================================================================
       ATMOSPHERIC 60FPS CANVAS (Golden Dawn Motes + Sunrise Aura + Vignette)
       ===================================================================== */
    function initMotes(w, h) {
      const count = w < 640 ? 26 : 42;
      motes = [];
      for (let i = 0; i < count; i++) {
        const depth = 0.35 + Math.random() * 0.95;
        motes.push({
          x: Math.random() * w,
          y: Math.random() * h,
          r: (1.1 + Math.random() * 2.6) * depth,
          vy: -(6 + Math.random() * 14) * depth,
          vx: (Math.random() - 0.5) * 6 * depth,
          phase: Math.random() * Math.PI * 2,
          sway: 8 + Math.random() * 16,
          alpha: 0.16 + Math.random() * 0.4,
          hue: Math.random() > 0.35 ? "253, 230, 138" : "251, 191, 36",
          depth,
        });
      }
    }

    function syncCanvasSize() {
      if (destroyed || !stageEl || !ctx) return;
      const rect = stageEl.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvasW = rect.width;
      canvasH = rect.height;
      const targetW = Math.round(canvasW * dpr);
      const targetH = Math.round(canvasH * dpr);
      if (canvasEl.width !== targetW || canvasEl.height !== targetH) {
        canvasEl.width = targetW;
        canvasEl.height = targetH;
      }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      if (!motes.length) initMotes(canvasW, canvasH);
    }

    function updateKenBurns(now) {
      const preset = CAMERA_PRESETS[currentSceneIdx % CAMERA_PRESETS.length];
      const elapsedSec = (now - sceneStartedAt) / 1000;
      const cycle = 0.5 - 0.5 * Math.cos((elapsedSec / preset.dur) * Math.PI);
      const scale = preset.s0 + (preset.s1 - preset.s0) * cycle;
      const tx = preset.x0 + (preset.x1 - preset.x0) * cycle;
      const ty = preset.y0 + (preset.y1 - preset.y0) * cycle;

      const activeImg = activeLayer === "A" ? imgAEl : imgBEl;
      activeImg.style.transform = `translate3d(${tx.toFixed(3)}%, ${ty.toFixed(3)}%, 0) scale(${scale.toFixed(4)})`;
    }

    function drawFrame(now) {
      if (destroyed) return;
      const dt = Math.min(0.05, Math.max(0.001, (now - lastFrameTime) / 1000));
      lastFrameTime = now;

      // 1. Update continuous 2.5D Ken Burns camera on active Nano3 layer
      updateKenBurns(now);

      // 2. Sync live progress bar smoothly if audio is playing
      if (isPlaying && !isPaused && currentAudio && currentAudio.duration > 0) {
        const chunks = getSceneChunks(currentSceneIdx);
        const totalC = Math.max(1, chunks.length);
        const chunkFrac = Math.min(1, Math.max(0, currentAudio.currentTime / currentAudio.duration));
        currentSceneProgress = Math.min(1, (currentChunkIdx + chunkFrac) / totalC);
        updateSegmentProgressUi();
      }

      // 3. Draw 60fps Atmospheric Canvas Overlay
      if (ctx && canvasW > 0 && canvasH > 0) {
        ctx.clearRect(0, 0, canvasW, canvasH);

        const speakingNow = isPlaying && !isPaused && !isLoadingAudio && !isMuted && volume > 0;
        targetAuraEnergy = speakingNow
          ? 0.58 + 0.22 * Math.sin(now * 0.0042) + 0.1 * Math.sin(now * 0.0115)
          : 0.24 + 0.08 * Math.sin(now * 0.0014);
        auraEnergy += (targetAuraEnergy - auraEnergy) * Math.min(1, dt * 4.5);

        const auraX = canvasW * (0.5 + 0.04 * Math.sin(now * 0.0005));
        const auraY = canvasH * 0.26;
        const auraR = Math.max(canvasW, canvasH) * (0.48 + auraEnergy * 0.14);
        const auraGrad = ctx.createRadialGradient(auraX, auraY, 8, auraX, auraY, auraR);
        auraGrad.addColorStop(0, `rgba(253, 224, 138, ${(0.15 * auraEnergy).toFixed(3)})`);
        auraGrad.addColorStop(0.45, `rgba(245, 158, 11, ${(0.07 * auraEnergy).toFixed(3)})`);
        auraGrad.addColorStop(1, "rgba(245, 158, 11, 0)");
        ctx.fillStyle = auraGrad;
        ctx.fillRect(0, 0, canvasW, canvasH);

        const speedBoost = speakingNow ? 1.24 : 0.85;
        for (let i = 0; i < motes.length; i++) {
          const m = motes[i];
          m.y += m.vy * dt * speedBoost;
          m.x += (m.vx + Math.sin(now * 0.0008 + m.phase) * m.sway * 0.22) * dt;

          if (m.y < -12) {
            m.y = canvasH + 10;
            m.x = Math.random() * canvasW;
          }
          if (m.x < -12) m.x = canvasW + 10;
          if (m.x > canvasW + 12) m.x = -10;

          const twinkle = 0.55 + 0.45 * Math.sin(now * 0.0022 + m.phase);
          const alpha = m.alpha * twinkle * (0.78 + auraEnergy * 0.42);
          const rad = m.r * (1 + auraEnergy * 0.14);

          const g = ctx.createRadialGradient(m.x, m.y, 0, m.x, m.y, rad * 3.1);
          g.addColorStop(0, `rgba(255, 251, 235, ${Math.min(0.95, alpha * 1.25).toFixed(3)})`);
          g.addColorStop(0.42, `rgba(${m.hue}, ${(alpha * 0.65).toFixed(3)})`);
          g.addColorStop(1, `rgba(${m.hue}, 0)`);
          ctx.fillStyle = g;
          ctx.beginPath();
          ctx.arc(m.x, m.y, rad * 3.1, 0, Math.PI * 2);
          ctx.fill();
        }

        const vig = ctx.createRadialGradient(
          canvasW * 0.5,
          canvasH * 0.5,
          Math.min(canvasW, canvasH) * 0.34,
          canvasW * 0.5,
          canvasH * 0.5,
          Math.max(canvasW, canvasH) * 0.74
        );
        vig.addColorStop(0, "rgba(7, 9, 15, 0)");
        vig.addColorStop(1, "rgba(4, 6, 12, 0.46)");
        ctx.fillStyle = vig;
        ctx.fillRect(0, 0, canvasW, canvasH);
      }

      rafId = window.requestAnimationFrame(drawFrame);
    }

    /* =====================================================================
       SCENE VISUALS & CENTER OVERLAY RENDERER
       ===================================================================== */
    function crossfadeToSceneImage(sceneIdx) {
      const sc = scenes[sceneIdx];
      const targetUrl = sc ? sc.image : fallbackImgUrl;
      const targetFile = sc ? sc.imageFile || "" : "";
      const incomingLayer = activeLayer === "A" ? "B" : "A";
      const incomingWrap = incomingLayer === "A" ? layerAEl : layerBEl;
      const outgoingWrap = activeLayer === "A" ? layerAEl : layerBEl;
      const incomingImg = incomingLayer === "A" ? imgAEl : imgBEl;

      sceneStartedAt = performance.now();
      const preset = CAMERA_PRESETS[sceneIdx % CAMERA_PRESETS.length];
      incomingImg.dataset.fallbackTier = "0";
      incomingImg.dataset.file = targetFile;
      incomingImg.src = targetUrl;
      incomingImg.style.transform = `translate3d(${preset.x0}%, ${preset.y0}%, 0) scale(${preset.s0})`;

      activeLayer = incomingLayer;
      incomingWrap.classList.add("is-visible");
      outgoingWrap.classList.remove("is-visible");
    }

    function renderCenterOverlay(sceneIdx) {
      const sc = scenes[sceneIdx];
      if (!sc) return;
      const taMode = uiTa();
      let html = "";

      if (sc.kind === "opening") {
        html = `
          <div class="gkd-cin-card gkd-cin-opening-slate">
            <div class="gkd-cin-eyebrow">✦ ${esc(taMode ? sc.tagTa : sc.tagEn)}</div>
            <h2 class="gkd-cin-slate-title">${esc(taMode ? sc.titleTa : sc.titleEn)}</h2>
            <p class="gkd-cin-slate-phase">${esc(taMode ? sc.phaseTa : sc.phaseEn)}</p>
          </div>
        `;
      } else if (sc.kind === "anchor") {
        const a = sc.anchor || {};
        const srcLabel = taMode ? a.source_ta || a.source_en : a.source_en || a.source_ta;
        const primaryVerse = taMode
          ? a.verse_ta || a.translit || a.meaning_ta
          : a.verse_ta || a.translit || a.meaning_en;
        const secondaryLine = a.translit && a.verse_ta ? a.translit : "";
        const meaning = taMode ? a.meaning_ta || a.meaning_en : a.meaning_en || a.meaning_ta;
        html = `
          <div class="gkd-cin-card gkd-cin-verse-card">
            <div class="gkd-cin-verse-source">✦ ${esc(srcLabel || t("Sacred Wisdom Anchor", "மறைமொழி நங்கூரம்"))}</div>
            ${primaryVerse ? `<div class="gkd-cin-verse-primary">${esc(primaryVerse)}</div>` : ""}
            ${secondaryLine ? `<div class="gkd-cin-verse-translit">${esc(secondaryLine)}</div>` : ""}
            ${meaning ? `<div class="gkd-cin-verse-meaning">${esc(meaning)}</div>` : ""}
          </div>
        `;
      } else if (sc.kind === "paragraph") {
        html = `
          <div class="gkd-cin-card gkd-cin-chapter-badge">
            <span>✦ ${esc(taMode ? `பத்தி ${sc.paraNum}/${sc.paraTotal}` : `Part ${sc.paraNum}/${sc.paraTotal}`)}</span>
            ${esc(taMode ? sc.themeTa : sc.themeEn)}
          </div>
        `;
      } else if (sc.kind === "practice_step") {
        const stepCopy = taMode ? sc.stepTextTa || sc.stepTextEn : sc.stepTextEn || sc.stepTextTa;
        html = `
          <div class="gkd-cin-card gkd-cin-practice-pill">
            <div class="gkd-cin-practice-head">
              <span class="gkd-cin-practice-kicker">✦ ${esc(t("Honest Daily Practice", "இன்றைய நேர்மையான பயிற்சி"))}</span>
              <span class="gkd-cin-step-badge">${esc(taMode ? `படி ${sc.stepNum} / ${sc.stepTotal}` : `Step ${sc.stepNum} of ${sc.stepTotal}`)}</span>
            </div>
            <div class="gkd-cin-practice-body">${esc(stepCopy)}</div>
          </div>
        `;
      } else if (sc.kind === "grace") {
        html = `
          <div class="gkd-cin-card gkd-cin-breath-card">
            <div class="gkd-cin-eyebrow" style="color:#5EEAD4;margin-bottom:2px;">
              ✦ ${esc(taMode ? sc.tagTa : sc.tagEn)}
            </div>
            <div class="gkd-cin-breath-ring-shell" aria-hidden="true">
              <div class="gkd-cin-breath-ring-outer"></div>
              <div class="gkd-cin-breath-ring-mid"></div>
              <span class="gkd-cin-breath-core">${esc(t("60s Calm", "60வி அமைதி"))}</span>
            </div>
            <p class="gkd-cin-breath-cue">${esc(t("Inhale slowly · Exhale gently", "மெதுவாக மூச்சிழுங்கள் · அமைதியாக விடுங்கள்"))}</p>
            <p class="gkd-cin-breath-sub">${esc(t("Let the urge pass while grace steadies your heart", "இறை அருள் நெஞ்சை நிலைநிறுத்த ஏக்க அலை அடங்கட்டும்"))}</p>
          </div>
        `;
      } else if (sc.kind === "crest") {
        const bName = taMode ? sc.badgeTa : sc.badgeEn;
        html = `
          <div class="gkd-cin-card gkd-cin-crest-reveal">
            <div class="gkd-cin-medallion-shell">
              <div class="gkd-cin-medallion-halo"></div>
              <div class="gkd-cin-medallion-disc">
                <img src="${esc(badgeUrl)}" alt="${esc(bName)}">
              </div>
            </div>
            <div class="gkd-cin-eyebrow" style="margin-bottom:3px;">
              ${esc(unlocked ? t("★ Counseling Crest Earned", "★ ஆலோசனைப் பதக்கம் பெற்றது") : t("✦ Counseling Milestone", "✦ ஆலோசனை மைல்கல்"))}
            </div>
            <h3 class="gkd-cin-crest-name">${esc(bName)}</h3>
            <p class="gkd-cin-crest-sub">
              ${esc(
                studentName
                  ? t(
                      `${studentName} · Session ${sNum} of ${totalSessions} Complete`,
                      `${studentName} · அமர்வு ${sNum} / ${totalSessions} நிறைவு`
                    )
                  : t(
                      `Session ${sNum} of ${totalSessions} · Steady Grace Forward`,
                      `அமர்வு ${sNum} / ${totalSessions} · அமைதியோடு முன்னேறுங்கள்`
                    )
              )}
            </p>
            ${
              onCompleteSession
                ? `<button type="button" class="gkd-cin-complete-btn" data-el="completeSessionBtn">
                     ${SVG_CHECK}
                     <span>${esc(t(`Complete Session ${sNum}`, `அமர்வு ${sNum} நிறைவு செய்`))}</span>
                   </button>`
                : ""
            }
          </div>
        `;
      }

      centerSlotEl.innerHTML = html;

      // Bind final beat completion CTA if present
      const doneBtn = centerSlotEl.querySelector('[data-el="completeSessionBtn"]');
      if (doneBtn && onCompleteSession) {
        doneBtn.addEventListener("click", (e) => {
          e.stopPropagation();
          try {
            onCompleteSession(session);
          } catch {}
        });
      }

      window.requestAnimationFrame(() => {
        if (destroyed) return;
        const card = centerSlotEl.querySelector(".gkd-cin-card");
        if (card) card.classList.add("is-active");
      });
    }

    function updateSubtitle(sceneIdx, text) {
      const sc = scenes[sceneIdx];
      if (!sc) return;
      const taMode = useTamilContent();
      subTagEl.textContent = taMode ? sc.tagTa : sc.tagEn;
      subTextEl.textContent = text || "";
      const shouldShow = captionsOn && Boolean(text) && (isPlaying || isPaused || hasStartedOnce);
      subtitleWrapEl.classList.toggle("is-hidden", !shouldShow);
    }

    function updateSegmentTooltips() {
      segButtons.forEach((btn, idx) => {
        const sc = scenes[idx];
        if (!sc) return;
        const label = t(sc.shortEn, sc.shortTa);
        btn.setAttribute("aria-label", label);
        if (segTips[idx]) segTips[idx].textContent = label;
      });
    }

    function updateSegmentProgressUi() {
      segButtons.forEach((btn, idx) => {
        btn.classList.toggle("is-current", idx === currentSceneIdx);
        btn.classList.toggle("is-done", idx < currentSceneIdx);
        const fill = segFills[idx];
        if (!fill) return;
        if (idx < currentSceneIdx) {
          fill.style.width = "100%";
        } else if (idx === currentSceneIdx) {
          fill.style.width = `${Math.round(currentSceneProgress * 100)}%`;
        } else {
          fill.style.width = "0%";
        }
      });
    }

    function updateSoundStatusUi() {
      const beatFrac = `${currentSceneIdx + 1}/${scenes.length}`;
      const activeNow = isPlaying && !isPaused;
      const effectivelyMuted = isMuted || volume <= 0.001;

      muteBtn.innerHTML = getVolumeIconSvg();
      muteBtn.classList.toggle("is-muted", effectivelyMuted);
      const pct = effectivelyMuted ? 0 : Math.round(volume * 100);
      volSlider.value = String(pct);
      volSlider.style.background = `linear-gradient(90deg, #FBBF24 0%, #FDE68A ${pct}%, rgba(255,255,255,0.24) ${pct}%, rgba(255,255,255,0.24) 100%)`;

      soundStatusEl.classList.remove("is-warn", "is-cta");

      if (autoplayBlocked) {
        soundStatusEl.textContent = t(
          "Tap ▶ to begin with sound",
          "ஒலியுடன் தொடங்க ▶ அழுத்தவும்"
        );
        soundStatusEl.classList.add("is-cta");
      } else if (effectivelyMuted) {
        soundStatusEl.textContent = t(
          "🔇 Muted — click speaker to unmute",
          "🔇 ஒலி நிறுத்தம் — ஒலிப்பானை அழுத்தவும்"
        );
        soundStatusEl.classList.add("is-warn");
      } else if (audioStatusNote === "retry") {
        soundStatusEl.textContent = t(`Audio retry… · ${beatFrac}`, `ஒலி மீண்டும் முயற்சி… · ${beatFrac}`);
        soundStatusEl.classList.add("is-cta");
      } else if (isLoadingAudio) {
        soundStatusEl.textContent = t(`Preparing voice… · ${beatFrac}`, `குரல் தயாராகிறது… · ${beatFrac}`);
      } else if (activeNow) {
        if (audioStatusNote === "speech") {
          soundStatusEl.textContent = `🔊 ${t("Device Voice", "சாதனக் குரல்")} · ${beatFrac}`;
        } else if (audioStatusNote === "captions") {
          soundStatusEl.textContent = `${t("Visual Captions", "காட்சி வாசிப்பு")} · ${beatFrac}`;
        } else {
          soundStatusEl.textContent = `🔊 ${getVoiceShortLabel()} · ${beatFrac}`;
        }
      } else if (isPaused) {
        soundStatusEl.textContent = `${t("Paused", "இடைநிறுத்தம்")} · ${beatFrac}`;
      } else {
        soundStatusEl.textContent = `🔊 ${getVoiceShortLabel()} · ${beatFrac}`;
      }

      eqBarsEl.classList.toggle(
        "is-live",
        activeNow && !isLoadingAudio && !effectivelyMuted && audioStatusNote !== "captions"
      );
    }

    function syncControlUi() {
      if (destroyed) return;
      const activeNow = isPlaying && !isPaused;
      stageEl.classList.toggle("is-playing", activeNow);

      const showOverlay = !isPlaying && !isLoadingAudio && (!hasStartedOnce || autoplayBlocked);
      playOverlayEl.classList.toggle("is-hidden", !showOverlay);
      centerSlotEl.classList.toggle("is-obscured", showOverlay);

      if (isLoadingAudio) {
        playBtn.innerHTML = '<span class="gkd-cin-spin" aria-hidden="true"></span>';
      } else {
        playBtn.innerHTML = activeNow ? SVG_PAUSE : SVG_PLAY;
      }

      voiceLabelEl.textContent = getVoiceBadgeLabel();
      heroPlaySub.textContent = getPlayOverlaySubtitle();
      speedBtn.textContent = `${playbackRate}x`;
      ccBtn.classList.toggle("is-active", captionsOn);

      updateSegmentTooltips();
      updateSoundStatusUi();

      if (dimTimer) {
        clearTimeout(dimTimer);
        dimTimer = null;
      }
      if (activeNow) {
        dimTimer = setTimeout(() => {
          if (!destroyed && isPlaying && !isPaused) {
            stageEl.classList.add("is-dimmed");
          }
        }, 2400);
      } else {
        stageEl.classList.remove("is-dimmed");
      }

      updateSegmentProgressUi();
    }

    /* =====================================================================
       TTS ENGINE WITH ZERO-GAP PREFETCH + AUDIO RETRY + SPEECH FALLBACK
       POST https://ai.gurukuladesam.org/api/tts (Deepgram Aura-2 + Google Free)
       ===================================================================== */
    function buildTtsPayload(text) {
      if (voiceMode === "tamil") {
        return { text, lang: "ta" };
      }
      if (voiceMode === "female") {
        return { text, lang: "en", gender: "female", speaker: femaleSpeaker };
      }
      return { text, lang: "en", gender: "male", speaker: maleSpeaker };
    }

    function getCacheKey(sceneIdx, chunkIdx) {
      const spk = voiceMode === "tamil" ? "google-ta" : voiceMode === "female" ? femaleSpeaker : maleSpeaker;
      return `${voiceMode}:${spk}:${sceneIdx}:${chunkIdx}`;
    }

    function fetchTtsAudio(sceneIdx, chunkIdx, isActiveChunk) {
      const chunks = getSceneChunks(sceneIdx);
      const text = chunks[chunkIdx];
      if (!text) return Promise.resolve(null);

      const key = getCacheKey(sceneIdx, chunkIdx);
      if (ttsCache.has(key)) return ttsCache.get(key);

      const promise = (async () => {
        for (let attempt = 0; attempt < 2; attempt++) {
          if (destroyed) return null;
          if (attempt === 1 && isActiveChunk) {
            audioStatusNote = "retry";
            updateSoundStatusUi();
          }
          const ctrl = new AbortController();
          activeControllers.add(ctrl);
          try {
            const resp = await fetch(TTS_ENDPOINT, {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify(buildTtsPayload(text)),
              signal: ctrl.signal,
            });
            activeControllers.delete(ctrl);
            if (!resp.ok) {
              if (attempt === 0) continue;
              return null;
            }
            const ct = resp.headers.get("content-type") || "";
            if (!ct.includes("audio")) {
              if (attempt === 0) continue;
              return null;
            }
            const ttsModel = resp.headers.get("x-tts-model") || "";
            const blob = await resp.blob();
            if (blob && blob.size > 200) {
              return { blob, ttsModel };
            }
          } catch {
            activeControllers.delete(ctrl);
            if (destroyed) return null;
          }
        }
        return null;
      })();

      ttsCache.set(key, promise);
      promise.then((res) => {
        if (!res) ttsCache.delete(key);
      });
      return promise;
    }

    function prefetchUpcoming(sceneIdx, chunkIdx) {
      if (destroyed) return;
      const chunks = getSceneChunks(sceneIdx);
      if (chunkIdx + 1 < chunks.length) {
        fetchTtsAudio(sceneIdx, chunkIdx + 1, false);
      }
      if (sceneIdx + 1 < scenes.length) {
        fetchTtsAudio(sceneIdx + 1, 0, false);
      }
    }

    function cancelWebSpeech() {
      currentUtterance = null;
      try {
        if (typeof window !== "undefined" && window.speechSynthesis) {
          window.speechSynthesis.cancel();
        }
      } catch {}
    }

    function stopCurrentAudioOnly() {
      if (fallbackTimer) {
        clearTimeout(fallbackTimer);
        fallbackTimer = null;
      }
      cancelWebSpeech();
      if (currentAudio) {
        try {
          currentAudio.onended = null;
          currentAudio.onerror = null;
          currentAudio.pause();
          currentAudio.src = "";
        } catch {}
        currentAudio = null;
      }
      currentAudioModel = "";
    }

    function revokeObjectUrl(url) {
      if (!url) return;
      try {
        URL.revokeObjectURL(url);
      } catch {}
      activeObjectUrls.delete(url);
    }

    function speakWithWebSpeech(text, seq, sIdx, cIdx, totalChunks) {
      if (
        typeof window === "undefined" ||
        !window.speechSynthesis ||
        typeof window.SpeechSynthesisUtterance === "undefined" ||
        !text
      ) {
        return Promise.resolve(false);
      }

      return new Promise((resolve) => {
        let settled = false;
        let progTimer = null;
        const estMs = Math.min(20000, Math.max(3500, Math.round((text.length * 64) / playbackRate)));
        const startedAt = performance.now();

        const finish = (ok) => {
          if (settled) return;
          settled = true;
          if (progTimer) {
            clearInterval(progTimer);
            progTimer = null;
          }
          currentUtterance = null;
          resolve(ok);
        };

        try {
          window.speechSynthesis.cancel();
          const utter = new window.SpeechSynthesisUtterance(text);
          utter.lang = voiceMode === "tamil" ? "ta-IN" : "en-US";
          utter.volume = isMuted ? 0 : Math.max(0, Math.min(1, volume));
          utter.rate = Math.max(0.75, Math.min(1.5, playbackRate));
          utter.pitch = voiceMode === "male" ? 0.86 : voiceMode === "female" ? 1.04 : 1.0;

          const voices = window.speechSynthesis.getVoices ? window.speechSynthesis.getVoices() : [];
          if (voices && voices.length) {
            const langPrefix = voiceMode === "tamil" ? "ta" : "en";
            const langVoices = voices.filter((v) =>
              String(v.lang || "").toLowerCase().startsWith(langPrefix)
            );
            if (langVoices.length) {
              const genderRx =
                voiceMode === "male"
                  ? /male|david|daniel|alex|google uk english male|mark|arthur|guy/i
                  : /female|samantha|victoria|karen|zira|google us english|aria|jenny/i;
              utter.voice = langVoices.find((v) => genderRx.test(v.name || "")) || langVoices[0];
            }
          }

          utter.onstart = () => {
            if (destroyed || seq !== playbackSeq) {
              finish(false);
              return;
            }
            audioStatusNote = "speech";
            updateSoundStatusUi();
          };
          utter.onend = () => finish(true);
          utter.onerror = () => finish(false);

          currentUtterance = utter;
          window.speechSynthesis.speak(utter);

          // Progress ticker + safety watchdog so stalled Web Speech never freezes the film
          progTimer = setInterval(() => {
            if (destroyed || seq !== playbackSeq) {
              finish(false);
              return;
            }
            const elapsed = performance.now() - startedAt;
            const frac = Math.min(0.96, elapsed / estMs);
            currentSceneProgress = Math.min(1, (cIdx + frac) / totalChunks);
            updateSegmentProgressUi();
            if (elapsed > estMs + 4500 && !window.speechSynthesis.speaking) {
              finish(false);
            }
          }, 180);
        } catch {
          finish(false);
        }
      });
    }

    /* =====================================================================
       PLAYBACK STATE MACHINE (10–12+ Beat Emotional Documentary Loop)
       ===================================================================== */
    async function runStoryboardFrom(startSceneIdx, startChunkIdx, isAutoAttempt) {
      if (destroyed) return;

      if (window.GKD_VOICE && typeof window.GKD_VOICE.stop === "function") {
        try {
          window.GKD_VOICE.stop();
        } catch {}
      }

      const seq = ++playbackSeq;
      stopCurrentAudioOnly();

      autoplayBlocked = false;
      audioStatusNote = "";
      isPlaying = true;
      isPaused = false;
      isLoadingAudio = true;
      hasStartedOnce = true;

      for (let sIdx = startSceneIdx; sIdx < scenes.length; sIdx++) {
        if (destroyed || seq !== playbackSeq) return;

        const isSceneChange = sIdx !== currentSceneIdx || !centerSlotEl.children.length;
        currentSceneIdx = sIdx;
        currentSceneProgress = 0;

        if (isSceneChange) {
          crossfadeToSceneImage(sIdx);
          renderCenterOverlay(sIdx);
        }

        const chunks = getSceneChunks(sIdx);
        const totalChunks = Math.max(1, chunks.length);
        const firstChunk = sIdx === startSceneIdx ? Math.min(startChunkIdx, totalChunks - 1) : 0;

        for (let cIdx = firstChunk; cIdx < totalChunks; cIdx++) {
          if (destroyed || seq !== playbackSeq) return;

          currentChunkIdx = cIdx;
          const chunkText = chunks[cIdx] || "";
          currentSceneProgress = cIdx / totalChunks;
          isLoadingAudio = true;
          audioStatusNote = "";
          updateSubtitle(sIdx, chunkText);
          syncControlUi();

          prefetchUpcoming(sIdx, cIdx);

          const ttsRes = await fetchTtsAudio(sIdx, cIdx, true);
          if (destroyed || seq !== playbackSeq) return;

          isLoadingAudio = false;
          audioStatusNote = "";
          syncControlUi();

          let playedAudibly = false;

          if (ttsRes && ttsRes.blob && ttsRes.blob.size > 200) {
            const objUrl = URL.createObjectURL(ttsRes.blob);
            activeObjectUrls.add(objUrl);

            const audio = new Audio(objUrl);
            audio.preload = "auto";
            currentAudio = audio;
            currentAudioModel = ttsRes.ttsModel || "";
            applyAudioSettings(audio, currentAudioModel);

            const outcome = await new Promise((resolve) => {
              let settled = false;
              const finish = (val) => {
                if (settled) return;
                settled = true;
                resolve(val);
              };
              audio.onended = () => finish("ended");
              audio.onerror = () => finish("error");

              const playProm = audio.play();
              if (playProm && typeof playProm.catch === "function") {
                playProm.catch((err) => {
                  const blocked =
                    err &&
                    (err.name === "NotAllowedError" ||
                      /not allowed|gesture|autoplay/i.test(String(err.message || "")));
                  finish(blocked ? "blocked" : "error");
                });
              }
            });

            if (currentAudio === audio) {
              currentAudio = null;
              currentAudioModel = "";
            }
            revokeObjectUrl(objUrl);

            if (destroyed || seq !== playbackSeq) return;

            if (outcome === "blocked") {
              isPlaying = false;
              isPaused = false;
              isLoadingAudio = false;
              autoplayBlocked = true;
              if (isAutoAttempt) hasStartedOnce = false;
              updateSubtitle(sIdx, "");
              syncControlUi();
              return;
            }

            if (outcome === "ended") {
              playedAudibly = true;
            }
          }

          if (!playedAudibly) {
            // Audio failed or /api/tts unreachable -> show subtle retry note & try Web Speech API first
            audioStatusNote = "retry";
            updateSoundStatusUi();

            const spokeOk = await speakWithWebSpeech(chunkText, seq, sIdx, cIdx, totalChunks);
            if (destroyed || seq !== playbackSeq) return;

            if (!spokeOk) {
              // Last-resort smooth timed captions so documentary never stalls
              audioStatusNote = "captions";
              updateSoundStatusUi();
              await waitVisualCaptionSlot(chunkText, seq, sIdx, cIdx, totalChunks);
              if (destroyed || seq !== playbackSeq) return;
            }
          }

          currentSceneProgress = (cIdx + 1) / totalChunks;
          updateSegmentProgressUi();
        }
      }

      // Film finished cleanly on final Counseling Milestone & Crest beat
      if (!destroyed && seq === playbackSeq) {
        isPlaying = false;
        isPaused = false;
        isLoadingAudio = false;
        audioStatusNote = "";
        currentSceneProgress = 1;
        syncControlUi();
      }
    }

    function waitVisualCaptionSlot(text, seq, sIdx, cIdx, totalChunks) {
      const ms = Math.min(
        13000,
        Math.max(4000, Math.round((String(text || "").length * 60) / playbackRate))
      );
      const start = performance.now();
      return new Promise((resolve) => {
        const tick = () => {
          if (destroyed || seq !== playbackSeq) {
            resolve();
            return;
          }
          if (isPaused) {
            fallbackTimer = setTimeout(tick, 180);
            return;
          }
          const frac = Math.min(1, (performance.now() - start) / ms);
          currentSceneProgress = Math.min(1, (cIdx + frac) / totalChunks);
          updateSegmentProgressUi();
          if (frac >= 1) {
            resolve();
          } else {
            fallbackTimer = setTimeout(tick, 140);
          }
        };
        fallbackTimer = setTimeout(tick, 140);
      });
    }

    /* =====================================================================
       PUBLIC INTERACTION HANDLERS
       ===================================================================== */
    function setVolume(nextVol) {
      if (destroyed) return;
      const clamped = Math.max(0, Math.min(1, Number(nextVol)));
      volume = Number.isFinite(clamped) ? clamped : 1.0;
      if (volume > 0.001) {
        lastNonZeroVolume = volume;
        isMuted = false;
      } else {
        isMuted = true;
      }
      if (currentAudio) applyAudioSettings(currentAudio, currentAudioModel);
      updateSoundStatusUi();
    }

    function toggleMute() {
      if (destroyed) return;
      if (isMuted || volume <= 0.001) {
        isMuted = false;
        if (volume <= 0.001) volume = lastNonZeroVolume > 0.05 ? lastNonZeroVolume : 1.0;
      } else {
        isMuted = true;
      }
      if (currentAudio) applyAudioSettings(currentAudio, currentAudioModel);
      updateSoundStatusUi();
    }

    function play() {
      if (destroyed) return;
      autoplayBlocked = false;
      if (isPlaying && isPaused && currentAudio) {
        isPaused = false;
        applyAudioSettings(currentAudio, currentAudioModel);
        currentAudio.play().catch(() => {});
        syncControlUi();
        return;
      }
      if (isPlaying && isPaused && currentUtterance && window.speechSynthesis) {
        isPaused = false;
        try {
          window.speechSynthesis.resume();
        } catch {}
        syncControlUi();
        return;
      }
      if (isPlaying && !isPaused) return;
      const restartFromZero = currentSceneIdx === scenes.length - 1 && currentSceneProgress >= 0.99;
      runStoryboardFrom(
        restartFromZero ? 0 : currentSceneIdx,
        restartFromZero ? 0 : currentChunkIdx,
        false
      );
    }

    function pause() {
      if (destroyed || !isPlaying) return;
      if (currentAudio && !currentAudio.paused) {
        currentAudio.pause();
      }
      if (currentUtterance && window.speechSynthesis) {
        try {
          window.speechSynthesis.pause();
        } catch {}
      }
      isPaused = true;
      syncControlUi();
    }

    function togglePlay() {
      if (isPlaying && !isPaused) pause();
      else play();
    }

    function restart() {
      if (destroyed) return;
      currentSceneIdx = 0;
      currentChunkIdx = 0;
      currentSceneProgress = 0;
      crossfadeToSceneImage(0);
      renderCenterOverlay(0);
      runStoryboardFrom(0, 0, false);
    }

    function jumpToScene(idx) {
      if (destroyed) return;
      let target = 0;
      if (typeof idx === "string") {
        const found = scenes.findIndex((s) => s.id === idx || s.kind === idx);
        target = found >= 0 ? found : 0;
      } else {
        target = Math.max(0, Math.min(scenes.length - 1, Number(idx) || 0));
      }
      currentSceneIdx = target;
      currentChunkIdx = 0;
      currentSceneProgress = 0;
      crossfadeToSceneImage(target);
      renderCenterOverlay(target);
      runStoryboardFrom(target, 0, false);
    }

    function cycleVoiceMode() {
      if (destroyed) return;
      const order = ["male", "female", "tamil"];
      const nextIdx = (order.indexOf(voiceMode) + 1) % order.length;
      voiceMode = order[nextIdx];
      renderCenterOverlay(currentSceneIdx);
      syncControlUi();

      if (isPlaying) {
        runStoryboardFrom(currentSceneIdx, 0, false);
      } else {
        fetchTtsAudio(currentSceneIdx, 0, false);
      }
    }

    function cycleSpeed() {
      if (destroyed) return;
      speedIdx = (speedIdx + 1) % SPEED_OPTIONS.length;
      playbackRate = SPEED_OPTIONS[speedIdx];
      if (currentAudio) applyAudioSettings(currentAudio, currentAudioModel);
      syncControlUi();
    }

    function toggleCaptions() {
      if (destroyed) return;
      captionsOn = !captionsOn;
      const hasSub = Boolean(subTextEl.textContent);
      subtitleWrapEl.classList.toggle("is-hidden", !captionsOn || !hasSub);
      syncControlUi();
    }

    function toggleFullscreen() {
      if (destroyed) return;
      const fsEl = document.fullscreenElement || document.webkitFullscreenElement;
      if (fsEl === stageEl) {
        if (document.exitFullscreen) document.exitFullscreen().catch(() => {});
        else if (document.webkitExitFullscreen) document.webkitExitFullscreen();
      } else {
        if (stageEl.requestFullscreen) stageEl.requestFullscreen().catch(() => {});
        else if (stageEl.webkitRequestFullscreen) stageEl.webkitRequestFullscreen();
      }
    }

    function onFullscreenChange() {
      if (destroyed) return;
      const isFs = (document.fullscreenElement || document.webkitFullscreenElement) === stageEl;
      fsBtn.innerHTML = isFs ? SVG_EXIT_FS : SVG_FULLSCREEN;
      syncCanvasSize();
    }

    function onStageKeyDown(e) {
      if (destroyed) return;
      if (e.target && /^(INPUT|TEXTAREA|SELECT)$/i.test(e.target.tagName)) return;
      if (e.code === "Space" || e.key === "k" || e.key === "K") {
        e.preventDefault();
        togglePlay();
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        if (currentSceneIdx < scenes.length - 1) jumpToScene(currentSceneIdx + 1);
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        if (currentSceneIdx > 0) jumpToScene(currentSceneIdx - 1);
      } else if (e.key === "m" || e.key === "M") {
        e.preventDefault();
        toggleMute();
      } else if (e.key === "c" || e.key === "C") {
        toggleCaptions();
      } else if (e.key === "f" || e.key === "F") {
        toggleFullscreen();
      }
    }

    /* =====================================================================
       EVENT BINDINGS
       ===================================================================== */
    heroPlayBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      play();
    });
    playOverlayEl.addEventListener("click", () => play());
    hitAreaEl.addEventListener("click", () => togglePlay());
    playBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      togglePlay();
    });
    restartBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      restart();
    });
    muteBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      toggleMute();
    });
    volSlider.addEventListener("input", (e) => {
      e.stopPropagation();
      setVolume(Number(e.target.value) / 100);
    });
    volSlider.addEventListener("click", (e) => e.stopPropagation());
    voiceBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      cycleVoiceMode();
    });
    speedBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      cycleSpeed();
    });
    ccBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      toggleCaptions();
    });
    fsBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      toggleFullscreen();
    });

    segButtons.forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        jumpToScene(Number(btn.dataset.sceneIdx));
      });
    });

    stageEl.addEventListener("keydown", onStageKeyDown);
    document.addEventListener("fullscreenchange", onFullscreenChange);
    document.addEventListener("webkitfullscreenchange", onFullscreenChange);
    window.addEventListener("resize", syncCanvasSize);

    if (typeof ResizeObserver !== "undefined") {
      resizeObs = new ResizeObserver(syncCanvasSize);
      resizeObs.observe(stageEl);
    }

    /* =====================================================================
       INITIALIZE AMBIENT CINEMA & OPTIONAL AUTOPLAY
       ===================================================================== */
    syncCanvasSize();
    renderCenterOverlay(0);
    syncControlUi();
    lastFrameTime = performance.now();
    rafId = window.requestAnimationFrame(drawFrame);

    if (options.autoPlay) {
      runStoryboardFrom(0, 0, true);
    }

    /* =====================================================================
       CLEAN TEARDOWN (ZERO AUDIO / MEMORY / RAF LEAKS)
       ===================================================================== */
    function destroy() {
      if (destroyed) return;
      destroyed = true;
      playbackSeq++;

      if (rafId !== null) {
        window.cancelAnimationFrame(rafId);
        rafId = null;
      }
      if (dimTimer) {
        clearTimeout(dimTimer);
        dimTimer = null;
      }
      stopCurrentAudioOnly();

      activeControllers.forEach((ctrl) => {
        try {
          ctrl.abort();
        } catch {}
      });
      activeControllers.clear();

      activeObjectUrls.forEach((url) => {
        try {
          URL.revokeObjectURL(url);
        } catch {}
      });
      activeObjectUrls.clear();
      ttsCache.clear();

      if (resizeObs) {
        try {
          resizeObs.disconnect();
        } catch {}
        resizeObs = null;
      }

      stageEl.removeEventListener("keydown", onStageKeyDown);
      document.removeEventListener("fullscreenchange", onFullscreenChange);
      document.removeEventListener("webkitfullscreenchange", onFullscreenChange);
      window.removeEventListener("resize", syncCanvasSize);

      if (hostEl) {
        hostEl.innerHTML = "";
      }
    }

    return {
      destroy,
      play,
      pause,
      togglePlay,
      restart,
      jumpToScene,
      cycleVoiceMode,
      toggleMute,
      setVolume,
      setVoiceMode(mode) {
        if (["male", "female", "tamil"].includes(mode) && mode !== voiceMode) {
          voiceMode = mode;
          renderCenterOverlay(currentSceneIdx);
          syncControlUi();
          if (isPlaying) runStoryboardFrom(currentSceneIdx, 0, false);
        }
      },
      getState() {
        return {
          isPlaying,
          isPaused,
          isLoadingAudio,
          currentSceneIdx,
          totalScenes: scenes.length,
          voiceMode,
          playbackRate,
          captionsOn,
          volume,
          isMuted,
          autoplayBlocked,
          scenes: scenes.map((s) => ({
            index: s.index,
            id: s.id,
            kind: s.kind,
            imageFile: s.imageFile,
            image: s.image,
            shortEn: s.shortEn,
            themeEn: s.themeEn,
          })),
        };
      },
    };
  }

  /* =====================================================================
     PUBLIC MODULE EXPORT: window.GKD_RECOVERY_CINEMA
     ===================================================================== */
  window.GKD_RECOVERY_CINEMA = {
    version: "2.0.0",
    imageLibraryCount: EMOTIONAL_IMAGE_LIBRARY.length,

    previewStoryboard(base, book, session) {
      return buildStoryboard(base, book, session);
    },

    mount(hostEl, opts) {
      if (activeInstance) {
        try {
          activeInstance.destroy();
        } catch {}
        activeInstance = null;
      }
      if (!hostEl) return null;
      activeInstance = createCinemaInstance(hostEl, opts);
      return activeInstance;
    },

    destroy() {
      if (activeInstance) {
        try {
          activeInstance.destroy();
        } catch {}
        activeInstance = null;
      }
    },

    play() {
      if (activeInstance) activeInstance.play();
    },

    pause() {
      if (activeInstance) activeInstance.pause();
    },

    jumpToScene(idx) {
      if (activeInstance) activeInstance.jumpToScene(idx);
    },

    getState() {
      return activeInstance ? activeInstance.getState() : null;
    },
  };
})();
