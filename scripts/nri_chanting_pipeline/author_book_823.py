#!/usr/bin/env python3
"""Builder for Book 823 — NRI Chanting Level 3: Intermediate
(Temple Pathigams, Ashtakams & Sacred Hymns for Global NRI Families).

Reads metadata from data/nri_chanting_5_manifest.json (key "823") and emits
data/books/book823.json conforming 100% to scripts/validate_vwi_book.py.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MANIFEST_PATH = ROOT / "data" / "nri_chanting_5_manifest.json"
OUT_PATH = ROOT / "data" / "books" / "book823.json"

BANNED_PHRASES = [
    "divine music",
    "divine tamil music",
    "தெய்வீக இசை",
    "தெய்வீகஇசை",
    "ஸ்கந்த குரு கவசம்",
]

# Chapter-level metadata supplementing the manifest
CHAPTER_META = {
    "1": {
        "neri_badge": "ஞான நெறி • Jnana & Advaita Stotras",
        "intro": (
            "Adi Shankaracharya's Nirvana Shatakam and Dakshinamurthy Stotram guide intermediate "
            "learners from outer ritual to quiet inner awareness. Chant slowly in a calm seated "
            "posture, noticing the refrain 'Chidananda Rupah Shivoham' and the silent wisdom of "
            "Sri Dakshinamurthy beneath the banyan tree."
        ),
        "learning_outcomes": [
            "Recite four core verses of Nirvana Shatakam and three core verses of Dakshinamurthy Stotram with accurate Devanagari pronunciation.",
            "Distinguish body, breath, mind, and emotions from the witnessing awareness (Atman).",
            "Explain the mirror and seed metaphors of Advaita Vedanta in simple family conversation.",
        ],
    },
    "2": {
        "neri_badge": "சிவ நெறி • Time, Fearlessness & Panchakshara",
        "intro": (
            "Kalabhairava Ashtakam celebrates the guardian of sacred time (Kala) in Kashi, while "
            "Shiva Panchakshara Stotram unfolds the five sacred syllables Na-Ma-Shi-Va-Ya. Together "
            "they teach global families to respect every fleeting hour and cultivate steady courage."
        ),
        "learning_outcomes": [
            "Chant key stanzas of Kalabhairava Ashtakam in balanced rhythm with steady breathing.",
            "Unfold the elemental and devotional meaning of all five syllables Na, Ma, Shi, Va, Ya.",
            "Apply daily reverence for time and humility in school, work, and home routines.",
        ],
    },
    "3": {
        "neri_badge": "லட்சுமி நெறி • Gratitude, Grace & Dharma Prosperity",
        "intro": (
            "Composed by Adi Shankaracharya for a humble household that offered a single gooseberry "
            "with pure love, Kanakadhara Stotram pairs naturally with Mahalakshmi Ashtakam. These "
            "verses teach that true abundance begins with generosity, purity, and gratitude."
        ),
        "learning_outcomes": [
            "Recite opening verses of Kanakadhara Stotram and core verses of Mahalakshmi Ashtakam.",
            "Connect material wellbeing with ethical dharma, compassion, and humble giving.",
            "Share the story of the golden gooseberries with younger siblings and peers.",
        ],
    },
    "4": {
        "neri_badge": "திருவாசகம் • Heartfelt Tamil Bhakthi",
        "intro": (
            "Manikkavasagar's Sivapuranam opens the sacred Thiruvasagam (8th Thirumurai). Written "
            "in crystalline Tamil, these passages melt the heart with humility, wonder at evolution "
            "and nature, and gratitude for the Guru's grace."
        ),
        "learning_outcomes": [
            "Chant seven landmark passages from Thiruvasagam (Sivapuranam and Achchopathigam) in pure Tamil meter.",
            "Trace the poetic arc from praise of the five syllables to seeing the One in all life.",
            "Memorize short Tamil lines suitable for evening lamp prayers abroad.",
        ],
    },
    "5": {
        "neri_badge": "தேவாரம் • Temple Pathigams of the Moovar",
        "intro": (
            "Thevaram collects the temple hymns of the three great Shaiva poet-saints: "
            "Thirugnanasambandar, Thirunavukkarasar (Appar), and Sundarar. Sung across Tamil Nadu's "
            "ancient shrines, their verses teach fearlessness, healing devotion, and loving service."
        ),
        "learning_outcomes": [
            "Chant iconic temple verses by all three Moovar saints with clear Tamil articulation.",
            "Identify the shrine, occasion, and moral strength behind each pathigam.",
            "Practice gentle seva (selfless service) as the living commentary on Appar's hymns.",
        ],
    },
    "6": {
        "neri_badge": "சக்தி நெறி • Mother Grace in Tamil & Sanskrit",
        "intro": (
            "Abirami Andhadhi by Abirami Bhattar and Soundarya Lahari by Adi Shankaracharya unite "
            "Tamil linked-verse poetry (Andhadhi) with classical Sanskrit Shikhariṇī meter. Both "
            "celebrate the Mother Goddess as light, wisdom, compassion, and creative energy."
        ),
        "learning_outcomes": [
            "Chant four treasured Abirami Andhadhi verses and the opening triad of Soundarya Lahari.",
            "Understand how 'Andhadhi' chains the ending word of one verse to the start of the next.",
            "Recognize the complementary unity of Shiva (awareness) and Shakti (living energy).",
        ],
    },
    "7": {
        "neri_badge": "கௌமார நெறி • Kandar Anubhuthi & Thiruppugazh",
        "intro": (
            "Arunagirinathar's Kandar Anubhuthi condenses direct spiritual realization into fifty-one "
            "luminous quatrains, while Thiruppugazh elevates Tamil prosody through intricate rhythmic "
            "chandam. This final chapter builds vocal precision, focus, and serene joy."
        ),
        "learning_outcomes": [
            "Recite four landmark Kandar Anubhuthi verses and three celebrated Thiruppugazh hymns.",
            "Clap and feel the rhythmic cadences (chandam) that anchor the mind during chanting.",
            "Summarize the progression from outer melody to quiet inward contemplation.",
        ],
    },
}

# Tuple format per lesson for clean, readable authoring:
# Each entry is a dict with all verse-specific authentic content.
# Fields: code, title_ta, title_en, original_lang, original_script, translit,
#         source, padavurai, meaning_en, meaning_ta, meaning_hi, meaning_te,
#         exp1, exp2, takeaway, story_title, story_source, story_p1, story_p2,
#         story_moral, story_q, img1, img2, text_type_ta, tradition_ta, recit_note,
#         scholarly_h1, scholarly_p1, callout1, scholarly_h2, scholarly_p2, callout2,
#         activity, parent_note

LESSONS: dict[str, list[dict]] = {
    "1": [
        {
            "code": "1.1",
            "title_ta": "நிர்வாண ஷடகம் 1: மனோபுத்த்யஹங்கார",
            "title_en": "Nirvana Shatakam v1: Manobuddhyahankara",
            "original_lang": "sa",
            "original_script": (
                "मनोबुद्ध्यहङ्कारचित्तानि नाहं\n"
                "न च श्रोत्रजिह्वे न च घ्राणनेत्रे ।\n"
                "न च व्योम भूमिर्न तेजो न वायुः\n"
                "चिदानन्दरूपः शिवोऽहं शिवोऽहम् ॥ १ ॥"
            ),
            "translit": (
                "manobuddhyahaṅkāracittāni nāhaṁ\n"
                "na ca śrotrajihve na ca ghrāṇanetre |\n"
                "na ca vyoma bhūmirna tejo na vāyuḥ\n"
                "cidānandarūpaḥ śivo'haṁ śivo'ham || 1 ||"
            ),
            "source": "Adi Shankaracharya — Nirvana Shatakam (Atma Shatakam), Verse 1",
            "padavurai": (
                "मनः (manah) = mind; बुद्धि (buddhi) = intellect; अहङ्कार (ahankara) = ego; चित्तानि (chittani) = memory-stuff; "
                "न अहम् (na aham) = I am not; श्रोत्र-जिह्वे (shrotra-jihve) = ear and tongue; घ्राण-नेत्रे (ghrana-netre) = nose and eyes; "
                "व्योम (vyoma) = space; भूमिः (bhumih) = earth; तेजः (tejah) = fire; वायुः (vayuh) = air; "
                "चिदानन्दरूपः (chidananda-rupah) = of the nature of consciousness and bliss; शिवः अहम् (shivah aham) = I am auspicious Shiva."
            ),
            "meaning_en": (
                "I am not the mind, intellect, ego, or memory; I am not the organs of hearing, taste, smell, or sight; "
                "I am not space, earth, fire, or air. I am pure consciousness and bliss—I am Shiva, I am Shiva."
            ),
            "meaning_ta": (
                "நான் மனம், புத்தி, அகங்காரம், சித்தம் ஆகிய நான்கும் அல்லேன்; காது, நாக்கு, மூக்கு, கண் ஆகிய புலன்களும் அல்லேன்; "
                "ஆகாயம், நிலம், நெருப்பு, காற்று ஆகிய பஞ்சபூதங்களும் அல்லேன். நான் அறிவும் ஆனந்தமும் வடிவான சிவமே; சிவமே!"
            ),
            "meaning_hi": (
                "मैं मन, बुद्धि, अहंकार और चित्त नहीं हूँ; मैं कान, जीभ, नाक और नेत्र नहीं हूँ; "
                "मैं आकाश, पृथ्वी, तेज और वायु भी नहीं हूँ। मैं चिदानन्द स्वरूप शिव हूँ, मैं शिव हूँ।"
            ),
            "meaning_te": (
                "నేను మనస్సు, బుద్ధి, అహంకారం, చిత్తం కాను; చెవులు, నాలుక, ముక్కు, కన్నులు కాను; "
                "ఆకాశం, భూమి, అగ్ని, వాయువు కాను. నేను చిదానంద స్వరూపుడైన శివుడను, శివుడను."
            ),
            "exp1": (
                "This opening verse applies the gentle Advaita method of 'neti, neti'—not this, not that. "
                "Instead of condemning the mind or body, it invites us to step back like a calm observer watching clouds pass across the sky."
            ),
            "exp2": (
                "For NRI teenagers balancing school identity, digital feeds, and peer pressure, remembering that "
                "'I am not just my shifting thoughts or moods' builds quiet emotional resilience and self-respect."
            ),
            "takeaway": "Thoughts and senses are tools you use, not the deepest awareness that you are.",
            "story_title": "The Boy Who Answered 'Shivoham'",
            "story_source": "Traditional Life of Adi Shankaracharya (Madhaviya Shankara Vijayam)",
            "story_p1": (
                "When the young wanderer Shankara reached the banks of the Narmada river seeking his Guru Govinda Bhagavatpada, "
                "a voice from the cave asked, 'Who are you?'"
            ),
            "story_p2": (
                "Instead of reciting a family lineage, hometown, or title, the boy spontaneously sang these six luminous verses—"
                "declaring his true identity beyond body and thought. The Guru immediately welcomed him."
            ),
            "story_moral": "Knowing yourself beyond labels brings humility, clarity, and fearlessness.",
            "story_q": "Why did young Shankara not answer with his name or village when asked who he was?",
            "img1": "thavam_tapas_meditation.jpg",
            "img2": "mountain_cave_tapas.jpg",
            "text_type_ta": "அத்வைத ஸ்தோத்திரம் (Advaita Stotra)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Chant slowly in Bhujangaprayata meter, pausing slightly before 'cidānandarūpaḥ śivo'ham'.",
            "scholarly_h1": "Antahkarana Chatushtaya — The Four Inner Instruments",
            "scholarly_p1": (
                "Vedanta groups inner mental activity into four functions: manas (emotion and doubt), buddhi (discernment), "
                "ahankara (the 'I-maker'), and chitta (memory). Negating identification with them frees awareness from anxiety."
            ),
            "callout1": "Notice the meter's steady gallop: it mirrors a disciplined breath that settles the wandering mind.",
            "scholarly_h2": "Why 'Shiva' Means Auspicious Awareness",
            "scholarly_p2": (
                "In this hymn, 'Shiva' does not mean claiming a personal supernatural power; it points to pure, calm, "
                "auspicious consciousness present in every being equally."
            ),
            "callout2": "Say the closing refrain softly while exhaling slowly.",
            "activity": "Sit quietly for 2 minutes, notice 3 passing thoughts without judging them, then whisper the refrain once.",
            "parent_note": "Help older kids discuss the difference between 'I feel stressed' and 'stress is visiting my mind right now.'",
        },
        {
            "code": "1.2",
            "title_ta": "நிர்வாண ஷடகம் 2: ந ச ப்ராண ஸஞ்ஞோ",
            "title_en": "Nirvana Shatakam v2: Na Cha Prana Sanjno",
            "original_lang": "sa",
            "original_script": (
                "न च प्राणसंज्ञो न वै पञ्चवायुः\n"
                "न वा सप्तधातुर्न वा पञ्चकोशः ।\n"
                "न वाक्पाणिपादं न चोपस्थपायु\n"
                "चिदानन्दरूपः शिवोऽहं शिवोऽहम् ॥ २ ॥"
            ),
            "translit": (
                "na ca prāṇasaṁjño na vai pañcavāyuḥ\n"
                "na vā saptadhāturna vā pañcakośaḥ |\n"
                "na vākpāṇipādaṁ na copasthapāyu\n"
                "cidānandarūpaḥ śivo'haṁ śivo'ham || 2 ||"
            ),
            "source": "Adi Shankaracharya — Nirvana Shatakam, Verse 2",
            "padavurai": (
                "प्राणसंज्ञः (prana-samjnah) = called vital breath; पञ्चवायुः (pancha-vayuh) = five vital airs; "
                "सप्तधातुः (sapta-dhatuh) = seven bodily tissues; पञ्चकोशः (pancha-koshah) = five sheaths; "
                "वाक्-पाणि-पादम् (vak-pani-padam) = speech, hands, and feet; उपस्थ-पायु (upastha-payu) = organs of excretion and reproduction; "
                "चिदानन्दरूपः (chidananda-rupah) = consciousness and bliss."
            ),
            "meaning_en": (
                "I am not the vital breath, nor the five physiological airs, nor the seven bodily tissues, nor the five sheaths. "
                "I am not the organs of speech, hands, feet, or elimination. I am consciousness and bliss—I am Shiva, I am Shiva."
            ),
            "meaning_ta": (
                "நான் பிராணன் எனப்படும் உயிர்க்காற்றோ, ஐவகை வாயுக்களோ, ஏழு உடல் தாதுக்களோ, பஞ்சகோசங்களோ அல்லேன்; "
                "வாக்கு, கை, கால் முதலிய கர்மேந்திரியங்களும் அல்லேன். நான் அறிவும் ஆனந்தமும் வடிவான சிவமே!"
            ),
            "meaning_hi": (
                "मैं प्राण नामक वायु नहीं हूँ, न ही पाँच प्राण-वायु, न सात धातु और न ही पाँच कोश। "
                "मैं वाणी, हाथ, पैर आदि कर्मेन्द्रियाँ भी नहीं हूँ। मैं चिदानन्द स्वरूप शिव हूँ।"
            ),
            "meaning_te": (
                "నేను ప్రాణం అని పిలువబడే వాయువును కాను, పంచవాయువులు, సప్తధాతువులు, పంచకోశాలు కాను; "
                "వాక్కు, చేతులు, కాళ్ళు మొదలైన కర్మేంద్రియాలు కాను. నేను చిదానంద స్వరూపుడైన శివుడను."
            ),
            "exp1": (
                "Verse 2 moves from the mind to the living biological body—vital breaths (prana, apana, vyana, udana, samana), "
                "seven tissues (dhatus), and five layered sheaths (koshas). Understanding these layers promotes respect for health while avoiding obsession with appearances."
            ),
            "exp2": (
                "The five sheaths (food, breath, mind, intellect, bliss) act like nested jackets worn by awareness. "
                "We care for the jackets thoughtfully, yet we know who wears them."
            ),
            "takeaway": "Care for your body as a sacred instrument while remembering you are deeper than biology.",
            "story_title": "Five Lantern Shades Around One Flame",
            "story_source": "Classical Vedantic Illustration (Taittiriya Upanishad tradition)",
            "story_p1": (
                "A teacher placed a bright oil lamp inside five colored glass shades—thick clay, woven cloth, tinted paper, clear crystal, and fine silk."
            ),
            "story_p2": (
                "Students first debated which color the light truly was. When the teacher lifted the shades one by one, they smiled: the flame had always been pure white light."
            ),
            "story_moral": "Outer layers shape how we appear, not the pure awareness shining within.",
            "story_q": "What do the five colored glass shades represent in the teacher's example?",
            "img1": "grade11_pancha_koshas.jpg",
            "img2": "thavam_tapas_meditation.jpg",
            "text_type_ta": "அத்வைத ஸ்தோத்திரம் (Advaita Stotra)",
            "tradition_ta": "உபநிஷத் & ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Keep a gentle, even pulse on 'na vā saptadhāturna vā pañcakośaḥ'.",
            "scholarly_h1": "Pancha Koshas in Daily Life",
            "scholarly_p1": (
                "Annamaya (physical), Pranamaya (energetic), Manomaya (mental), Vijnanamaya (discerning), and Anandamaya (blissful) "
                "sheaths offer a practical map for balanced eating, breathing, study, ethics, and rest."
            ),
            "callout1": "Healthy habits harmonize the koshas so meditation feels natural.",
            "scholarly_h2": "Sapta Dhatus & Ayurvedic Respect",
            "scholarly_p2": (
                "Ayurveda enumerates seven bodily tissues from rasa (plasma) to shukra (vital essence). "
                "The verse honors this science by naming it accurately before pointing beyond it."
            ),
            "callout2": "Spiritual detachment never means neglecting physical wellness.",
            "activity": "Take 5 slow belly breaths and feel how the breath moves without being 'who you are.'",
            "parent_note": "Connect 'pancha kosha' to balanced daily sleep, food, play, study, and gratitude.",
        },
        {
            "code": "1.3",
            "title_ta": "நிர்வாண ஷடகம் 3: ந மே த்வேஷ ராகௌ",
            "title_en": "Nirvana Shatakam v3: Na Me Dvesha Ragau",
            "original_lang": "sa",
            "original_script": (
                "न मे द्वेषरागौ न मे लोभमोहौ\n"
                "मदो नैव मे नैव मात्सर्यभावः ।\n"
                "न धर्मो न चार्थो न कामो न मोक्षः\n"
                "चिदानन्दरूपः शिवोऽहं शिवोऽहम् ॥ ३ ॥"
            ),
            "translit": (
                "na me dveṣarāgau na me lobhamohau\n"
                "mado naiva me naiva mātsaryabhāvaḥ |\n"
                "na dharmo na cārtho na kāmo na mokṣaḥ\n"
                "cidānandarūpaḥ śivo'haṁ śivo'ham || 3 ||"
            ),
            "source": "Adi Shankaracharya — Nirvana Shatakam, Verse 3",
            "padavurai": (
                "द्वेष-रागौ (dvesha-ragau) = hatred and attachment; लोभ-मोहौ (lobha-mohau) = greed and delusion; "
                "मदः (madah) = pride; मात्सर्यभावः (matsarya-bhavah) = jealousy; "
                "धर्मः-अर्थः-कामः-मोक्षः (dharma-artha-kama-moksha) = the four human pursuits (purusharthas)."
            ),
            "meaning_en": (
                "I have neither hatred nor clinging attachment, neither greed nor delusion, neither pride nor envy. "
                "Even duty, wealth, pleasure, and liberation do not bind my essential nature. I am consciousness and bliss—I am Shiva."
            ),
            "meaning_ta": (
                "எனக்கு வெறுப்பும் விருப்பும் இல்லை; பேராசையும் மயக்கமும் இல்லை; அகந்தையும் பொறாமையும் இல்லை; "
                "அறம், பொருள், இன்பம், வீடு எனும் நான்கின் தளையும் இல்லை. நான் அறிவும் ஆனந்தமும் வடிவான சிவமே!"
            ),
            "meaning_hi": (
                "मुझमें न द्वेष है न राग, न लोभ है न मोह, न मद (अहंकार) है और न ही ईर्ष्या। "
                "धर्म, अर्थ, काम और मोक्ष भी मेरे शुद्ध स्वरूप को नहीं बाँधते। मैं चिदानन्द स्वरूप शिव हूँ।"
            ),
            "meaning_te": (
                "నాలో ద్వేషం, రాగం లేవు; లోభం, మోహం లేవు; గర్వం, ఈర్ష్య లేవు. "
                "ధర్మం, అర్థం, కామం, మోక్షం కూడా నా శుద్ధ స్వరూపాన్ని బంధించవు. నేను చిదానంద స్వరూపుడైన శివుడను."
            ),
            "exp1": (
                "Verse 3 names the six inner enemies (shat-ripu): attachment, aversion, greed, delusion, pride, and jealousy. "
                "Naming them clearly weakens their grip during everyday disagreements at school or home."
            ),
            "exp2": (
                "In daily life we still honor dharma, honest livelihood, wholesome joy, and liberation—yet we remember "
                "that our core stillness is not earned by hoarding things or winning envy-driven contests."
            ),
            "takeaway": "Peace begins the moment we stop feeding jealousy, pride, and clinging anger.",
            "story_title": "The Sky Untouched by Storm Clouds",
            "story_source": "Classical Vedanta Teaching Parable",
            "story_p1": (
                "Two friends watched dark rain clouds cross a wide blue sky. One worried that the sky itself was turning muddy and angry."
            ),
            "story_p2": (
                "His elder smiled and replied, 'Watch closely—clouds arrive, pour, and drift away, yet the sky never gets wet or stained.'"
            ),
            "story_moral": "Anger and envy are passing weather; calm awareness is your true sky.",
            "story_q": "What happens to the sky after a heavy storm cloud passes?",
            "img1": "western-ghats-peak.jpg",
            "img2": "dharma_18_forgiveness_resolving_dispute.jpg",
            "text_type_ta": "அத்வைத ஸ்தோத்திரம் (Advaita Stotra)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Articulate 'dveṣarāgau' and 'mātsaryabhāvaḥ' crisply without rushing.",
            "scholarly_h1": "Shat-Ripu — Six Inner Obstacles",
            "scholarly_p1": (
                "Classical Indian psychology identifies kama (craving), krodha (anger), lobha (greed), moha (delusion), "
                "mada (pride), and matsarya (envy) as the root causes of restlessness."
            ),
            "callout1": "Spotting one impulse early prevents hours of regret.",
            "scholarly_h2": "Purusharthas as Stepping Stones",
            "scholarly_p2": (
                "Dharma, artha, kama, and moksha guide responsible living. Nirvana Shatakam affirms that once inner harmony "
                "matures, awareness rests naturally in its own freedom."
            ),
            "callout2": "Practice fairness in action and lightness in heart.",
            "activity": "Pick one habit from envy, pride, or irritability to observe—and pause 3 seconds before reacting today.",
            "parent_note": "Celebrate moments when your child chooses honesty and apology over stubborn pride.",
        },
        {
            "code": "1.4",
            "title_ta": "நிர்வாண ஷடகம் 6: நிர்விகல்போ நிராகாரோ",
            "title_en": "Nirvana Shatakam v6: Nirvikalpo Nirakaro",
            "original_lang": "sa",
            "original_script": (
                "अहं निर्विकल्पो निराकाररूपो\n"
                "विभुत्वाच्च सर्वत्र सर्वेन्द्रियाणाम् ।\n"
                "न चासङ्गत्वं नैव मुक्तिर्न मेयः\n"
                "चिदानन्दरूपः शिवोऽहं शिवोऽहम् ॥ ६ ॥"
            ),
            "translit": (
                "ahaṁ nirvikalpo nirākārarūpo\n"
                "vibhutvācca sarvatra sarvendriyāṇām |\n"
                "na cāsaṅgatvaṁ naiva muktirna meyaḥ\n"
                "cidānandarūpaḥ śivo'haṁ śivo'ham || 6 ||"
            ),
            "source": "Adi Shankaracharya — Nirvana Shatakam, Verse 6",
            "padavurai": (
                "अहम् (aham) = I; निर्विकल्पः (nirvikalpah) = free from division or thought-constructs; "
                "निराकाररूपः (nirakara-rupah) = formless in essence; विभुत्वात् (vibhutvat) = being all-pervading; "
                "सर्वत्र सर्वेन्द्रियाणाम् (sarvatra sarvendriyanam) = present across all senses everywhere; "
                "न च आसङ्गत्वम् (na ca asangatvam) = neither bound nor merely aloof; न मुक्तिः न मेयः (na muktih na meyah) = beyond even bondage or measurement."
            ),
            "meaning_en": (
                "I am undivided and formless, all-pervading throughout all senses everywhere. "
                "I am untouched by attachment or aloofness, beyond bondage, liberation, or measure. I am pure consciousness and bliss—I am Shiva."
            ),
            "meaning_ta": (
                "நான் விகல்பமற்றவன், உருவமற்றவன்; எங்கும் நிறைந்திருப்பதால் அனைத்துப் புலன்களிலும் வியாபித்துள்ளேன். "
                "பற்றுதலுக்கும் விலகலுக்கும் அப்பாற்பட்டவன்; அளவிட முடியாத அறிவும் ஆனந்தமும் வடிவான சிவமே!"
            ),
            "meaning_hi": (
                "मैं निर्विकल्प और निराकार हूँ; सर्वव्यापक होने से समस्त इन्द्रियों में स्थित हूँ। "
                "मुझे न आसक्ति है न विराग, न बन्धन है न मुक्ति, न मैं मापा जा सकता हूँ। मैं चिदानन्द स्वरूप शिव हूँ।"
            ),
            "meaning_te": (
                "నేను నిర్వికల్పుడను, నిరాకారుడను; సర్వవ్యాపకుడనై సమస్త ఇంద్రియాలలో ఉన్నాను. "
                "నాకు ఆసక్తి లేదు, బంధనము లేదా విమోచనము అను భేదము లేదు. నేను చిదానంద స్వరూపుడైన శివుడను."
            ),
            "exp1": (
                "In the closing climax of Nirvana Shatakam, negation blossoms into radiant affirmation. "
                "Because true awareness is all-pervading (vibhu), it excludes no creature, nation, or language."
            ),
            "exp2": (
                "Growing up across continents, NRI learners can hold this spacious vision: cultures and forms vary beautifully, "
                "yet the same undivided presence shines in every heart."
            ),
            "takeaway": "True unity honors every outer difference while seeing one shared inner light.",
            "story_title": "Space Inside the Jar and Outside the Jar",
            "story_source": "Gaudapada Karika Metaphor (Advaita Vedanta)",
            "story_p1": (
                "A potter lined up ten clay pots of different colors and asked his apprentice, 'Are there ten separate skies inside these pots?'"
            ),
            "story_p2": (
                "The apprentice laughed: 'No—clay shapes the boundary, yet the space inside and outside is one undivided sky.'"
            ),
            "story_moral": "Bodies and names are vessels; awareness is one shared space.",
            "story_q": "What happens to the space inside a clay pot if the pot moves across the room?",
            "img1": "grade12_jivanmukti_36tattvas.jpg",
            "img2": "universal_anjali_prayer.jpg",
            "text_type_ta": "அத்வைத ஸ்தோத்திரம் (Advaita Stotra)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Slow the final refrain slightly and rest in two seconds of silence after the chant.",
            "scholarly_h1": "Vibhutva — All-Pervading Presence",
            "scholarly_p1": (
                "Unlike a limited object located at one spot, awareness is likened to space (akasha) that supports every sound "
                "and movement without ever being broken."
            ),
            "callout1": "Silence after chanting is part of the chant itself.",
            "scholarly_h2": "From Negation to Wholeness",
            "scholarly_p2": (
                "Verses 1–5 clear away narrow labels; Verse 6 ends in serene fullness where no sense of lack remains."
            ),
            "callout2": "Keep the final 'śivo'ham' gentle, warm, and unhurried.",
            "activity": "Chant Verses 1, 2, 3, and 6 together as a family and sit silently for 30 seconds at the end.",
            "parent_note": "Remind children that Advaita encourages deep kindness because every person shares the same awareness.",
        },
        {
            "code": "1.5",
            "title_ta": "தட்சிணாமூர்த்தி ஸ்தோத்திரம் 1: விச்வம் தர்பண",
            "title_en": "Dakshinamurthy v1: Vishvam Darpana",
            "original_lang": "sa",
            "original_script": (
                "विश्वं दर्पणदृश्यमाननगरीतुल्यं निजान्तर्गतं\n"
                "पश्यन्नात्मनि मायया बहिरिवोद्भूतं यथा निद्रया ।\n"
                "यः साक्षात्कुरुते प्रबोधसमये स्वात्मानमेवाद्वयं\n"
                "तस्मै श्रीगुरुमूर्तये नम इदं श्रीदक्षिणामूर्तये ॥ १ ॥"
            ),
            "translit": (
                "viśvaṁ darpaṇadṛśyamānanagarītulyaṁ nijāntargataṁ\n"
                "paśyannātmani māyayā bahirivodbhūtaṁ yathā nidrayā |\n"
                "yaḥ sākṣātkurute prabodhasamaye svātmānamevādvayaṁ\n"
                "tasmai śrīgurumūrtaye nama idaṁ śrīdakṣiṇāmūrtaye || 1 ||"
            ),
            "source": "Adi Shankaracharya — Sri Dakshinamurthy Stotram, Verse 1",
            "padavurai": (
                "विश्वम् (vishvam) = universe; दर्पण-दृश्यमान-नगरी-तुल्यम् (darpana-drishyamana-nagari-tulyam) = like a city seen inside a mirror; "
                "निजान्तर्गतम् (nijantargatam) = existing within oneself; मायया (mayaya) = by illusion/appearance; "
                "प्रबोधसमये (prabodha-samaye) = at the moment of awakening; स्वात्मानमेव अद्वयम् (svatmanameva advayam) = one's own non-dual Self; "
                "श्रीगुरुमूर्तये (shri-guru-murtaye) = to the sacred Guru form; श्रीदक्षिणामूर्तये (shri-dakshinamurtaye) = to Sri Dakshinamurthy."
            ),
            "meaning_en": (
                "The entire universe is like a city reflected in a mirror—existing within one's own Self yet seeming outside through maya, "
                "just as in sleep. Upon awakening, one directly realizes one's own non-dual Self. Salutations to that supreme Guru, Sri Dakshinamurthy."
            ),
            "meaning_ta": (
                "கண்ணாடியில் தெரியும் நகரத்தைப் போல, இந்தப் பிரபஞ்சம் முழுவதும் தனக்குள்ளேயே உள்ளதை மாயையால் வெளியே உள்ளதுபோல் காண்பது "
                "கனவில் நிகழ்வதைப் போன்றது. விழிப்பு வரும்போது இரண்டற்ற தன்னையே நேராக உணரும் அந்தக் குருமூர்த்தியான தட்சிணாமூர்த்திக்கு வணக்கம்."
            ),
            "meaning_hi": (
                "यह संपूर्ण विश्व दर्पण में दिखने वाले नगर की भाँति अपने भीतर स्थित है, किन्तु माया से बाहर दिखता है जैसे स्वप्न में। "
                "जाग्रत ज्ञान होने पर जो अपने अद्वैत आत्मा को ही साक्षात् अनुभव करता है, उन गुरुमूर्ति श्री दक्षिणामूर्ति को नमस्कार है।"
            ),
            "meaning_te": (
                "ఈ సమస్త విశ్వం అద్దంలో కనిపించే నగరం వలె తనలోనే ఉన్నప్పటికీ మాయ వల్ల బయట ఉన్నట్లు తోస్తుంది. "
                "జ్ఞానోదయం కలిగినప్పుడు తన అద్వయ ఆత్మనే ప్రత్యక్షంగా దర్శించే ఆ గురుమూర్తి శ్రీ దక్షిణామూర్తికి నమస్కారం."
            ),
            "exp1": (
                "Composed in the majestic Shardulavikridita meter, this opening verse compares the world to a vibrant city inside a spotless mirror. "
                "When you look at a mirror, the buildings appear far away, yet they rest right on the smooth glass surface."
            ),
            "exp2": (
                "Dakshinamurthy faces south beneath the banyan tree, teaching silent clarity through the chin-mudra. "
                "Students honor the quiet inner intelligence that makes learning any subject—math, music, or ethics—possible."
            ),
            "takeaway": "A calm mind reflects the world clearly, just like a clean mirror.",
            "story_title": "The Silent Sermon Beneath the Banyan",
            "story_source": "Srimad Bhagavatam / Traditional Dakshinamurthy Legend",
            "story_p1": (
                "Four ancient sages, the Sanaka brothers, approached the youthful teacher Dakshinamurthy under a giant banyan tree "
                "with many subtle questions about the cosmos."
            ),
            "story_p2": (
                "The teacher simply sat smiling in silence, forming the circle of thumb and forefinger. In that stillness, "
                "all their doubts vanished like morning mist."
            ),
            "story_moral": "Deep listening and stillness often answer questions louder than debate.",
            "story_q": "How did Sri Dakshinamurthy resolve the doubts of the four sages?",
            "img1": "disciples_under_sacred_tree.jpg",
            "img2": "gurukula-banyan-tree-bg.jpg",
            "text_type_ta": "குரு ஸ்தோத்திரம் (Guru Stotra)",
            "tradition_ta": "அத்வைத வேதாந்த மரபு — ஷார்தூலவிக்ரீடித சந்தம்",
            "recit_note": "Pause gracefully at the 12th syllable caesura in each line of Shardulavikridita meter.",
            "scholarly_h1": "The Mirror Analogy (Darpana Drishtanta)",
            "scholarly_p1": (
                "Just as a mirror stays unbroken and unstained whether it reflects a busy city or a quiet garden, "
                "pure consciousness remains peaceful while experiences come and go."
            ),
            "callout1": "Notice the beauty of the meter: 19 syllables per quarter-line.",
            "scholarly_h2": "Why Dakshinamurthy Faces South",
            "scholarly_p2": (
                "'Dakshina' means south (traditionally the direction of transformation and mortality) as well as 'skillful grace.' "
                "Facing south, the Guru dissolves fear of change."
            ),
            "callout2": "Begin Thursday study sessions with this verse.",
            "activity": "Look at a mirror for 10 seconds and notice how reflections appear inside the glass without scratching it.",
            "parent_note": "Use the mirror simile to help teens stay steady amid social media opinions.",
        },
        {
            "code": "1.6",
            "title_ta": "தட்சிணாமூர்த்தி ஸ்தோத்திரம் 2: பீஜஸ்யாந்தரிவாங்குரோ",
            "title_en": "Dakshinamurthy v2: Beejasya Antarivankuro",
            "original_lang": "sa",
            "original_script": (
                "बीजस्यान्तरिवाङ्कुरो जगदिदं प्राङ्निर्विकल्पं पुनः\n"
                "मायाकल्पितदेशकालकलनावैचित्र्यचित्रीकृतम् ।\n"
                "मायावीव विजृम्भयत्यपि महायोगीव यः स्वेच्छया\n"
                "तस्मै श्रीगुरुमूर्तये नम इदं श्रीदक्षिणामूर्तये ॥ २ ॥"
            ),
            "translit": (
                "bījasyāntarivāṅkuro jagadidaṁ prāṅnirvikalpaṁ punaḥ\n"
                "māyākalpitadeśakālakalanāvaicitryacitrīkṛtam |\n"
                "māyāvīva vijṛmbhayatyapi mahāyogīva yaḥ svecchayā\n"
                "tasmai śrīgurumūrtaye nama idaṁ śrīdakṣiṇāmūrtaye || 2 ||"
            ),
            "source": "Adi Shankaracharya — Sri Dakshinamurthy Stotram, Verse 2",
            "padavurai": (
                "बीजस्य अन्तः (bijasya antah) = inside a seed; इव अङ्कुरः (iva ankurah) = like a sprout; "
                "जगत् इदम् (jagat idam) = this universe; प्राक् निर्विकल्पम् (prak nirvikalpam) = originally undifferentiated; "
                "देश-काल-कलना (desha-kala-kalana) = framework of space and time; वैचित्र्य-चित्रीकृतम् (vaichitrya-chitrikritam) = painted with variety; "
                "महायोगीव (maha-yogiva) = like a great yogi; स्वेच्छया (svecchaya) = by free will."
            ),
            "meaning_en": (
                "Just as a mighty sprout rests folded within a tiny seed, this universe lay undivided at first, "
                "and then unfolded in wondrous variety across space and time—like the vision of a great yogi acting by free grace. "
                "Salutations to Sri Dakshinamurthy, the supreme Guru."
            ),
            "meaning_ta": (
                "சிறிய விதைக்குள் பெரிய விருட்சத்தின் முளை அடங்கி இருப்பதுபோல, முதலில் வேறுபாடின்றி இருந்த இந்த உலகம், "
                "மாயையால் இடம், காலம் எனும் வண்ணங்களில் விரிகிறது. மகாயோகியைப் போல தன் சுதந்திரச் சங்கல்பத்தால் அதை விரிக்கும் "
                "ஸ்ரீ தட்சிணாமூர்த்திக்கு வணக்கம்."
            ),
            "meaning_hi": (
                "जैसे बीज के भीतर अंकुर छिपा रहता है, वैसे ही यह जगत् पहले निर्विकल्प था और फिर माया द्वारा देश-काल की "
                "विचित्रता में चित्रित हुआ। जो महायोगी की भाँति स्वेच्छा से इसे विस्तार देते हैं, उन श्री दक्षिणामूर्ति को नमस्कार है।"
            ),
            "meaning_te": (
                "విత్తనం లోపల మొలక దాగి ఉన్నట్లే, ఈ జగత్తు మొదట నిర్వికల్పంగా ఉండి, మాయచేత దేశకాల వైచిత్రిలో చిత్రించబడింది. "
                "మహాయోగి వలె స్వేచ్ఛగా విస్తరించే ఆ గురుమూర్తి శ్రీ దక్షిణామూర్తికి నమస్కారం."
            ),
            "exp1": (
                "The banyan seed analogy is unforgettable: hold one tiny banyan seed in your palm and remember that "
                "trunk, branches, leaves, and shade all rest silently inside it before time and space unfold them."
            ),
            "exp2": (
                "Likewise, a student's future skill or character already rests as potential within present patience, curiosity, and discipline."
            ),
            "takeaway": "Great outcomes begin quietly inside small, faithful seeds of effort.",
            "story_title": "Inside the Tiny Banyan Seed",
            "story_source": "Chandogya Upanishad 6.12 (Uddalaka and Shvetaketu)",
            "story_p1": (
                "Sage Uddalaka asked his son Shvetaketu to bring a banyan fruit and break open one tiny seed. "
                "'What do you see?' asked the father. 'Nothing at all, father,' replied the boy."
            ),
            "story_p2": (
                "Uddalaka smiled gently: 'That subtle essence you cannot see is precisely what gives rise to the entire towering banyan tree.'"
            ),
            "story_moral": "What is quiet and invisible is often the source of everything vast and strong.",
            "story_q": "What lesson did Uddalaka teach Shvetaketu with the banyan seed?",
            "img1": "gurukula-banyan-tree-bg.jpg",
            "img2": "disciples_under_sacred_tree.jpg",
            "text_type_ta": "குரு ஸ்தோத்திரம் (Guru Stotra)",
            "tradition_ta": "உபநிஷத் & ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Keep compound words like 'deśakālakalanāvaicitryacitrīkṛtam' clear by breaking softly after 'kalana'.",
            "scholarly_h1": "Potency to Manifestation (Satkaryavada Echo)",
            "scholarly_p1": (
                "Just as an artist holds a whole painting in mind before lifting the brush, creation unfolds from subtle unity into diverse forms."
            ),
            "callout1": "Practice long Sanskrit compounds slowly, syllable by syllable.",
            "scholarly_h2": "Desha & Kala — Space and Time",
            "scholarly_p2": (
                "The verse remarkably describes space (desha) and time (kala) as the organizing canvas on which the universe's variety appears."
            ),
            "callout2": "Respect both history and present possibility.",
            "activity": "Plant a seed (basil, bean, or marigold) in a small pot and note one daily habit you are nurturing too.",
            "parent_note": "Connect 'seed to banyan' to long-term skill building in music, coding, or languages.",
        },
        {
            "code": "1.7",
            "title_ta": "தட்சிணாமூர்த்தி ஸ்தோத்திரம் 10: ஸர்வாத்மத்வம்",
            "title_en": "Dakshinamurthy v10: Sarvatmatvam",
            "original_lang": "sa",
            "original_script": (
                "सर्वात्मत्वमिति स्फुटीकृतमिदं यस्मादमुष्मिन् स्तवे\n"
                "तेनास्य श्रवणात्तदर्थमननाद्ध्यानाच्च सङ्कीर्तनात् ।\n"
                "सर्वात्मत्वमहाविभूतिसहितं स्यादीश्वरत्वं स्वतः\n"
                "सिद्ध्येत्तत्पुनरष्टधा परिणतं चैश्वर्यमव्याहतम् ॥ १० ॥"
            ),
            "translit": (
                "sarvātmatvamiti sphuṭīkṛtamidaṁ yasmādamuṣmin stave\n"
                "tenāsya śravaṇāttadarthamananāddhyānācca saṅkīrtanāt |\n"
                "sarvātmatvamahāvibhūtisahitaṁ syādīśvaratvaṁ svataḥ\n"
                "siddhyettatpunaraṣṭadhā pariṇataṁ caiśvaryamavyāhatam || 10 ||"
            ),
            "source": "Adi Shankaracharya — Sri Dakshinamurthy Stotram, Verse 10 (Phalasruti)",
            "padavurai": (
                "सर्वात्मत्वम् (sarvatmatvam) = being the Self of all; स्फुटीकृतम् (sphutikritam) = made crystal clear; "
                "श्रवणात् (shravanat) = by listening; तदर्थमननात् (tad-artha-mananat) = by reflecting on its meaning; "
                "ध्यानात् (dhyanat) = by meditation; सङ्कीर्तनात् (sankirtanat) = by heartfelt chanting; "
                "महाविभूतिसहितम् (maha-vibhuti-sahitam) = filled with noble glory; अव्याहतम् (avyahatam) = unobstructed."
            ),
            "meaning_en": (
                "Because the truth that one Self pervades all beings is clearly revealed in this hymn, "
                "by listening, reflecting, meditating, and chanting it with devotion, one naturally awakens "
                "to the greatness of universal Selfhood and unshakeable inner mastery."
            ),
            "meaning_ta": (
                "அனைத்து உயிர்களிலும் ஒரே ஆத்மா நிறைந்திருக்கிறது என்ற உண்மை இத்துதியில் தெளிவாக விளக்கப்பட்டுள்ளதால், "
                "இதனைக் கேட்டல், பொருள் சிந்தித்தல், தியானித்தல், போற்றிப் பாடுதல் ஆகியவற்றால் அனைத்தையும் தன்னுள் காணும் "
                "பேரருளும் தடையற்ற ஆன்ம வல்லமையும் தானே சித்திக்கும்."
            ),
            "meaning_hi": (
                "इस स्तोत्र में सर्वात्मत्व (सबमें एक ही आत्मा) का स्पष्ट बोध कराया गया है। इसके श्रवण, अर्थ-मनन, ध्यान और "
                "संकीर्तन से मनुष्य को स्वाभाविक रूप से सर्वात्मभाव रूपी महान ऐश्वर्य और अविचल आत्म-सिद्धि प्राप्त होती है।"
            ),
            "meaning_te": (
                "సమస్త ప్రాణులలో ఒకే ఆత్మ ఉందనే సర్వాత్మభావం ఈ స్తోత్రంలో స్పష్టంగా తెలుపబడినందున, "
                "దీనిని వినడం, అర్థాన్ని మననం చేయడం, ధ్యానించడం మరియు కీర్తించడం వల్ల అఖండ ఆత్మైశ్వర్యం సిద్ధిస్తుంది."
            ),
            "exp1": (
                "The closing Phalasruti outlines the complete four-step Vedantic study cycle: shravana (attentive listening), "
                "manana (thoughtful reflection), dhyana (quiet meditation), and sankirtana (joyful chanting)."
            ),
            "exp2": (
                "It also defines true spiritual greatness as 'sarvatmatva'—feeling genuine kinship with all living beings."
            ),
            "takeaway": "Listen deeply, reflect clearly, meditate quietly, and chant with joy.",
            "story_title": "Four Steps That Ripen a Lesson",
            "story_source": "Classical Gurukula Study Tradition",
            "story_p1": (
                "A student complained that although he memorized many verses, he still grew impatient easily. "
                "His acharya drew four rungs on a ladder: listen, reflect, meditate, live it."
            ),
            "story_p2": (
                "When the student began pausing after chanting to reflect on one line during the day, peace followed naturally."
            ),
            "story_moral": "Chanting becomes wisdom when paired with reflection and quiet living.",
            "story_q": "What are the four practices named in Verse 10?",
            "img1": "sage_sacred_scripture.jpg",
            "img2": "dharma_17_learning_scriptures_olai_chuvadi.jpg",
            "text_type_ta": "குரு ஸ்தோத்திரம் (பலஸ்ருதி)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Recite slightly slower on the concluding verse to close the chapter with serenity.",
            "scholarly_h1": "Shravana-Manana-Dhyana-Sankirtana",
            "scholarly_p1": (
                "These four verbs unite intellect, heart, silence, and community—making Vedanta practical for families anywhere."
            ),
            "callout1": "Always close a study session with 1 minute of quiet reflection.",
            "scholarly_h2": "Sarvatmatva as Universal Compassion",
            "scholarly_p2": (
                "Seeing one Self in all beings naturally inspires kindness, ecological care, and fairness across cultures."
            ),
            "callout2": "Mastery over oneself is the highest mastery.",
            "activity": "Pick your favorite line from Chapter 1 and apply the 4 steps: hear, think, sit quietly, share.",
            "parent_note": "Review Chapter 1 aloud together once on a calm weekend evening.",
        },
    ],
    "2": [
        {
            "code": "2.1",
            "title_ta": "காலபைரவாஷ்டகம் 1: தேவராஜ ஸேவ்யமான",
            "title_en": "Kalabhairava v1: Devaraja Sevyamana",
            "original_lang": "sa",
            "original_script": (
                "देवराजसेव्यमानपावनाङ्घ्रिपङ्कजं\n"
                "व्यालयज्ञसूत्रमिन्दुशेखरं कृपाकरम् ।\n"
                "नारदादियोगिवृन्दवन्दितं दिगम्बरं\n"
                "काशिकापुराधिनाथकालभैरवं भजे ॥ १ ॥"
            ),
            "translit": (
                "devarājasevyamānapāvanāṅghripaṅkajaṁ\n"
                "vyālayajñasūtraminduśekharaṁ kṛpākaram |\n"
                "nāradādiyogivṛndavanditaṁ digambaraṁ\n"
                "kāśikāpurādhināthakālabhairavaṁ bhaje || 1 ||"
            ),
            "source": "Adi Shankaracharya — Sri Kalabhairava Ashtakam, Verse 1",
            "padavurai": (
                "देवराज (devaraja) = Indra, king of celestials; सेव्यमान-पावनाङ्घ्रि-पङ्कजम् = whose purifying lotus feet are served; "
                "व्यालयज्ञसूत्रम् = wearing a serpent as sacred thread; इन्दुशेखरम् = adorned with the crescent moon; "
                "कृपाकरम् = ocean of compassion; दिगम्बरम् = clad in the directions (infinite); "
                "काशिकापुराधिनाथ = sovereign lord of Kashi; कालभैरवं भजे = I adore Kalabhairava."
            ),
            "meaning_en": (
                "I worship Sri Kalabhairava, lord of sacred Kashi, whose purifying lotus feet are served by Indra, "
                "who wears a serpent as his sacred thread and the crescent moon on his brow, who is merciful, "
                "saluted by Narada and yogis, and clad in boundless space."
            ),
            "meaning_ta": (
                "தேவேந்திரன் போற்றும் தூய திருவடித்தாமரைகளை உடையவரும், பாம்பைப் பூணூலாகவும் பிறைச்சந்திரனைச் சடையில் அணியாகவும் கொண்டவரும், "
                "கருணைக் கடலும், நாரதர் முதலிய யோகியர் வணங்கும் திகம்பரருமான காசிப் பேரரசர் காலபைரவரைத் தொழுகிறேன்."
            ),
            "meaning_hi": (
                "जिनके पावन चरण-कमलों की सेवा देवराज इन्द्र करते हैं, जो सर्प को यज्ञोपवीत और चन्द्रमा को मस्तक पर धारण करते हैं, "
                "दयालु, नारद आदि योगियों द्वारा वन्दित और दिगम्बर हैं—उन काशी के अधिपति कालभैरव को मैं भजता हूँ।"
            ),
            "meaning_te": (
                "దేవేంద్రుడు సేవించే పవిత్ర పాదపద్మాలు కలవాడు, సర్పాన్ని యజ్ఞోపవీతంగా, చంద్రుడిని శిరస్సున ధరించినవాడు, "
                "కరుణామయుడు, నారదాది యోగులచే వందింపబడే దిగంబరుడైన కాశీపురాధినాథుడు కాలభైరవుని నేను భజిస్తాను."
            ),
            "exp1": (
                "Kalabhairava Ashtakam is sung in energetic Rathoddhata/Panchachamara cadence that wakes up sluggishness instantly. "
                "The hymn reminds devotees that the guardian of fierce time (Kala) is also 'kripakaram'—deeply compassionate."
            ),
            "exp2": (
                "In Kashi (Varanasi), Kalabhairava is honored as the 'Kotwal' or protector of dharma. "
                "Remembering him helps young learners respect punctuality, truthfulness, and honest discipline."
            ),
            "takeaway": "Time protects those who live truthfully, bravely, and with compassion.",
            "story_title": "The Guardian of Kashi's Hours",
            "story_source": "Kashi Khanda (Skanda Purana) Tradition",
            "story_p1": (
                "Pilgrims arriving in ancient Kashi first offered silent respect to Kalabhairava at the city's gate, "
                "asking for courage to leave behind carelessness and pride."
            ),
            "story_p2": (
                "Old teachers explained: 'Before entering the temple of wisdom, ask the lord of time to teach you the value of every breath.'"
            ),
            "story_moral": "Respecting time is the first gate to wisdom.",
            "story_q": "What quality is balanced with fierceness in Kalabhairava's description?",
            "img1": "panchakshara_mandala.jpg",
            "img2": "temple_architecture.jpg",
            "text_type_ta": "அஷ்டகம் (Ashtakam)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் — காசி மரபு",
            "recit_note": "Chant briskly and evenly, landing gently on the refrain 'kāśikāpurādhināthakālabhairavaṁ bhaje'.",
            "scholarly_h1": "Why the Serpent and Crescent Moon?",
            "scholarly_p1": (
                "The coiled serpent signifies mastery over restless fear and cyclic time; the cool crescent moon symbolizes "
                "the calm mind shining above storms."
            ),
            "callout1": "Discipline and kindness always travel together.",
            "scholarly_h2": "Kashi as the City of Light",
            "scholarly_p2": (
                "Kashi means 'shining.' Its guardian ensures that seekers honor humility before claiming knowledge."
            ),
            "callout2": "Keep a consistent morning routine for one full week.",
            "activity": "Write down 3 time-wasters you can trim this week and replace with 10 minutes of focused study or chanting.",
            "parent_note": "Frame Kalabhairava as a guardian of fairness, punctuality, and fearless honesty.",
        },
        {
            "code": "2.2",
            "title_ta": "காலபைரவாஷ்டகம் 2: பானுகோடி பாஸ்வரம்",
            "title_en": "Kalabhairava v2: Bhanukoti Bhasvaram",
            "original_lang": "sa",
            "original_script": (
                "भानुकोटिभास्वरं भवाब्धितारकं परं\n"
                "नीलकण्ठमीप्सितार्थदायकं त्रिलोचनम् ।\n"
                "कालकालमम्बुजाक्षमक्षशूलमक्षरं\n"
                "काशिकापुराधिनाथकालभैरवं भजे ॥ २ ॥"
            ),
            "translit": (
                "bhānukoṭibhāsvaraṁ bhavābdhitārakaṁ paraṁ\n"
                "nīlakaṇṭhamīpsitārthadāyakaṁ trilocanam |\n"
                "kālakālamambujākṣamakṣaśūlamakṣaraṁ\n"
                "kāśikāpurādhināthakālabhairavaṁ bhaje || 2 ||"
            ),
            "source": "Adi Shankaracharya — Sri Kalabhairava Ashtakam, Verse 2",
            "padavurai": (
                "भानुकोटि-भास्वरम् = radiant like ten million suns; भवाब्धि-तारकम् = who ferries across the ocean of worldly sorrow; "
                "नीलकण्ठम् = blue-throated (who held poison to save others); त्रिलोचनम् = three-eyed; "
                "कालकालम् = time of time; अक्षरम् = imperishable."
            ),
            "meaning_en": (
                "I adore Kalabhairava, lord of Kashi—radiant as ten million suns, the supreme rescuer across the ocean of rebirth, "
                "blue-throated, three-eyed giver of noble wishes, sovereign over time itself, holding the trident, and imperishable."
            ),
            "meaning_ta": (
                "கோடி சூரியர்களைப் போல் ஒளிவீசுபவரும், பிறவிக்கடலைக் கடத்தும் பரம்பொருளும், நீலகண்டனும், முக்கண்ணனும், "
                "காலனுக்கே காலனும், அழிவற்றவருமான காசித் தலைவன் காலபைரவரை வணங்குகிறேன்."
            ),
            "meaning_hi": (
                "करोड़ों सूर्यों के समान तेजोमय, भवसागर से पार उतारने वाले, नीलकंठ, त्रिनेत्र, काल के भी काल, "
                "त्रिशूलधारी और अविनाशी—उन काशी के स्वामी कालभैरव को मैं भजता हूँ।"
            ),
            "meaning_te": (
                "కోటి సూర్యుల వలె ప్రకాశించేవాడు, భవసాగరాన్ని దాటించేవాడు, నీలకంఠుడు, త్రినేత్రుడు, "
                "కాలానికే కాలుడు, అక్షరుడైన కాశీనాథుడు కాలభైరవుని నేను భజిస్తాను."
            ),
            "exp1": (
                "Notice the striking title 'Kalakalam'—time of time. Even vast galaxies and centuries unfold inside awareness, "
                "which itself does not age or decay (aksharam)."
            ),
            "exp2": (
                "'Nilakantham' recalls Shiva's selfless act of drinking poison so the world could live safely. "
                "Real strength absorbs negativity calmly without throwing it back at others."
            ),
            "takeaway": "Strength means absorbing stress calmly rather than passing harm to others.",
            "story_title": "Holding the Poison Without Anger",
            "story_source": "Samudra Manthana (Bhagavata Purana)",
            "story_p1": (
                "When the ocean of milk churned forth the deadly Halahala poison, both devas and asuras panicked and ran for shelter."
            ),
            "story_p2": (
                "Shiva stepped forward quietly and held the poison in his throat so the entire cosmos remained safe. "
                "That blue mark became his highest ornament."
            ),
            "story_moral": "Compassion chooses to protect others even when it requires personal restraint.",
            "story_q": "Why did Shiva become known as Nilakantha?",
            "img1": "temple_bell_morning.jpg",
            "img2": "panchakshara_mandala.jpg",
            "text_type_ta": "அஷ்டகம் (Ashtakam)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Emphasize the rhythmic alliteration in 'kālakālamambujākṣamakṣaśūlamakṣaram'.",
            "scholarly_h1": "Aksharam — The Imperishable",
            "scholarly_p1": (
                "Literally 'not decaying' (and also meaning 'syllable' or 'letter'), aksharam connects sacred sound with eternity."
            ),
            "callout1": "Clear pronunciation honors the sacred syllable.",
            "scholarly_h2": "Trilochanam — The Third Eye",
            "scholarly_p2": (
                "Two eyes see outer form; the third eye symbolizes insight into motive, truth, and long-term consequence."
            ),
            "callout2": "Pause and look beneath surface appearances.",
            "activity": "When someone speaks sharply today, choose a calm Nilakantha pause instead of snapping back.",
            "parent_note": "Share how calm restraint takes more courage than angry retaliation.",
        },
        {
            "code": "2.3",
            "title_ta": "காலபைரவாஷ்டகம் 4: புக்தி முக்தி தாயகம்",
            "title_en": "Kalabhairava v4: Bhukti Mukti Dayakam",
            "original_lang": "sa",
            "original_script": (
                "भुक्तिमुक्तिदायकं प्रशस्तचारुविग्रहं\n"
                "भक्तवत्सलं स्थितं समस्तलोकविग्रहम् ।\n"
                "विनिक्वणन्मनोज्ञहेमकिङ्किणीलसत्कटिं\n"
                "काशिकापुराधिनाथकालभैरवं भजे ॥ ४ ॥"
            ),
            "translit": (
                "bhuktimuktidāyakaṁ praśastacāruvigrahaṁ\n"
                "bhaktavatsalaṁ sthitaṁ samastalokavigraham |\n"
                "vinikvaṇanmanojñahemakiṅkiṇīlasatkaṭiṁ\n"
                "kāśikāpurādhināthakālabhairavaṁ bhaje || 4 ||"
            ),
            "source": "Adi Shankaracharya — Sri Kalabhairava Ashtakam, Verse 4",
            "padavurai": (
                "भुक्ति-मुक्ति-दायकम् = giver of righteous wellbeing and liberation; प्रशस्त-चारु-विग्रहम् = of noble, graceful form; "
                "भक्तवत्सलम् = affectionate to devotees; समस्त-लोक-विग्रहम् = whose form holds all worlds; "
                "विनिक्वणन्-मनोज्ञ-हेम-किङ्किणी = twinkling pleasant golden waist-bells."
            ),
            "meaning_en": (
                "I worship Kalabhairava, lord of Kashi—bestower of wholesome wellbeing and spiritual freedom, "
                "of noble grace, deeply loving toward devotees, whose form embraces all worlds, adorned with softly ringing golden bells."
            ),
            "meaning_ta": (
                "நல்லற இன்பத்தையும் முக்தியையும் அருள்பவரும், அழகிய திருமேனியரும், அடியார்மேல் பரிவு கொண்டவரும், "
                "அனைத்து உலகங்களையும் தன்னில் தாங்குபவரும், இனிய பொன் சதங்கைகள் ஒலிக்க விளங்குபவருமான காலபைரவரை வணங்குகிறேன்."
            ),
            "meaning_hi": (
                "जो भोग (शुभ समृद्धि) और मोक्ष दोनों देते हैं, भव्य सुंदर स्वरूप वाले, भक्तवत्सल, समस्त लोकों के आधार, "
                "और कमर में मधुर बजती स्वर्ण किंकिणियों से शोभित हैं—उन कालभैरव को मैं भजता हूँ।"
            ),
            "meaning_te": (
                "భుక్తిని, ముక్తిని ప్రసాదించేవాడు, సుందర రూపధారుడు, భక్తవత్సలుడు, సమస్త లోకాల ఆధారుడు, "
                "మధురంగా మోగే బంగారు గజ్జెలు ధరించిన కాశీనాథుడు కాలభైరవుని నేను భజిస్తాను."
            ),
            "exp1": (
                "Sanatana Dharma sees no clash between 'bhukti' (wholesome, ethical living) and 'mukti' (inner freedom). "
                "Both blossom together when we stay grateful and unselfish."
            ),
            "exp2": (
                "The gentle sound of golden ankle-bells ('kinkini') reminds us that even fierce discipline carries grace and sweetness."
            ),
            "takeaway": "Live well with honesty, and inner freedom grows beside it.",
            "story_title": "The Small Bell of Remembrance",
            "story_source": "Temple Worship Tradition",
            "story_p1": (
                "A temple artisan crafted tiny brass bells for the sanctum doorway. When asked why such small bells mattered, "
                "he smiled: 'Their quiet chime wakes the wandering mind back to gratitude.'"
            ),
            "story_p2": (
                "Every time visitors stepped in, the gentle ring reminded them to leave stress outside."
            ),
            "story_moral": "Small reminders keep big ideals alive during busy days.",
            "story_q": "What two gifts does Kalabhairava grant in the opening words of Verse 4?",
            "img1": "temple_bell_morning.jpg",
            "img2": "agrarian_abundance.jpg",
            "text_type_ta": "அஷ்டகம் (Ashtakam)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Break 'vinikvaṇan-manojña-hema-kiṅkiṇī-lasat-kaṭim' smoothly on breath.",
            "scholarly_h1": "Bhukti and Mukti in Harmony",
            "scholarly_p1": (
                "Dharma encourages studying hard, building skills, and enjoying family life ethically (bhukti) "
                "while never losing sight of inner serenity (mukti)."
            ),
            "callout1": "Success without peace is incomplete; peace inspires true success.",
            "scholarly_h2": "Bhaktavatsala — Parental Tenderness",
            "scholarly_p2": (
                "The word 'vatsala' comes from 'vatsa' (calf)—describing the tender care a mother cow shows her young calf."
            ),
            "callout2": "Devotion grows best in warmth and trust.",
            "activity": "List one wholesome worldly goal (bhukti) and one character goal (mukti) for this month.",
            "parent_note": "Discuss how academic ambition and inner calmness strengthen each other.",
        },
        {
            "code": "2.4",
            "title_ta": "காலபைரவாஷ்டகம் 8: பூத ஸங்க நாயகம்",
            "title_en": "Kalabhairava v8: Bhuta Sangha Nayakam",
            "original_lang": "sa",
            "original_script": (
                "भूतसङ्घनायकं विशालकीर्तिदायकं\n"
                "काशिवासलोकपुण्यपापशोधकं विभुम् ।\n"
                "नीतिमार्गकोविदं पुरातनं जगत्पतिं\n"
                "काशिकापुराधिनाथकालभैरवं भजे ॥ ८ ॥"
            ),
            "translit": (
                "bhūtasaṅghanāyakaṁ viśālakīrtidāyakaṁ\n"
                "kāśivāsalokapuṇyapāpaśodhakaṁ vibhum |\n"
                "nītimārgakovidaṁ purātanaṁ jagatpatiṁ\n"
                "kāśikāpurādhināthakālabhairavaṁ bhaje || 8 ||"
            ),
            "source": "Adi Shankaracharya — Sri Kalabhairava Ashtakam, Verse 8",
            "padavurai": (
                "भूतसङ्घ-नायकम् = leader of all elemental beings; विशाल-कीर्ति-दायकम् = bestower of noble renown; "
                "पुण्य-पाप-शोधकम् = purifier of merit and demerit; विभुम् = all-pervading; "
                "नीतिमार्ग-कोविदम् = master of the path of ethics (niti); पुरातनम् जगत्पतिम् = ancient lord of the universe."
            ),
            "meaning_en": (
                "I adore Kalabhairava, lord of Kashi—leader of all beings, giver of far-reaching noble fame, "
                "purifier of karma for those who dwell in Kashi, all-pervading master of ethical conduct (niti), "
                "and timeless sovereign of the universe."
            ),
            "meaning_ta": (
                "அனைத்து உயிர்களுக்கும் தலைவனும், பெரும் புகழை அருள்பவனும், காசி வாழ் மக்களின் நல்வினை தீவினைகளைச் "
                "சுத்திகரிக்கும் வியாபகனும், நீதிநெறியில் வல்லவனும், தொன்மையான உலக நாதனுமான காலபைரவரைத் தொழுகிறேன்."
            ),
            "meaning_hi": (
                "समस्त भूतगणों के नायक, विशाल कीर्ति देने वाले, काशीवासियों के पुण्य-पाप का शोधन करने वाले, "
                "सर्वव्यापक, नीति-मार्ग के ज्ञाता और पुरातन जगत्पति कालभैरव को मैं भजता हूँ।"
            ),
            "meaning_te": (
                "సమస్త భూతగణాల నాయకుడు, విశాల కీర్తిని ఇచ్చేవాడు, కాశీవాసుల కర్మలను శుద్ధిచేసేవాడు, "
                "నీతిమార్గ కోవిదుడు, పురాతన జగత్పతి అయిన కాలభైరవుని నేను భజిస్తాను."
            ),
            "exp1": (
                "Verse 8 culminates in 'niti-marga-kovidam'—master of the path of righteous conduct. "
                "True reverence for the guardian of time always shows up as integrity when nobody is watching."
            ),
            "exp2": (
                "Noble fame ('vishala kirti') is not loud popularity; it is the quiet trust people place in someone fair and reliable."
            ),
            "takeaway": "Lasting respect comes from walking the path of niti—honesty and fairness.",
            "story_title": "The Unwatched Exam Room",
            "story_source": "Modern Family Dharma Vignette",
            "story_p1": (
                "During an online exam abroad, a student noticed his study sheet was still open on the desk while the camera was paused."
            ),
            "story_p2": (
                "He remembered the phrase 'niti-marga-kovidam' and closed the sheet immediately, smiling at the quiet peace he felt afterward."
            ),
            "story_moral": "Integrity means choosing right even when no one could ever catch a shortcut.",
            "story_q": "Why did the phrase 'niti-marga-kovidam' help the student in the story?",
            "img1": "gentle_justice_governance.jpg",
            "img2": "panchakshara_mandala.jpg",
            "text_type_ta": "அஷ்டகம் (Ashtakam)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Recite steadily with pride in 'nītimārgakovidaṁ purātanaṁ jagatpatim'.",
            "scholarly_h1": "Niti — Practical Dharma",
            "scholarly_p1": (
                "Niti bridges lofty philosophy and daily conduct: keeping promises, speaking truthfully, and treating everyone justly."
            ),
            "callout1": "Honesty saves energy and builds quiet confidence.",
            "scholarly_h2": "Vishala Kirti — Wholesome Reputation",
            "scholarly_p2": (
                "Classical ethics prizes fame rooted in goodness and helpfulness, never vanity."
            ),
            "callout2": "Let your daily choices be your loudest prayer.",
            "activity": "Keep one promise today completely on time, without needing a reminder.",
            "parent_note": "Praise honest effort over shortcuts in academics and sports.",
        },
        {
            "code": "2.5",
            "title_ta": "சிவ பஞ்சாக்ஷர ஸ்தோத்திரம் 1: நாகேந்த்ரஹாராய (ந)",
            "title_en": "Shiva Panchakshara v1: Na — Nagendraharaya",
            "original_lang": "sa",
            "original_script": (
                "नागेन्द्रहाराय त्रिलोचनाय\n"
                "भस्माङ्गरागाय महेश्वराय ।\n"
                "नित्याय शुद्धाय दिगम्बराय\n"
                "तस्मै नकाराय नमः शिवाय ॥ १ ॥"
            ),
            "translit": (
                "nāgendrahārāya trilocanāya\n"
                "bhasmāṅgarāgāya maheśvarāya |\n"
                "nityāya śuddhāya digambarāya\n"
                "tasmai nakārāya namaḥ śivāya || 1 ||"
            ),
            "source": "Adi Shankaracharya — Sri Shiva Panchakshara Stotram, Verse 1",
            "padavurai": (
                "नागेन्द्रहाराय = to Him who wears the king of serpents as a garland; त्रिलोचनाय = three-eyed; "
                "भस्माङ्गरागाय = smeared with sacred ash; महेश्वराय = supreme Lord; "
                "नित्याय = eternal; शुद्धाय = pure; दिगम्बराय = space-clad; "
                "तस्मै नकाराय = to that syllable 'Na'; नमः शिवाय = salutations to Shiva."
            ),
            "meaning_en": (
                "To the Lord adorned with a king serpent garland, three-eyed, smeared with sacred vibhuti, "
                "eternal, pure, and clad in the directions—to that sacred syllable 'Na' (earth element), salutations to Shiva."
            ),
            "meaning_ta": (
                "பாம்பரசை மாலையாக அணிந்தவரும், முக்கண்ணனும், திருநீறு பூசியவரும், அழிவற்ற தூயவரும், "
                "திகம்பரருமான அந்த 'ந' கார எழுத்து வடிவான சிவபெருமானுக்கு வணக்கம்."
            ),
            "meaning_hi": (
                "जो नागराज का हार धारण करते हैं, त्रिनेत्र हैं, शरीर पर भस्म लगाते हैं, नित्य, शुद्ध और दिगम्बर हैं—उन "
                "'न' कार स्वरूप भगवान शिव को नमस्कार है।"
            ),
            "meaning_te": (
                "నాగరాజును హారంగా ధరించినవాడు, త్రినేత్రుడు, భస్మాంగరాగుడు, నిత్యుడు, శుద్ధుడు, దిగంబరుడైన "
                "ఆ 'న' కార స్వరూప శివునికి నమస్కారం."
            ),
            "exp1": (
                "Shiva Panchakshara Stotram honors the five syllables of 'Na-Ma-Shi-Va-Ya' one verse at a time. "
                "The opening syllable 'Na' corresponds to the earth element (prithvi)—symbolizing steadiness, patience, and grounding."
            ),
            "exp2": (
                "Sacred ash (bhasma/vibhuti) teaches a gentle lesson: when outer pride burns away, what remains is pure, humble simplicity."
            ),
            "takeaway": "Grounded patience ('Na') and simple humility are the foundation of inner strength.",
            "story_title": "Why Sacred Ash Stays Pure",
            "story_source": "Shaiva Agamic Teaching",
            "story_p1": (
                "A child asked why temple priests offer white vibhuti after lighting camphor. "
                "The priest explained that wood, leaves, and flowers all change form—yet pure white ash does not decay or spoil."
            ),
            "story_p2": (
                "So when our mind lets go of small jealousies and anger, pure goodness remains steady."
            ),
            "story_moral": "Simplicity endures long after flashy pride fades.",
            "story_q": "Which of the five natural elements corresponds to the syllable 'Na'?",
            "img1": "shiva_tripundram.jpg",
            "img2": "panchakshara_mandala.jpg",
            "text_type_ta": "பஞ்சாக்ஷர ஸ்தோத்திரம் (Panchakshara)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Chant in calm, measured cadence, softly elongating 'namāḥ śivāya'.",
            "scholarly_h1": "Five Syllables & Five Elements",
            "scholarly_p1": (
                "Traditional Shaiva lore links Na (earth), Ma (water), Shi (fire), Va (air), and Ya (space)—reminding us "
                "that the entire physical world lives inside sacred order."
            ),
            "callout1": "Touch the floor gently in gratitude when waking up.",
            "scholarly_h2": "Indravajra / Upajati Clarity",
            "scholarly_p2": (
                "Each crisp dative ending (-āya) sounds like offering a single fresh flower at the altar."
            ),
            "callout2": "Chant slowly as if offering five flowers—one per syllable.",
            "activity": "Write 'न मः शि वा य' cleanly on a card and place it on your study desk for calm focus.",
            "parent_note": "Explain that 'namah' simply means 'not mine—I offer my ego in humility.'",
        },
        {
            "code": "2.6",
            "title_ta": "சிவ பஞ்சாக்ஷர ஸ்தோத்திரம் 2: மந்தாகினீ ஸலில (ம)",
            "title_en": "Shiva Panchakshara v2: Ma — Mandakini Salila",
            "original_lang": "sa",
            "original_script": (
                "मन्दाकिनीसलिलचन्दनचर्चिताय\n"
                "नन्दीश्वरप्रमथनाथमहेश्वराय ।\n"
                "मन्दारपुष्पबहुपुष्पसुपूजिताय\n"
                "तस्मै मकाराय नमः शिवाय ॥ २ ॥"
            ),
            "translit": (
                "mandākinīsalilacandanacarcitāya\n"
                "nandīśvarapramathanāthamaheśvarāya |\n"
                "mandārapuṣpabahupuṣpasupūjitāya\n"
                "tasmai makārāya namaḥ śivāya || 2 ||"
            ),
            "source": "Adi Shankaracharya — Sri Shiva Panchakshara Stotram, Verse 2",
            "padavurai": (
                "मन्दाकिनी-सलिल = sacred waters of the heavenly Ganga; चन्दन-चर्चिताय = anointed with cool sandalwood paste; "
                "नन्दीश्वर-प्रमथनाथ = Lord of Nandi and the attendants; मन्दारपुष्प-बहुपुष्प = worshipped with fragrant Mandara and many flowers; "
                "तस्मै मकाराय = to that syllable 'Ma' (water element)."
            ),
            "meaning_en": (
                "To the Lord bathed in the sacred waters of Ganga and anointed with cool sandalwood, "
                "master of Nandi and the attendants, adored with Mandara and countless fragrant flowers—"
                "to that syllable 'Ma', salutations to Shiva."
            ),
            "meaning_ta": (
                "கங்கை நீராலும் குளிர்ந்த சந்தனத்தாலும் அபிஷேகம் செய்யப்படுபவரும், நந்தீசர் முதலிய கணங்களின் நாதரும், "
                "மந்தாரம் முதலிய பல மலர்களால் பூஜிக்கப்படுபவருமான அந்த 'ம' கார எழுத்து வடிவான சிவபெருமானுக்கு வணக்கம்."
            ),
            "meaning_hi": (
                "जो मन्दाकिनी (गंगा) के जल और चन्दन से चर्चित हैं, नन्दीश्वर व प्रमथगणों के स्वामी हैं, और मन्दार आदि "
                "अनेक पुष्पों से पूजित हैं—उन 'म' कार स्वरूप भगवान शिव को नमस्कार है।"
            ),
            "meaning_te": (
                "మందాకినీ జలాలతో, చందనంతో అర్చింపబడేవాడు, నందీశ్వర ప్రమథనాథుడు, మందార పుష్పాది బహుపుష్పాలతో "
                "పూజింపబడే ఆ 'మ' కార స్వరూప శివునికి నమస్కారం."
            ),
            "exp1": (
                "The syllable 'Ma' honors water (jala)—coolness, adaptability, and purity. "
                "Like a river that nourishes every bank it touches, gentle speech refreshes family and friends."
            ),
            "exp2": (
                "Notice the lush devotional imagery: Ganga water, sandalwood, Mandara blossoms. "
                "Even if we live far from India without rare flowers, offering a glass of clean water with pure love carries the exact same meaning."
            ),
            "takeaway": "Adapt with kindness like flowing water, and keep the heart cool like sandalwood.",
            "story_title": "The Pure Offering of One Flower",
            "story_source": "Bhagavad Gita 9.26 Tradition",
            "story_p1": (
                "A poor villager worried that he could not afford silk garlands for the festival puja."
            ),
            "story_p2": (
                "His grandmother told him, 'Place one clean leaf, one flower, and a spoon of pure water with steady love—that is richer than gold.'"
            ),
            "story_moral": "Sincerity matters infinitely more than luxury in worship.",
            "story_q": "What element is linked to the syllable 'Ma'?",
            "img1": "dharma_04_garland_making_puja.jpg",
            "img2": "shiva_tripundram.jpg",
            "text_type_ta": "பஞ்சாக்ஷர ஸ்தோத்திரம் (Panchakshara)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Keep a gentle, flowing rhythm that mirrors river water on 'mandākinīsalila'.",
            "scholarly_h1": "Sacred Water in Daily Worship",
            "scholarly_p1": (
                "From Ganga to Kaveri, flowing water reminds practitioners to release yesterday's grudges and stay clear today."
            ),
            "callout1": "Hydrate thoughtfully and honor clean water as a sacred gift.",
            "scholarly_h2": "Nandi — Focused Attention",
            "scholarly_p2": (
                "Nandi sits forever gazing patiently at the sanctum, symbolizing steady one-pointed listening."
            ),
            "callout2": "Cultivate Nandi's calm patience when learning difficult verses.",
            "activity": "Offer a glass of water mindfully at the home altar or dinner table with quiet gratitude.",
            "parent_note": "Encourage children to care for local rivers, parks, and clean water conservation.",
        },
        {
            "code": "2.7",
            "title_ta": "சிவ பஞ்சாக்ஷர ஸ்தோத்திரம் 3–5: ஷி-வா-ய",
            "title_en": "Shiva Panchakshara v3–5: Shi-Va-Ya",
            "original_lang": "sa",
            "original_script": (
                "शिवाय गौरीवदनाब्जबृन्द-\n"
                "सूर्याय दक्षाध्वरनाशकाय ।\n"
                "श्रीनीलकण्ठाय वृषध्वजाय\n"
                "तस्मै शिकाराय नमः शिवाय ॥ ३ ॥\n\n"
                "वसिष्ठकुम्भोद्भवगौतमार्य-\n"
                "मुनीन्द्रदेवार्चितशेखराय ।\n"
                "चन्द्रार्कवैश्वानरलोचनाय\n"
                "तस्मै वकाराय नमः शिवाय ॥ ४ ॥\n\n"
                "यज्ञस्वरूपाय जटाधराय\n"
                "पिनाकहस्ताय सनातनाय ।\n"
                "दिव्याय देवाय दिगम्बराय\n"
                "तस्मै यकाराय नमः शिवाय ॥ ५ ॥"
            ),
            "translit": (
                "śivāya gaurīvadanābjabṛndasūryāya dakṣādhvaranāśakāya |\n"
                "śrīnīlakaṇṭhāya vṛṣadhvajāya tasmai śikārāya namaḥ śivāya || 3 ||\n\n"
                "vasiṣṭhakumbhodbhavagautamāryamunīndradevārcitaśekharāya |\n"
                "candrārkavaiśvānaralocanāya tasmai vakārāya namaḥ śivāya || 4 ||\n\n"
                "yajñasvarūpāya jaṭādharāya pinākahastāya sanātanāya |\n"
                "divyāya devāya digambarāya tasmai yakārāya namaḥ śivāya || 5 ||"
            ),
            "source": "Adi Shankaracharya — Sri Shiva Panchakshara Stotram, Verses 3–5",
            "padavurai": (
                "शिकाराय = to syllable 'Shi' (fire/transformation); गौरी-वदनाब्ज-सूर्याय = sun to Gauri's lotus face; "
                "वकाराय = to syllable 'Va' (air/grace); चन्द्रार्क-वैश्वानर-लोचनाय = whose three eyes are moon, sun, and fire; "
                "यकाराय = to syllable 'Ya' (space/soul); यज्ञस्वरूपाय = embodiment of selfless sacrifice; सनातनाय = eternal."
            ),
            "meaning_en": (
                "Salutations to 'Shi' (who brings radiance to Gauri, removes arrogant rituals, bears the blue throat and bull banner), "
                "to 'Va' (honored by sages Vasishtha, Agastya, and Gautama, with moon, sun, and fire as his eyes), and "
                "to 'Ya' (embodiment of selfless sacrifice, matted-haired, holding the Pinaka bow, eternal and radiant)."
            ),
            "meaning_ta": (
                "கௌரியின் முகத்தாமரைக்குச் சூரியனும், நீலகண்டனும், இடபக்கொடியோனுமான 'சி' காரத்திற்கும்; வசிஷ்டர், அகத்தியர், கௌதமர் போற்றும், "
                "சந்திர-சூரிய-அக்னி கண்களை உடைய 'வ' காரத்திற்கும்; வேள்வி வடிவான, சடைமுடி கொண்ட, பினாக வில்லேந்திய நித்திய 'ய' காரத்திற்கும் வணக்கம்."
            ),
            "meaning_hi": (
                "गौरी के मुखकमल के लिए सूर्य, नीलकंठ व वृषभध्वज 'शि' कार को नमस्कार; वसिष्ठ, अगस्त्य व गौतम मुनियों द्वारा पूजित, "
                "चन्द्र-सूर्य-अग्नि नेत्र वाले 'व' कार को नमस्कार; यज्ञस्वरूप, जटाधारी, पिनाकधारी सनातन 'य' कार को नमस्कार।"
            ),
            "meaning_te": (
                "గౌరీ ముఖపద్మానికి సూర్యుడు, నీలకంఠుడైన 'శి' కారానికి నమస్కారం; వసిష్ఠ, అగస్త్య, గౌతమాదులచే పూజింపబడే "
                "చంద్రసూర్యాగ్ని నేత్రుడు 'వ' కారానికి నమస్కారం; యజ్ఞస్వరూపుడు, జటాధరుడు, సనాతనుడైన 'య' కారానికి నమస్కారం."
            ),
            "exp1": (
                "Bringing 'Shi' (fire/clarity), 'Va' (air/grace), and 'Ya' (space/soul) together completes the sacred five-syllable temple of sound. "
                "Earth and water anchor us; fire, wind, and space lift us into clarity and vast compassion."
            ),
            "exp2": (
                "Notice the mention of 'Kumbhodbhava'—Sage Agastya—bridging the Himalayan tradition with the Tamil heritage of South India."
            ),
            "takeaway": "Together, Na-Ma-Shi-Va-Ya harmonize body, nature, wisdom, and selfless grace.",
            "story_title": "Five Lamps Lighting One Sanctum",
            "story_source": "Classical Shaiva Commentary",
            "story_p1": (
                "In a quiet stone sanctum, a teacher lit five small clay lamps in a row, naming them Na, Ma, Shi, Va, and Ya."
            ),
            "story_p2": (
                "As the flames steadied, the whole chamber glowed evenly. 'One syllable alone is beautiful,' she said; "
                "'all five together awaken the whole person.'"
            ),
            "story_moral": "Balanced living honors matter, mind, energy, grace, and awareness together.",
            "story_q": "Who are the three sages named in the 'Va' verse?",
            "img1": "panchakshara_mandala.jpg",
            "img2": "grade6_pancha_maha_yajna.jpg",
            "text_type_ta": "பஞ்சாக்ஷர ஸ்தோத்திரம் (Panchakshara)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Recite Verses 1–5 together continuously as a complete five-petal offering.",
            "scholarly_h1": "Sun, Moon, and Fire as Three Eyes",
            "scholarly_p1": (
                "Sun stands for clear reasoning, moon for cool empathy, and fire for transformative insight—all three united in balanced vision."
            ),
            "callout1": "Use reasoning, empathy, and courage together.",
            "scholarly_h2": "Yajna-Svarupa — Selfless Giving",
            "scholarly_p2": (
                "In the concluding syllable 'Ya', Shiva is called the very essence of selfless offering (yajna), echoing the Gita's teaching on karma yoga."
            ),
            "callout2": "Close Chapter 2 with a peaceful triple 'Om Shantih.'",
            "activity": "Chant the complete Shiva Panchakshara Stotram (Verses 1–5) once together this evening.",
            "parent_note": "Point out Sage Agastya's link to Tamil language and South Indian heritage.",
        },
    ],
    "3": [
        {
            "code": "3.1",
            "title_ta": "கனகதாரா ஸ்தோத்திரம் 1: அங்கம் ஹரேஃ புலக",
            "title_en": "Kanakadhara v1: Angam Hareh Pulaka",
            "original_lang": "sa",
            "original_script": (
                "अङ्गं हरेः पुलकभूषणमाश्रयन्ती\n"
                "भृङ्गाङ्गनेव मुकुलाभरणं तमालम् ।\n"
                "अङ्गीकृताखिलविभूतिरपाङ्गलीला\n"
                "माङ्गल्यदास्तु मम मङ्गलदेवतायाः ॥ १ ॥"
            ),
            "translit": (
                "aṅgaṁ hareḥ pulakabhūṣaṇamāśrayantī\n"
                "bhṛṅgāṅganeva mukulābharaṇaṁ tamālam |\n"
                "aṅgīkṛtākhilavibhūtirapāṅgalīlā\n"
                "māṅgalyadāstu mama maṅgaladevatāyāḥ || 1 ||"
            ),
            "source": "Adi Shankaracharya — Kanakadhara Stotram, Verse 1",
            "padavurai": (
                "अङ्गं हरेः = the form of Hari (Vishnu); पुलकभूषणम् = thrilled with joy; आश्रयन्ती = resting lovingly upon; "
                "भृङ्गाङ्गना इव = like a honeybee; तमालम् = dark Tamala tree in blossom; "
                "अपाङ्गलीला = graceful sidelong glance; माङ्गल्यदा अस्तु = may it grant auspiciousness; मङ्गलदेवतायाः = of the Goddess of auspiciousness (Lakshmi)."
            ),
            "meaning_en": (
                "Like a honeybee resting lovingly upon a blossoming dark Tamala tree, the graceful glance of Goddess Mahalakshmi—"
                "who is the source of all noble prosperity—rests upon the joyful form of Lord Hari. May that auspicious glance bless me with goodness."
            ),
            "meaning_ta": (
                "மலர் நிறைந்த கருந்தமால மரத்தைத் தேனீ அணைவது போல, மகிழ்ச்சி பொங்கும் திருமாலின் திருமேனியில் தங்கும் "
                "மங்கல தேவியான திருமகளின் கருணைக் கடைக்கண் பார்வை, எனக்கு எல்லா மங்கலங்களையும் அருளட்டும்."
            ),
            "meaning_hi": (
                "जैसे भ्रमरी खिले हुए तमाल वृक्ष का आश्रय लेती है, वैसे ही रोमांचित श्रीहरि के श्रीअंगों पर ठहरी हुई "
                "समस्त ऐश्वर्य की स्वामिनी माँ लक्ष्मी की कटाक्ष-लीला मेरे लिए मंगलदायिनी हो।"
            ),
            "meaning_te": (
                "పుష్పించిన తమాల వృక్షాన్ని ఆశ్రయించే తుమ్మెద వలె, శ్రీహరిపై నిలిచిన సమస్త ఐశ్వర్యప్రదాయిని "
                "మహాలక్ష్మి యొక్క కరుణా కటాక్షం నాకు సర్వమంగళాలను ప్రసాదించుగాక."
            ),
            "exp1": (
                "This hymn is famous for the shower of golden gooseberries (kanaka-dhara), yet its poetry is wonderfully gentle: "
                "it begins not with gold, but with mutual love and tenderness between Lakshmi and Narayana."
            ),
            "exp2": (
                "Notice the Vasantatilaka meter—light, graceful, and flowing like spring breeze across blossoms."
            ),
            "takeaway": "True abundance starts with a loving glance and an appreciative heart.",
            "story_title": "A Single Gooseberry Given With Love",
            "story_source": "Life of Adi Shankaracharya",
            "story_p1": (
                "During his morning bhiksha walk, young Shankara paused at the doorway of a very poor home. "
                "All the mother possessed was a single dried gooseberry (amla), yet she placed it in his bowl with tears of sincere joy."
            ),
            "story_p2": (
                "Deeply moved by her selfless generosity, Shankara composed the Kanakadhara Stotram on the spot, "
                "praying that prosperity bless her noble household."
            ),
            "story_moral": "Generosity is measured by the warmth of the heart, not the size of the gift.",
            "story_q": "What humble gift moved young Shankara to compose the Kanakadhara Stotram?",
            "img1": "agrarian_abundance.jpg",
            "img2": "dharma_04_feeding_hungry_guest.jpg",
            "text_type_ta": "லட்சுமி ஸ்தோத்திரம் (Lakshmi Stotra)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் — வசந்ததிலகா சந்தம்",
            "recit_note": "Keep a soft, smiling tone matching the spring-like Vasantatilaka meter.",
            "scholarly_h1": "Mangalya — Holistic Auspiciousness",
            "scholarly_p1": (
                "'Mangalya' means far more than money: health, harmony at home, wise friendships, and peaceful sleep."
            ),
            "callout1": "Thank your family today for one small kindness you usually overlook.",
            "scholarly_h2": "Tamala & Honeybee Imagery",
            "scholarly_p2": (
                "Sanskrit poets compare Vishnu's deep-blue radiance to the dark Tamala tree, and Lakshmi's devoted gaze to a humming bee drawn by nectar."
            ),
            "callout2": "Let gratitude draw good habits toward you like nectar.",
            "activity": "Give one small, sincere act of help or sharing today without expecting anything back.",
            "parent_note": "Share the gooseberry story whenever discussing charity (dana) with kids.",
        },
        {
            "code": "3.2",
            "title_ta": "கனகதாரா ஸ்தோத்திரம் 2: முக்தா முஹுர் விதததீ",
            "title_en": "Kanakadhara v2: Mugdha Muhur Vidhati",
            "original_lang": "sa",
            "original_script": (
                "मुग्धा मुहुर्विदधती वदने मुरारेः\n"
                "प्रेमत्रपाप्रणिहितानि गतागतानि ।\n"
                "माला दृशोर्मधुकरीव महोत्पले या\n"
                "सा मे श्रियं दिशतु सागरसम्भवायाः ॥ २ ॥"
            ),
            "translit": (
                "mugdhā muhurvidadhatī vadane murāreḥ\n"
                "prematrapāpraṇihitāni gatāgatāni |\n"
                "mālā dṛśormadhukarīva mahotpale yā\n"
                "sā me śriyaṁ diśatu sāgarasambhavāyāḥ || 2 ||"
            ),
            "source": "Adi Shankaracharya — Kanakadhara Stotram, Verse 2",
            "padavurai": (
                "मुग्धा = charmingly modest; मुहुः विदधती = again and again casting; वदने मुरारेः = upon the face of Murari (Vishnu); "
                "प्रेम-त्रपा = affectionate shyness; गतागतानि = gentle coming and going; "
                "माला दृशोः = garland of glances; महोत्पले = on a grand blue lotus; सागरसम्भवायाः = of the ocean-born Goddess."
            ),
            "meaning_en": (
                "May the garland of modest, affectionate glances of ocean-born Mahalakshmi—returning again and again "
                "to the lotus face of Lord Murari like a honeybee visiting a grand blue lotus—bestow auspicious grace (shri) upon me."
            ),
            "meaning_ta": (
                "கடல் மகளான திருமகளின் அன்பும் நாணமும் நிறைந்த திருப்பார்வைகள், நீலத் தாமரையில் தேனீ மீண்டும் மீண்டும் "
                "அமர்வது போல் திருமாலின் திருமுகத்தில் படிகின்றன; அந்தப் பார்வை எனக்குச் சிறந்த செல்வமும் அருளும் தரட்டும்."
            ),
            "meaning_hi": (
                "समुद्र-तनया माँ लक्ष्मी के प्रेम और लज्जा से भरे वे नेत्र-कटाक्ष, जो नीलकमल पर भ्रमरी के समान बार-बार "
                "भगवान मुरारि के मुख पर ठहरते हैं, मुझे शुभ श्री (समृद्धि) प्रदान करें।"
            ),
            "meaning_te": (
                "సముద్ర తనయ అయిన మహాలక్ష్మి ప్రేమ, బిడియంతో కూడిన చూపులు మహానీలకమలంపై తుమ్మెదలా మరలా మరలా "
                "శ్రీహరి ముఖంపై నిలుస్తున్నాయి; ఆ చూపులు నాకు శుభ శ్రేయస్సును ప్రసాదించుగాక."
            ),
            "exp1": (
                "This verse expands the word 'Shri': in Sanskrit, Shri means radiant dignity, beauty, gentle grace, and righteous prosperity."
            ),
            "exp2": (
                "Notice the quiet respect of 'prema-trapa'—affection joined with modesty. True confidence never needs to boast loudly."
            ),
            "takeaway": "Graceful modesty makes kindness and talent shine even brighter.",
            "story_title": "The Quiet Student Who Helped Everyone",
            "story_source": "Everyday Dharma Vignette",
            "story_p1": (
                "Ananya rarely bragged about her grades, yet whenever a classmate struggled with geometry, she sat patiently explaining until they smiled."
            ),
            "story_p2": (
                "At the end of the year, teachers praised her not just for high scores, but for the dignity and warmth she brought to the whole room."
            ),
            "story_moral": "Humility turns intelligence into true grace ('Shri').",
            "story_q": "What does the Sanskrit word 'Shri' mean beyond material wealth?",
            "img1": "dharma_02_kolam_courtyard_sanctity.jpg",
            "img2": "agrarian_abundance.jpg",
            "text_type_ta": "லட்சுமி ஸ்தோத்திரம் (Lakshmi Stotra)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Allow gentle breathing after 'mahotpale yā' before closing the line.",
            "scholarly_h1": "Sagara-Sambhava — Born of the Churning Ocean",
            "scholarly_p1": (
                "The ocean symbolizes our vast mind; when churned with steady effort and patience, noble qualities (Shri) naturally rise."
            ),
            "callout1": "Consistent effort brings steady grace.",
            "scholarly_h2": "Poetic Symmetry",
            "scholarly_p2": (
                "Repeated 'm' sounds ('mugdhā muhur... madhukarīva mahotpale') create a soothing musical lull."
            ),
            "callout2": "Notice how Sanskrit sounds echo their calm mood.",
            "activity": "Compliment one classmate or family member sincerely on their quiet kindness today.",
            "parent_note": "Encourage kids to notice inner grace as much as visible trophies.",
        },
        {
            "code": "3.3",
            "title_ta": "கனகதாரா ஸ்தோத்திரம் 3: ஆமீலிதாக்ஷமதிகம்ய",
            "title_en": "Kanakadhara v3: Amiladaksha Madhigamya",
            "original_lang": "sa",
            "original_script": (
                "आमीलिताक्षमधिगम्य मुदा मुकुन्दम्-\n"
                "आनन्दकन्दमनिमेषमनङ्गतन्त्रम् ।\n"
                "आकेकरस्थितकनीनिकपक्ष्मनेत्रं\n"
                "भूत्यै भवेन्मम भुजङ्गशयाङ्गनायाः ॥ ३ ॥"
            ),
            "translit": (
                "āmīlitākṣamadhigamya mudā mukundam\n"
                "ānandakandamanimeṣamanaṅgatantram |\n"
                "ākekarasthitakanīnikapakṣmanetraṁ\n"
                "bhūtyai bhavenmama bhujaṅgaśayāṅganāyāḥ || 3 ||"
            ),
            "source": "Adi Shankaracharya — Kanakadhara Stotram, Verse 3",
            "padavurai": (
                "आमीलिताक्षम् = with eyes gently half-closed in bliss; मुदा = with joy; मुकुन्दम् = Lord Mukunda (giver of liberation); "
                "आनन्दकन्दम् = root-spring of joy; भूत्यै भवेत् = may it be for my welfare/prosperity; "
                "भुजङ्गशयाङ्गनायाः = of the consort of Him who reclines on the serpent Adishesha."
            ),
            "meaning_en": (
                "May the tender, half-closed joyful glance of Goddess Mahalakshmi—consort of Lord Mukunda who reclines peacefully "
                "on Adishesha and is the very root-spring of bliss—bring wholesome welfare and abundance into my life."
            ),
            "meaning_ta": (
                "ஆதிசேஷனில் அமைதியாகப் பள்ளிகொண்ட ஆனந்த ஊற்றான முகுந்தனை மகிழ்ச்சியுடன் காணும், பாதி மூடிய "
                "திருமகளின் கருணை விழிகள் எனக்கு எல்லா நலன்களையும் வளத்தையும் அருளட்டும்."
            ),
            "meaning_hi": (
                "शेषनाग पर शयन करने वाले आनन्दकन्द मुकुन्द को देखकर आनन्द से अधखुले व स्नेहपूर्ण हुए माँ लक्ष्मी के वे नेत्र "
                "मेरी समृद्धि और कल्याण के हेतु बनें।"
            ),
            "meaning_te": (
                "ఆదిశేషునిపై శయనించే ఆనందకందుడైన ముకుందుని చూసి ఆనందంతో కూడిన మహాలక్ష్మి కటాక్ష నేత్రం "
                "నా శ్రేయస్సుకూ, ఐశ్వర్యానికీ కారణమవుగాక."
            ),
            "exp1": (
                "Notice the phrase 'ananda-kandam'—the root of joy. Just as a healthy root keeps a tree green through every season, "
                "inner contentment keeps a household resilient through ups and downs."
            ),
            "exp2": (
                "The verse asks for 'bhuti'—true wellbeing that uplifts family, community, and future generations."
            ),
            "takeaway": "Outer prosperity lasts when rooted in calm joy ('ananda-kanda').",
            "story_title": "The Banyan Root Beneath the Stone",
            "story_source": "Nature Reflection",
            "story_p1": (
                "During a dry summer, small garden annuals wilted quickly, while the old courtyard tree remained lush and shady."
            ),
            "story_p2": (
                "Its strength came from deep hidden roots drinking quiet groundwater—just like a family rooted in gratitude and dharma."
            ),
            "story_moral": "Deep roots sustain lasting peace through every season.",
            "story_q": "What does 'ananda-kanda' mean in Verse 3?",
            "img1": "harvesting_family_dharma.jpg",
            "img2": "dharma_06_cow_veneration_kamadhenu.jpg",
            "text_type_ta": "லட்சுமி ஸ்தோத்திரம் (Lakshmi Stotra)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Break gently at 'mudā mukundam' and 'ananga-tantram' for smooth flow.",
            "scholarly_h1": "Adishesha — The Calm Remainder",
            "scholarly_p1": (
                "'Shesha' means what remains serene when storms subside. Resting peacefully on Shesha symbolizes steadiness amid change."
            ),
            "callout1": "Practice calm poise even on busy weekdays.",
            "scholarly_h2": "Bhuti — Wholesome Flourishing",
            "scholarly_p2": (
                "Across Vedic hymns, bhuti includes courage, learning, good health, and ethical wealth shared with others."
            ),
            "callout2": "Prosperity grows sweeter when shared.",
            "activity": "Do a quick family gratitude round at dinner: each person names one root blessing they appreciate.",
            "parent_note": "Link 'bhuti' to saving, sharing, and spending thoughtfully.",
        },
        {
            "code": "3.4",
            "title_ta": "மகாலட்சுமி அஷ்டகம் 1: நமஸ்தேஸ்து மஹாமாயே",
            "title_en": "Mahalakshmi v1: Namastestu Mahamaye",
            "original_lang": "sa",
            "original_script": (
                "नमस्तेऽस्तु महामाये श्रीपीठे सुरपूजिते ।\n"
                "शङ्खचक्रगदाहस्ते महालक्ष्मि नमोऽस्तु ते ॥ १ ॥"
            ),
            "translit": (
                "namaste'stu mahāmāye śrīpīṭhe surapūjite |\n"
                "śaṅkhacakragadāhaste mahālakṣmi namo'stu te || 1 ||"
            ),
            "source": "Padma Purana (Indra Kruta) — Sri Mahalakshmi Ashtakam, Verse 1",
            "padavurai": (
                "नमस्ते अस्तु = salutations be unto You; महामाये = O great creative power; श्रीपीठे = enthroned in sacred radiance; "
                "सुरपूजिते = worshipped by celestials; शङ्ख-चक्र-गदा-हस्ते = holding conch, discus, and mace; महालक्ष्मि नमोऽस्तु ते = O Mahalakshmi, salutations to You."
            ),
            "meaning_en": (
                "Salutations to You, O Mahamaya, seated on the throne of auspiciousness and adored by the celestials; "
                "holding the conch, discus, and mace—O Goddess Mahalakshmi, my reverent salutations to You."
            ),
            "meaning_ta": (
                "மங்களப் பீடத்தில் வீற்றிருந்து தேவர்களால் பூஜிக்கப்படும் மஹாமாயையே! சங்கு, சக்கரம், கதை ஆகியவற்றைக் "
                "கைகளில் ஏந்திய மஹாலட்சுமி தாயே! உமக்குப் பணிவான வணக்கங்கள்."
            ),
            "meaning_hi": (
                "श्रीपीठ पर विराजमान, देवताओं द्वारा पूजित हे महामाये! शंख, चक्र और गदा धारण करने वाली "
                "हे महालक्ष्मी! आपको मेरा बारम्बार नमस्कार है।"
            ),
            "meaning_te": (
                "శ్రీపీఠంపై అధిష్ఠించి దేవతలచే పూజింపబడే ఓ మహామాయా! శంఖ, చక్ర, గదా ధారిణీ "
                "ఓ మహాలక్ష్మీ! నీకు నా నమస్కారములు."
            ),
            "exp1": (
                "Easy to memorize in short Anushtubh meter, Mahalakshmi Ashtakam is chanted by families worldwide every Friday evening. "
                "Notice the three emblems: conch (clear sacred sound), discus (alert focus), and mace (firm ethical courage)."
            ),
            "exp2": (
                "The Goddess of abundance holds protective emblems because real prosperity must always be guarded by clarity and fairness."
            ),
            "takeaway": "Prosperity shines brightest when paired with clarity, focus, and courage.",
            "story_title": "Indra's Prayer of Humility",
            "story_source": "Padma Purana",
            "story_p1": (
                "Once, forgetting humility, Indra lost his harmony and splendor. Realizing his pride, he bowed deeply "
                "and chanted this simple eight-verse prayer to Goddess Mahalakshmi."
            ),
            "story_p2": (
                "Touched by his sincerity, the Goddess returned—reminding him that gratitude invites grace, while arrogance drives it away."
            ),
            "story_moral": "Gratitude keeps blessings close; pride pushes them away.",
            "story_q": "What three emblems are named in Mahalakshmi's hands in Verse 1?",
            "img1": "dharma_02_kolam_courtyard_sanctity.jpg",
            "img2": "dharma_06_cow_veneration_kamadhenu.jpg",
            "text_type_ta": "அஷ்டகம் (Ashtakam)",
            "tradition_ta": "பத்ம புராணம் — இந்திர கிருதம்",
            "recit_note": "Ideal Friday lamp-lighting chant; crisp, warm, and unhurried.",
            "scholarly_h1": "Three Symbolic Emblems",
            "scholarly_p1": (
                "Conch (shankha) awakens inner alertness, discus (chakra) cuts through confusion, and mace (gada) stands for ethical discipline."
            ),
            "callout1": "Clear study habits protect future wellbeing.",
            "scholarly_h2": "Friday Evening Tradition",
            "scholarly_p2": (
                "Many NRI households recite these verses together on Fridays after lighting a small ghee or sesame oil lamp."
            ),
            "callout2": "Keep the refrain warm and steady.",
            "activity": "Draw a neat lotus or simple kolam pattern on paper to honor beauty and welcome at home.",
            "parent_note": "Keep a consistent 5-minute Friday evening chanting tradition at home.",
        },
        {
            "code": "3.5",
            "title_ta": "மகாலட்சுமி அஷ்டகம் 2: நமஸ்தே கருடாரூடே",
            "title_en": "Mahalakshmi v2: Namaste Garudarudhe",
            "original_lang": "sa",
            "original_script": (
                "नमस्ते गरुडारूढे कोलासुरभयङ्करि ।\n"
                "सर्वपापहरे देवि महालक्ष्मि नमोऽस्तु ते ॥ २ ॥"
            ),
            "translit": (
                "namaste garuḍārūḍhe kolāsurabhayaṅkari |\n"
                "sarvapāpahare devi mahālakṣmi namo'stu te || 2 ||"
            ),
            "source": "Padma Purana — Sri Mahalakshmi Ashtakam, Verse 2",
            "padavurai": (
                "गरुडारूढे = mounted upon swift Garuda; कोलासुरभयङ्करि = fearless vanquisher of the ego-demon Kola; "
                "सर्वपापहरे = remover of all impurities and regrets; देवि = radiant Goddess; महालक्ष्मि नमोऽस्तु ते = salutations to You."
            ),
            "meaning_en": (
                "Salutations to You who ride upon swift Garuda, formidable remover of negative forces like Kolasura, "
                "O radiant Goddess who dissolves all impurities and missteps—salutations to You, Mahalakshmi."
            ),
            "meaning_ta": (
                "கருட வாகனத்தில் எழுந்தருளித் தீய கோலாசுரனை அழிப்பவளே! எல்லாத் தவறுகளையும் மாசுகளையும் "
                "நீக்கி அருளும் தேவியான மஹாலட்சுமியே! உமக்கு வணக்கங்கள்."
            ),
            "meaning_hi": (
                "गरुड़ पर आरूढ़, कोलासुर जैसे अहंकार का नाश करने वाली और समस्त पाप-दोषों को हरने वाली "
                "हे देवी महालक्ष्मी! आपको मेरा नमस्कार है।"
            ),
            "meaning_te": (
                "గరుడవాహనంపై అధిష్ఠించిన, కోలాసుర సంహారిణి, సమస్త పాపాలను తొలగించే ఓ దేవీ "
                "మహాలక్ష్మీ! నీకు నా నమస్కారములు."
            ),
            "exp1": (
                "Garuda symbolizes swift, soaring focus—rising cleanly above petty distractions. "
                "Overcoming 'Kolasura' represents letting go of stubborn bad habits that cloud judgment."
            ),
            "exp2": (
                "Calling on 'sarva-papa-hare' invites a fresh start: past mistakes can be corrected through honest learning and sincere prayer."
            ),
            "takeaway": "Soar above distractions like Garuda and embrace a clean, honest fresh start.",
            "story_title": "The Eagle Above the Dust Storm",
            "story_source": "Classical Parable",
            "story_p1": (
                "When a swirling dust storm swept across a valley, small birds darted anxiously low to the ground."
            ),
            "story_p2": (
                "An eagle simply caught a warm breeze and climbed above the clouds into crisp blue sunlight."
            ),
            "story_moral": "Focused values lift you above everyday distractions.",
            "story_q": "What does Garuda symbolize in this verse?",
            "img1": "dharma_04_garland_making_puja.jpg",
            "img2": "dharma_18_forgiveness_resolving_dispute.jpg",
            "text_type_ta": "அஷ்டகம் (Ashtakam)",
            "tradition_ta": "பத்ம புராணம் — இந்திர கிருதம்",
            "recit_note": "Recite briskly and clearly, especially the compound 'garuḍārūḍhe'.",
            "scholarly_h1": "Overcoming Inner Obstacles",
            "scholarly_p1": (
                "Purana stories of defeating asuras always mirror overcoming inner inertia, greed, and carelessness."
            ),
            "callout1": "Apologizing cleanly clears the slate.",
            "scholarly_h2": "Veda Wings of Garuda",
            "scholarly_p2": (
                "In Vedic imagery, Garuda's wings symbolize sacred rhythm and truthful inquiry carrying the soul upward."
            ),
            "callout2": "Keep posture upright and breathing steady while chanting.",
            "activity": "Choose one small bad habit (like delaying homework) and replace it with a 2-minute swift start today.",
            "parent_note": "Encourage kids to see mistakes as correctable lessons rather than permanent flaws.",
        },
        {
            "code": "3.6",
            "title_ta": "மகாலட்சுமி அஷ்டகம் 3: ஸர்வஜ்ஞே ஸர்வவரதே",
            "title_en": "Mahalakshmi v3: Sarvajne Sarva Varade",
            "original_lang": "sa",
            "original_script": (
                "सर्वज्ञे सर्ववरदे सर्वदुष्टभयङ्करि ।\n"
                "सर्वदुःखहरे देवि महालक्ष्मि नमोऽस्तु ते ॥ ३ ॥"
            ),
            "translit": (
                "sarvajñe sarvavarade sarvaduṣṭabhayaṅkari |\n"
                "sarvaduḥkhahare devi mahālakṣmi namo'stu te || 3 ||"
            ),
            "source": "Padma Purana — Sri Mahalakshmi Ashtakam, Verse 3",
            "padavurai": (
                "सर्वज्ञे = all-knowing wisdom; सर्ववरदे = bestower of every wholesome boon; "
                "सर्वदुष्टभयङ्करि = who protects from all harm; सर्वदुःखहरे = remover of all sorrow; "
                "देवि महालक्ष्मि नमोऽस्तु ते = salutations to You, O Mahalakshmi."
            ),
            "meaning_en": (
                "O all-knowing Goddess, giver of all righteous blessings, protector against all wrongdoing, "
                "and tender remover of all sorrow—O Mahalakshmi, my salutations to You."
            ),
            "meaning_ta": (
                "எல்லாம் அறிந்தவளே! அனைத்து நல்வரங்களையும் அருள்பவளே! தீமையைத் தடுத்து அனைத்துத் துன்பங்களையும் "
                "நீக்கும் மஹாலட்சுமித் தாயே! உமக்குப் பணிவான வணக்கங்கள்."
            ),
            "meaning_hi": (
                "हे सर्वज्ञा, सब शुभ वर देने वाली, समस्त दुष्टता से रक्षा करने वाली और सब दुःखों को हरने वाली "
                "देवी महालक्ष्मी! आपको नमस्कार है।"
            ),
            "meaning_te": (
                "సర్వజ్ఞురాలవు, సర్వవరప్రదాయిని, దుష్టశక్తుల నివారిణి, సర్వదుఃఖాలను హరించే "
                "ఓ దేవీ మహాలక్ష్మీ! నీకు నా నమస్కారములు."
            ),
            "exp1": (
                "Notice the fourfold 'sarva' (all): all-knowing, all-blessing, all-protecting, all-comforting. "
                "This comforts anxious minds when facing big exams, moves abroad, or family transitions."
            ),
            "exp2": (
                "Asking for relief from sorrow reminds us to also become gentle comforters to friends in need."
            ),
            "takeaway": "Wisdom watches over you with care—so share that comfort with others too.",
            "story_title": "A Warm Message Across Time Zones",
            "story_source": "Global NRI Family Story",
            "story_p1": (
                "When a grandmother felt lonely after her family moved overseas, her granddaughter started sending one tiny voice note "
                "every Friday chanting this verse."
            ),
            "story_p2": (
                "Those thirty seconds of familiar melody dissolved miles of distance and filled both homes with smiles."
            ),
            "story_moral": "Shared prayer bridges oceans and lifts sorrow.",
            "story_q": "What four 'sarva' qualities describe Mahalakshmi in Verse 3?",
            "img1": "dharma_07_family_evening_thevaram.jpg",
            "img2": "dharma_10_elderly_parent_loving_care.jpg",
            "text_type_ta": "அஷ்டகம் (Ashtakam)",
            "tradition_ta": "பத்ம புராணம் — இந்திர கிருதம்",
            "recit_note": "Keep a warm, comforting rhythm across all four 'sarva-' phrases.",
            "scholarly_h1": "Anaphora — Poetic Repetition",
            "scholarly_p1": (
                "Repeating 'sarva' builds quiet confidence and makes the verse effortless for children and elders alike to remember."
            ),
            "callout1": "Share a 30-second voice note chant with grandparents.",
            "scholarly_h2": "Knowledge Before Boons",
            "scholarly_p2": (
                "'Sarvajne' (all-knowing) comes before 'sarvavarade' (boon-giver)—showing that true blessings always follow wisdom."
            ),
            "callout2": "Ask for wisdom first, and right choices follow.",
            "activity": "Send a short voice recording of Verse 3 to a grandparent, aunt, or uncle today.",
            "parent_note": "Let children feel the warmth of staying connected with extended family through chants.",
        },
        {
            "code": "3.7",
            "title_ta": "மகாலட்சுமி பலஸ்ருதி: பத்மாஸனஸ்திதே தேவி",
            "title_en": "Mahalakshmi Phalasruti: Padmasanasthite Devi",
            "original_lang": "sa",
            "original_script": (
                "पद्मासनस्थिते देवि परब्रह्मस्वरूपिणि ।\n"
                "परमेशि जगन्मातर्महालक्ष्मि नमोऽस्तु ते ॥ ८ ॥"
            ),
            "translit": (
                "padmāsanasthite devi parabrahmasvarūpiṇi |\n"
                "parameśi jaganmātarmahālakṣmi namo'stu te || 8 ||"
            ),
            "source": "Padma Purana — Sri Mahalakshmi Ashtakam, Verse 8",
            "padavurai": (
                "पद्मासनस्थिते = seated gracefully upon the lotus; परब्रह्मस्वरूपिणि = whose nature is the supreme Absolute; "
                "परमेशि = supreme sovereign; जगन्मातः = Mother of the entire universe; महालक्ष्मि नमोऽस्तु ते = salutations to You."
            ),
            "meaning_en": (
                "O Goddess seated upon the pure lotus, embodiment of supreme Brahman, sovereign ruler and loving Mother of the universe—"
                "O Mahalakshmi, my reverent salutations to You."
            ),
            "meaning_ta": (
                "தூய தாமரை மலரில் வீற்றிருப்பவளே! பரப்பிரம்ம வடிவானவளே! பரமேஸ்வரியே! அனைத்து உலகங்களுக்கும் தாயே! "
                "மஹாலட்சுமியே! உமக்குப் பணிவான வணக்கங்கள்."
            ),
            "meaning_hi": (
                "कमलासन पर विराजमान, परब्रह्म स्वरूपिणी, परमेश्वरी और जगत् की जननी हे देवी महालक्ष्मी! "
                "आपको मेरा बारम्बार नमस्कार है।"
            ),
            "meaning_te": (
                "పద్మాసనంపై అధిష్ఠించిన, పరబ్రహ్మ స్వరూపిణి, పరమేశ్వరి, జగన్మాత అయిన "
                "ఓ దేవీ మహాలక్ష్మీ! నీకు నా నమస్కారములు."
            ),
            "exp1": (
                "A lotus grows out of muddy water yet unfolds spotless petals untouched by mud. "
                "So too, families living in a busy global world can remain clean in ethics, calm in mind, and warm in spirit."
            ),
            "exp2": (
                "Calling Mahalakshmi 'Jaganmata' (Mother of all) expands our circle of care from one house to the whole planet."
            ),
            "takeaway": "Stay unstained like a lotus petal—rooted in the world, yet pure and bright.",
            "story_title": "Unstained in the Lotus Pond",
            "story_source": "Classical Indian Symbolism",
            "story_p1": (
                "A droplet of rainwater landed on a fresh lotus leaf and rolled cleanly like a tiny silver pearl without wetting the leaf."
            ),
            "story_p2": (
                "A teacher smiled: 'Let stress and gossip roll off your mind just like that water pearl.'"
            ),
            "story_moral": "Purity and calmness flourish even inside busy surroundings.",
            "story_q": "Why is the lotus chosen as Mahalakshmi's sacred seat?",
            "img1": "dharma_08_satvik_food_preparation.jpg",
            "img2": "dharma_02_kolam_courtyard_sanctity.jpg",
            "text_type_ta": "அஷ்டகம் (நிறைவு ஸ்லோகம்)",
            "tradition_ta": "பத்ம புராணம் — இந்திர கிருதம்",
            "recit_note": "Slow down softly on 'jaganmātarmahālakṣmi namo'stu te' to conclude peacefully.",
            "scholarly_h1": "Lakshmi as Parabrahma-Svarupini",
            "scholarly_p1": (
                "The closing verse reveals that Lakshmi is not merely a giver of coins—she is the living light of supreme consciousness itself."
            ),
            "callout1": "Honor both inner wisdom and outer responsibility.",
            "scholarly_h2": "Jaganmata — Planetary Care",
            "scholarly_p2": (
                "Respecting the Mother of the universe naturally leads to eco-friendly living and kindness to creatures."
            ),
            "callout2": "Close with a moment of quiet thanks.",
            "activity": "Chant Verses 1–3 and 8 together on Friday evening as a family lamp prayer.",
            "parent_note": "Reflect on one way your family shares blessings beyond your own home.",
        },
    ],
    "4": [
        {
            "code": "4.1",
            "title_ta": "சிவபுராணம்: நமச்சிவாய வாழ்க",
            "title_en": "Sivapuranam: Namachivaya Vaazhga",
            "original_lang": "ta",
            "original_script": (
                "நமச்சிவாய வாஅழ்க நாதன் தாள் வாழ்க\n"
                "இமைப்பொழுதும் என் நெஞ்சில் நீங்காதான் தாள் வாழ்க\n"
                "கோகழி ஆண்ட குருமணிதன் தாள் வாழ்க\n"
                "ஆகமம் ஆகிநின்று அண்ணிப்பான் தாள் வாழ்க\n"
                "ஏகன் அநேகன் இறைவன் அடிவாழ்க"
            ),
            "translit": (
                "namachivāya vāazhga nāthan tāḷ vāzhga\n"
                "imaippozhudhum en neñjil nīṅgādhān tāḷ vāzhga\n"
                "kōkazhi āṇḍa gurumaṇidhan tāḷ vāzhga\n"
                "āgamam āginiṉṟu aṇṇippān tāḷ vāzhga\n"
                "ēgan anēgan iṟaivan aḍivāzhga"
            ),
            "source": "Manikkavasagar — Thiruvasagam, Sivapuranam (Lines 1–5)",
            "padavurai": (
                "நமச்சிவாய வாழ்க = hail the five syllables Namachivaya; நாதன் தாள் = sacred feet of the Lord; "
                "இமைப்பொழுதும் = even for the blink of an eye; கோகழி = Thirupperundurai; குருமணி = precious gem-like Guru; "
                "ஆகமம் ஆகிநின்று அண்ணிப்பான் = standing sweetly near as sacred Agamic truth; ஏகன் அநேகன் = the One who appears as Many."
            ),
            "meaning_en": (
                "Hail the sacred five syllables Namachivaya! Hail the feet of the Lord who never leaves my heart "
                "even for the blink of an eye! Hail the precious Guru who ruled Thirupperundurai! Hail the One who draws sweetly "
                "near through sacred scripture! Hail the One who shines as the Many!"
            ),
            "meaning_ta": (
                "திருவைந்தெழுத்தான நமச்சிவாயம் வாழ்க! தலைவனின் திருவடிகள் வாழ்க! ஒரு கண் இமைக்கும் நேரமும் என் நெஞ்சை விட்டு "
                "நீங்காத பெருமானின் திருவடிகள் வாழ்க! திருப்பெருந்துறையில் ஆண்ட குருமணியும், ஆகமமாகி இனிப்பவனும், "
                "ஒன்றாயும் பலவாயும் திகழும் இறைவனின் திருவடிகள் வாழ்க!"
            ),
            "meaning_hi": (
                "पवित्र पंचाक्षर 'नमः शिवाय' की जय हो! उन नाथ के श्रीचरणों की जय हो जो पलक झपकने भर भी मेरे हृदय से "
                "दूर नहीं होते! तिरुपेरुन्दुरै के गुरुमणि, आगम स्वरूप मधुर प्रभु और एक होकर भी अनेक दिखने वाले ईश्वर के चरणों की जय हो!"
            ),
            "meaning_te": (
                "పవిత్ర పంచాక్షరం 'నమశ్శివాయ' వర్ధిల్లుగాక! కనురెప్ప పాటు కూడా నా హృదయాన్ని వీడని నాథుని పాదాలు వర్ధిల్లుగాక! "
                "తిరుప్పెరుందురై గురుమణి, ఆగమ స్వరూపుడు, ఏకుడై అనేకుడై వెలిగే భగవంతుని పాదాలు వర్ధిల్లుగాక!"
            ),
            "exp1": (
                "Sivapuranam opens Manikkavasagar's Thiruvasagam with a gentle cascade of blessings ('vaazhga'). "
                "Notice how the poet celebrates 'Egan Anegan'—the One truth that manifests lovingly across infinite forms."
            ),
            "exp2": (
                "Chanting this opening in Tamil connects NRI households directly to centuries of Tamil temple heritage."
            ),
            "takeaway": "What is truly sacred never leaves the heart—even for the blink of an eye.",
            "story_title": "The Minister Who Found His Guru Under a Kurundha Tree",
            "story_source": "Thiruvilaiyadal Puranam / Periya Puranam Tradition",
            "story_p1": (
                "Manikkavasagar, a wise prime minister sent to buy royal horses, heard rhythmic Vedic chanting drifting from a grove in Thirupperundurai."
            ),
            "story_p2": (
                "Under a flowering Kurundha tree sat a serene Guru. One gracious glance transformed the minister into the poet whose hymns still melt hearts."
            ),
            "story_moral": "One moment of sincere humility can open a lifetime of wisdom.",
            "story_q": "What does the phrase 'Egan Anegan' mean?",
            "img1": "grade5_manikkavasagar_thiruvasagam.jpg",
            "img2": "grade10_manikkavasagar_horses_miracle.jpg",
            "text_type_ta": "திருவாசகம் — சிவபுராணம்",
            "tradition_ta": "எட்டாம் திருமுறை — மாணிக்கவாசகர்",
            "recit_note": "Chant gently in flowing Kali-venba cadence, keeping 'vaazhga' warm and steady.",
            "scholarly_h1": "Egan Anegan — Unity in Diversity",
            "scholarly_p1": (
                "Tamil Saiva philosophy sums up the cosmos in two luminous words: One (Egan) in essence, Many (Anegan) in loving expression."
            ),
            "callout1": "Always pronounce 'ழ' (zh) cleanly in 'வாழ்க' and 'கோகழி'.",
            "scholarly_h2": "Opening With Blessing",
            "scholarly_p2": (
                "Before asking for anything, Tamil hymns begin by celebrating goodness ('vaazhga')."
            ),
            "callout2": "Start your day by wishing goodness for everyone.",
            "activity": "Recite these 5 lines aloud cleanly twice, paying special attention to the Tamil 'ழ' sound.",
            "parent_note": "Share how Thiruvasagam is celebrated with the proverb 'Thiruvasagathukku urugaar oru vaasagathukkum urugaar.'",
        },
        {
            "code": "4.2",
            "title_ta": "சிவபுராணம்: இமைப்பொழுதும் என் நெஞ்சில்",
            "title_en": "Sivapuranam: Imai Pozhudhum",
            "original_lang": "ta",
            "original_script": (
                "வேகம் கெடுத்தாண்ட வேந்தன் அடிவெல்க\n"
                "பிறப்பறுக்கும் பிஞ்ஞகன்தன் பெய்கழல்கள் வெல்க\n"
                "புறந்தார்க்குச் சேயோன் தன் பூங்கழல்கள் வெல்க\n"
                "கரங்குவிவார் உள்மகிழும் கோன்கழல்கள் வெல்க\n"
                "சிரம்குவிவார் ஓங்குவிக்கும் சீரோன் கழல் வெல்க"
            ),
            "translit": (
                "vēgam keḍuttāṇḍa vēndhan aḍivelga\n"
                "piṟappaṟukkum piññagandhan peykazhalgaḷ velga\n"
                "puṟandhārkkuch chēyōn than pūṅgazhalgaḷ velga\n"
                "karaṅguvivār uḷmagizhum kōṅkazhalgaḷ velga\n"
                "siraṅguvivār ōṅguvikkum sīrōn kazhal velga"
            ),
            "source": "Manikkavasagar — Thiruvasagam, Sivapuranam (Lines 6–10)",
            "padavurai": (
                "வேகம் கெடுத்தாண்ட = who calmed restless agitation and accepted me; வேந்தன் = sovereign King; "
                "பிஞ்ஞகன் = crested Lord; புறந்தார்க்குச் சேயோன் = distant to those who turn away; "
                "கரங்குவிவார் = those who fold their hands in humility; சிரம்குவிவார் ஓங்குவிக்கும் = who lifts up those who bow."
            ),
            "meaning_en": (
                "Victory to the feet of the King who calmed my restless agitation and made me His! "
                "Victory to the Lord who snaps the cycle of sorrow! Distant to the indifferent, He rejoices in the heart "
                "of those who join their palms in humility, and lifts high those who bow with sincerity."
            ),
            "meaning_ta": (
                "மனத்தின் கொந்தளிப்பையும் வேகத்தையும் தணித்து என்னை ஆட்கொண்ட அரசின் திருவடிகள் வெல்க! "
                "பிறவிப்பிணியை அறுப்பவனின் கழல்கள் வெல்க! கைகூப்புவோர் உள்ளத்தில் மகிழ்ந்து, "
                "தலைவணங்குவோரை உயர்த்தும் சீரோனின் திருவடி வெல்க!"
            ),
            "meaning_hi": (
                "मन की चंचलता को शांत कर मुझे अपनाने वाले राजा के श्रीचरणों की जय! "
                "हाथ जोड़ने वालों के हृदय में हर्षित होने वाले और विनम्रता से झुकने वालों को ऊँचा उठाने वाले प्रभु के चरण विजयी हों!"
            ),
            "meaning_te": (
                "మనస్సు యొక్క ఆవేశాన్ని అణచి నన్ను స్వీకరించిన రాజు పాదాలు జయించుగాక! "
                "నమస్కరించే వారి హృదయంలో ఆనందించే, వినయంతో వంగేవారిని ఉన్నతులను చేసే ప్రభువు పాదాలు జయించుగాక!"
            ),
            "exp1": (
                "Here the blessings blossom into 'velga' (may goodness triumph). The first triumph is 'vegam keduthanda'—"
                "calming the frantic speed and restlessness of the mind."
            ),
            "exp2": (
                "What a timely line for modern global life! When we fold our palms in quiet humility ('karanguvivaar'), "
                "the heart grows spacious and lifted."
            ),
            "takeaway": "Humility does not shrink you—it lifts you higher ('siranguvivaar onguvikkum').",
            "story_title": "The Heavy Branch Bows Low",
            "story_source": "Tamil Moral Tradition",
            "story_p1": (
                "A proud young sapling stood stiffly mocking a mango tree whose branches bent toward the earth."
            ),
            "story_p2": (
                "When autumn came, villagers gathered sweet fruit from the bowed branches—learning that true greatness bows gracefully."
            ),
            "story_moral": "Genuine humility bears the sweetest fruit.",
            "story_q": "What is the first victory praised in these lines of Sivapuranam?",
            "img1": "universal_anjali_prayer.jpg",
            "img2": "grade5_manikkavasagar_thiruvasagam.jpg",
            "text_type_ta": "திருவாசகம் — சிவபுராணம்",
            "tradition_ta": "எட்டாம் திருமுறை — மாணிக்கவாசகர்",
            "recit_note": "Keep a bright, uplifting stress on each closing 'velga'.",
            "scholarly_h1": "Anjali Mudra — Folding the Palms",
            "scholarly_p1": (
                "Joining right and left palms balances active effort and quiet receptivity, signaling respect to both Teacher and world."
            ),
            "callout1": "Fold your palms calmly for 5 seconds before meals or study.",
            "scholarly_h2": "Calming Inner Velocity (Vegam)",
            "scholarly_p2": (
                "Rushed thoughts breed small errors; calm poise restores clear judgment."
            ),
            "callout2": "Slow down the breath whenever the mind speeds up.",
            "activity": "Greet elders today with a warm Vanakkam and folded palms—notice how calm it feels.",
            "parent_note": "Explain why bowing slightly is a sign of strength and culture, never weakness.",
        },
        {
            "code": "4.3",
            "title_ta": "சிவபுராணம்: புல்லாகிப் பூடாய்ப் புழுவாய்",
            "title_en": "Sivapuranam: Pul Aagi Poodaai",
            "original_lang": "ta",
            "original_script": (
                "புல்லாகிப் பூடாய்ப் புழுவாய் மரமாகிப்\n"
                "பல்விருக மாகிப் பறவையாய்ப் பாம்பாகிக்\n"
                "கல்லாய் மனிதராய்ப் பேயாய்க் கணங்களாய்\n"
                "வல்லசுரர் ஆகி முனிவராய்த் தேவராய்ச்\n"
                "செல்லா நின்ற இத்தாவர சங்கமத்துள்\n"
                "எல்லாப் பிறப்பும் பிறந்து இளைத்தேன் எம்பெருமான்"
            ),
            "translit": (
                "pullāgip pūḍāyp puzhuvāy maramāgip\n"
                "palviruga māgip paṟavaiyāyp pāmbāgik\n"
                "kallāy manidharāyp pēyāyk kaṇaṅgaḷāy\n"
                "vallasurar āgi munivarāydh dhēvarāych\n"
                "chellā niṉṟa itthāvara saṅgamatthuḷ\n"
                "ellāp piṟappum piṟandhu iḷaitthēn emperumān"
            ),
            "source": "Manikkavasagar — Thiruvasagam, Sivapuranam (Lines 26–31)",
            "padavurai": (
                "புல் = grass; பூடு = small shrub; புழு = worm; மரம் = tree; பல்விருகம் = many animals; "
                "பறவை = bird; பாம்பு = serpent; கல் = stone; மனிதர் = human; "
                "தாவர சங்கமம் = moving and non-moving forms of life; இளைத்தேன் = I grew weary."
            ),
            "meaning_en": (
                "As grass, shrub, worm, and tree; as many beasts, birds, and serpents; as stone, human, and subtle beings; "
                "as mighty asuras, sages, and celestials—across all moving and unmoving forms of life, "
                "I have taken birth and grown weary, O my Lord!"
            ),
            "meaning_ta": (
                "புல்லாகவும், செடியாகவும், புழுவாகவும், மரமாகவும், பல விலங்குகளாகவும், பறவையாகவும், பாம்பாகவும், "
                "கல்லாகவும், மனிதராகவும், முனிவராகவும், தேவராகவும் அசையும் அசையாப் பிறவிகள் அனைத்தும் பிறந்து இளைத்தேன் எம்பெருமானே!"
            ),
            "meaning_hi": (
                "घास, पौधे, कीड़े, वृक्ष, अनेक पशु, पक्षी, सर्प, पत्थर, मनुष्य, मुनि और देवता—इन सभी चर-अचर योनियों में "
                "बार-बार जन्म लेकर मैं थक गया हूँ, हे मेरे प्रभु!"
            ),
            "meaning_te": (
                "గడ్డిగా, మొక్కగా, పురుగుగా, చెట్టుగా, పశువుగా, పక్షిగా, పాముగా, రాయిగా, మనిషిగా, "
                "మునిగా, దేవతగా సమస్త చరాచర జన్మలెత్తి అలసిపోయాను, ఓ నా ప్రభువా!"
            ),
            "exp1": (
                "Scholars worldwide marvel at this thousand-year-old poetic vision of interconnected life: from grass and shrubs "
                "to trees, creatures, birds, and conscious human awareness."
            ),
            "exp2": (
                "When we realize every living thing shares this long journey, compassion for animals, plants, and people becomes effortless."
            ),
            "takeaway": "Respect all life—grass, trees, birds, and people share one sacred journey.",
            "story_title": "The Child Who Spared a Trail of Ants",
            "story_source": "Eco-Dharma Vignette",
            "story_p1": (
                "While playing in the backyard, a child paused with his chalk so he would not block a line of tiny ants carrying crumbs home."
            ),
            "story_p2": (
                "His grandfather smiled warmly: 'That is Sivapuranam living in your heart.'"
            ),
            "story_moral": "Awareness of shared life inspires gentle kindness to every creature.",
            "story_q": "What does 'thaavara sangamam' mean in this passage?",
            "img1": "wildlife_stream_harmony.jpg",
            "img2": "animals_peaceful_sanctuary.jpg",
            "text_type_ta": "திருவாசகம் — சிவபுராணம்",
            "tradition_ta": "எட்டாம் திருமுறை — மாணிக்கவாசகர்",
            "recit_note": "Recite the rhythmic list clearly, pausing softly before 'emperumān'.",
            "scholarly_h1": "Ecological Wonder in Tamil Poetry",
            "scholarly_p1": (
                "Manikkavasagar honors both rooted plants ('thaavaram') and moving beings ('sangamam') as fellow travelers in creation."
            ),
            "callout1": "Water one plant gently today as an act of gratitude.",
            "scholarly_h2": "Value of Human Birth",
            "scholarly_p2": (
                "Because human awareness can choose compassion and reflection, it is treasured as a rare opportunity for growth."
            ),
            "callout2": "Use your gifts to heal and encourage.",
            "activity": "Take a 5-minute walk outside and notice 5 distinct forms of life—grass, tree, insect, bird, sky.",
            "parent_note": "Compare Manikkavasagar's poetic ladder of life with modern ecological respect.",
        },
        {
            "code": "4.4",
            "title_ta": "சிவபுராணம்: மெய்யே உன் பொன்னடிகள்",
            "title_en": "Sivapuranam: Meyye Un Ponnadigal",
            "original_lang": "ta",
            "original_script": (
                "மெய்யே உன் பொன்னடிகள் கண்டுஇன்று வீடுற்றேன்\n"
                "உய்யஎன் உள்ளத்துள் ஓங்காரமாய் நின்ற\n"
                "மெய்யா விமலா விடைப்பாகா வேதங்கள்\n"
                "ஐயா எனவோங்கி ஆழ்ந்தகன்ற நுண்ணியனே"
            ),
            "translit": (
                "meyyē uṉ poṉṉaḍigaḷ kaṇḍuiṉṟu vīḍuṟṟēn\n"
                "uyyaeṉ uḷḷatthuḷ ōṅgāramāy niṉṟa\n"
                "meyyā vimalā viḍaippāgā vēdhaṅgaḷ\n"
                "aiyā eṉavōṅgi āzhndhagaṉṟa nuṇṇiyanē"
            ),
            "source": "Manikkavasagar — Thiruvasagam, Sivapuranam (Lines 32–35)",
            "padavurai": (
                "மெய்யே = truly indeed; பொன்னடிகள் = golden sacred feet; வீடுற்றேன் = attained liberation/refuge; "
                "உய்ய = so I may be uplifted; ஓங்காரமாய் நின்ற = dwelling within as Om (Pranava); "
                "விமலா = spotless pure One; விடைப்பாகா = rider of the bull (Dharma); "
                "ஆழ்ந்தகன்ற நுண்ணியனே = deep, vast, and subtler than the subtlest."
            ),
            "meaning_en": (
                "Truly, beholding Your golden feet today, I have found refuge and freedom! "
                "To uplift me, You stand within my heart as the sacred sound Om—O True One, Spotless One, Rider of Dharma! "
                "Even the Vedas cry out 'O Father!' in wonder at You—so deep, so vast, and so wonderfully subtle!"
            ),
            "meaning_ta": (
                "உண்மையாகவே உன் பொன் திருவடிகளைக் கண்டு இன்று நான் வீடுபேறு அடைந்தேன்! "
                "நான் உய்யும்படி என் உள்ளத்தில் ஓங்காரமாய் நின்ற மெய்யனே, தூயவனே, அறமாம் இடபத்தை ஊர்பவனே! "
                "வேதங்களும் 'ஐயா' எனப் போற்றி வியக்கும் ஆழ்ந்த, அகன்ற, நுட்பமானவனே!"
            ),
            "meaning_hi": (
                "सचमुच आज आपके स्वर्णिम चरणों का दर्शन कर मैंने मोक्ष (शरण) पा लिया! "
                "मेरा उद्धार करने हेतु आप मेरे हृदय में ओंकार रूप में विराजमान हैं। हे सत्यस्वरूप, निर्मल प्रभु! "
                "वेद भी आपको 'पिता' कहकर आपकी गहन, व्यापक और सूक्ष्म महिमा को नमन करते हैं।"
            ),
            "meaning_te": (
                "నిజంగా నీ బంగారు పాదాలను నేడు దర్శించి నేను ముక్తిని పొందాను! "
                "నన్ను ఉద్ధరించడానికి నా హృదయంలో ఓంకారంగా నిలిచిన సత్యస్వరూపా, నిర్మలా! "
                "వేదాలు సైతం 'అయ్యా' అని స్తుతించే లోతైన, విశాలమైన, సూక్ష్మస్వరూపుడవు నీవే!"
            ),
            "exp1": (
                "Right after feeling weary of countless births, the poet discovers pure peace right inside his own heart: "
                "'en uḷḷatthuḷ ōṅgāramāy niṉṟa'—dwelling within as the quiet resonance of Om."
            ),
            "exp2": (
                "The triad 'aazhndhu agandra nunniyane' (deep, wide, and subtle) captures infinity in three simple Tamil words."
            ),
            "takeaway": "The peace you seek across oceans already dwells quietly inside your heart as Om.",
            "story_title": "Searching Outside for the Lost Key",
            "story_source": "Traditional Devotional Parable",
            "story_p1": (
                "A traveler searched frantically down the dusty road for his lost house key while evening fell."
            ),
            "story_p2": (
                "When he finally stopped to catch his breath, he felt the cool metal key resting safely inside his own pocket."
            ),
            "story_moral": "Stillness helps us discover the treasure already held within.",
            "story_q": "How does Manikkavasagar describe God's presence inside the heart?",
            "img1": "grade5_manikkavasagar_thiruvasagam.jpg",
            "img2": "thavam_tapas_meditation.jpg",
            "text_type_ta": "திருவாசகம் — சிவபுராணம்",
            "tradition_ta": "எட்டாம் திருமுறை — மாணிக்கவாசகர்",
            "recit_note": "Pause gently after 'ōṅgāramāy niṉṟa' to feel the sweetness of Om.",
            "scholarly_h1": "Pranava — The Inner Compass",
            "scholarly_p1": (
                "Both Sanskrit Upanishads and Tamil Thirumurai celebrate Om (Pranava) as the quiet humming thread linking heart and cosmos."
            ),
            "callout1": "Chant one soft, unhurried 'Om' before starting homework.",
            "scholarly_h2": "Vidaippaga — Riding Dharma",
            "scholarly_p2": (
                "The white bull symbolizes unwavering dharma (truth and steadiness). Grace rides naturally upon righteous conduct."
            ),
            "callout2": "Truthfulness invites quiet peace.",
            "activity": "Sit tall, close your eyes for 3 breaths, and listen silently to the stillness inside.",
            "parent_note": "Connect 'veyyōn/vimalā' to clarity and honesty in family speech.",
        },
        {
            "code": "4.5",
            "title_ta": "சிவபுராணம்: ஆக்கம் அளவிறுதி இல்லாய் (அழகாய் நின்ற)",
            "title_en": "Sivapuranam: Azhaghaai Nindra",
            "original_lang": "ta",
            "original_script": (
                "ஆக்கம் அளவு இறுதி இல்லாய் அனைத்துலகும்\n"
                "ஆக்குவாய் காப்பாய் அழிப்பாய் அருள்தருவாய்\n"
                "போக்குவாய் என்னைப் புகுவிப்பாய் நின்தொழும்பின்\n"
                "நாற்றத்தின் நேரியாய் சேயாய் நணியானே"
            ),
            "translit": (
                "ākkam aḷavu iṟudhi illāy aṉaitthulagum\n"
                "ākkuvāy kāppāy azhippāy aruḷdharuvāy\n"
                "pōkkuvāy eṉṉaip puguvippāy niṉdhozhumpiṉ\n"
                "nāṟṟatthiṉ nēriyāy sēyāy naṇiyāṉē"
            ),
            "source": "Manikkavasagar — Thiruvasagam, Sivapuranam (Lines 42–45)",
            "padavurai": (
                "ஆக்கம் அளவு இறுதி இல்லாய் = without beginning, measure, or end; "
                "ஆக்குவாய் காப்பாய் அழிப்பாய் அருள்தருவாய் = You create, preserve, dissolve, and bestow grace; "
                "நின்தொழும்பின் = in Your loving service; நாற்றத்தின் நேரியாய் = subtler than fragrance; "
                "சேயாய் நணியானே = distant yet wonderfully near."
            ),
            "meaning_en": (
                "Without beginning, measure, or end—You create, preserve, dissolve, and bestow grace upon all worlds! "
                "Remove my flaws and welcome me into Your loving service—You who are subtler than the fragrance of a flower, "
                "far beyond imagination yet closer than breath!"
            ),
            "meaning_ta": (
                "தோற்றமும் அளவும் முடிவும் இல்லாதவனே! அனைத்து உலகங்களையும் படைப்பாய், காப்பாய், ஒடுக்குவாய், அருள்புரிவாய்! "
                "என் குறைகளை நீக்கி உன் தொண்டில் என்னைச் சேர்ப்பாய்! நறுமணத்திலும் நுட்பமானவனே, "
                "தொலைவில் உள்ளவனே, மிக அருகிலும் இருப்பவனே!"
            ),
            "meaning_hi": (
                "आदि, माप और अंत से रहित प्रभु! आप सभी लोकों को रचते, पालते, संवारते और अनुग्रह देते हैं। "
                "मुझे अपनी पावन सेवा में सम्मिलित कीजिए! आप पुष्प की सुगन्ध से भी सूक्ष्म, दूरस्थ होते हुए भी अत्यंत निकट हैं!"
            ),
            "meaning_te": (
                "ఆది, పరిమితి, అంతం లేనివాడా! సమస్త లోకాలను సృష్టిస్తావు, రక్షిస్తావు, లయం చేస్తావు, అనుగ్రహిస్తావు! "
                "పుష్ప పరిమళం కంటే సూక్ష్ముడవు, దూరంలో ఉంటూనే అత్యంత సమీపంలో ఉన్నావు!"
            ),
            "exp1": (
                "Tamil Saiva Siddhanta celebrates the delicate simile 'naatratthin neriyaay'—subtler than the invisible fragrance "
                "that fills a room from a single jasmine blossom. You cannot hold fragrance in your fist, yet you instantly know it is there."
            ),
            "exp2": (
                "Loving service ('thozhumbu') transforms lofty philosophy into practical warmth at home and in the community."
            ),
            "takeaway": "Goodness works quietly like flower fragrance—invisible yet unmistakable.",
            "story_title": "Fragrance in a Closed Room",
            "story_source": "Tamil Poetic Illustration",
            "story_p1": (
                "A teacher brought a single fresh jasmine garland into the hall inside a woven basket."
            ),
            "story_p2": (
                "Even before anyone opened the lid, the entire room smiled at its gentle scent. 'That,' she said, 'is how kind character announces itself.'"
            ),
            "story_moral": "You do not have to advertise kindness; people feel it naturally.",
            "story_q": "What everyday sensory simile does Manikkavasagar use for God's subtlety?",
            "img1": "dharma_04_garland_making_puja.jpg",
            "img2": "grade10_pati_pasu_pasam.jpg",
            "text_type_ta": "திருவாசகம் — சிவபுராணம்",
            "tradition_ta": "எட்டாம் திருமுறை — மாணிக்கவாசகர்",
            "recit_note": "Recite 'ākkuvāy kāppāy azhippāy aruḷdharuvāy' with gentle rhythmic dignity.",
            "scholarly_h1": "Pancha Kritya — Five Sacred Acts",
            "scholarly_p1": (
                "The poem echoes creation, preservation, renewal, concealment, and grace—reminding us that change always makes room for growth."
            ),
            "callout1": "Notice the grace hidden inside life's changes.",
            "scholarly_h2": "Seyaay Naniyaane — Near and Far",
            "scholarly_p2": (
                "Far to careless pride, instantly near to sincere love."
            ),
            "callout2": "Keep the heart humble and approachable.",
            "activity": "Do one helpful chore at home quietly today without waiting to be asked.",
            "parent_note": "Link 'thozhumbu' (loving service) to joyful family teamwork.",
        },
        {
            "code": "4.6",
            "title_ta": "அச்சோப் பதிகம்: முத்திநெறி அறியாத",
            "title_en": "Sivapuranam / Thiruvasagam: Muththi Neri Ariyaadha",
            "original_lang": "ta",
            "original_script": (
                "முத்திநெறி அறியாத மூர்க்கரொடு முயல்வேனைப்\n"
                "பத்திநெறி அறிவித்துப் பழவினைகள் பாறும்வண்ணம்\n"
                "சித்தமலம் அறுவித்துச் சிவமாக்கி எனைஆண்ட\n"
                "அத்தனெனக் கருளியவா றார்பெறுவார் அச்சோவே"
            ),
            "translit": (
                "mutthi-neṟi aṟiyādha mūrkkaroḍu muyalvēṉaip\n"
                "patthi-neṟi aṟivitthup pazhavinaigaḷ pāṟumvaṇṇam\n"
                "sitthamalam aṟuvitthuch chivamākki eṉaiāṇḍa\n"
                "atthaṉeṉak karuḷiyavā ṟārpeṟuvār achchōvē"
            ),
            "source": "Manikkavasagar — Thiruvasagam, Achchopathigam (Verse 1)",
            "padavurai": (
                "முத்திநெறி = path of liberation; மூர்க்கரொடு முயல்வேனை = me who wandered with stubborn/reckless company; "
                "பத்திநெறி அறிவித்து = revealing the gentle path of devotion; பழவினைகள் பாறும்வண்ணம் = so old habits fall away; "
                "சித்தமலம் அறுவித்து = clearing mental impurities; அத்தன் = loving Father; அச்சோவே = O what wonder!"
            ),
            "meaning_en": (
                "When I wandered in stubborn company, ignorant of the path to freedom, the loving Father revealed the path "
                "of devotion, dissolved my old tangled habits, cleansed my mind's impurities, and made me His own in pure grace—"
                "O what wonder, who else has received such mercy!"
            ),
            "meaning_ta": (
                "முக்தி வழியை அறியாமல் அறியாமைச் சூழலில் திரிந்த எனக்கு, பக்தி நெறியை அறிவித்து, பழைய தீய வினைகளைப் போக்கி, "
                "உள்ளத்து மாசை நீக்கி, சிவமயமாக்கி ஆட்கொண்ட தந்தையின் கருணையே கருணை! என்னே அற்புதம்!"
            ),
            "meaning_hi": (
                "जब मैं मुक्ति-मार्ग से अनजान होकर भटक रहा था, तब मेरे दयालु पिता ने मुझे भक्ति-मार्ग दिखाया, "
                "पुराने कर्म-दोष हटाकर चित्त को शुद्ध किया और अपना बना लिया—अहो, ऐसी अद्भुत कृपा कौन पा सकता है!"
            ),
            "meaning_te": (
                "ముక్తి మార్గం తెలియక తిరుగుతున్న నాకు భక్తి మార్గాన్ని చూపి, పాత కర్మలను తొలగించి, "
                "మనస్సు మాలిన్యాన్ని శుద్ధిచేసి నన్ను తనవానిగా చేసుకున్న తండ్రి కరుణ ఎంత అద్భుతం!"
            ),
            "exp1": (
                "Placed in Manikkavasagar's Achchopathigam (Thiruvasagam, Hymn 51), this gem pairs naturally with Sivapuranam "
                "as a song of pure wonder ('achchove!'). Notice the honest humility: recognizing one's past confusion is the first step toward growth."
            ),
            "exp2": (
                "Notice the role of good company ('satsanga'). The company we keep shapes our speech, goals, and peace of mind."
            ),
            "takeaway": "Good company and sincere devotion wash away old stubborn habits.",
            "story_title": "The Power of Gentle Company",
            "story_source": "Tamil Classical Tradition",
            "story_p1": (
                "A drop of pure rainwater falling into an oyster becomes a shining pearl; falling on mud it turns murky."
            ),
            "story_p2": (
                "Elders tell young learners: 'Choose friends who lift your character, just like clean water nurtures a garden.'"
            ),
            "story_moral": "Wholesome friendships protect and brighten your future.",
            "story_q": "What exclamation of wonder closes this Thiruvasagam verse?",
            "img1": "disciples_under_sacred_tree.jpg",
            "img2": "grade5_manikkavasagar_thiruvasagam.jpg",
            "text_type_ta": "திருவாசகம் — அச்சோப் பதிகம்",
            "tradition_ta": "எட்டாம் திருமுறை — மாணிக்கவாசகர்",
            "recit_note": "Sing the final 'achchōvē' with genuine warmth and childlike wonder.",
            "scholarly_h1": "Note on Source Placement",
            "scholarly_p1": (
                "While widely memorized alongside Sivapuranam, this verse is the opening stanza of Achchopathigam in the 8th Thirumurai."
            ),
            "callout1": "Accuracy in attribution honors Tamil literary heritage.",
            "scholarly_h2": "Chitta-Malam — Clearing Mental Clutter",
            "scholarly_p2": (
                "Like wiping dust off a windowpane so sunlight pours in, devotion cleanses resentment and worry."
            ),
            "callout2": "Gratitude is the quickest broom for a cluttered mind.",
            "activity": "Name 2 positive friends or mentors who inspire your best habits and thank one of them today.",
            "parent_note": "Guide teens gently on choosing uplifting online and offline friendships.",
        },
        {
            "code": "4.7",
            "title_ta": "சிவபுராணம்: சொல்லற்கரியானை",
            "title_en": "Sivapuranam: Sollarkariya",
            "original_lang": "ta",
            "original_script": (
                "அல்லல் பிறவி அறுப்பானே ஓவென்று\n"
                "சொல்லற் கரியானைச் சொல்லித் திருவடிக்கீழ்\n"
                "சொல்லிய பாட்டின் பொருள் உணர்ந்து சொல்லுவார்\n"
                "செல்வர் சிவபுரத்தின் உள்ளார் சிவனடிக்கீழ்ப்\n"
                "பல்லோரும் ஏத்தப் பணிந்து"
            ),
            "translit": (
                "allal piṟavi aṟuppāṉē ōveṉṟu\n"
                "sollaṟ kariyāṉaich chollith thiruvaḍikkīzh\n"
                "solliya pāṭṭiṉ poruḷ uṇarndhu solluvār\n"
                "selvar sivapuratthiṉ uḷḷār sivaṉaḍikkīzhp\n"
                "pallōrum ētthap paṇindhu"
            ),
            "source": "Manikkavasagar — Thiruvasagam, Sivapuranam (Closing Lines)",
            "padavurai": (
                "அல்லல் பிறவி அறுப்பானே = O You who end sorrowful birth; சொல்லற்கரியானை = the One beyond all words; "
                "சொல்லிய பாட்டின் பொருள் உணர்ந்து சொல்லுவார் = those who chant this song understanding its meaning; "
                "செல்வர் = blessed ones; சிவபுரத்தின் உள்ளார் = dwell in the realm of grace; பல்லோரும் ஏத்த = praised by all."
            ),
            "meaning_en": (
                "Calling out 'O Destroyer of sorrowful birth!' to the One beyond all words and bowing at His sacred feet— "
                "those who chant this hymn understanding its meaning dwell blessed in the luminous city of grace, "
                "honored by all, resting peacefully beneath Shiva's feet."
            ),
            "meaning_ta": (
                "'துன்பப் பிறவியை அறுப்பவனே' என்று சொல்லுக்கு எட்டாத பெருமானைப் போற்றித் திருவடிக்கீழ்ப் பணிந்து, "
                "இப்பாடலின் பொருளை உணர்ந்து பாடுபவர்கள் சிவபுரத்தில் செல்வர்களாய் நிலைபெற்று, அனைவரும் போற்ற வாழ்வார்கள்."
            ),
            "meaning_hi": (
                "'दुःखमय जन्म को काटने वाले!' कहकर वर्णनातीत प्रभु के चरणों में नतमस्तक होकर, जो इस गीत का अर्थ समझकर गाते हैं, "
                "वे शिवपुर में आनन्दित होकर सबके द्वारा सम्मानित हो विराजते हैं।"
            ),
            "meaning_te": (
                "'దుఃఖమయ జన్మను తొలగించేవాడా!' అంటూ వర్ణనాతీతుడైన ప్రభువు పాదాలకు నమస్కరించి, "
                "ఈ గీతం యొక్క అర్థాన్ని గ్రహించి పాడేవారు శివపురంలో సర్వసంపన్నులై వెలుగొందుతారు."
            ),
            "exp1": (
                "The closing secret of Sivapuranam is unforgettable: 'poruḷ uṇarndhu solluvār'—chant understanding the meaning! "
                "That very principle inspires this entire 4-language side-by-side NRI book series."
            ),
            "exp2": (
                "When rhythm, language, and meaning unite, a chant stops being mere sound and becomes living wisdom."
            ),
            "takeaway": "Always chant understanding the meaning ('porul unarndhu solluvaar').",
            "story_title": "The Parrot That Chanted Without Understanding",
            "story_source": "Tamil Folk Teaching Story",
            "story_p1": (
                "A merchant taught his parrot to repeat 'Escape! Escape!' every morning, yet the bird stayed happily inside its gilded cage."
            ),
            "story_p2": (
                "One day a quiet wise visitor laughed gently: 'Words only open the cage when you understand what they mean.'"
            ),
            "story_moral": "Chanting with understanding unlocks the true joy of every hymn.",
            "story_q": "What key phrase in Sivapuranam's ending reminds us to learn the meaning?",
            "img1": "grade5_manikkavasagar_thiruvasagam.jpg",
            "img2": "scholar_palm_manuscript.jpg",
            "text_type_ta": "திருவாசகம் — சிவபுராணம் (நிறைவு)",
            "tradition_ta": "எட்டாம் திருமுறை — மாணிக்கவாசகர்",
            "recit_note": "Pause calmly on 'poruḷ uṇarndhu solluvār' and finish softly with 'Thiruchitrambalam!'",
            "scholarly_h1": "Why Meaning Multiplies Devotion",
            "scholarly_p1": (
                "Sound creates focus; meaning transforms character. Together they carry heritage across generations abroad."
            ),
            "callout1": "Read the right-hand meaning once before memorizing a new hymn.",
            "scholarly_h2": "Traditional Closing: Thiruchitrambalam",
            "scholarly_p2": (
                "Chanting 'Thiruchitrambalam' (sacred hall of consciousness) honors Chidambaram and seals Tamil Thirumurai recitation."
            ),
            "callout2": "Conclude every Tamil pathigam peacefully with 'Thiruchitrambalam.'",
            "activity": "Recite the opening and closing passages of Sivapuranam together and explain one line in your own words.",
            "parent_note": "Make 'porul unarndhu' your family's golden motto for chanting.",
        },
    ],
    "5": [
        {
            "code": "5.1",
            "title_ta": "திருநீற்றுப் பதிகம்: மந்திரமாவது நீறு",
            "title_en": "Sambandar: Mandhiram Aavadhu Neeru (Thiruneetru)",
            "original_lang": "ta",
            "original_script": (
                "மந்திர மாவது நீறு வானவர் மேலது நீறு\n"
                "சுந்தர மாவது நீறு துதிக்கப் படுவது நீறு\n"
                "தந்திர மாவது நீறு சமயத்தி லுள்ளது நீறு\n"
                "செந்துவர் வாயுமை பங்கன் திருவால வாயான் திருநீறே"
            ),
            "translit": (
                "mandhira māvadhunīṟu vānavar mēladhu nīṟu\n"
                "sundhara māvadhunīṟu dhudhikkappaduvadhu nīṟu\n"
                "thandhira māvadhunīṟu samayatthil uḷḷadhu nīṟu\n"
                "sendhuvar vāyumai paṅgan thiruvāla vāyān thirunīṟē"
            ),
            "source": "Thirugnanasambandar — Thevaram 2.66.1 (Thiruneetru Pathigam)",
            "padavurai": (
                "மந்திரம் ஆவது = that which protects the mind; வானவர் மேலது = honored above celestials; "
                "சுந்தரம் = beauty; துதிக்கப்படுவது = praised by all; தந்திரம் = spiritual science/practice; "
                "திருவாலவாயான் திருநீறு = sacred vibhuti of Lord Sundareswarar of Madurai (Thiruvalavai)."
            ),
            "meaning_en": (
                "The sacred ash is the protective mantra; it stands honored above the celestials; it is true beauty and worthy of praise; "
                "it is the essence of spiritual practice and true faith—the holy vibhuti of Madurai's Lord who shares His form with Uma!"
            ),
            "meaning_ta": (
                "திருநீறே காக்கும் மந்திரம்; தேவர்களின் மேன்மையாய் விளங்குவதும் திருநீறே; அழகானதும் போற்றப்படுவதும் திருநீறே; "
                "வழிபாட்டு நெறியிலும் சமயத்திலும் நிறைந்துள்ளதும், உமைபங்கனான மதுரை ஆலவாயான் அருளும் திருநீறே!"
            ),
            "meaning_hi": (
                "पवित्र भस्म (विभूति) ही रक्षा करने वाला मंत्र है; देवताओं द्वारा सम्मानित, सौंदर्यस्वरूप, स्तुति-योग्य, "
                "साधना और धर्म का सार यही है—मदुरै के उमा-सहित प्रभु की यह पावन विभूति!"
            ),
            "meaning_te": (
                "పవిత్ర విభూతే రక్షించే మంత్రం; దేవతలచే గౌరవించబడేది, సౌందర్యం, స్తుతింపబడేది, "
                "సాధనకు మరియు ధర్మానికి సారం ఆ మధుర ఆలవాయాన్ పవిత్ర విభూతే!"
            ),
            "exp1": (
                "Young saint Thirugnanasambandar sang this buoyant hymn in Madurai when healing the Pandya king's severe fever. "
                "Its bright rhythm turns humble white ash into a joyful banner of hope and healing."
            ),
            "exp2": (
                "Notice how 'mandhiram' (mind-protection) reminds us that sacred symbols work by steadying our thoughts in courage and clarity."
            ),
            "takeaway": "True protection begins with a calm, fearless, and humble mind.",
            "story_title": "The Young Saint Who Healed Madurai's King",
            "story_source": "Periya Puranam — Thirugnanasambandar Puranam",
            "story_p1": (
                "When King Ninra Seer Nedumaran of Madurai suffered from a scorching fever that no medicine relieved, "
                "Queen Mangaiyarkkarasi invited the young saint Sambandar to help."
            ),
            "story_p2": (
                "Singing 'Mandhiram Aavadhu Neeru,' Sambandar applied a gentle pinch of sacred ash, and the king awakened refreshed and calm."
            ),
            "story_moral": "Faith joined with humility brings calm strength in difficult hours.",
            "story_q": "Which ancient Tamil city is honored by the name 'Thiruvalavai'?",
            "img1": "grade3_sambandar_divine_milk.jpg",
            "img2": "grade9_sambandar_madurai_debate.jpg",
            "text_type_ta": "தேவாரத் திருப்பதிகம் (2-ஆம் திருமுறை)",
            "tradition_ta": "திருஞானசம்பந்தர் — மதுரைத் திருப்பதிகம்",
            "recit_note": "Keep a lively, reassuring cadence echoing the repeated closing word 'nīṟē'.",
            "scholarly_h1": "Mantra, Tantra, Sundaram",
            "scholarly_p1": (
                "Sambandar unites thought (mantra), practice (tantra), and beauty (sundaram)—showing that wholesome spirituality is practical and graceful."
            ),
            "callout1": "Good posture and calm breath make prayer beautiful.",
            "scholarly_h2": "Madurai Meenakshi-Sundareswarar",
            "scholarly_p2": (
                "'Thiruvalavai' is the historic devotional name of Madurai, celebrated in both Sangam poetry and Thevaram."
            ),
            "callout2": "Explore Madurai's living temple heritage with family.",
            "activity": "Apply a small dot of vibhuti cleanly (if part of family custom) while reciting line 1 calmly.",
            "parent_note": "Share Queen Mangaiyarkkarasi's inspiring courage in preserving Tamil devotion.",
        },
        {
            "code": "5.2",
            "title_ta": "நமச்சிவாயப் பதிகம்: காதலாகி கசிந்து",
            "title_en": "Sambandar: Kaadhalagi Kasindhu (Namachivaya)",
            "original_lang": "ta",
            "original_script": (
                "காதலாகிக் கசிந்து கண்ணீர் மல்கி\n"
                "ஓதுவார்தமை நன்னெறிக் குய்ப்பது\n"
                "வேதம் நான்கினும் மெய்ப்பொரு ளாவது\n"
                "நாதன் நாமம் நமச்சிவாயவே"
            ),
            "translit": (
                "kādhalāgik kasindhu kaṇṇīr malgi\n"
                "ōdhuvārdhamai naṉṉeṟik kuyppadhu\n"
                "vēdham nāṉgiṉum meypporuḷ āvadhu\n"
                "nādhan nāmam namachivāyavē"
            ),
            "source": "Thirugnanasambandar — Thevaram 3.49.1 (Namachivaya Pathigam)",
            "padavurai": (
                "காதலாகி = filled with tender love; கசிந்து = melting in heart; கண்ணீர் மல்கி = eyes brimming with joyful tears; "
                "ஓதுவார்தமை = those who chant; நன்னெறிக்கு உய்ப்பது = guides onto the noble path; "
                "வேதம் நான்கினும் மெய்ப்பொருள் = true essence of the four Vedas; நாதன் நாமம் நமச்சிவாயவே = Lord's name Namachivaya."
            ),
            "meaning_en": (
                "Leading those who chant it with melting love and joyful tears onto the noble path of goodness—"
                "the true essence within all four Vedas is the sacred name of the Lord: Namachivaya!"
            ),
            "meaning_ta": (
                "அன்பில் உருகி, நெஞ்சம் கசிந்து, ஆனந்தக் கண்ணீர் மல்கிப் பாடுவோரை நல்வழியில் நடத்திச் செல்வதும், "
                "நான்கு வேதங்களின் மெய்ப்பொருளாகத் திகழ்வதும் எம்பெருமானின் 'நமச்சிவாய' எனும் திருநாமமே!"
            ),
            "meaning_hi": (
                "प्रेम से द्रवित होकर आनंद के आँसुओं सहित जपने वालों को सन्मार्ग पर ले जाने वाला, "
                "तथा चारों वेदों का परम सार तत्त्व भगवान शिव का पावन नाम 'नमः शिवाय' ही है!"
            ),
            "meaning_te": (
                "ప్రేమతో కరిగి, ఆనందభాష్పాలతో జపించేవారిని సన్మార్గంలో నడిపించేది, "
                "నాలుగు వేదాల పరమ సారమైనది ఆ నాథుని నామం 'నమశ్శివాయ' మాత్రమే!"
            ),
            "exp1": (
                "Here is the tender secret of chanting: 'kaadhalagi kasindhu'—let love melt the hardness of pride. "
                "This single quatrain unites all four Vedas with simple Tamil bhakti."
            ),
            "exp2": (
                "Notice that chanting leads directly to 'nanneri'—walking a noble, ethical path in daily life."
            ),
            "takeaway": "Real devotion melts the heart with love and guides your steps onto a noble path.",
            "story_title": "The Melody of Sincere Love",
            "story_source": "Tamil Devotional Lore",
            "story_p1": (
                "Two singers entered a music hall: one sang flawlessly to win applause, while the other sang softly with genuine gratitude."
            ),
            "story_p2": (
                "The entire audience sat hushed and moved by the second singer's simple voice—feeling the truth of 'kaadhalagi kasindhu.'"
            ),
            "story_moral": "Sincerity touches hearts far more deeply than showiness.",
            "story_q": "Where does the name Namachivaya guide those who chant it with love?",
            "img1": "grade3_naalvar_saints.jpg",
            "img2": "dharma_07_family_evening_thevaram.jpg",
            "text_type_ta": "தேவாரத் திருப்பதிகம் (3-ஆம் திருமுறை)",
            "tradition_ta": "திருஞானசம்பந்தர் — நமச்சிவாயப் பதிகம்",
            "recit_note": "Sing tenderly and slowly; never shout this verse.",
            "scholarly_h1": "Four Vedas in Five Syllables",
            "scholarly_p1": (
                "Tamil Saiva saints honor Sanskrit Vedas warmly and distill their heart into the five loving syllables Na-Ma-Shi-Va-Ya."
            ),
            "callout1": "Harmony between Sanskrit and Tamil is our shared treasure.",
            "scholarly_h2": "Nanneri — Noble Conduct",
            "scholarly_p2": (
                "Any chant that leaves us kinder, calmer, and more honest is fulfilling its highest purpose."
            ),
            "callout2": "Measure daily prayer by daily kindness.",
            "activity": "Chant 'Om Namah Shivaya' 11 times softly after reciting these 4 lines.",
            "parent_note": "Keep this verse as a bedtime comfort chant for stressful weeks.",
        },
        {
            "code": "5.3",
            "title_ta": "திருநாவுக்கரசர்: நாமார்க்கும் குடியல்லோம் (6.98.1)",
            "title_en": "Appar: Naamarkkum Kudiyallom (6.98.1)",
            "original_lang": "ta",
            "original_script": (
                "நாமார்க்கும் குடியல்லோம் நமனை அஞ்சோம்\n"
                "நரகத்தில் இடர்ப்படோம் நடலை இல்லோம்\n"
                "ஏமாப்போம் பிணியறியோம் பணிவோ மல்லோம்\n"
                "இன்பமே எந்நாளும் துன்ப மில்லை"
            ),
            "translit": (
                "nāmārkkum kuḍiyallōm namaṉai añjōm\n"
                "naragatthil iḍarppaḍōm naḍalai illōm\n"
                "ēmāppōm piṇiyaṟiyōm paṇivō mallōm\n"
                "iṉbamē ennāḷum thuṉba millai"
            ),
            "source": "Thirunavukkarasar (Appar) — Thevaram 6.98.1 (Marumaatra Thirutthandagam)",
            "padavurai": (
                "நாம் ஆர்க்கும் குடியல்லோம் = we are subject to no unjust tyrant; நமனை அஞ்சோம் = we do not fear Yama (death); "
                "நடலை இல்லோம் = we hold no deceit; ஏமாப்போம் = we stand joyful and confident; "
                "இன்பமே எந்நாளும் துன்பம் இல்லை = joy always, no lasting sorrow."
            ),
            "meaning_en": (
                "We are subject to no unjust power; we fear not even death! We fall not into despair, we harbor no deceit; "
                "we live joyfully, unbowed by falsehood—for grounded in grace, ours is abiding joy every day without sorrow!"
            ),
            "meaning_ta": (
                "நாம் யாருக்கும் அடிமையல்லோம்; எமனுக்கு அஞ்சோம்; துன்பத்திலும் பொய்ம்மையிலும் விழோம்; "
                "எப்போதும் மகிழ்ச்சியும் திடமும் கொண்டிருப்போம்; இறைவனடி சேர்ந்த நமக்கு எந்நாளும் இன்பமே, துன்பமில்லை!"
            ),
            "meaning_hi": (
                "हम किसी अन्यायी शक्ति के अधीन नहीं; मृत्यु से भी नहीं डरते; छल-कपट से मुक्त हैं; "
                "प्रभु के शरण में हमें सदैव आनंद और साहस प्राप्त है, स्थायी दुःख नहीं!"
            ),
            "meaning_te": (
                "మనం ఎవరికీ బానిసలం కాము; యమునికి భయపడం; కపటం ఎరుగము; "
                "నిరంతర ఆనందంతో, ధైర్యంతో ఉంటాము—ప్రభువు శరణులో ఎల్లప్పుడూ సుఖమే, దుఃఖం లేదు!"
            ),
            "exp1": (
                "Perhaps the boldest declaration of spiritual freedom in all world literature! "
                "Appar composed this fearless stanza when summoned by an unjust king—standing tall with dignity, zero hatred, and total calm."
            ),
            "exp2": (
                "True fearlessness ('anjom') grows from integrity ('nadalai illom'—no deceit). When you speak truthfully, you stand free anywhere."
            ),
            "takeaway": "Live truthfully without deceit, and you will walk with quiet, unshakeable courage.",
            "story_title": "Calm Inside the Lime Kiln",
            "story_source": "Periya Puranam — Thirunavukkarasar Puranam",
            "story_p1": (
                "When an unjust king tried to silence Appar's faith, the saint neither cursed nor panicked; "
                "he simply sang calmly of God's closeness as cool as a shaded lotus pond."
            ),
            "story_p2": (
                "His quiet dignity transformed the king's heart and inspired generations across Tamil Nadu."
            ),
            "story_moral": "Quiet integrity is stronger than threats or anger.",
            "story_q": "What is the connection between having no deceit ('nadalai illom') and fearlessness?",
            "img1": "grade4_appar_lime_kiln.jpg",
            "img2": "grade4_appar_service.jpg",
            "text_type_ta": "தேவாரம் — திருத்தாண்டகம் (6-ஆம் திருமுறை)",
            "tradition_ta": "திருநாவுக்கரசர் (அப்பர் பெருமான்)",
            "recit_note": "Recite in a strong, dignified, unhurried chest voice—steady, never aggressive.",
            "scholarly_h1": "Freedom Rooted in Service",
            "scholarly_p1": (
                "Appar called himself fearless before worldly bullies precisely because he humbly bowed to dharma and selfless service (uzhavaram)."
            ),
            "callout1": "Stand tall against bullying with calm words and truth.",
            "scholarly_h2": "Historic Inspiration",
            "scholarly_p2": (
                "Poet Subramania Bharathiyar echoed Appar's fearless spirit centuries later in 'Achamillai Achamillai.'"
            ),
            "callout2": "Courage without anger is the noblest strength.",
            "activity": "Recite these 4 lines tall with straight shoulders whenever you feel nervous before a big presentation.",
            "parent_note": "Teach children that standing against unfairness can always stay calm and respectful.",
        },
        {
            "code": "5.4",
            "title_ta": "அப்பர்: மந்திரமும் தந்திரமும் மருந்தும் (மருந்துப் பதிகம்)",
            "title_en": "Appar: Kaniyur Kaari (Marundhu Pathigam)",
            "original_lang": "ta",
            "original_script": (
                "பேராயிரம் பரவி வானோர் ஏத்தும்\n"
                "பெம்மானைப் பிரிவிலா அடியார்க்கென்றும்\n"
                "வாராத செல்வம் வருவிப்பானை\n"
                "மந்திரமும் தந்திரமும் மருந்தும் ஆகித்\n"
                "தீராநோய் தீர்த்தருள வல்லான் தன்னைப்\n"
                "புள்ளிருக்கு வேளூரானைப் போற்றாதே ஆற்றநாள் போக்கினேனே"
            ),
            "translit": (
                "pērāyiram paravi vāṉōr ētthum\n"
                "pemmāṉaip pirivilā aḍiyārkkeṉṟum\n"
                "vārādha selvam varuvippāṉai\n"
                "mandhiramum thandhiramum marundhum āgidh\n"
                "thīrānōy thīrttharuḷa vallāṉ thaṉṉaip\n"
                "puḷḷirukku vēḷūrāṉaip pōṟṟādhē āṟṟanāḷ pōkkiṉēṉē"
            ),
            "source": "Thirunavukkarasar (Appar) — Thevaram 6.54.8 (Pullirukkuvelur / Vaitheeswaran Koil)",
            "padavurai": (
                "பேராயிரம் பரவி = praised with a thousand names; வாராத செல்வம் = rare, lasting spiritual wealth; "
                "மந்திரமும் தந்திரமும் மருந்தும் ஆகி = becoming mantra, healing method, and medicine itself; "
                "தீராநோய் தீர்த்தருள வல்லான் = able to heal lingering afflictions; புள்ளிருக்குவேளூர் = Vaitheeswaran Koil."
            ),
            "meaning_en": (
                "The great Lord praised with a thousand names by celestials, who grants rare lasting wealth to steadfast devotees—"
                "who Himself becomes mantra, right method, and medicine to heal enduring ailments! "
                "Alas, how many days I let slip without praising Him of Pullirukkuvelur (Vaitheeswaran Koil)!"
            ),
            "meaning_ta": (
                "ஆயிரம் திருநாமங்களால் வானோர் போற்றும் பெருமானும், பிரியாத அடியார்க்கு அரிய செல்வம் அருள்பவனும், "
                "மந்திரமும் வழிமுறையும் மருந்துமாகித் தீராத நோய்களையும் தீர்க்க வல்லவனுமான புள்ளிருக்குவேளூர் (வைத்தீஸ்வரன் கோயில்) "
                "இறைவனைப் போற்றாமல் பல நாட்களை வீணாக்கிவிட்டேனே!"
            ),
            "meaning_hi": (
                "हजारों नामों से देवताओं द्वारा स्तुति किए जाने वाले, जो मंत्र, उपाय और औषधि बनकर असाध्य रोगों का भी "
                "निवारण करते हैं—उन पुल्लिरुक्कुवेलूर (वैद्येश्वरन कोविल) के प्रभु की स्तुति बिना मैंने कितने दिन बिता दिए!"
            ),
            "meaning_te": (
                "సహస్రనామాలతో దేవతలచే కీర్తించబడేవాడు, మంత్రం, ఉపాయం మరియు ఔషధమై దీర్ఘవ్యాధులను సైతం "
                "నివారించగల పుళ్ళిరుక్కువేళూర్ (వైదీశ్వరన్ కోవిల్) ప్రభువును స్తుతించకుండా ఎన్నో రోజులు వృథా చేశానే!"
            ),
            "exp1": (
                "Chanted lovingly for healing and comfort, this famous Thevaram verse unites three pillars: "
                "prayer ('mantra'), skilled wise care ('tantra'), and proper medicine ('marundhu')."
            ),
            "exp2": (
                "Faith and science walk hand in hand in Tamil tradition—encouraging grateful trust alongside sensible medical care."
            ),
            "takeaway": "Combine steady prayer, wise effort, and proper care for true holistic healing.",
            "story_title": "Vaitheeswaran Koil — The Shrine of the Divine Healer",
            "story_source": "Sthala Puranam of Pullirukkuvelur",
            "story_p1": (
                "For centuries, families visiting Pullirukkuvelur (Vaitheeswaran Koil) have praised Shiva as 'Vaidyanatha'—the compassionate physician."
            ),
            "story_p2": (
                "Even today, Tamil elders teach children to recite 'mandhiramum thandhiramum marundhum' whenever someone is recovering from illness."
            ),
            "story_moral": "Hope, care, and medicine work best together.",
            "story_q": "What three healing supports does Appar praise together in this verse?",
            "img1": "siddha_herbal_wisdom.jpg",
            "img2": "grade4_appar_service.jpg",
            "text_type_ta": "தேவாரம் — புள்ளிருக்குவேளூர் (6.54.8)",
            "tradition_ta": "திருநாவுக்கரசர் (அப்பர் பெருமான்)",
            "recit_note": "Recite gently with compassion—think of someone wishing for healing and strength.",
            "scholarly_h1": "Faith + Wise Care Together",
            "scholarly_p1": (
                "Appar respects real medicine ('marundhu') and skill ('tantra') right alongside prayer ('mantra')."
            ),
            "callout1": "Never neglect rest, nutrition, or medical advice alongside prayer.",
            "scholarly_h2": "Historic Shrine Geography",
            "scholarly_p2": (
                "Pullirukkuvelur honors four devotees: Jatayu (pull/bird), Rig Veda (irukku), Murugan (vel), and Surya (oor)."
            ),
            "callout2": "Keep the verse's tender closing humility close.",
            "activity": "Write a cheerful get-well note or send a kind prayer to someone recovering from a cold or fatigue.",
            "parent_note": "Note the manifest label 'Marundhu Pathigam'; this is the celebrated 6.54.8 healing stanza.",
        },
        {
            "code": "5.5",
            "title_ta": "அப்பர்: குனித்த புருவமும் (நடராஜர்)",
            "title_en": "Appar: Kunitha Puruvamum (Nataraja)",
            "original_lang": "ta",
            "original_script": (
                "குனித்த புருவமும் கொவ்வைச்செவ் வாயிற் குமிண்சிரிப்பும்\n"
                "பனித்த சடையும் பவளம்போல் மேனியிற் பால்வெண்ணீறும்\n"
                "இனித்தமுடைய எடுத்தபொற் பாதமும் காணப்பெற்றால்\n"
                "மனித்தப் பிறவியும் வேண்டுவதே இந்த மாநிலத்தே"
            ),
            "translit": (
                "kunittha puruvamum kovvaichchev vāyiṟ kumiṇsirippum\n"
                "panittha saḍaiyum pavaḷambōl mēṉiyiṟ pālveṇṇīṟum\n"
                "initthamuḍaiya eḍutthapoṟ pādhamum kāṇappeṟṟāl\n"
                "manitthap piṟaviyum vēṇḍuvadhē indha mānilatthē"
            ),
            "source": "Thirunavukkarasar (Appar) — Thevaram 4.81.4 (Chidambaram / Kovil)",
            "padavurai": (
                "குனித்த புருவமும் = arched eyebrow; கொவ்வைச்செவ் வாயிற் குமிண்சிரிப்பும் = gentle budding smile on coral lips; "
                "பனித்த சடையும் = cool, Ganga-dewed matted locks; பவளம்போல் மேனியிற் பால்வெண்ணீறும் = milk-white ash on coral-red form; "
                "எடுத்த பொற்பாதமும் = uplifted golden foot; மனித்தப் பிறவியும் வேண்டுவதே = even this human birth is worth cherishing!"
            ),
            "meaning_en": (
                "If one may behold the arched eyebrow, the gentle blossoming smile, the cool dewy locks, "
                "the milk-white sacred ash on His coral-red form, and the sweetly uplifted golden foot of Lord Nataraja—"
                "then even this human birth on this vast earth is deeply worth welcoming!"
            ),
            "meaning_ta": (
                "வளைந்த புருவமும், கொவ்வைப்பழம் போன்ற செவ்வாயில் பூக்கும் குறுஞ்சிரிப்பும், குளிர்ந்த சடையும், "
                "பவள மேனியில் பால் போன்ற வெண்ணீறும், இனிய தூக்கிய பொற்பாதமும் காணப்பெற்றால், "
                "இந்தப் பூமியில் மனிதப் பிறவியும் மிகவும் விரும்பத்தக்கதே!"
            ),
            "meaning_hi": (
                "यदि धनुषाकार भौंहें, कोमल मुस्कान, शीतल जटाएँ, प्रवाल-सी देह पर दूध-सी श्वेत भस्म और "
                "श्रीनटराज के उठे हुए स्वर्णिम चरणों के दर्शन हो जाएँ, तो इस धरती पर मानव-जन्म भी बार-बार वांछनीय है!"
            ),
            "meaning_te": (
                "నటరాజుని వంపు తిరిగిన కనుబొమ్మలు, చిరునవ్వు, చల్లని జడలు, పగడపు దేహంపై పాలలాంటి విభూతి, "
                "ఎత్తిన బంగారు పాదాన్ని దర్శిస్తే, ఈ భూమిపై మానవ జన్మ కూడా కోరుకోదగినదే!"
            ),
            "exp1": (
                "In contrast to weary laments, Appar joyfully celebrates human life! Why? Because human eyes can behold beauty, "
                "and human hearts can appreciate grace, art, dance, and kindness."
            ),
            "exp2": (
                "Chidambaram's cosmic dance of Nataraja unites science, rhythm, sculpture, and stillness in one beloved icon."
            ),
            "takeaway": "Life on earth is a precious gift whenever you keep your eyes open to beauty and grace.",
            "story_title": "The Raised Foot of Promise",
            "story_source": "Chidambaram Temple Iconography",
            "story_p1": (
                "A Bharatanatyam student asked her teacher why Lord Nataraja lifts his left foot high while dancing in a ring of fire."
            ),
            "story_p2": (
                "Her teacher smiled: 'That raised golden foot (kunjita pada) is a promise of grace—saying you are never alone in life's rhythm.'"
            ),
            "story_moral": "Sacred art reminds us to live with balance, rhythm, and joyful courage.",
            "story_q": "Why does Appar say human birth on earth is worth welcoming?",
            "img1": "nataraja_cosmic_dance.jpg",
            "img2": "temple_architecture.jpg",
            "text_type_ta": "தேவாரம் — கோயில் பதிகம் (4.81.4)",
            "tradition_ta": "திருநாவுக்கரசர் (அப்பர் பெருமான்) — சிதம்பரம்",
            "recit_note": "Smile gently while reciting this joyous visual meditation on Nataraja.",
            "scholarly_h1": "Contrast of Colors in Tamil Poetry",
            "scholarly_p1": (
                "Coral-red body, milk-white ash, cool water droplets, and shining gold—Appar paints a living cinema frame in just 4 lines."
            ),
            "callout1": "Notice color and poise when viewing temple bronzes.",
            "scholarly_h2": "Affirmation of Earthly Life",
            "scholarly_p2": (
                "Appar balances renunciation with luminous gratitude for being alive in a world filled with sacred beauty."
            ),
            "callout2": "Say 'thank you for today' before turning off the light.",
            "activity": "Observe a photo or idol of Nataraja and spot 3 details mentioned in Appar's poem.",
            "parent_note": "Great verse to connect with Bharatanatyam, Carnatic music, or Chola bronze history.",
        },
        {
            "code": "5.6",
            "title_ta": "சுந்தரர்: பொன்னார் மேனியனே (7.24.1)",
            "title_en": "Sundarar: Ponnaar Meniyane (7.24.1)",
            "original_lang": "ta",
            "original_script": (
                "பொன்னார் மேனியனே புலித்தோலை அரைக்கசைத்து\n"
                "மின்னார் செஞ்சடைமேல் மிளிர்கொன்றை அணிந்தவனே\n"
                "மன்னே மாமணியே மழபாடியுள் மாணிக்கமே\n"
                "அன்னே உன்னையல்லால் இனியாரை நினைக்கேனே"
            ),
            "translit": (
                "poṉṉār mēṉiyaṉē pulitthōlai araikkasaitthu\n"
                "miṉṉār señjaḍaimēl miḷirkoṉṟai aṇindhavaṉē\n"
                "maṉṉē māmaṇiyē mazhapāḍiyuḷ māṇikkamē\n"
                "aṉṉē uṉṉaiyallāl iṉiyārai niṉaikkēṉē"
            ),
            "source": "Sundaramurthy Nayanar (Sundarar) — Thevaram 7.24.1 (Thirumazhapadi)",
            "padavurai": (
                "பொன்னார் மேனியனே = O golden-bodied Lord; மின்னார் செஞ்சடை = gleaming reddish matted locks; "
                "மிளிர்கொன்றை = shining golden cassia (konrai) blossoms; மன்னே மாமணியே = O King, precious gem; "
                "மழபாடியுள் மாணிக்கமே = ruby of Thirumazhapadi; அன்னே = O loving Mother; யாரை நினைக்கேனே = whom else can I remember!"
            ),
            "meaning_en": (
                "O golden-hued Lord wearing the tiger skin at Your waist, crowning Your gleaming crimson locks with shining konrai blossoms! "
                "O King, precious gem, luminous ruby of Thirumazhapadi! O loving Mother, whom else can I ever keep in mind besides You!"
            ),
            "meaning_ta": (
                "பொன் போன்ற மேனியனே! புலித்தோல் உடுத்தியவனே! ஒளிரும் செஞ்சடையில் கொன்றை மலர் சூடியவனே! "
                "அரசே, மாமணியே, திருமழபாடியின் மாணிக்கமே! என் தாயே, உன்னையல்லால் இனி யாரை நான் நினைப்பேன்!"
            ),
            "meaning_hi": (
                "स्वर्ण-सदृश काया वाले, बाघम्बरधारी, दमकती जटाओं में अमलतास (कोंड्रै) के फूल सजाने वाले प्रभु! "
                "हे राजन्, महामणि, मड़पाडि के माणिक्य! हे माता! आपके सिवा अब मैं किसे स्मरण करूँ!"
            ),
            "meaning_te": (
                "బంగారు దేహం కలవాడా, పులితోలు ధరించినవాడా, మెరిసే జడలపై కొండ్రై పుష్పాలు అలంకరించినవాడా! "
                "మహారాజా, మహామణీ, మళపాడి మాణిక్యమా! ఓ తల్లీ, నిన్ను తప్ప ఇంకెవరిని నేను తలచుకోను!"
            ),
            "exp1": (
                "Calling Shiva 'Anne' (O Mother!), Sundarar sings with affectionate friendship ('thozhamai'). "
                "Notice the musical warmth of Tamil alliteration: ponnār, minnār, manné, māmaṇiyē, māṇikkamē."
            ),
            "exp2": (
                "Every NRI household knows this beloved tune—it brings immediate serenity and smile to elders and children alike."
            ),
            "takeaway": "True devotion feels as warm, safe, and natural as calling out to a loving mother.",
            "story_title": "The Pillar Calling 'Sundara!'",
            "story_source": "Periya Puranam — Thirumazhapadi Episode",
            "story_p1": (
                "Walking near Thirumazhapadi, Sundarar heard a tender voice calling from the riverbank: 'Sundara, have you forgotten me?'"
            ),
            "story_p2": (
                "Overwhelmed with joyful love, the saint hurried straight into the temple and sang 'Ponnaar Meniyane' from the depths of his heart."
            ),
            "story_moral": "Devotion is not formal distance—it is warm, loyal friendship.",
            "story_q": "What affectionate family word does Sundarar use in the last line?",
            "img1": "grade5_sundarar_thiruvarur.jpg",
            "img2": "grade10_temple_chariot_festival.jpg",
            "text_type_ta": "தேவாரம் (7-ஆம் திருமுறை)",
            "tradition_ta": "சுந்தரமூர்த்தி நாயனார் — திருமழபாடி",
            "recit_note": "Sing gently in flowing melody, savoring the closing refrain 'aṉṉē uṉṉaiyallāl'.",
            "scholarly_h1": "Konrai — Golden Tamil Temple Blossom",
            "scholarly_p1": (
                "The bright yellow cassia (konrai) flower celebrates monsoon renewal across Tamil Nadu and Kerala."
            ),
            "callout1": "Notice how nature's colors brighten devotional lyrics.",
            "scholarly_h2": "Thozhamai — Sacred Friendship",
            "scholarly_p2": (
                "Among the Moovar saints, Sundarar models 'Sakhya' (loving friendship) alongside Sambandar's childlike trust and Appar's humble service."
            ),
            "callout2": "Keep warmth and joy at the center of daily prayers.",
            "activity": "Listen to or sing this 4-line hymn together during a quiet evening drive or dinner prep.",
            "parent_note": "Easy first Thevaram song for teens to sing completely from memory.",
        },
        {
            "code": "5.7",
            "title_ta": "சுந்தரர்: மீளா அடிமை (திருவாரூர் 7.95.1)",
            "title_en": "Sundarar: Meeladha Adimai (Thiruvarur)",
            "original_lang": "ta",
            "original_script": (
                "மீளா அடிமை உமக்கே ஆளாய்ப் பிறரை வேண்டாதே\n"
                "மூளாத் தீப்போல் உள்ளே கனன்று முகத்தால் மிகவாடி\n"
                "ஆளாய் இருக்கும் அடியார் தங்கள் அல்லல் சொன்னக்கால்\n"
                "வாளாங் கிருப்பீர் திருவாரூரீர் வாழ்ந்து போதீரே"
            ),
            "translit": (
                "mīḷā aḍimai umakkē āḷāyp piṟarai vēṇḍādhē\n"
                "mūḷādh thīppōl uḷḷē kaṉaṉṟu mugatthāl migavāḍi\n"
                "āḷāy irukkum aḍiyār thaṅgaḷ allal soṉṉakkāl\n"
                "vāḷāṅ kiruppīr thiruvārūrīr vāzhndhu pōdhīrē"
            ),
            "source": "Sundaramurthy Nayanar (Sundarar) — Thevaram 7.95.1 (Thiruvarur)",
            "padavurai": (
                "மீளா அடிமை = unyielding, lifelong devotion; பிறரை வேண்டாதே = without begging elsewhere; "
                "மூளாத் தீப்போல் உள்ளே கனன்று = smoldering silently inside like a covered ember; "
                "அல்லல் சொன்னக்கால் = when devotees share their sorrow; வாளாங்கு இருப்பீர் = can You remain silent? "
                "திருவாரூரீர் = O Lord of Thiruvarur."
            ),
            "meaning_en": (
                "Having vowed lifelong devotion to You alone without seeking anyone else—when Your faithful devotees "
                "glow silently with pain inside and finally pour out their sorrow, O Lord of Thiruvarur, "
                "how can You remain quiet? Please live happily in our hearts and respond!"
            ),
            "meaning_ta": (
                "மீளாத அடியவனாய் உமக்கே ஆளாய்ப் பிறரை நாடாமல், மூடிவைத்த நெருப்புப்போல் உள்ளே வருந்தி முகம் வாடி நிற்கும் "
                "அடியார்கள் தங்கள் துன்பத்தைச் சொல்லும்போது, திருவாரூர் பெருமானே நீர் வாளாவிருக்கலாமோ? அருள் புரிவீரே!"
            ),
            "meaning_hi": (
                "अनन्य समर्पित होकर किसी अन्य से याचना किए बिना, भीतर ही भीतर व्यथित भक्त जब अपना दुःख कहते हैं, "
                "तो हे तिरुवारूर के स्वामी! आप मौन कैसे रह सकते हैं? कृपया अनुग्रह कीजिए!"
            ),
            "meaning_te": (
                "ఇతరులను ఆశ్రయించక నీకే అంకితమైన భక్తులు తమ దుఃఖాన్ని చెప్పుకున్నప్పుడు, "
                "ఓ తిరువారూర్ ప్రభువా! నీవు మౌనంగా ఉండగలవా? దయచూపి కాపాడు!"
            ),
            "exp1": (
                "Only a close friend speaks with such playful, honest candor! Sundarar models 'Ninda-stuti'—gentle affectionate "
                "teasing of God born from total trust."
            ),
            "exp2": (
                "It teaches children an important emotional lesson: you never have to bottle up pain silently like a hidden ember. "
                "Speak honestly to family, elders, and the Divine."
            ),
            "takeaway": "Speak honestly about your feelings—trusting hearts never hide pain silently.",
            "story_title": "Honest Friendship at Thiruvarur",
            "story_source": "Periya Puranam — Thiruvarur Tradition",
            "story_p1": (
                "When Sundarar temporarily lost his sight after breaking a promise, he felt deep sorrow inside—yet he didn't grow bitter."
            ),
            "story_p2": (
                "Walking to Thiruvarur, he sang honestly to his divine friend, and his inner light returned brighter than ever."
            ),
            "story_moral": "Honest expression heals pain and deepens trust.",
            "story_q": "What simile describes silent worry held inside the heart?",
            "img1": "grade5_sundarar_thiruvarur.jpg",
            "img2": "dharma_18_forgiveness_resolving_dispute.jpg",
            "text_type_ta": "தேவாரம் (7-ஆம் திருமுறை)",
            "tradition_ta": "சுந்தரமூர்த்தி நாயனார் — திருவாரூர்",
            "recit_note": "Recite with warm, expressive honesty—like speaking to a trusted friend.",
            "scholarly_h1": "Thiruvarur — Capital of Music & Devotion",
            "scholarly_p1": (
                "Thiruvarur gave the world Thyagaraja, Muthuswami Dikshitar, and Syama Sastri centuries after Sundarar's hymns echoed there."
            ),
            "callout1": "Music and devotion grow side by side across generations.",
            "scholarly_h2": "Emotional Honesty in Bhakti",
            "scholarly_p2": (
                "Tamil bhakti welcomes both laughter and tears—never forcing fake smiles."
            ),
            "callout2": "Check in kindly with friends who seem unusually quiet.",
            "activity": "If something has been bothering you quietly this week, share it calmly with a parent or mentor.",
            "parent_note": "Create a safe, listening dinner table where honest feelings are always welcomed.",
        },
    ],
    "6": [
        {
            "code": "6.1",
            "title_ta": "அபிராமி அந்தாதி 1: உதிக்கின்ற செங்கதிர்",
            "title_en": "Abirami Andhadhi v1: Udhikkindra Senghadir",
            "original_lang": "ta",
            "original_script": (
                "உதிக்கின்ற செங்கதிர் உச்சித் திலகம் உணர்வுடையோர்\n"
                "மதிக்கின்ற மாணிக்கம் மாதுளம்போது மலர்க்கமலை\n"
                "துதிக்கின்ற மின்கொடி மென்கடிக் குங்கும தோயமென்ன\n"
                "விதிக்கின்ற மேனி அபிராமி என்தன் விழுத்துணையே"
            ),
            "translit": (
                "udhikkindṟa seṅgadhir uchchith thilagam uṇarvuḍaiyōr\n"
                "madhikkindṟa māṇikkam mādhulam-pōdhu malarkkamalai\n"
                "dhudhikkindṟa miṉkoḍi meṅgaḍik kuṅguma dhōyameṉṉa\n"
                "vidhikkindṟa mēṉi abirāmi eṉdhaṉ vizhutthuṇaiyē"
            ),
            "source": "Abirami Bhattar — Abirami Andhadhi, Verse 1 (Thirukkadavur)",
            "padavurai": (
                "உதிக்கின்ற செங்கதிர் = rising crimson morning sun; உச்சித் திலகம் = sacred tilak on the brow; "
                "உணர்வுடையோர் மதிக்கின்ற மாணிக்கம் = ruby treasured by the wise; மாதுளம்போது = pomegranate blossom; "
                "மலர்க்கமலை துதிக்கின்ற = praised by Lakshmi; விழுத்துணையே = supreme companion and refuge."
            ),
            "meaning_en": (
                "Radiant like the rising crimson dawn, the auspicious tilak upon the brow, the ruby treasured by the wise, "
                "a fresh pomegranate blossom praised by Lakshmi, luminous like fragrant crimson kumkum—"
                "Goddess Abirami is my supreme companion and refuge!"
            ),
            "meaning_ta": (
                "உதயச் செங்கதிர்போல் ஒளிர்பவளும், நெற்றித் திலகமும், அறிஞர் போற்றும் மாணிக்கமும், மாதுளம்பூ போன்றவளும், "
                "திருமகள் துதிக்கும் மின்னற்கொடியும், மணம் வீசும் குங்குமம் போன்ற திருமேனியளுமான அபிராமியே என் சிறந்த துணை!"
            ),
            "meaning_hi": (
                "उदित होते लाल सूर्य के समान तेजस्वी, माथे का शुभ तिलक, ज्ञानियों द्वारा पूजित माणिक्य, "
                "अनार के पुष्प सी कोमल और लक्ष्मीजी द्वारा स्तुति की गई माँ अभिरामी ही मेरी परम सहारा हैं!"
            ),
            "meaning_te": (
                "ఉదయించే ఎర్రని సూర్యకాంతి వలె ప్రకాశించేది, నుదుటి తిలకం, జ్ఞానులు గౌరవించే మాణిక్యం, "
                "లక్ష్మీదేవి చేత స్తుతింపబడే తల్లి అభిరామి నాకు పరమ తోడు!"
            ),
            "exp1": (
                "Abirami Andhadhi is a dazzling garland of 100 crimson-sunrise verses sung at Thirukkadavur. "
                "'Andhadhi' means the ending word of each stanza becomes the opening word of the next—creating an unbroken circle of grace."
            ),
            "exp2": (
                "Notice how the poet celebrates the Mother not as distant royalty, but as 'vizhutthunai'—a steadfast lifelong companion."
            ),
            "takeaway": "Step into every new day with the bright warmth of rising dawn.",
            "story_title": "The Full Moon on a New-Moon Night",
            "story_source": "Thirukkadavur Sthala Tradition",
            "story_p1": (
                "Deeply absorbed in contemplating the Mother's radiant face, Abirami Bhattar absentmindedly told King Serfoji "
                "that an amavasya (new-moon) night was a full-moon night."
            ),
            "story_p2": (
                "Composed in serene trust right then, the 100 verses of Abirami Andhadhi brought forth the Goddess's radiant crescent "
                "as a glowing full moon in the sky."
            ),
            "story_moral": "Pure steadiness of heart illuminates even the darkest night.",
            "story_q": "What literary technique gives 'Andhadhi' its name?",
            "img1": "grade8_karaikkal_ammaiyar_kailash.jpg",
            "img2": "dharma_02_kolam_courtyard_sanctity.jpg",
            "text_type_ta": "அந்தாதி — சக்தித் தமிழ்",
            "tradition_ta": "அபிராமி பட்டர் — திருக்கடையூர்",
            "recit_note": "Recite in warm, bright cadence, honoring the rising-sun imagery.",
            "scholarly_h1": "Andhadhi — Word-Chain Architecture",
            "scholarly_p1": (
                "'Antham' (end) + 'Aadhi' (beginning): every stanza links directly to the next, aiding effortless memorization."
            ),
            "callout1": "Notice 'துணையே' at the end links directly to 'துணையும்' in Verse 2!",
            "scholarly_h2": "Color Harmony in Sakti Poetry",
            "scholarly_p2": (
                "Dawn sun, ruby, pomegranate blossom, and kumkum—red symbolizes warm, compassionate creative energy."
            ),
            "callout2": "Greet the morning sunrise with gratitude.",
            "activity": "Notice how Verse 1 ends with 'துணையே' and Verse 2 begins with 'துணையும்'—spot the chain!",
            "parent_note": "Explain Andhadhi as a fun poetic word-chain game kids can even try in English.",
        },
        {
            "code": "6.2",
            "title_ta": "அபிராமி அந்தாதி 2: துணையும் தொழும் தெய்வமும்",
            "title_en": "Abirami Andhadhi v2: Kalaiyarum",
            "original_lang": "ta",
            "original_script": (
                "துணையும் தொழும் தெய்வமும் பெற்ற தாயும் சுருதிகளின்\n"
                "பணையும் கொழுந்தும் பதிகொண்ட வேரும் பனிமலர்ப்பூங்\n"
                "கணையும் கருப்புச் சிலையும் மென்பாசாங்குசமும் கையில்\n"
                "அணையும் திரிபுர சுந்தரி ஆவது அறிந்தனமே"
            ),
            "translit": (
                "thuṇaiyum thozhum dheyvamum peṟṟa dhāyum surudhigaḷiṉ\n"
                "paṇaiyum kozhundhum padhigoṇḍa vērum paṉimalarppūṅ\n"
                "kaṇaiyum karuppuch chilaiyum meṉpāsāṅgusamum kaiyil\n"
                "aṇaiyum thripura sundhari āvadhu aṟindhaṉamē"
            ),
            "source": "Abirami Bhattar — Abirami Andhadhi, Verse 2",
            "padavurai": (
                "துணையும் = steadfast friend; தொழும் தெய்வமும் = worshipped deity; பெற்ற தாயும் = birth mother; "
                "சுருதிகளின் பணையும் கொழுந்தும் பதிகொண்ட வேரும் = branch, tender shoot, and deep root of the Vedas; "
                "மலர்க்கணையும் கருப்புச்சிலையும் = flower-arrows and sugarcane bow; திரிபுரசுந்தரி = Beauty of the three realms."
            ),
            "meaning_en": (
                "I have come to know that the steadfast companion, the worshipped deity, the loving mother who bore me, "
                "the very branch, tender shoot, and deep root of all the Vedas—holding flower-arrows, sugarcane bow, noose, and goad—"
                "is none other than Goddess Tripurasundari (Abirami)!"
            ),
            "meaning_ta": (
                "எனக்குத் துணையும், வணங்கும் தெய்வமும், பெற்ற தாயும், வேதங்களின் கிளையும் தளிரும் ஆழமான வேரும்—மலர் அம்பு, "
                "கரும்பு வில், பாசம், அங்குசம் ஆகியவற்றைக் கையில் ஏந்தும் திரிபுரசுந்தரி தாயே என அறிந்துகொண்டேன்!"
            ),
            "meaning_hi": (
                "मेरी सखा, आराध्य देवी, जन्मदात्री माँ, और वेदों की शाखा, कोंपल व गहरी जड़—हाथ में पुष्पबाण, इक्षु-धनुष, "
                "पाश व अंकुश धारण करने वाली माँ त्रिपुरसुन्दरी ही हैं, यह मैंने जान लिया!"
            ),
            "meaning_te": (
                "నా తోడు, ఆరాధ్య దైవం, కన్నతల్లి, వేదాల కొమ్మ, చిగురు మరియు మూలమైన వేరు—పుష్పబాణం, చెరకు విల్లు, "
                "పాశాంకుశాలు ధరించిన త్రిపురసుందరియే అని తెలుసుకున్నాను!"
            ),
            "exp1": (
                "In one breathtaking metaphor, the Mother is the entire sacred tree of knowledge: deep root (eternal wisdom), "
                "branching trunk (living tradition), and fresh tender shoot (creative discovery for each new generation)."
            ),
            "exp2": (
                "Every NRI child is that tender new shoot ('kozhundhu'), growing strong because of deep cultural roots ('ver')."
            ),
            "takeaway": "Deep roots nourish fresh leaves—honor tradition while growing creatively.",
            "story_title": "Root, Branch, and New Shoot",
            "story_source": "Family Heritage Reflection",
            "story_p1": (
                "During summer holidays, a grandfather pointed out tiny pale-green sprouts on the tip of an old mango tree."
            ),
            "story_p2": (
                "'Those young leaves travel in the sky,' he smiled, 'because our deep hidden roots drink steady water beneath the soil.'"
            ),
            "story_moral": "Connecting to your roots helps you reach higher.",
            "story_q": "What three parts of a tree describe the Vedas in Verse 2?",
            "img1": "gurukula-banyan-tree-bg.jpg",
            "img2": "dharma_04_garland_making_puja.jpg",
            "text_type_ta": "அந்தாதி — சக்தித் தமிழ்",
            "tradition_ta": "அபிராமி பட்டர் — திருக்கடையூர்",
            "recit_note": "Recite gently, pausing softly at 'vērum' to appreciate the tree image.",
            "scholarly_h1": "Andhadhi Link Verified",
            "scholarly_p1": (
                "Verse 1 closes with 'துணையே'; Verse 2 opens with 'துணையும்'—the authentic unbroken Abirami Andhadhi chain."
            ),
            "callout1": "Notice the gentle flower-arrows symbolize winning hearts through love.",
            "scholarly_h2": "Sugarcane Bow (Mind)",
            "scholarly_p2": (
                "Classical iconography uses the sweet sugarcane bow to represent the disciplined mind and five flower-arrows for purified senses."
            ),
            "callout2": "Sweetness and self-control belong together.",
            "activity": "Draw a small tree labeling 'Root = heritage,' 'Trunk = family,' and 'New leaf = you.'",
            "parent_note": "A wonderful verse to reinforce pride in both Indian roots and global education.",
        },
        {
            "code": "6.3",
            "title_ta": "அபிராமி அந்தாதி 20: உறைகின்ற நின்திருக் கோயில்",
            "title_en": "Abirami Andhadhi v20: Poonaadhumaai",
            "original_lang": "ta",
            "original_script": (
                "உறைகின்ற நின்திருக் கோயில் நின் கேள்வர் ஒருபக்கமோ\n"
                "அறைகின்ற நான்மறையின் அடியோ முடியோ அமுதம்\n"
                "நிறைகின்ற வெண்திங்களோ கஞ்சமோ எந்தன் நெஞ்சகமோ\n"
                "மறைகின்ற வாரிதியோ பூரணாசல மங்கலையே"
            ),
            "translit": (
                "uṟaigindṟa niṉthiruk kōyil niṉ kēḷvar orupakkamō\n"
                "aṟaigindṟa nāṉmaṟaiyiṉ aḍiyō muḍiyō amudham\n"
                "niṟaigindṟa veṇdhiṅgaḷō kañjamō endhaṉ neñjagamō\n"
                "maṟaigindṟa vāridhiyō pūraṇāsala maṅgalaiyē"
            ),
            "source": "Abirami Bhattar — Abirami Andhadhi, Verse 20",
            "padavurai": (
                "உறைகின்ற நின் திருக்கோயில் = Your sacred dwelling temple; நின் கேள்வர் ஒருபக்கமோ = the side of Your Lord (Shiva)? "
                "நான்மறையின் அடியோ முடியோ = beginning or crown of the four Vedas? வெண்திங்களோ = nectar-filled full moon? "
                "கஞ்சமோ = lotus? எந்தன் நெஞ்சகமோ = my own humble heart? வாரிதியோ = deep ocean? பூரணாசல மங்கலையே = complete auspicious Mother."
            ),
            "meaning_en": (
                "Where is Your true sacred temple, O auspicious Goddess of Fullness? Is it at Your Lord's side? "
                "Is it the root or crown of the four Vedas? The nectar-filled full moon? The blooming lotus? "
                "The vast ocean? Or right here inside my own humble heart?"
            ),
            "meaning_ta": (
                "பூரணமான மங்கலத் தாயே! நீ வாழும் திருக்கோயில் உன் தலைவனின் ஒரு பக்கமா? நான்மறைகளின் அடியா முடியா? "
                "அமுதம் நிறைந்த வெண்மதியா? தாமரை மலரா? பரந்த கடலா? அல்லது இந்த என் எளிய நெஞ்சகமா?"
            ),
            "meaning_hi": (
                "हे परिपूर्ण मंगला देवी! आपका पावन मंदिर कहाँ है—शिवजी का वाम भाग? चारों वेदों का आदि या शिखर? "
                "अमृत से भरा पूर्ण चन्द्र? कमल? गहरा सागर? या फिर मेरा यह छोटा-सा हृदय?"
            ),
            "meaning_te": (
                "పరిపూర్ణ మంగళ స్వరూపిణి ఓ తల్లీ! నీ పవిత్ర ఆలయం ఎక్కడ—శివుని వామ భాగంలోనా? "
                "వేదాల ఆది-అంతంలోనా? వెన్నెల చంద్రుడిలోనా? కమలంలోనా? సాగరంలోనా? లేక నా హృదయంలోనా?"
            ),
            "exp1": (
                "This poetic wonder-question expands a child's imagination across the cosmos—and then gently brings it home: "
                "even if you live thousands of miles from India's grand temples, a clean, loving heart is always the Mother's temple."
            ),
            "exp2": (
                "The title 'Pooranaachala Mangalai' honors steady mountain-like wholeness."
            ),
            "takeaway": "Keep your heart clean and kind—it is the most sacred temple anywhere on earth.",
            "story_title": "The Temple You Carry Everywhere",
            "story_source": "Global NRI Reflection",
            "story_p1": (
                "Moving to a new city abroad, a young student missed the towering stone gopuram of her hometown temple."
            ),
            "story_p2": (
                "Her mother read this verse aloud and smiled: 'Look at the third line—endhan nenjagamo! Wherever you go, the temple travels with you.'"
            ),
            "story_moral": "Sacredness is not confined to geography; it lives in a reverent heart.",
            "story_q": "What final humble place does the poet wonder if the Goddess calls home?",
            "img1": "temple_architecture.jpg",
            "img2": "dharma_07_family_evening_thevaram.jpg",
            "text_type_ta": "அந்தாதி — சக்தித் தமிழ்",
            "tradition_ta": "அபிராமி பட்டர் — திருக்கடையூர்",
            "recit_note": "Raise your intonation gently on each wondering question mark.",
            "scholarly_h1": "Authentic Verse 20 Text",
            "scholarly_p1": (
                "Verified verbatim from Project Madurai's Abirami Andhadhi edition (Verse 20: 'உறைகின்ற நின்திருக் கோயில்...')."
            ),
            "callout1": "Notice the gentle wonder—like a child gazing at the night sky.",
            "scholarly_h2": "Inner Shrine (Hridaya Guha)",
            "scholarly_p2": (
                "Both Tamil Andhadhi and Sanskrit Upanishads agree that the quiet heart is the most immediate sanctuary."
            ),
            "callout2": "Keep the mind uncluttered like a freshly swept courtyard.",
            "activity": "Create one quiet, neat corner at home—even a single shelf with a photo and tiny flower.",
            "parent_note": "Reassure kids growing up abroad that their connection to dharma travels inside them.",
        },
        {
            "code": "6.4",
            "title_ta": "அபிராமி அந்தாதி 69: தனம் தரும் கல்வி தரும்",
            "title_en": "Abirami Andhadhi v69: Thanam Tharum",
            "original_lang": "ta",
            "original_script": (
                "தனம் தரும் கல்வி தரும் ஒரு நாளும் தளர்வறியா\n"
                "மனம் தரும் தெய்வ வடிவும் தரும் நெஞ்சில் வஞ்சமில்லா\n"
                "இனம் தரும் நல்லன எல்லாம் தரும் அன்பர் என்பவர்க்கே\n"
                "கனம் தரும் பூங்குழலாள் அபிராமி கடைக்கண்களே"
            ),
            "translit": (
                "dhaṉam tharum kalvi tharum oru nāḷum thaḷarvaṟiyā\n"
                "maṉam tharum dheyva vaḍivum tharum neñjil vañjamillā\n"
                "iṉam tharum nallaṉa ellām tharum aṉbar eṉbavarkkē\n"
                "kaṉam tharum pūṅguzhalāḷ abirāmi kaḍaikkaṇgaḷē"
            ),
            "source": "Abirami Bhattar — Abirami Andhadhi, Verse 69",
            "padavurai": (
                "தனம் தரும் = grants wealth; கல்வி தரும் = grants wisdom/education; "
                "ஒருநாளும் தளர்வறியா மனம் தரும் = grants a mind that never falters; "
                "நெஞ்சில் வஞ்சமில்லா இனம் தரும் = grants loyal friends without deceit; "
                "நல்லன எல்லாம் தரும் = grants all good things; அபிராமி கடைக்கண்களே = Abirami's graceful glance."
            ),
            "meaning_en": (
                "Prosperity, noble learning, a mind that never loses heart on any day, divine grace, "
                "loyal friends free of deceit, and every wholesome blessing—all these are bestowed upon loving devotees "
                "by the graceful sidelong glance of Goddess Abirami!"
            ),
            "meaning_ta": (
                "செல்வம் தரும், கல்வி தரும், ஒருநாளும் சோர்வு அறியாத உறுதியான மனம் தரும், தெய்வ அருள் தரும், "
                "வஞ்சனை இல்லாத நல்ல சுற்றமும் நட்பும் தரும், நல்லவை அனைத்தும் தரும்—அபிராமி அன்னையின் கடைக்கண் பார்வையே!"
            ),
            "meaning_hi": (
                "सच्चा धन, श्रेष्ठ विद्या, कभी न थकने वाला दृढ़ मन, दिव्य तेज, निष्कपट मित्र और समस्त शुभ फल—ये सब "
                "प्रेमपूर्ण भक्तों को माँ अभिरामी की करुणामयी कृपा-दृष्टि ही प्रदान करती है!"
            ),
            "meaning_te": (
                "సంపద, ఉత్తమ విద్య, ఏనాడూ అలసిపోని దృఢమైన మనస్సు, దైవీక తేజస్సు, కపటం లేని మంచి బంధుమిత్రులు, "
                "సమస్త శుభాలను ప్రేమగల భక్తులకు అభిరామి అమ్మవారి కటాక్షమే ప్రసాదిస్తుంది!"
            ),
            "exp1": (
                "Easily the most memorized verse of Abirami Andhadhi! Notice the wise priority: wealth AND education, "
                "followed by the rarest gift of all—'oru naalum thalarvariya manam' (a resilient mind that never gives up)."
            ),
            "exp2": (
                "Adding 'vanjamillaa inam' (sincere, deceit-free company) turns this single quatrain into a complete prayer for a thriving life."
            ),
            "takeaway": "A steady, undiscouraged mind and sincere friends are richer than gold.",
            "story_title": "The Resilient Mind Before Finals",
            "story_source": "Student Life Vignette",
            "story_p1": (
                "Before his demanding high-school exams, Karthik felt tempted to quit after one low practice score."
            ),
            "story_p2": (
                "His mother taped Verse 69 beside his desk—underlining 'oru naalum thalarvariya manam.' Each morning he chanted it, "
                "rebuilt his schedule, and finished proudly."
            ),
            "story_moral": "Resilience turns temporary setbacks into stepping stones.",
            "story_q": "What kind of friends does Verse 69 pray for?",
            "img1": "scholar_palm_manuscript.jpg",
            "img2": "harvest_triumph_effort.jpg",
            "text_type_ta": "அந்தாதி — சக்தித் தமிழ்",
            "tradition_ta": "அபிராமி பட்டர் — திருக்கடையூர்",
            "recit_note": "Ideal morning chant for students; warm, steady, and uplifting.",
            "scholarly_h1": "Five Holistic Blessings",
            "scholarly_p1": (
                "Resource (thanam), knowledge (kalvi), resilience (manam), grace (dheyva vadivam), and wholesome community (inam)—"
                "a timeless Tamil blueprint for flourishing."
            ),
            "callout1": "Memorize this 4-line treasure first!",
            "scholarly_h2": "Vanjamillaa Inam",
            "scholarly_p2": (
                "Healthy friendships free of jealousy multiply joy and soften hardship."
            ),
            "callout2": "Be that sincere friend to someone else first.",
            "activity": "Memorize Verse 69 completely this week and recite it aloud before a study session.",
            "parent_note": "Frame Verse 69 neatly near your child's desk for daily encouragement.",
        },
        {
            "code": "6.5",
            "title_ta": "சௌந்தர்ய லஹரி 1: சிவஃ சக்த்யா யுக்தோ",
            "title_en": "Soundarya Lahari v1: Shivah Shaktya Yukto",
            "original_lang": "sa",
            "original_script": (
                "शिवः शक्त्या युक्तो यदि भवति शक्तः प्रभवितुं\n"
                "न चेदेवं देवो न खलु कुशलः स्पन्दितुमपि ।\n"
                "अतस्त्वामाराध्यां हरिहरविरिञ्चादिभिरपि\n"
                "प्रणन्तुं स्तोतुं वा कथमकृतपुण्यः प्रभवति ॥ १ ॥"
            ),
            "translit": (
                "śivaḥ śaktyā yukto yadi bhavati śaktaḥ prabhavituṁ\n"
                "na cedevaṁ devo na khalu kuśalaḥ spanditumapi |\n"
                "atastvāmārādhyāṁ hariharaviriñcādibhirapi\n"
                "praṇantuṁ stotuṁ vā kathamakṛtapuṇyaḥ prabhavati || 1 ||"
            ),
            "source": "Adi Shankaracharya — Soundarya Lahari, Verse 1",
            "padavurai": (
                "शिवः शक्त्या युक्तः = Shiva united with Shakti; यदि भवति शक्तः प्रभवितुम् = becomes capable of creating; "
                "न चेत् = if not so; न कुशलः स्पन्दितुमपि = cannot even stir; "
                "अतः = therefore; हरि-हर-विरिञ्चादिभिरपि = even by Vishnu, Shiva, and Brahma; "
                "अकृतपुण्यः = one without merit/grace; प्रणन्तुं स्तोतुं वा = to bow or praise."
            ),
            "meaning_en": (
                "United with Shakti, Shiva has the power to create and govern; without Her, He cannot even stir. "
                "Therefore, You who are adored even by Vishnu, Shiva, and Brahma—how can one lacking humble grace "
                "presume to bow to You or praise You adequately?"
            ),
            "meaning_ta": (
                "சக்தியுடன் கூடியிருந்தாலே சிவன் படைக்கும் வல்லமை பெறுகிறார்; இன்றேல் அசைவதற்குங்கூட இயலாது. "
                "ஆதலால், அரி, அரன், அயன் ஆகியோராலும் வணங்கப்படும் தாயே! புண்ணியமற்றவன் உன்னை எவ்வாறு வணங்கிப் போற்ற இயலும்!"
            ),
            "meaning_hi": (
                "शक्ति से युक्त होने पर ही शिव सृष्टि करने में समर्थ होते हैं, अन्यथा वे स्पन्दन करने में भी समर्थ नहीं। "
                "अतः विष्णु, शिव और ब्रह्मा द्वारा भी आराध्य हे देवी! पुण्यहीन व्यक्ति आपको कैसे प्रणाम या स्तुति कर सकता है!"
            ),
            "meaning_te": (
                "శక్తితో కూడినప్పుడే శివుడు సృష్టికి సమర్థుడు అవుతాడు; లేనిచో కదలడానికి కూడా చాలడు. "
                "కాబట్టి హరిహరబ్రహ్మాదులచే పూజింపబడే ఓ తల్లీ! పుణ్యం లేనివాడు నిన్ను ఎలా స్తుతించగలడు!"
            ),
            "exp1": (
                "In the stately 17-syllable Shikharini meter, Adi Shankaracharya opens the 'Wave of Beauty' with profound humility: "
                "awareness (Shiva) and living energy (Shakti) are completely inseparable—like sunlight and warmth."
            ),
            "exp2": (
                "Even having the chance to bow and learn a sacred hymn is itself a blessing ('punya') worth cherishing."
            ),
            "takeaway": "Calm awareness and loving energy always work together as one.",
            "story_title": "Fire and Its Warmth",
            "story_source": "Classical Advaita–Shakta Simile",
            "story_p1": (
                "A young scholar asked his teacher whether Shiva or Shakti was greater."
            ),
            "story_p2": (
                "The teacher lit a small lamp and asked, 'Can you separate the flame from its heat and light?' Both smiled at the clear answer."
            ),
            "story_moral": "Wisdom and active compassion are two faces of one truth.",
            "story_q": "What happens to Shiva's capacity to act without Shakti according to Verse 1?",
            "img1": "nataraja_cosmic_dance.jpg",
            "img2": "grade8_karaikkal_ammaiyar_kailash.jpg",
            "text_type_ta": "சாக்த ஸ்தோத்திரம் (Soundarya Lahari)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் — சிகரிணி சந்தம்",
            "recit_note": "Pause gracefully after the 6th syllable in Shikharini meter.",
            "scholarly_h1": "Shikharini Meter Beauty",
            "scholarly_p1": (
                "Each line rises like a gentle wave crest and descends peacefully—matching the title 'Wave of Beauty.'"
            ),
            "callout1": "Notice the gentle wave rhythm as you recite.",
            "scholarly_h2": "Shiva–Shakti Harmony",
            "scholarly_p2": (
                "Clear planning (awareness) paired with faithful action (energy) brings every noble goal to life."
            ),
            "callout2": "Pair quiet reflection with active kindness.",
            "activity": "Identify one dream you have (Shiva/vision) and one small step you'll take today (Shakti/action).",
            "parent_note": "Highlight how Shakti honors feminine strength, wisdom, and creative grace.",
        },
        {
            "code": "6.6",
            "title_ta": "சௌந்தர்ய லஹரி 2: தனீயாம்ஸம் பாம்ஸும்",
            "title_en": "Soundarya Lahari v2: Taniyansam Pamsum",
            "original_lang": "sa",
            "original_script": (
                "तनीयांसं पांसुं तव चरणपङ्केरुहभवं\n"
                "विरिञ्चिः सञ्चिन्वन् विरचयति लोकानविकलम् ।\n"
                "वहत्येनं शौरिः कथमपि सहस्रेण शिरसां\n"
                "हरः सङ्क्षुद्यैनं भजति भसितोद्धूलनविधिम् ॥ २ ॥"
            ),
            "translit": (
                "tanīyāṁsaṁ pāṁsuṁ tava caraṇapaṅkeruhabhavaṁ\n"
                "viriñciḥ sañcinvan viracayati lokānavikalam |\n"
                "vahatyenaṁ śauriḥ kathamapi sahasreṇa śirasāṁ\n"
                "haraḥ saṅkṣudyainaṁ bhajati bhasitoddhūlanavidhim || 2 ||"
            ),
            "source": "Adi Shankaracharya — Soundarya Lahari, Verse 2",
            "padavurai": (
                "तनीयांसं पांसुम् = tiniest speck of dust; तव चरणपङ्केरुहभवम् = from Your lotus feet; "
                "विरिञ्चिः = Brahma (creator); विरचयति लोकान् = fashions all worlds; "
                "शौरिः = Vishnu (sustainer, as Adishesha); सहस्रेण शिरसाम् = on a thousand hoods; "
                "हरः = Shiva; भसितोद्धूलनविधिम् = wears it as sacred ash."
            ),
            "meaning_en": (
                "Gathering a tiny speck of dust from Your lotus feet, Brahma fashions all the worlds flawlessly! "
                "With effort, Vishnu supports that speck upon a thousand hoods! And Shiva pulverizes it to wear "
                "as His sacred adorning ash!"
            ),
            "meaning_ta": (
                "உன் தாமரைத் திருவடிகளில் உள்ள நுண்ணிய தூசியைக் கொண்டே பிரம்மா எல்லா உலகங்களையும் படைக்கிறார்; "
                "அதனைத் திருமால் ஆயிரம் தலைகளால் சுமந்து காக்கிறார்; சிவன் அதனையே திருநீறாகத் தன் திருமேனியில் அணிகிறார்!"
            ),
            "meaning_hi": (
                "आपके चरण-कमलों के सूक्ष्म से धूलिकण को एकत्र कर ब्रह्माजी संपूर्ण लोकों की रचना करते हैं; "
                "विष्णुजी उसे अपने सहस्र मस्तकों से धारण करते हैं; और शिवजी उसे भस्म रूप में शरीर पर लगाते हैं!"
            ),
            "meaning_te": (
                "నీ పాదపద్మాలలోని అతి సూక్ష్మమైన ధూళికణాన్నే సేకరించి బ్రహ్మ లోకాలను సృష్టిస్తాడు; "
                "విష్ణువు దానిని సహస్ర శిరస్సులతో ధరిస్తాడు; శివుడు దానినే భస్మంగా అలంకరించుకుంటాడు!"
            ),
            "exp1": (
                "What soaring poetry! Even a microscopic speck of humble grace becomes the building block of galaxies. "
                "It invites students never to look down on small, humble beginnings."
            ),
            "exp2": (
                "Brahma, Vishnu, and Shiva all honor the exact same dust—teaching unity rather than rivalry among traditions."
            ),
            "takeaway": "Even the smallest drop of humility and grace can build entire worlds.",
            "story_title": "One Grain of Rice, One Grain of Gratitude",
            "story_source": "Classical Dharma Lesson",
            "story_p1": (
                "A farmer picked up a single grain of spilled rice and placed it carefully on his palm, telling his daughter:"
            ),
            "story_p2": (
                "'Every tiny speck carries sun, rain, and months of patient labor. Respect the small things, and abundance stays.'"
            ),
            "story_moral": "Respecting small blessings awakens vast gratitude.",
            "story_q": "How do Brahma, Vishnu, and Shiva each honor the dust from the Goddess's lotus feet?",
            "img1": "dharma_02_kolam_courtyard_sanctity.jpg",
            "img2": "grade8_karaikkal_ammaiyar_kailash.jpg",
            "text_type_ta": "சாக்த ஸ்தோத்திரம் (Soundarya Lahari)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Keep compound 'bhasitoddhūlanavidhim' crisp and unhurried.",
            "scholarly_h1": "Trimurti in Harmony",
            "scholarly_p1": (
                "By weaving creator, sustainer, and transformer into one verse, Shankara teaches respect across all streams of Sanatana Dharma."
            ),
            "callout1": "Value unity across family traditions.",
            "scholarly_h2": "Reverence for the Tiny",
            "scholarly_p2": (
                "What looks tiny to arrogant eyes holds infinite wonder to a grateful heart."
            ),
            "callout2": "Never underestimate a small daily habit.",
            "activity": "Pick up one small piece of litter or straighten one crooked book quietly with respect.",
            "parent_note": "Discuss how the Trimurti represent three cooperating functions of one cosmos.",
        },
        {
            "code": "6.7",
            "title_ta": "சௌந்தர்ய லஹரி 3: அவித்யானாமந்தஃ",
            "title_en": "Soundarya Lahari v3: Avidyanamantah",
            "original_lang": "sa",
            "original_script": (
                "अविद्यानामन्तस्तिमिरमिहिरद्वीपनगरी\n"
                "जडानां चैतन्यस्तबकमकरन्दस्रुतिझरी ।\n"
                "दरिद्राणां चिन्तामणिगुणनिका जन्मजलधौ\n"
                "निमग्नानां दंष्ट्रा मुररिपुवराहस्य भवति ॥ ३ ॥"
            ),
            "translit": (
                "avidyānāmantastimiramihiradvīpanagarī\n"
                "jaḍānāṁ caitanyastabakamakrandasrutijharī |\n"
                "daridrāṇāṁ cintāmaṇiguṇanikā janmajaladhau\n"
                "nimagnānāṁ daṁṣṭrā muraripuvarāhasya bhavati || 3 ||"
            ),
            "source": "Adi Shankaracharya — Soundarya Lahari, Verse 3",
            "padavurai": (
                "अविद्यानाम् = for those clouded by ignorance; अन्तः-तिमिर-मिहिर-द्वीपनगरी = island-city of suns dispelling inner darkness; "
                "जडानाम् = for the dull/weary; चैतन्य-स्तबक-मकरन्द-स्रुतिझरी = flowing stream of honey from the blossom-cluster of awareness; "
                "दरिद्राणाम् = for the needy; चिन्तामणि-गुणनिका = garland of wish-fulfilling gems; "
                "मुररिपु-वराहस्य दंष्ट्रा = rescuing tusk of Vishnu's Varaha avatar."
            ),
            "meaning_en": (
                "That dust of grace is an island-city of rising suns dispelling the inner darkness of ignorance; "
                "a flowing stream of nectar from the blossoms of consciousness for the dull; "
                "a garland of wish-fulfilling gems for the needy; and the rescuing tusk of Lord Varaha "
                "lifting up those drowning in the ocean of worldly sorrow!"
            ),
            "meaning_ta": (
                "அந்தத் திருவடித் தூளி, அறியாமை இருளைப் போக்கும் சூரிய நகரமாகவும், மந்தமான மனங்களுக்கு "
                "அறிவுத்தேன் பொழியும் அருவியாகவும், வறியவர்க்குச் சிந்தாமணி மாலையாகவும், பிறவிக்கடலில் தவிப்போரைத் "
                "தூக்கும் வராகப் பெருமானின் திருக்கொம்பாகவும் விளங்குகிறது!"
            ),
            "meaning_hi": (
                "वह चरण-धूलि अज्ञान के अन्धकार को मिटाने वाली सूर्य-नगरी, जड़ बुद्धि के लिए चैतन्य-मकरन्द की झरी, "
                "दरिद्रों के लिए चिन्तामणि की माला, और जन्म-सागर में डूबते लोगों का उद्धार करने वाली वराह भगवान की दंष्ट्रा है!"
            ),
            "meaning_te": (
                "ఆ పాదధూళి అజ్ఞాన చీకటిని పోగొట్టే సూర్యనగరం, మందబుద్ధులకు చైతన్య మకరంద సెలయేరు, "
                "దరిద్రులకు చింతామణి మాల, భవసాగరంలో మునిగినవారిని రక్షించే వరాహమూర్తి దంష్ట్ర అవుతుంది!"
            ),
            "exp1": (
                "Four unforgettable metaphors in one stanza: sun-island against ignorance, nectar-stream against dullness, "
                "gem-garland against lack, and Varaha's rescuing tusk against despair."
            ),
            "exp2": (
                "Notice how the poet turns every human struggle into a promise of uplift and light."
            ),
            "takeaway": "Grace meets every need with light, fresh energy, abundance, and rescue.",
            "story_title": "The Rescuing Tusk of Varaha",
            "story_source": "Bhagavata Purana — Varaha Avatar",
            "story_p1": (
                "When Mother Earth sank deep beneath the dark cosmic waters, all hope seemed lost."
            ),
            "story_p2": (
                "Lord Vishnu appeared as mighty Varaha, dove fearlessly down, and gently lifted the earth back into the bright sunlight."
            ),
            "story_moral": "No matter how deep a setback feels, steady grace lifts you back into the light.",
            "story_q": "What four metaphors describe the Goddess's grace in Verse 3?",
            "img1": "western-ghats-peak.jpg",
            "img2": "dharma_04_feeding_hungry_guest.jpg",
            "text_type_ta": "சாக்த ஸ்தோத்திரம் (Soundarya Lahari)",
            "tradition_ta": "ஸ்ரீ ஆதி சங்கராசார்யர் மரபு",
            "recit_note": "Break long compounds smoothly—pause after 'dvīpanagarī', 'srutijharī', and 'guṇanikā'.",
            "scholarly_h1": "A Sun-City Against Ignorance",
            "scholarly_p1": (
                "Notice the core promise comes first: dispelling 'avidya' (ignorance). Learning and inner clarity are the highest wealth."
            ),
            "callout1": "When confused, pause and ask for clear light.",
            "scholarly_h2": "Poetic Crescendo",
            "scholarly_p2": (
                "Soundarya Lahari builds momentum line by line, leaving the listener refreshed and hopeful."
            ),
            "callout2": "Close Chapter 6 with one soft 'Om Sri Matre Namah.'",
            "activity": "Pick one of the four metaphors (sun, nectar, gem, rescue) and explain why it speaks to you today.",
            "parent_note": "Wonderful verse for building hope when children face tough challenges.",
        },
    ],
    "7": [
        {
            "code": "7.1",
            "title_ta": "கந்தர் அநுபூதி 1: ஆடும் பரிவேல்",
            "title_en": "Kandar Anubhuthi v1: Aadum Parivel",
            "original_lang": "ta",
            "original_script": (
                "ஆடும் பரிவேல் அணிசேவல் எனப்\n"
                "பாடும் பணியே பணியா அருள்வாய்\n"
                "தேடும் கயமா முகனைச் செருவில்\n"
                "சாடும் தனியானைச் சகோதரனே"
            ),
            "translit": (
                "āḍum parivēl aṇisēval eṉap\n"
                "pāḍum paṇiyē paṇiyā aruḷvāy\n"
                "thēḍum kayamā muganaich cheruvil\n"
                "sāḍum thaṉiyāṉaich sagōdharaṉē"
            ),
            "source": "Arunagirinathar — Kandar Anubhuthi, Verse 1",
            "padavurai": (
                "ஆடும் பரி = dancing peacock mount; வேல் = luminous spear (vel); அணிசேவல் = graceful rooster banner; "
                "பாடும் பணியே பணியா அருள்வாய் = grant that singing Your praise be my chief duty; "
                "கயமாமுகன் = elephant-faced foe Gajasura; தனியானைச் சகோதரனே = brother of Lord Ganesha."
            ),
            "meaning_en": (
                "O younger brother of Lord Ganesha—who defeated the elephant-faced foe in battle! "
                "Grant me the blessing that my lifelong service be to sing with joy of Your dancing peacock, "
                "Your luminous Vel, and Your graceful rooster banner!"
            ),
            "meaning_ta": (
                "ஆடும் மயிலும், கூரிய வேலும், அழகிய சேவற்கொடியும் எனப் போற்றிப் பாடும் திருப்பணியே என் "
                "முதன்மைப் பணியாக அருள்புரிவாயாக! யானைமுக அசுரனைப் போரில் வென்ற தனிப்பெரும் யானையான "
                "விநாயகரின் இளைய சகோதரனே!"
            ),
            "meaning_hi": (
                "हाथी-मुख वाले गजासुर को युद्ध में पराजित करने वाले भगवान गणेश के अनुज! "
                "कृपा कीजिए कि आपके नृत्य करते मयूर, तेजस्वी वेल (भाले) और सुंदर कुक्कुट-ध्वज का गुणगान ही "
                "मेरा प्रमुख जीवन-कर्तव्य बन जाए!"
            ),
            "meaning_te": (
                "గజాసురుని సంహరించిన వినాయకుని సోదరా! నీ నాట్యమాడే నెమలి, తేజోమయ వేల్ మరియు "
                "సుందర కోడి పతాకాన్ని కీర్తించడమే నా ప్రధాన కర్తవ్యంగా అనుగ్రహించు!"
            ),
            "exp1": (
                "Arunagirinathar opens Kandar Anubhuthi ('Direct Experience of Skanda') with joyful simplicity: "
                "let singing of courage (Vel), beauty (peacock), and dawn-awakening (rooster) become my daily rhythm."
            ),
            "exp2": (
                "Notice the sweet family affection—honoring Murugan right alongside His elder brother Ganesha."
            ),
            "takeaway": "Joyful remembrance of courage and clarity turns daily duty into delight.",
            "story_title": "The Awakening Call of the Rooster Banner",
            "story_source": "Tamil Kaumara Symbolism",
            "story_p1": (
                "Before sunrise, the rooster greets the dark sky with a crisp call announcing that dawn is arriving."
            ),
            "story_p2": (
                "So Murugan's rooster banner reminds learners to wake up early, shed laziness, and welcome fresh clarity."
            ),
            "story_moral": "Waking with purpose sets a bright tone for the entire day.",
            "story_q": "What three emblems of Lord Murugan are praised in Verse 1?",
            "img1": "grade10_arunagirinathar_murugan_grace.jpg",
            "img2": "sacred_peacock_grove.jpg",
            "text_type_ta": "கந்தர் அநுபூதி — அருள் இலக்கியம்",
            "tradition_ta": "அருணகிரிநாதர் — கௌமார நெறி",
            "recit_note": "Recite in brisk, lilting four-beat cadence (kaliviruttham).",
            "scholarly_h1": "Vel — Piercing Clarity",
            "scholarly_p1": (
                "Deep, wide, and sharp—the Vel symbolizes a clear, focused intellect that pierces through confusion and fear."
            ),
            "callout1": "Sharp focus + kind heart = true Vel energy.",
            "scholarly_h2": "Fifty-One Jewels of Experience",
            "scholarly_p2": (
                "Every single quatrain in Kandar Anubhuthi is treasured as a complete meditation seed."
            ),
            "callout2": "Keep Verse 1 bright and joyful.",
            "activity": "Say 'Vetri Vel Muruganukku Arohara!' softly once and list one goal you will tackle with sharp focus.",
            "parent_note": "Great opening chant for children beginning a new school year.",
        },
        {
            "code": "7.2",
            "title_ta": "கந்தர் அநுபூதி 2: உல்லாச நிராகுல யோக",
            "title_en": "Kandar Anubhuthi v2: Ullam Urugi",
            "original_lang": "ta",
            "original_script": (
                "உல்லாச நிராகுல யோக இதச்\n"
                "சல்லாப விநோதனும் நீ அலையோ\n"
                "எல்லாம் அற என்னை இழந்த நலம்\n"
                "சொல்லாய் முருகா சுரபூபதியே"
            ),
            "translit": (
                "ullāsa nirākula yōga idhach\n"
                "challāpa vinōdhaṉum nī alaiyō\n"
                "ellām aṟa eṉṉai izhandha nalam\n"
                "sollāy murugā surapūbadhiyē"
            ),
            "source": "Arunagirinathar — Kandar Anubhuthi, Verse 2",
            "padavurai": (
                "உல்லாச = radiant joy; நிராகுல = free of worry/agitation; யோக இதச் சல்லாப விநோதன் = delightful companion in peaceful yoga; "
                "எல்லாம் அற = letting go of all clinging; என்னை இழந்த நலம் = blessing of losing the small ego; "
                "சுரபூபதியே = sovereign of the celestials."
            ),
            "meaning_en": (
                "Are You not the blissful, worry-free delight of serene yogic dialogue? "
                "O Murugan, Lord of the celestials, tell me the wonder of that grace where all clinging ceases "
                "and even the small selfish 'I' melts peacefully away!"
            ),
            "meaning_ta": (
                "மகிழ்ச்சியும் கவலையற்ற அமைதியும் நிறைந்த யோக இன்பத் தோழனும் நீயல்லவோ? "
                "எல்லாப் பற்றுகளும் அற்று, என் சிறு அகங்காரத்தை இழந்த நலத்தை எனக்குச் சொல்லி அருள்வாய், "
                "தேவர்கள் தலைவனான முருகா!"
            ),
            "meaning_hi": (
                "क्या आप ही उल्लास और चिन्ता-रहित योग-संवाद के आनंदमय सहचर नहीं हैं? "
                "हे देवराज मुरुगन! सब आसक्तियों से मुक्त होकर छोटे अहंकार को खो देने का वह अद्भुत सुख मुझे बताइए!"
            ),
            "meaning_te": (
                "ఆనందమూ, చింతలేని యోగ సంభాషణకూ ఆధారమైన మిత్రుడవు నీవు కాదా? "
                "ఓ మురుగా, సమస్త బంధాలు వీడి అహంకారాన్ని కోల్పోయిన ఆ మహాసుఖాన్ని నాకు తెలియజేయి!"
            ),
            "exp1": (
                "Notice the sparkling word 'nirakula'—completely free of inner worry! Arunagirinathar describes spirituality "
                "not as heavy sadness, but as 'ullasa'—light, sparkling joy."
            ),
            "exp2": (
                "Losing the small stubborn ego ('ennai izhandha nalam') brings relief—like setting down a heavy backpack after a long hike."
            ),
            "takeaway": "Setting down stubborn ego feels light, joyful, and free of worry.",
            "story_title": "Setting Down the Heavy Backpack",
            "story_source": "Mountain Hike Analogy",
            "story_p1": (
                "Halfway up Palani hill, a young hiker realized he was carrying five unnecessary rocks inside his pack just to prove he could."
            ),
            "story_p2": (
                "Once he set them down gently, the final climb felt light, breezy, and full of laughter."
            ),
            "story_moral": "Letting go of unnecessary pride and worry makes life's climb joyful.",
            "story_q": "What two joyful qualities does 'ullasa nirakula' describe?",
            "img1": "sacred_peacock_grove.jpg",
            "img2": "western_ghats_hermitage.jpg",
            "text_type_ta": "கந்தர் அநுபூதி — அருள் இலக்கியம்",
            "tradition_ta": "அருணகிரிநாதர் — கௌமார நெறி",
            "recit_note": "Keep a serene, smiling cadence on 'ullāsa nirākula yōga'.",
            "scholarly_h1": "Authentic Verse 2 Text",
            "scholarly_p1": (
                "Verified verbatim from Kandar Anubhuthi Verse 2 ('உல்லாச நிராகுல யோக இதச் சல்லாப...')."
            ),
            "callout1": "Notice 'யோகம்' here means joyful harmony, not strain.",
            "scholarly_h2": "Peaceful Surrender",
            "scholarly_p2": (
                "Releasing the need to control every detail opens space for calm creativity."
            ),
            "callout2": "Give your best effort, then exhale worry.",
            "activity": "Write down one unnecessary worry on scratch paper, crumple it lightly, and take 3 peaceful breaths.",
            "parent_note": "Help teens distinguish healthy preparation from anxious overthinking.",
        },
        {
            "code": "7.3",
            "title_ta": "கந்தர் அநுபூதி 49: தன்னந் தனி நின்றது",
            "title_en": "Kandar Anubhuthi v49: Urudhaari",
            "original_lang": "ta",
            "original_script": (
                "தன்னந் தனிநின்றது தான் அறிய\n"
                "இன்னம் ஒருவர்க் கிசைவிப்பதுவோ\n"
                "மின்னும் கதிர்வேல் விகிர்தா நினைவார்\n"
                "கின்னம் களையும் கிருபைசூழ் சுடரே"
            ),
            "translit": (
                "thaṉṉan thaṉiniṉṟadhu dhāṉ aṟiya\n"
                "iṉṉam oruvark kisaivippadhuvō\n"
                "miṉṉum kadhirvēl vigirdhā niṉaivār\n"
                "kiṉṉam kaḷaiyum kirubaisūzh suḍarē"
            ),
            "source": "Arunagirinathar — Kandar Anubhuthi, Verse 49",
            "padavurai": (
                "தன்னந்தனி நின்றது = That which stands alone in pure stillness; தானறிய = to know oneself directly; "
                "மின்னூம் கதிர்வேல் = gleaming radiant Vel; விகிர்தா = wondrous Lord; "
                "நினைவார் கின்னம் களையும் = who removes the sorrow of those who remember Him; "
                "கிருபை சூழ் சுடரே = flame encircled by grace."
            ),
            "meaning_en": (
                "To directly experience That which stands alone in pure stillness—how could it ever be borrowed from another? "
                "O wondrous Lord of the gleaming radiant Vel, O luminous flame encircled by compassion, "
                "who removes the sorrow of all who hold You in remembrance!"
            ),
            "meaning_ta": (
                "தன்னந்தனியே நிற்கும் மெய்ப்பொருளைத் தானே உணர்வதற்கு வேறொருவர் துணை வேண்டுமோ? "
                "ஒளிரும் கதிர்வேல் ஏந்திய விகிர்தனே! உன்னை நினைப்போரின் துயரைப் போக்கும் கருணை சூழ்ந்த சுடரே!"
            ),
            "meaning_hi": (
                "जो परम तत्त्व अपने-आप में अकेला व शांत स्थित है, उसका अनुभव किसी और के सहारे कैसे हो सकता है? "
                "चमकते वेलधारी हे अद्भुत प्रभु! स्मरण करने वालों की व्यथा हरने वाले कृपा से घिरे ज्योति-स्वरूप!"
            ),
            "meaning_te": (
                "ఏకాకిగా, నిశ్చలంగా నిలిచిన పరమ సత్యాన్ని తాను స్వయంగా తెలుసుకోవడానికి మరొకరి అవసరం ఏమిటి? "
                "ప్రకాశించే వేల్ ధరించిన ప్రభువా! నిన్ను తలచుకునే వారి దుఃఖాన్ని తొలగించే కరుణాజ్యోతి!"
            ),
            "exp1": (
                "As Kandar Anubhuthi nears its climax, the voice becomes razor-clear: you must taste calm stillness directly for yourself—"
                "just as nobody else can taste honey on your behalf."
            ),
            "exp2": (
                "Yet the poet balances Advaitic boldness with tender warmth: 'kirubai soozh sudare'—a radiant lamp wrapped in compassion."
            ),
            "takeaway": "Nobody else can experience peace for you—take one quiet minute each day to taste it yourself.",
            "story_title": "Tasting Honey for Yourself",
            "story_source": "Classical Spiritual Analogy",
            "story_p1": (
                "Two friends read ten books describing the exact sweetness of forest honey, yet still wondered what it was like."
            ),
            "story_p2": (
                "Finally they dipped a tiny spoon and tasted one drop. Both laughed softly—one taste said more than a hundred chapters."
            ),
            "story_moral": "Direct quiet practice completes every lesson you read.",
            "story_q": "What radiant phrase closes Verse 49?",
            "img1": "thavam_tapas_meditation.jpg",
            "img2": "grade10_arunagirinathar_murugan_grace.jpg",
            "text_type_ta": "கந்தர் அநுபூதி — அருள் இலக்கியம்",
            "tradition_ta": "அருணகிரிநாதர் — கௌமார நெறி",
            "recit_note": "Pause gently on 'kirubaisūzh suḍarē' and feel its quiet warmth.",
            "scholarly_h1": "Authentic Verse 49 Text",
            "scholarly_p1": (
                "Verified verbatim from Kandar Anubhuthi Verse 49 ('தன்னந் தனிநின்றது...')."
            ),
            "callout1": "Direct experience ('anubhuthi') is the heart of the title.",
            "scholarly_h2": "Removing Kinnah (Weariness)",
            "scholarly_p2": (
                "'Kinnam' means quiet dejection or heaviness—dissolved by remembering a flame wrapped in grace."
            ),
            "callout2": "Keep a single lamp image in mind when tired.",
            "activity": "Sit quietly looking at a soft lamp or candle flame (or sunrise) for 60 silent seconds.",
            "parent_note": "Encourage kids to notice the difference between reading about calm and feeling calm.",
        },
        {
            "code": "7.4",
            "title_ta": "கந்தர் அநுபூதி 51: உருவாய் அருவாய்",
            "title_en": "Kandar Anubhuthi v51: Uruvai Aruvai",
            "original_lang": "ta",
            "original_script": (
                "உருவாய் அருவாய் உளதாய் இலதாய்\n"
                "மருவாய் மலராய் மணியாய் ஒளியாய்க்\n"
                "கருவாய் உயிராய்க் கதியாய் விதியாய்க்\n"
                "குருவாய் வருவாய் அருள்வாய் குகனே"
            ),
            "translit": (
                "uruvāy aruvāy uḷadhāy iladhāy\n"
                "maruvāy malarāy maṇiyāy oḷiyāyk\n"
                "karuvāy uyirāyk kadhiyāy vidhiyāyk\n"
                "guruvāy varuvāy aruḷvāy gugañē"
            ),
            "source": "Arunagirinathar — Kandar Anubhuthi, Verse 51 (Grand Finale)",
            "padavurai": (
                "உருவாய் அருவாய் = with form and formless; உளதாய் இலதாய் = manifest and beyond description; "
                "மருவாய் மலராய் = fragrance and flower; மணியாய் ஒளியாய் = gem and its radiance; "
                "கருவாய் உயிராய் = womb/seed and living breath; கதியாய் விதியாய் = refuge and order; "
                "குருவாய் வருவாய் அருள்வாய் குகனே = come as my Guru and bestow grace, O Guha!"
            ),
            "meaning_en": (
                "With form and without form, visible and invisible, as fragrance and as flower, as jewel and as its radiance, "
                "as seed and as living breath, as refuge and as guiding order—come as my Guru and bestow grace, O Lord Guha!"
            ),
            "meaning_ta": (
                "உருவமாகவும் அருவமாகவும், இருப்பதாகவும் இல்லாததாகவும், மணமாகவும் மலராகவும், மணியாகவும் ஒளியாகவும், "
                "கருவாகவும் உயிராகவும், கதியாகவும் விதியாகவும், குருவாக வந்து அருள்புரிவாயாக குகனே!"
            ),
            "meaning_hi": (
                "साकार और निराकार, व्यक्त और अव्यक्त, सुगन्ध और पुष्प, मणि और प्रकाश, बीज और प्राण, "
                "गति और विधि रूप—हे गुह! आप गुरु बनकर पधारें और कृपा प्रदान करें!"
            ),
            "meaning_te": (
                "రూపంగానూ అరూపంగానూ, ఉన్నదానిగానూ లేనిదానిగానూ, సుగంధంగా పూవుగా, మణిగా కాంతిగా, "
                "బీజంగా ప్రాణంగా, గతిగా విధిగా—ఓ గుహా! గురువై విచ్చేసి అనుగ్రహించు!"
            ),
            "exp1": (
                "The crowning jewel of all Tamil poetry! In just 16 effortless words, Arunagirinathar reconciles "
                "every philosophical debate—form and formless, flower and fragrance, gem and sparkle—and brings it home "
                "in a tender prayer: 'Guruvaai varuvaai, arulvaai Guhane!'"
            ),
            "exp2": (
                "For every global family, this single quatrain can be learned in five minutes and treasured for a lifetime."
            ),
            "takeaway": "One living truth shines in both visible beauty and invisible stillness—ask it to guide you as Guru.",
            "story_title": "The Gem and Its Sparkle",
            "story_source": "Tamil Vedantic Summary",
            "story_p1": (
                "A jeweler held up a sparkling ruby before his apprentice: 'Tell me—where does the stone end and its light begin?'"
            ),
            "story_p2": (
                "The apprentice smiled: 'They are inseparable—just like Guha's flower and fragrance, form and formless grace.'"
            ),
            "story_moral": "Life's deepest unity is found right inside everyday beauty.",
            "story_q": "What final form does Arunagirinathar invite Lord Guha to take in line 4?",
            "img1": "grade10_arunagirinathar_murugan_grace.jpg",
            "img2": "grade12_jivanmukti_36tattvas.jpg",
            "text_type_ta": "கந்தர் அநுபூதி — நிறைவுப் பாடல்",
            "tradition_ta": "அருணகிரிநாதர் — கௌமார நெறி",
            "recit_note": "Recite slowly in gentle paired beats; hold a quiet pause after 'Gugañē!'.",
            "scholarly_h1": "Six Paired Harmonies",
            "scholarly_p1": (
                "Form/Formless, Being/Beyond, Scent/Blossom, Gem/Light, Seed/Life, Goal/Path—complete synthesis in one breath."
            ),
            "callout1": "Memorize all 4 lines—the crown jewel of Tamil wisdom.",
            "scholarly_h2": "Why 'Guha'?",
            "scholarly_p2": (
                "'Guha' means 'He who dwells in the cave of the heart'—ever near in quiet honesty."
            ),
            "callout2": "Say 'Guha' softly when seeking inner clarity.",
            "activity": "Memorize Kandar Anubhuthi Verse 51 completely and recite it with your family this weekend.",
            "parent_note": "Wonderful anchor verse to conclude any family puja or study evening.",
        },
        {
            "code": "7.5",
            "title_ta": "திருப்புகழ்: முத்தைத்தரு பத்தித் திருநகை",
            "title_en": "Thiruppugazh: Muththai Tharu",
            "original_lang": "ta",
            "original_script": (
                "முத்தைத்தரு பத்தித் திருநகை\n"
                "அத்திக்கிறை சத்திச் சரவண\n"
                "முத்திக்கொரு வித்துக் குருபர …… எனவோதும்\n\n"
                "முக்கட்பர மற்குச் சுருதியின்\n"
                "முற்பட்டது கற்பித் திருவரும்\n"
                "முப்பத்துமு வர்க்கத் தமரரும் …… அடிபேணப்"
            ),
            "translit": (
                "mutthaittharu patthidh thirunagai\n"
                "atthikkiṟai satthich charavaṇa\n"
                "mutthikk-oru vitthuk gurupara ...... eṉavōdhum\n\n"
                "mukkaṭpara maṟkuch churudhiyiṉ\n"
                "muṟpaṭṭadhu kaṟpitth iruvarum\n"
                "muppatthumu varkkatth amararum ...... aḍipēṇap"
            ),
            "source": "Arunagirinathar — Thiruppugazh (Opening Stanzas, Thiruvannamalai)",
            "padavurai": (
                "முத்தைத்தரு பத்தித் திருநகை = pearl-like rows of radiant smile; அத்திக்கிறை = Lord of Devasena (raised by elephants); "
                "சத்திச் சரவண = born in Saravana lake holding Shakti's Vel; முத்திக்கொரு வித்து = single seed of liberation; "
                "குருபர = supreme Guru; முக்கட்பரமற்கு = to three-eyed Shiva; சுருதியின் முற்பட்டது = Om (Pranava), before the Vedas."
            ),
            "meaning_en": (
                "Praising You—O Lord of the pearl-like smile, beloved of Devasena, born in the Saravana pond holding the Shakti Vel, "
                "O single seed of liberation and supreme Guru!—You who gently whispered the meaning of Om (older than the Vedas) "
                "to three-eyed Lord Shiva himself, while all celestials adored Your sacred feet!"
            ),
            "meaning_ta": (
                "முத்துப் போன்ற வரிசைப் பற்களின் அழகிய சிரிப்பும், தெய்வானை மணவாளனும், சரவணப்பொய்கையில் உதித்த சக்திவேலனும், "
                "முக்திக்கான ஒப்பற்ற வித்தும், குருபரனும் என்று போற்றப்படும் முருகனே! முக்கண் சிவனுக்கே வேதத்தின் முன்னால் உள்ள "
                "ஓங்காரப் பொருளைக் கற்பித்தருளியவனே!"
            ),
            "meaning_hi": (
                "मोती-सी मधुर मुस्कान वाले, देवसेना के नाथ, शरवण सरोवर में प्रकट शक्ति-वेलधारी, मुक्ति के अद्वितीय बीज और "
                "परम गुरु हे मुरुगन! आपने त्रिनेत्र शिवजी को भी वेदों से पूर्व स्थित ओंकार का रहस्य सिखाया!"
            ),
            "meaning_te": (
                "ముత్యాల వంటి చిరునవ్వు కలవాడా, దేవసేనా నాథుడా, శరవణ తటాకంలో ఉద్భవించిన శక్తివేల్ ధారీ, "
                "ముక్తికి బీజం మరియు పరమ గురువా! త్రినేత్ర శివునికే వేదాలకు ముందటి ఓంకార రహస్యాన్ని బోధించినవాడా!"
            ),
            "exp1": (
                "Arunagirinathar's very first Thiruppugazh opens with lightning-crisp rhythmic poetry (chandam)! "
                " legend says Lord Murugan Himself gave the poet the first three words—'Muththai tharu'—to begin this immortal hymn."
            ),
            "exp2": (
                "Notice the tender pride of Swamimalai: even a child with humble wisdom can teach an elder when grounded in truth."
            ),
            "takeaway": "Rhythm trains attention; humility allows wisdom to shine at any age.",
            "story_title": "The First Three Words",
            "story_source": "Thiruvannamalai Arunagirinathar Tradition",
            "story_p1": (
                "Rescued from deep despair at Tiruvannamalai, Arunagirinathar wondered how an ordinary person could ever praise Lord Murugan."
            ),
            "story_p2": (
                "In stillness he received the opening phrase 'Muththai tharu,' and out poured over 1,300 sparkling rhythmic Thiruppugazh hymns."
            ),
            "story_moral": "One spark of grace can turn despair into lifelong joyful creativity.",
            "story_q": "What sacred word older than the Vedas did Murugan teach Lord Shiva?",
            "img1": "grade10_arunagirinathar_murugan_grace.jpg",
            "img2": "temple_architecture.jpg",
            "text_type_ta": "திருப்புகழ் — சந்தப் பாடல்",
            "tradition_ta": "அருணகிரிநாதர் — திருவண்ணாமலை",
            "recit_note": "Tap the steady 8-beat Adi tala gently on your knee while practicing 'mutthaittharu patthitthiru'.",
            "scholarly_h1": "Chandam — Rhythmic Architecture",
            "scholarly_p1": (
                "Thiruppugazh uses precise syllable patterns ('thanatthana thanatthana') that anchor the mind like a gentle drumbeat."
            ),
            "callout1": "Master slow clarity before increasing speed.",
            "scholarly_h2": "Om Before the Vedas",
            "scholarly_p2": (
                "Murugan teaching Pranava to Shiva honors listening with humility regardless of age or rank."
            ),
            "callout2": "Keep a curious beginner's mind.",
            "activity": "Clap softly while reciting line 1 ('Muththai-tharu patthi-thiru nagai') three times smoothly.",
            "parent_note": "Kids love the rhythmic challenge of Thiruppugazh—turn it into a joyful weekend family clap game!",
        },
        {
            "code": "7.6",
            "title_ta": "திருப்புகழ்: கைத்தல நிறைகனி",
            "title_en": "Thiruppugazh: Kaithala Niraikani",
            "original_lang": "ta",
            "original_script": (
                "கைத்தல நிறைகனி யப்பமொ டவல்பொரி\n"
                "கப்பிய கரிமுக ...... னடிபேணிக்\n"
                "கற்றிடு மடியவர் புத்தியி லுறைபவ\n"
                "கற்பக மெனவினை ...... கடிதேகும்\n\n"
                "மத்தமு மதியமும் வைத்திடு மரன்மகன்\n"
                "மற்பொரு திரள்புய ...... மதயானை\n"
                "மத்தள வயிறனை உத்தமி புதல்வனை\n"
                "மட்டவிழ் மலர்கொடு ...... பணிவேனே"
            ),
            "translit": (
                "kaitthala niṟaigani yappamo ḍavalpori\n"
                "kappiya karimuga ...... ṉaḍipēṇik\n"
                "kaṟṟiḍu maḍiyavar buddhiyi luṟaibava\n"
                "kaṟpaga meṉaviṉai ...... kaḍidhēgum\n\n"
                "matthamu madhiyamum vaitthiḍu maraṉmagaṉ\n"
                "maṟporu thiraḷbuya ...... madhayāṉai\n"
                "matthaḷa vayiṟaṉai utthami pudhalvaṉai\n"
                "maṭṭavizh malarkoḍu ...... paṇivēṉē"
            ),
            "source": "Arunagirinathar — Thiruppugazh (Vinayagar Invocation)",
            "padavurai": (
                "கைத்தல நிறைகனி = palm filled with sweet fruits; அப்பமொடு அவல்பொரி = appam, beaten rice, puffed rice; "
                "கரிமுகன் அடிபேணி = adoring the feet of elephant-faced Ganesha; கற்றிடும் அடியவர் புத்தியில் உறைபவ = dwelling inside learners' intellect; "
                "கற்பகம் என = like the wish-granting Kalpaka tree; வினை கடிதேகும் = obstacles swiftly depart; "
                "உத்தமி புதல்வனை = noble son of Goddess Uma; மட்டவிழ் மலர்கொடு பணிவேனே = I bow offering fresh honey-filled blossoms."
            ),
            "meaning_en": (
                "Adoring the feet of elephant-faced Lord Ganesha who delights in handfuls of fruit, appam, aval, and puffed rice—"
                "dwelling inside the intellect of diligent learners like a generous wish-granting tree, He swiftly clears all obstacles! "
                "Offering fresh blossoming flowers, I bow to the noble son of Shiva and Uma!"
            ),
            "meaning_ta": (
                "கையில் நிறைந்த பழம், அப்பம், அவல், பொரி ஆகியவற்றை விரும்பும் யானைமுகப் பெருமானின் திருவடிகளைப் போற்றி, "
                "கல்வி கற்கும் அடியவர்களின் புத்தியில் கற்பகமரம்போல் உறைபவனை வணங்கினால் தடைகள் விரைவில் நீங்கும்; "
                "உத்தமி உமையின் புதல்வனைப் புதுமலர் தூவி வணங்குவேன்!"
            ),
            "meaning_hi": (
                "हाथों में फल, अप्पम, चिवड़ा और खील धारण करने वाले गजानन के चरणों को भजते ही, "
                "विद्यार्थियों की बुद्धि में कल्पवृक्ष की भाँति विराजमान प्रभु समस्त विघ्नों को शीघ्र दूर करते हैं! "
                "मैं माँ उमा के उन सुपुत्र को ताजे पुष्पों से प्रणाम करता हूँ!"
            ),
            "meaning_te": (
                "చేతిలో పండ్లు, అప్పం, అటుకులు, పేలాలు ధరించిన గజముఖుని పాదాలను పూజిస్తే, "
                "విద్యార్థుల బుద్ధిలో కల్పవృక్షంలా కొలువైన ప్రభువు సకల ఆటంకాలను తొలగిస్తాడు! "
                "తాజా పుష్పాలతో ఆ ఉమాసుతునికి నేను నమస్కరిస్తాను!"
            ),
            "exp1": (
                "No Thiruppugazh recital begins without this affectionate Vinayagar salute! Notice the line "
                "'kaṟṟiḍu maḍiyavar buddhiyi luṟaibava'—He lives right inside the focused mind of earnest students."
            ),
            "exp2": (
                "Even more joyful: calling Ganesha the noble son of 'Utthami' (exemplary Mother Uma) honors both wisdom and family warmth."
            ),
            "takeaway": "Earnest learning invites clarity that swiftly clears every obstacle.",
            "story_title": "The First Scribe on Mount Meru",
            "story_source": "Mahabharata & Thiruppugazh Lore",
            "story_p1": (
                "Before composing the epic Mahabharata, Sage Vyasa prayed for a scribe swift and wise enough to keep pace with his verses."
            ),
            "story_p2": (
                "Lord Ganesha agreed—teaching learners everywhere to pause, think clearly, and write with precision and joy."
            ),
            "story_moral": "Patience and understanding are the best companions of any student.",
            "story_q": "Where does Arunagirinathar say Lord Ganesha dwells for diligent learners?",
            "img1": "scholar_palm_manuscript.jpg",
            "img2": "dharma_04_garland_making_puja.jpg",
            "text_type_ta": "திருப்புகழ் — விநாயகர் துதி",
            "tradition_ta": "அருணகிரிநாதர் — சந்தப் பாடல்",
            "recit_note": "Keep a cheerful, rolling tempo; traditionally sung at the start of every Thiruppugazh session.",
            "scholarly_h1": "Sweetness of Learning",
            "scholarly_p1": (
                "Fruits, appam, and aval symbolize the sweet harvest of patient effort."
            ),
            "callout1": "Always bow to Ganesha before beginning a new book or exam.",
            "scholarly_h2": "Also Recited at Skanda Sashti",
            "scholarly_p2": (
                "Global Tamil families sing this Vinayagar invocation at weddings, housewarmings, and music recitals."
            ),
            "callout2": "Keep the pronunciation of 'மத்தள வயிறனை' crisp and smiling.",
            "activity": "Chant the first four lines once at the start of your weekend study or music practice.",
            "parent_note": "Fun fact: this hymn also celebrates Ganesha writing the Mahabharata on the northern peak!",
        },
        {
            "code": "7.7",
            "title_ta": "திருப்புகழ்: ஏறுமயில் ஏறி விளையாடும் முகம் ஒன்றே",
            "title_en": "Thiruppugazh: Erumayil Eri",
            "original_lang": "ta",
            "original_script": (
                "ஏறுமயில் ஏறி விளையாடும் முகம் ஒன்றே\n"
                "ஈசருடன் ஞானமொழி பேசும் முகம் ஒன்றே\n"
                "கூறும் அடியார்கள் வினை தீர்க்கும் முகம் ஒன்றே\n"
                "குன்று உருவ வேல் வாங்கி நின்ற முகம் ஒன்றே\n"
                "மாறுபடு சூரரை வதைத்த முகம் ஒன்றே\n"
                "வள்ளியை மணம் புணர வந்த முகம் ஒன்றே\n"
                "ஆறுமுகம் ஆன பொருள் நீ அருள வேண்டும்\n"
                "ஆதி அருணாசலம் அமர்ந்த பெருமாளே"
            ),
            "translit": (
                "ēṟumayil ēṟi viḷaiyāḍum mugam oṉṟē\n"
                "īsaruḍaṉ ñāṉamozhi pēsum mugam oṉṟē\n"
                "kūṟum aḍiyārgaḷ viṉai thīrkkum mugam oṉṟē\n"
                "kuṉṟu uruva vēl vāṅgi niṉṟa mugam oṉṟē\n"
                "māṟupaḍu sūrarai vadhaittha mugam oṉṟē\n"
                "vaḷḷiyai maṇam puṇara vandha mugam oṉṟē\n"
                "āṟumugam āṉa poruḷ nī aruḷa vēṇḍum\n"
                "ādhi aruṇāsalam amarndha perumāḷē"
            ),
            "source": "Arunagirinathar — Thiruppugazh 1328 (Tiruvannamalai)",
            "padavurai": (
                "ஏறுமயில் ஏறி விளையாடும் முகம் = playful face riding the peacock; ஈசருடன் ஞானமொழி பேசும் முகம் = wise face teaching Shiva; "
                "அடியார்கள் வினை தீர்க்கும் முகம் = compassionate face easing devotees' struggles; குன்று உருவ வேல் வாங்கி = holding the Vel that pierced ignorance's hill; "
                "வள்ளியை மணம் புணர வந்த முகம் = affectionate face wooing Valli; ஆறுமுகம் ஆன பொருள் = meaning of the six faces; "
                "ஆதி அருணாசலம் அமர்ந்த பெருமாளே = Lord seated at ancient Tiruvannamalai."
            ),
            "meaning_en": (
                "One face plays joyfully riding the peacock; one speaks wisdom with Lord Shiva; "
                "one clears the struggles of faithful devotees; one stands holding the Vel that pierces obstacles; "
                "one vanquishes stubborn ego-forces; one comes lovingly to wed Valli—O Lord seated at ancient Arunachalam, "
                "may You reveal the grace of Your Six Faces to me!"
            ),
            "meaning_ta": (
                "மயிலில் ஏறி விளையாடும் திருமுகம் ஒன்று; ஈசனோடு ஞானமொழி பேசும் திருமுகம் ஒன்று; "
                "அடியார் வினை தீர்க்கும் திருமுகம் ஒன்று; குன்றைத் துளைக்க வேல் ஏந்திய திருமுகம் ஒன்று; "
                "சூரரை வென்ற திருமுகம் ஒன்று; வள்ளியை மணக்க வந்த திருமுகம் ஒன்று—ஆதி அருணாசலத்தில் "
                "அமர்ந்த ஆறுமுகப் பெருமாளே, உன் அருளை எனக்குத் தந்தருள்வாய்!"
            ),
            "meaning_hi": (
                "एक मुख मयूर पर क्रीड़ा करता है; एक शिवजी से ज्ञान-संवाद करता है; एक भक्तों के कष्ट दूर करता है; "
                "एक पर्वत-भेदी वेल धारण करता है; एक असुरों का संहार करता है; एक वल्ली से स्नेहपूर्वक विवाह रचाता है—"
                "हे आदि अरुणाचल में विराजमान षड्मुख प्रभु! अपनी कृपा प्रदान कीजिए!"
            ),
            "meaning_te": (
                "ఒక ముఖం నెమలిపై క్రీడిస్తుంది; ఒకటి శివునితో జ్ఞానసంభాషణ చేస్తుంది; ఒకటి భక్తుల కష్టాలను తీరుస్తుంది; "
                "ఒకటి కొండను చీల్చే వేల్ పట్టింది; ఒకటి అసురులను జయించింది; ఒకటి వల్లిని ప్రేమగా పెళ్లాడింది—"
                "ఆది అరుణాచలంలో కొలువైన షణ్ముఖ ప్రభువా! నీ అనుగ్రహాన్ని ప్రసాదించు!"
            ),
            "exp1": (
                "What a joyful finale to Book 823! Each of Murugan's six faces models one human balance: "
                "playful joy, wise dialogue, compassionate help, focused strength, moral courage, and tender family love."
            ),
            "exp2": (
                "Together across all seven chapters—from Nirvana Shatakam to Erumayil Eri—you now carry a treasury of "
                "49 authentic Sanskrit and Tamil temple hymns wherever life takes you!"
            ),
            "takeaway": "Balance your life with all six faces: play, wisdom, compassion, focus, courage, and love.",
            "story_title": "Six Faces, One Harmonious Life",
            "story_source": "Grand Finale Reflection — Book 823",
            "story_p1": (
                "A teacher asked her graduating Level 3 chanting class which face of Shanmukha mattered most."
            ),
            "story_p2": (
                "After thinking happily, the students answered together: 'All six! Just like learning both Sanskrit and Tamil hymns, "
                "every face keeps us balanced and bright.'"
            ),
            "story_moral": "Complete living balances joy, learning, courage, and gentle love.",
            "story_q": "Name any three of the six acts of Lord Murugan praised in this Thiruppugazh.",
            "img1": "grade10_arunagirinathar_murugan_grace.jpg",
            "img2": "sacred_peacock_grove.jpg",
            "text_type_ta": "திருப்புகழ் — நிறைவுப் பாடல் (1328)",
            "tradition_ta": "அருணகிரிநாதர் — திருவண்ணாமலை",
            "recit_note": "Sing warmly and joyfully, letting the six 'mugam oṉṟē' lines rise steadily to the closing blessing.",
            "scholarly_h1": "Shanmukha — Sixfold Wholeness",
            "scholarly_p1": (
                "Six faces look in all directions—four quarters, above, and within—signifying mindful awareness across every situation."
            ),
            "callout1": "Celebrate finishing all 49 hymns of Book 823!",
            "scholarly_h2": "Gateway to Level 4",
            "scholarly_p2": (
                "Having mastered these Ashtakams, Pathigams, and Thiruppugazh rhythms, you are ready for Bhagavad Gita, "
                "Aditya Hridaya, and classical Sahasranama studies in Book 824."
            ),
            "callout2": "Keep chanting slowly with meaning every single day.",
            "activity": "Celebrate completing Level 3 by chanting one Sanskrit and one Tamil favorite together with family!",
            "parent_note": "Congratulate your learner warmly for completing Book 823 (all 7 chapters, 49 authentic hymns).",
        },
    ],
}


def build_lesson(item: dict) -> dict:
    lang_label = "Sanskrit Devanagari" if item["original_lang"] == "sa" else "original Tamil script"
    return {
        "code": item["code"],
        "title_ta": item["title_ta"],
        "title_en": item["title_en"],
        "original_script": item["original_script"],
        "original_lang": item["original_lang"],
        "verse_ta": item["original_script"],
        "translit": item["translit"],
        "source": item["source"],
        "padavurai": item["padavurai"],
        "meaning_en": item["meaning_en"],
        "meaning_ta": item["meaning_ta"],
        "meaning_hi": item["meaning_hi"],
        "meaning_te": item["meaning_te"],
        "meaning": f"{item['meaning_ta']}\n\nEnglish: {item['meaning_en']}",
        "exposition_paragraphs": [item["exp1"], item["exp2"]],
        "key_takeaway": item["takeaway"],
        "story_placement": "After Exposition",
        "story_title": item["story_title"],
        "story_source": item["story_source"],
        "story_paragraphs": [item["story_p1"], item["story_p2"]],
        "story_moral": item["story_moral"],
        "story_questions": [item["story_q"]],
        "image": item["img1"],
        "image_2": item["img2"],
        "questions": {
            "what": f"What is the core message of '{item['title_en']}'?",
            "how": f"How should global NRI families recite '{item['title_en']}' accurately?",
            "who": f"Who composed or revealed this sacred hymn ({item['source']})?",
            "when": "When is the best time of day or week to chant this passage?",
            "where": "Where can learners apply this verse's teaching beyond the prayer room?",
            "why": "Why is it important to read the meaning alongside the original script?",
            "while": "What calm inner posture should we keep while reciting this verse?",
        },
        "question_answers": {
            "what": item["meaning_en"],
            "how": f"Read the {lang_label} line slowly using the transliteration guide, articulating every syllable clearly. {item['recit_note']}",
            "who": f"This authentic public-domain hymn comes from {item['source']}.",
            "when": "Quiet early morning after freshening up or calm evening lamp-lighting time is ideal for steady recall.",
            "where": f"Apply it at school, work, and home by practicing: {item['takeaway']}",
            "why": "As Sivapuranam reminds us ('porul unarndhu solluvaar'), chanting with understanding turns sound into living character.",
            "while": "Sit upright with relaxed shoulders, soft breath, folded palms, and sincere gratitude.",
        },
        "duty_3ds": {
            "kadamai": f"Practice chanting '{item['title_en']}' cleanly once today with its meaning: {item['takeaway']}",
            "kattuppadu": "Maintain steady posture, calm breath, and clear pronunciation without rushing or multitasking.",
            "kanniyam": "Speak truthfully, treat elders and peers gently, and honor sacred verses with quiet dignity.",
        },
        "activity": item["activity"],
        "parent_note": item["parent_note"],
        "sacred_text_study": {
            "text_type_ta": item["text_type_ta"],
            "tradition_ta": item["tradition_ta"],
            "stanzas_ta": item["original_script"],
            "stanzas_en": f"{item['translit']}\n\n{item['meaning_en']}",
            "word_by_word": item["padavurai"],
            "deep_commentary": f"{item['exp1']} {item['exp2']}",
            "recitation_note": item["recit_note"],
        },
        "scholarly_reading": [
            {
                "kind": "philology",
                "heading_ta": item["scholarly_h1"],
                "paragraphs": [item["scholarly_p1"]],
                "callout_ta": item["callout1"],
            },
            {
                "kind": "practice",
                "heading_ta": item["scholarly_h2"],
                "paragraphs": [item["scholarly_p2"]],
                "callout_ta": item["callout2"],
            },
        ],
    }


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    entry = next(b for b in manifest["books"] if b["key"] == "823")

    chapters_out = []
    for ch in entry["chapters"]:
        cnum = str(ch["num"])
        cmeta = CHAPTER_META[cnum]
        raw_lessons = LESSONS[cnum]
        assert len(raw_lessons) == 7, f"Ch {cnum} expected 7 lessons, got {len(raw_lessons)}"
        chapters_out.append({
            "num": cnum,
            "ch_num": int(cnum),
            "neri_badge": cmeta["neri_badge"],
            "title_ta": ch["title_ta"],
            "title_en": ch["title_en"],
            "title_hi": ch["title_hi"],
            "title_te": ch["title_te"],
            "hero_image": ch["hero_image"],
            "intro": cmeta["intro"],
            "learning_outcomes": cmeta["learning_outcomes"],
            "lessons": [build_lesson(ls) for ls in raw_lessons],
        })

    book = {
        "key": "823",
        "grade": "NRI-L3",
        "book_num": entry["book_num"],
        "level": entry["level"],
        "slug": entry["slug"],
        "short_en": entry["short_en"],
        "series": entry["series_en"],
        "seriesId": entry["series_id"],
        "series_ta": entry["series_ta"],
        "tier": entry["tier"],
        "tier_ta": entry["tier_ta"],
        "wing_badge": entry["wing_badge"],
        "course_tier": entry["course_tier"],
        "title_ta": entry["title_ta"],
        "title_en": entry["title_en"],
        "title_hi": entry["title_hi"],
        "title_te": entry["title_te"],
        "subtitle_en": entry["subtitle_en"],
        "subtitle_ta": entry["subtitle_ta"],
        "subtitle_hi": entry["subtitle_hi"],
        "subtitle_te": entry["subtitle_te"],
        "stage_ta": entry["tier_ta"],
        "sources_line": entry["sources_line"],
        "cover_image": entry["cover_image"],
        "layout_standard": manifest["layout_standard"],
        "curriculum_profile": {
            "audience": "Grades 7–9 & Committed Global NRI Families",
            "mode": "Side-by-Side Original Script + Transliteration | 4-Language Meaning (EN/TA/HI/TE)",
            "edition": "NRI Slokas, Mantras & Pathigams — 5-Level Complete Series (Level 3 of 5)",
        },
        "chapters": chapters_out,
    }

    text = json.dumps(book, ensure_ascii=False, indent=2)
    low = text.lower()
    found_banned = [bp for bp in BANNED_PHRASES if bp.lower() in low]
    if found_banned:
        raise ValueError(f"Banned phrases detected: {found_banned}")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(text, encoding="utf-8")
    print(f"WROTE {OUT_PATH} ({OUT_PATH.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
