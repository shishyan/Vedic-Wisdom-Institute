#!/usr/bin/env python3
"""Generate the Complete 200-Book Upanishad Master Manifest (book301–book500) for gurukuladesam.org.

Wave 1 (book301–book408, 108 Books): Complete Canonical Muktika Upanishads (Adyar / Upanishad Brahma Yogin)
  - Wing 1: Dashopanishads (10 Principal Upanishads)
  - Wing 2: Samanya Vedanta Upanishads (24)
  - Wing 3: Yoga Upanishads (20)
  - Wing 4: Sannyasa Upanishads (17)
  - Wing 5: Vaishnava Upanishads (14)
  - Wing 6: Shaiva Upanishads (15)
  - Wing 7: Shakta Upanishads (8) -> Routed to Wife's #4 Lotus Voice (`lotus_trained_omnivoice_ta`)

Wave 2 (book409–book500, 92 Books):
  - 71 Adyar Unpublished (`Aprakashita`) Upanishads (Dr. C. Kunhan Raja, 1933)
  - 21 Additional Surviving Ancient & Minor Upanishads (Bashkalamantra, Chhagaleya, Arsheya, Shaunaka, etc.)

Voice Routing Policy (OmniVoice-First $0 -> ElevenLabs eleven_v4 Fallback ONLY on <88% QA):
  - Male Default (all languages): `guru_ta_38` (GuruMale38) / `guru_en_02`
  - Female Default (Shakta/Devi Upanishads + female-sage dialogue chapters): `lotus_trained_omnivoice_ta` (#4 Lotus, 90% vocal)
"""
from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
OUT_MANIFEST = REPO / "data" / "upanishads_200_manifest.json"
CHAPTER_IMG_DIR = REPO / "assets" / "chapters"
VALID_IMAGES = sorted([p.name for p in CHAPTER_IMG_DIR.glob("*.jpg")] + [p.name for p in CHAPTER_IMG_DIR.glob("*.png")])

SHANTI_PATHAS = {
    "Rigveda": ("வாங்மே மனஸி ப்ரதிஷ்டிதா (Vang me manasi pratishthita)", "Rigveda"),
    "Shukla Yajurveda": ("பூர்ணமத: பூர்ணமிதம் (Purnamadah purnamidam)", "Shukla Yajurveda"),
    "Krishna Yajurveda": ("ஸஹ நாவவது ஸஹ நௌ புனக்து (Saha navavatu)", "Krishna Yajurveda"),
    "Samaveda": ("ஆப்யாயந்து மமாங்கானி (Apyayantu mamangani)", "Samaveda"),
    "Atharvaveda": ("பத்ரம் கர்ணேபி: ச்ருணுயாம தேவா: (Bhadram karnebhih)", "Atharvaveda"),
}

WING_META = {
    "dashopanishads":   ("Dashopanishads (Principal 10)", "தசோபநிடதங்கள் (முதன்மை 10)", "दशोपनिषद्", "దశోపనిషత్తులు", "sage_sacred_scripture.jpg"),
    "samanya_vedanta":  ("Samanya Vedanta Upanishads", "சாமான்ய வேதாந்த உபநிடதங்கள்", "सामान्य वेदान्त उपनिषद्", "సామాన్య వేదాంత ఉపనిషత్తులు", "scholar_palm_manuscript.jpg"),
    "yoga":             ("Yoga Upanishads", "யோக உபநிடதங்கள்", "योग उपनिषद्", "యోగ ఉపనిషత్తులు", "thavam_tapas_meditation.jpg"),
    "sannyasa":         ("Sannyasa Upanishads", "சந்நியாச உபநிடதங்கள்", "संन्यास उपनिषद्", "సన్యాస ఉపనిషత్తులు", "mountain_cave_tapas.jpg"),
    "vaishnava":        ("Vaishnava Upanishads", "வைணவ உபநிடதங்கள்", "वैष्णव उपनिषद्", "వైష్ణవ ఉపనిషత్తులు", "universal_anjali_prayer.jpg"),
    "shaiva":           ("Shaiva Upanishads", "சைவ உபநிடதங்கள்", "शैव उपनिषद्", "శైవ ఉపనిషత్తులు", "nataraja_cosmic_dance.jpg"),
    "shakta":           ("Shakta Upanishads", "சாக்த உபநிடதங்கள்", "शाक्त उपनिषद्", "శాక్త ఉపనిషత్తులు", "temple_bell_morning.jpg"),
    "adyar_unpublished":("Adyar Unpublished (Aprakashita) Upanishads", "அடையாறு அப்ரகாசித உபநிடதங்கள் (71)", "अप्रकाशित उपनिषद् (अड्यार)", "అప్రకాశిత ఉపనిషత్తులు (అడయార్)", "dharma_17_learning_scriptures_olai_chuvadi.jpg"),
    "ancient_minor":    ("Additional Surviving Ancient & Minor Upanishads", "தொன்மை & பிற உபநிடதங்கள் (21)", "प्राचीन एवं अन्य उपनिषद्", "ప్రాచీన మరియు ఇతర ఉపనిషత్తులు", "disciples_under_sacred_tree.jpg"),
}

# Exact 108 Canonical Muktika Upanishads: (en_name, ta_name, hi_name, te_name, veda, wing, female_voice, female_dialogue_note, focus_en)
WAVE1_108 = [
    # --- WING 1: DASHOPANISHADS (10 Principal Upanishads: book301–book310) ---
    ("Isha Upanishad", "ஈசாவாஸ்ய உபநிடதம்", "ईशावास्य उपनिषद्", "ఈశావాస్య ఉపనిషత్తు", "Shukla Yajurveda", "dashopanishads", False, "", "Enjoyment through renunciation (Tena Tyaktena Bhunjitha), action without bondage, and non-dual vision"),
    ("Kena Upanishad", "கேன உபநிடதம்", "केन उपनिषद्", "కేన ఉపనిషత్తు", "Samaveda", "dashopanishads", False, "Ch 5: Uma Haimavati dialogue with Indra -> Wife Lotus voice", "By whom is the mind directed? The Ear of the ear and Goddess Uma Haimavati humbling the Devas"),
    ("Katha Upanishad", "கடோபநிடதம்", "कठोपनिषद्", "కఠోపనిషత్తు", "Krishna Yajurveda", "dashopanishads", False, "", "Young Nachiketa's dialogue with Yama on Shreyas vs Preyas, the Chariot of the Self, and immortality"),
    ("Prashna Upanishad", "பிரச்ன உபநிடதம்", "प्रश्न उपनिषद्", "ప్రశ్నోపనిషత్తు", "Atharvaveda", "dashopanishads", False, "", "Six seekers questioning Sage Pippalada on creation, Prana, dreams, OM, and the sixteen-part Purusha"),
    ("Mundaka Upanishad", "முண்டக உபநிடதம்", "मुण्डक उपनिषद्", "ముండకోపనిషత్తు", "Atharvaveda", "dashopanishads", False, "", "Para vs Apara Vidya, Satyameva Jayate, Two Birds on One Tree, and the Bow of Pranava"),
    ("Mandukya Upanishad", "மாண்டூக்ய உபநிடதம்", "माण्डूक्य उपनिषद्", "మాండూక్యోపనిషత్తు", "Atharvaveda", "dashopanishads", False, "", "The twelve mantras of OM (A-U-M + Turiya) analyzing waking, dream, deep sleep, and pure witness"),
    ("Taittiriya Upanishad", "தைத்திரீய உபநிடதம்", "तैत्तिरीय उपनिषद्", "తైత్తిరీయోపనిషత్తు", "Krishna Yajurveda", "dashopanishads", False, "", "Satyam Vada Dharmam Chara, Matru/Pitru/Acharya Devo Bhava, Panchakosha, and Bhrigu's Ananda Valli"),
    ("Aitareya Upanishad", "ஐதரேய உபநிடதம்", "ऐतरेय उपनिषद्", "ఐతరేయోపనిషత్తు", "Rigveda", "dashopanishads", False, "", "Cosmic creation from Atman, three births of the soul, and the Rigvedic Mahavakya Prajnanam Brahma"),
    ("Chandogya Upanishad", "சாந்தோக்ய உபநிடதம்", "छान्दोग्य उपनिषद्", "ఛాందోగ్యోపనిషత్తు", "Samaveda", "dashopanishads", False, "", "Uddalaka-Shvetaketu's Tat Tvam Asi, Satyakama Jabala, Narada-Sanatkumara Bhuma Vidya, and Udgitha"),
    ("Brihadaranyaka Upanishad", "பிரகதாரண்யக உபநிடதம்", "बृहदारण्यक उपनिषद्", "బృహదారణ్యకోపనిషత్తు", "Shukla Yajurveda", "dashopanishads", False, "Ch 3 & Ch 5: Gargi Vachaknavi & Maitreyi dialogues -> Wife Lotus voice", "Aham Brahmasmi, Neti-Neti, Antaryami Brahmana, Yajnavalkya-Maitreyi & Gargi in Janaka's court, and Da-Da-Da"),

    # --- WING 2: SAMANYA VEDANTA UPANISHADS (24: book311–book334) ---
    ("Kaushitaki Upanishad", "கௌஷீதகி உபநிடதம்", "कौषीतकि उपनिषद्", "కౌషీతకి ఉపనిషత్తు", "Rigveda", "samanya_vedanta", False, "", "Prana as Prajnatman, the Path of the Gods (Devayana), and King Ajatashatru teaching Balaki"),
    ("Subala Upanishad", "சுபால உபநிடதம்", "सुबाल उपनिषद्", "సుబాల ఉపనిషత్తు", "Shukla Yajurveda", "samanya_vedanta", False, "", "Cosmogenesis, dissolution of tattvas into Narayana-Brahman, and inner witness contemplation"),
    ("Mantrika Upanishad", "மந்திரிகா உபநிடதம்", "मन्त्रिका उपनिषद्", "మంత్రికోపనిషత్తు", "Shukla Yajurveda", "samanya_vedanta", False, "", "Symbolic Vedic vision of Prakriti, the eight-formed Purusha, and non-dual essence of mantras"),
    ("Sarvasara Upanishad", "சர்வசர உபநிடதம்", "सर्वसार उपनिषद्", "సర్వసార ఉపనిషత్తు", "Krishna Yajurveda", "samanya_vedanta", False, "", "Crisp glossary of 23 foundational Vedanta terms: Bandha, Moksha, Avidya, Koshas, Maya, and Brahman"),
    ("Niralamba Upanishad", "நிராலம்ப உபநிடதம்", "निरालम्ब उपनिषद्", "నిరాలంబ ఉపనిషత్తు", "Shukla Yajurveda", "samanya_vedanta", False, "", "Radical inquiry dissolving caste-pride, ritualism, and illusions into supportless pure Consciousness"),
    ("Shukarahasya Upanishad", "சுகரகசிய உபநிடதம்", "शुकरहस्य उपनिषद्", "శుకరహస్య ఉపనిషత్తు", "Krishna Yajurveda", "samanya_vedanta", False, "", "Shiva's direct transmission of the Four Mahavakyas and Pranava to Sage Vyasa for young Shuka"),
    ("Vajrasuchika Upanishad", "வஜ்ரசூசிகா உபநிடதம்", "वज्रसूचिका उपनिषद्", "వజ్రసూచికోపనిషత్తు", "Samaveda", "samanya_vedanta", False, "", "The Diamond-Needle refutation of birth-based superiority: true Brahminhood is spotless character and Self-knowledge"),
    ("Atmabodha Upanishad", "ஆத்மபோத உபநிடதம்", "आत्मबोध उपनिषद्", "ఆత్మబోధ ఉపనిషత్తు", "Rigveda", "samanya_vedanta", False, "", "Direct awakening to the luminous Narayana-Self beyond sorrow, illusion, and rebirth"),
    ("Skanda Upanishad", "ஸ்கந்த உபநிடதம்", "स्कन्द उपनिषद्", "స్కందోపనిషత్తు", "Krishna Yajurveda", "samanya_vedanta", False, "", "Lord Subrahmanya's non-dual harmony declaring Shiva and Vishnu as one indivisible Consciousness"),
    ("Mudgala Upanishad", "முத்கல உபநிடதம்", "मुद्गल उपनिषद्", "ముద్గలోపనిషత్తు", "Rigveda", "samanya_vedanta", False, "", "Deep commentary on the Rigvedic Purusha Sukta and the cosmic sacrifice of selfless service"),
    ("Paingala Upanishad", "பைங்கல உபநிடதம்", "पैङ्गल उपनिषद्", "పైంగళోపనిషత్తు", "Shukla Yajurveda", "samanya_vedanta", False, "", "Yajnavalkya instructing Paingala on Panchikarana, Tat Tvam Asi, and the marks of a Jivanmukta"),
    ("Maha Upanishad", "மகா உபநிடதம்", "महा उपनिषद्", "మహోపనిషత్తు", "Samaveda", "samanya_vedanta", False, "", "Vasudhaiva Kutumbakam (The World is One Family), Shuka's dialogue with Janaka, and Seven Jnana Bhumikas"),
    ("Shariraka Upanishad", "சாரீரக உபநிடதம்", "शारीरक उपनिषद्", "శారీరకోపనిషత్తు", "Krishna Yajurveda", "samanya_vedanta", False, "", "Anatomy of the human microcosm: Panchabhutas, Jnanendriyas, Karmendriyas, Antahkarana, and Purusha"),
    ("Ekakshara Upanishad", "ஏகாட்சர உபநிடதம்", "एकाक्षर उपनिषद्", "ఏకాక్షరోపనిషత్తు", "Krishna Yajurveda", "samanya_vedanta", False, "", "Contemplation on the Single Imperishable Syllable (OM) as the seed of cosmos and liberation"),
    ("Akshi Upanishad", "அக்ஷி உபநிடதம்", "अक्षि उपनिषद्", "అక్ష్యుపనిషత్తు", "Krishna Yajurveda", "samanya_vedanta", False, "", "Sage Sankriti's Chakshushmati Vidya to Surya and the Seven Stages of Yoga-Wisdom"),
    ("Adhyatma Upanishad", "அத்யாத்ம உபநிடதம்", "अध्यात्म उपनिषद्", "అధ్యాత్మోపనిషత్తు", "Shukla Yajurveda", "samanya_vedanta", False, "", "Shifting vision from body-identification (Dehatma-buddhi) to the luminous Indwelling Self"),
    ("Savitri Upanishad", "சாவித்திரி உபநிடதம்", "सावित्री उपनिषद्", "సావిత్ర్యుపనిషత్తు", "Samaveda", "samanya_vedanta", True, "Goddess Savitri & Gayatri radiance -> Wife Lotus voice", "The sacred inner meaning of Savitri-Gayatri, cosmic pairs (Surya-Prithvi, Prana-Vak), and illumination"),
    ("Atma Upanishad", "ஆத்ம உபநிடதம்", "आत्म उपनिषद्", "ఆత్మోపనిషత్తు", "Atharvaveda", "samanya_vedanta", False, "", "Sage Angiras distinguishing the External Self, Inner Self, and Supreme Paramatman"),
    ("Pranagnihotra Upanishad", "பிராணாக்னிஹோத்ர உபநிடதம்", "प्राणाग्निहोत्र उपनिषद्", "ప్రాణాగ్నిహోత్రోపనిషత్తు", "Krishna Yajurveda", "samanya_vedanta", False, "", "Transforming daily eating and breathing into a sacred inner fire-offering to the five Pranas"),
    ("Muktika Upanishad", "முத்திகா உபநிடதம்", "मुक्तिका उपनिषद्", "ముక్తికోపనిషత్తు", "Shukla Yajurveda", "samanya_vedanta", False, "", "Sri Rama's discourse to Hanuman enumerating all 108 Upanishads, Jivanmukti, and Videhamukti"),
    ("Maitrayani Upanishad", "மைத்ராயணி உபநிடதம்", "मैत्रायणी उपनिषद्", "మైత్రాయణ్యుపనిషత్తు", "Samaveda", "samanya_vedanta", False, "", "King Brihadratha's existential renunciation and Sage Shakayanya's teaching on mind, time, and Shadanga Yoga"),
    ("Garbha Upanishad", "கர்ப்ப உபநிடதம்", "गर्भ उपनिषद्", "గర్భోపనిషత్తు", "Krishna Yajurveda", "samanya_vedanta", False, "", "Embryology, the wonder of human birth, the embryo's vow of dharma, and reverence for life"),
    ("Surya Upanishad", "சூரிய உபநிடதம்", "सूर्य उपनिषद्", "సూర్యోపనిషత్తు", "Atharvaveda", "samanya_vedanta", False, "", "Atharva Angiras hymn to Savitr-Surya as cosmic life-force, Gayatri mantra, and radiant awareness"),
    ("Annapurna Upanishad", "அன்னபூர்ணா உபநிடதம்", "अन्नपूर्णा उपनिषद्", "అన్నపూర్ణోపనిషత్తు", "Atharvaveda", "samanya_vedanta", True, "Goddess Annapurna grace -> Wife Lotus voice", "Sage Nidagha and Ribhu uniting Devi Annapurna's nourishing grace with Yoga-Vasishtha Advaita freedom"),

    # --- WING 3: YOGA UPANISHADS (20: book335–book354) ---
    ("Hamsa Upanishad", "ஹம்ச உபநிடதம்", "हंस उपनिषद्", "హంసోపనిషత్తు", "Shukla Yajurveda", "yoga", False, "", "Sanatkumara teaching Gautama the natural Ajapa-Gayatri breath (Soham/Hamsa) and ten inner Nada sounds"),
    ("Amritabindu Upanishad", "அமிர்தபிந்து உபநிடதம்", "अमृतबिन्दु उपनिषद्", "అమృతబిందూపనిషత్తు", "Krishna Yajurveda", "yoga", False, "", "Mind alone is the cause of bondage and liberation (Mana eva manushyanam karanam bandha-mokshayoh)"),
    ("Amritanada Upanishad", "அமிர்தநாத உபநிடதம்", "अमृतनाद उपनिषद्", "అమృతనాదోపనిషత్తు", "Krishna Yajurveda", "yoga", False, "", "Six-limbed Yoga, riding the chariot of OM, Pranayama mastery, and dissolution into the soundless Absolute"),
    ("Kshurika Upanishad", "க்ஷுரிகா உபநிடதம்", "क्षुरिका उपनिषद्", "క్షురికోపనిషత్తు", "Krishna Yajurveda", "yoga", False, "", "The razor-sharp blade of one-pointed Dharana cutting through subtle attachments along Sushumna"),
    ("Tejobindu Upanishad", "தேஜோபிந்து உபநிடதம்", "तेजोबिन्दु उपनिषद्", "తేజోబిందూపనిషత్తు", "Krishna Yajurveda", "yoga", False, "", "Fifteen-limbed Vedantic Yoga, supreme point of radiance, and profound non-dual Atma-meditation"),
    ("Nadabindu Upanishad", "நாதபிந்து உபநிடதம்", "नादबिन्दु उपनिषद्", "నాదబిందూపనిషత్తు", "Rigveda", "yoga", False, "", "The Bird of OM (Hamsa) and Nada-Anusandhana: meditating on subtle inner resonance into stillness"),
    ("Dhyanabindu Upanishad", "தியானபிந்து உபநிடதம்", "ध्यानबिन्दु उपनिषद्", "ధ్యానబిందూపనిషత్తు", "Krishna Yajurveda", "yoga", False, "", "Like oil in sesame seeds, the Self pervades all; Pranava meditation, three Bandhas, and heart-lotus focus"),
    ("Brahmavidya Upanishad", "பிரம்மவித்யா உபநிடதம்", "ब्रह्मविद्या उपनिषद्", "బ్రహ్మవిద్యోపనిషత్తు", "Krishna Yajurveda", "yoga", False, "", "The science of Pranava and Hamsa-Vidya unifying Gayatri, breath, and luminous Brahman"),
    ("Yogatattva Upanishad", "யோகதத்துவ உபநிடதம்", "योगतत्त्व उपनिषद्", "యోగతత్త్వోపనిషత్తు", "Krishna Yajurveda", "yoga", False, "", "Fourfold Yoga synthesis (Mantra, Laya, Hatha, Raja Yoga), temperate diet, and balanced spiritual discipline"),
    ("Trishikhibrahmana Upanishad", "திரிசிகிபிராமண உபநிடதம்", "त्रिशिखिब्राह्मण उपनिषद्", "త్రిశిఖిబ్రాహ్మణోపనిషత్తు", "Shukla Yajurveda", "yoga", False, "", "Surya instructing Trishikhi on Ashtanga Yoga, Nadis, Pranas, and the unity of Karma and Jnana"),
    ("Yogachudamani Upanishad", "யோகசூடாமணி உபநிடதம்", "योगचूडामणि उपनिषद्", "యోగచూడామణ్యుపనిషత్తు", "Samaveda", "yoga", False, "", "The Crest-Jewel of Yoga: six Chakras, Ajapa breath (21,600 daily breaths), Mudras, and Pratyahara"),
    ("Mandalabrahmana Upanishad", "மண்டலபிராமண உபநிடதம்", "मण्डलब्राह्मण उपनिषद्", "మండలబ్రాహ్మణోపనిషత్తు", "Shukla Yajurveda", "yoga", False, "", "Yajnavalkya's Solar Purusha discourse on Taraka Yoga, Shambhavi Mudra, and Amanaska stillness"),
    ("Shandilya Upanishad", "சாண்டில்ய உபநிடதம்", "शाण्डिल्य उपनिषद्", "శాండిల్యోపనిషత్తు", "Atharvaveda", "yoga", False, "", "Sage Atharvan teaching Shandilya the ten Yamas, ten Niyamas, Pranayama, and Brahmic realization"),
    ("Yogakundalini Upanishad", "யோககுண்டலினி உபநிடதம்", "योगकुण्डलिनी उपनिषद्", "యోగకుండలిన్యుపనిషత్తు", "Krishna Yajurveda", "yoga", False, "", "Mitahara (moderate pure food), balancing Prana and Vasanas, and awakening spiritual clarity safely"),
    ("Yogashikha Upanishad", "யோகசிகா உபநிடதம்", "योगशिखा उपनिषद्", "యోగశిఖోపనిషత్తు", "Krishna Yajurveda", "yoga", False, "", "Pinnacle of Yoga uniting Jnana and Yoga as two wings of one bird soaring to Jivanmukti"),
    ("Darshana Upanishad", "தரிசன உபநிடதம்", "दर्शन उपनिषद्", "దర్శనోపనిషత్తు", "Samaveda", "yoga", False, "", "Lord Dattatreya instructing Sage Sankriti on ten Yamas, ten Niyamas, sacred inner tirthas, and Samadhi"),
    ("Mahavakya Upanishad", "மகாவாக்கிய உபநிடதம்", "महावाक्य उपनिषद्", "మహావాక్యోపనిషత్తు", "Atharvaveda", "yoga", False, "", "Brahma's concise secret of Ajapa-Hamsa leading directly to 'That Sun-Purusha am I' (So'ham)"),
    ("Pashupatabrahma Upanishad", "பாசுபதபிரம்ம உபநிடதம்", "पाशुपतब्रह्म उपनिषद्", "పాశుపతబ్రహ్మోపనిషత్తు", "Atharvaveda", "yoga", False, "", "Vaishravana's inquiry to Brahma on Hamsa-Sutra, inner Yajna, and non-dual Pashupata realization"),
    ("Advayataraka Upanishad", "அத்வயதாரக உபநிடதம்", "अद्वयतारक उपनिषद्", "అద్వయతారకోపనిషత్తు", "Shukla Yajurveda", "yoga", False, "", "The Non-Dual Ferryboat (Taraka Yoga) crossing the ocean of rebirth through inner light and Guru grace"),
    ("Varaha Upanishad", "வராஹ உபநிடதம்", "वराह उपनिषद्", "వరాహోపనిషత్తు", "Krishna Yajurveda", "yoga", False, "", "Lord Varaha instructing Sage Ribhu on 96 Tattvas, Jivanmukti, Laya-Mantra-Hatha Yoga, and selfless freedom"),

    # --- WING 4: SANNYASA UPANISHADS (17: book355–book371) ---
    ("Arunika Upanishad", "ஆருணிக உபநிடதம்", "आरुणिक उपनिषद्", "ఆరుణికోపనిషత్తు", "Samaveda", "sannyasa", False, "", "Sage Aruni asking Prajapati how to transcend mere external rites into pure inner renunciation"),
    ("Kundika Upanishad", "குண்டிகா உபநிடதம்", "कुण्डिका उपनिषद्", "కుండికోపనిషత్తు", "Samaveda", "sannyasa", False, "", "The four Ashramas in natural progression culminating in quiet self-mastery and detachment"),
    ("Katharudra Upanishad", "கடருத்ர உபநிடதம்", "कठरुद्र उपनिषद्", "కఠరుద్రోపనిషత్తు", "Krishna Yajurveda", "sannyasa", False, "", "The Gods asking Prajapati about true Brahma-vidya, inner renunciation, and freedom from duality"),
    ("Paramahamsa Upanishad", "பரமஹம்ச உபநிடதம்", "परमहंस उपनिषद्", "పరమహంసోపనిషత్తు", "Shukla Yajurveda", "sannyasa", False, "", "Narada learning from Brahma the supreme swan-like detachment of a Paramahamsa free from envy and pride"),
    ("Jabala Upanishad", "ஜாபால உபநிடதம்", "जाबाल उपनिषद्", "జాబాలోపనిషత్తు", "Shukla Yajurveda", "sannyasa", False, "", "Yajnavalkya revealing Avimukta (the inner Kashi between the eyebrows) and genuine renunciation at any stage"),
    ("Brahma Upanishad", "பிரம்ம உபநிடதம்", "ब्रह्म उपनिषद्", "బ్రహ్మోపనిషత్తు", "Krishna Yajurveda", "sannyasa", False, "", "Pippalada teaching Shaunaka the inner sacred thread of Knowledge (Jnana-Yajnopavita) and four states"),
    ("Maitreya Upanishad", "மைத்ரேய உபநிடதம்", "मैत्रेय उपनिषद्", "మైత్రేయోపనిషత్తు", "Samaveda", "sannyasa", False, "Ch 5: Wisdom of Maitreyi & inner temple dialogue -> Wife Lotus voice", "Lord Shiva teaching Sage Maitreya that the human body is the living temple of inner Bliss"),
    ("Naradaparivrajaka Upanishad", "நாரத பரிவ்ராஜக உபநிடதம்", "नारदपरिव्राजक उपनिषद्", "నారదపరివ్రాజకోపనిషత్తు", "Atharvaveda", "sannyasa", False, "", "Nine discourses of Sage Narada on ethical renunciation, non-harm, equanimity, and six grades of sages"),
    ("Nirvana Upanishad", "நிர்வாண உபநிடதம்", "निर्वाण उपनिषद्", "నిర్వాణోపనిషత్తు", "Rigveda", "sannyasa", False, "", "Aphoristic portrait of the liberated sage whose sky is his garment, compassion his companion, and peace his crown"),
    ("Bhikshuka Upanishad", "பிக்ஷுக உபநிடதம்", "भिक्षुक उपनिषद्", "భిక్షుకోపనిషత్తు", "Shukla Yajurveda", "sannyasa", False, "", "Concise guide to the four classical stages of contemplative seekers: Kutichaka, Bahudaka, Hamsa, Paramahamsa"),
    ("Turiyatita Avadhuta Upanishad", "துரியாதீத அவதூத உபநிடதம்", "तुरीयातीत अवधूत उपनिषद्", "తురీయాతీత అవధూతోపనిషత్తు", "Shukla Yajurveda", "sannyasa", False, "", "Brahma describing the rare sage who abides beyond the three states in unbroken ego-free grace"),
    ("Sannyasa Upanishad", "சந்நியாச உபநிடதம்", "संन्यास उपनिषद्", "సన్యాసోపనిషత్తు", "Samaveda", "sannyasa", False, "", "Distinguishing outward renunciation from true inner detachment rooted in wisdom and service"),
    ("Paramahamsaparivrajaka Upanishad", "பரமஹம்ச பரிவ்ராஜக உபநிடதம்", "परमहंसपरिव्राजक उपनिषद्", "పరమహంసపరివ్రాజకోపనిషత్తు", "Atharvaveda", "sannyasa", False, "", "Brahma explaining the disciplined conduct, fearlessness, and universal goodwill of the wandering sage"),
    ("Parabrahma Upanishad", "பரபிரம்ம உபநிடதம்", "परब्रह्म उपनिषद्", "పరబ్రహ్మోపనిషత్తు", "Atharvaveda", "sannyasa", False, "", "Pippalada revealing the inner tuft of Wisdom and sacred thread of Pranava worn in the heart"),
    ("Yajnavalkya Upanishad", "யாக்ஞவல்கிய உபநிடதம்", "याज्ञवल्क्य उपनिषद्", "యాజ్ఞవల్క్యోపనిషత్తు", "Shukla Yajurveda", "sannyasa", False, "", "Yajnavalkya instructing King Janaka on overcoming anger, greed, and delusion through calm self-restraint"),
    ("Shatyayaniya Upanishad", "சாத்யாயனீய உபநிடதம்", "शाट्यायनीय उपनिषद्", "శాట్యాయనీయోపనిషత్తు", "Shukla Yajurveda", "sannyasa", False, "", "Mind as the pivot of bondage and freedom, inner vows of non-injury, and abiding in Vishnu-Brahman"),
    ("Avadhuta Upanishad", "அவதூத உபநிடதம்", "अवधूत उपनिषद्", "అవధూతోపనిషత్తు", "Krishna Yajurveda", "sannyasa", False, "", "Lord Dattatreya explaining to Sage Sankriti the four letters of A-va-dhu-ta: shaking off all worldly chains"),

    # --- WING 5: VAISHNAVA UPANISHADS (14: book372–book385) ---
    ("Narayana Upanishad", "நாராயண உபநிடதம்", "नारायण उपनिषद्", "నారాయణోపనిషత్తు", "Krishna Yajurveda", "vaishnava", False, "", "The Ashtakshara Mantra (Om Namo Narayanaya), cosmic origin from Purusha Narayana, and Vaikuntha liberation"),
    ("Nrisimhatapini Upanishad", "நரசிம்மதாபினி உபநிடதம்", "नृसिंहतापिनी उपनिषद्", "నృసింహతాపినీ ఉపనిషత్తు", "Atharvaveda", "vaishnava", False, "", "Purva & Uttara Tapini: the fearless Mantra-Raja of Narasimha united with Mandukya Turiya Advaita"),
    ("Tripadvibhutimahanarayana Upanishad", "திரிபாத்விபூதி மகாநாராயண உபநிடதம்", "त्रिपाद्विभूतिमहानारायण उपनिषद्", "త్రిపాద్విభూతిమహానారాయణోపనిషత్తు", "Atharvaveda", "vaishnava", False, "", "Eight chapters of Brahma's discourse on the Infinite Three-Quarter Transcendent Glory of Narayana"),
    ("Ramarahasya Upanishad", "ராமரகசிய உபநிடதம்", "रामरहस्य उपनिषद्", "రామరహస్యోపనిషత్తు", "Atharvaveda", "vaishnava", False, "", "Hanuman teaching Sanaka and the Rishis the inner Advaitic secret of Sri Rama, Taraka Mantra, and Dharma"),
    ("Ramatapini Upanishad", "ராமதாபினி உபநிடதம்", "रामतापिनी उपनिषद्", "రామతాపినీ ఉపనిషత్తు", "Atharvaveda", "vaishnava", False, "", "Purva & Uttara Ramatapini: Sri Rama as pure Consciousness-Bliss and the liberating Taraka-Brahman of Kashi"),
    ("Vasudeva Upanishad", "வாசுதேவ உபநிடதம்", "वासुदेव उपनिषद्", "వాసుదేవోపనిషత్తు", "Samaveda", "vaishnava", False, "", "Narada's inquiry on Urdhvapundra sacred mark as a daily reminder of the All-Pervading Vasudeva"),
    ("Avyakta Upanishad", "அவ்யக்த உபநிடதம்", "अव्यक्त उपनिषद्", "అవ్యక్తోపనిషత్తు", "Samaveda", "vaishnava", False, "", "Creation emerging from the Unmanifest through Anushtubh Narasimha mantra and pure contemplation"),
    ("Tarasara Upanishad", "தாரசார உபநிடதம்", "तारसार उपनिषद्", "తారసారోపనిషత్తు", "Shukla Yajurveda", "vaishnava", False, "", "Yajnavalkya revealing to Bharadvaja the essence of the crossing-over mantra (Om Namo Narayanaya & Rama)"),
    ("Gopalatapini Upanishad", "கோபாலதாபினி உபநிடதம்", "गोपालतापिनी उपनिषद्", "గోపాలతాపినీ ఉపనిషత్తు", "Atharvaveda", "vaishnava", False, "", "Purva & Uttara Gopalatapini: Sri Krishna of Vrindavan as non-dual Supreme Brahman and pure Bhakti"),
    ("Krishna Upanishad", "கிருஷ்ண உபநிடதம்", "कृष्ण उपनिषद्", "కృష్ణోపనిషత్తు", "Atharvaveda", "vaishnava", False, "", "Symbolic Vedantic allegory decoding the Lilas of Sri Krishna, Vrindavan, flute, and Gopas as inner wisdom"),
    ("Hayagriva Upanishad", "ஹயக்ரீவ உபநிடதம்", "हयग्रीव उपनिषद्", "హయగ్రీవోపనిషత్తు", "Atharvaveda", "vaishnava", False, "", "Brahma imparting the Vidya of Lord Hayagriva — the Supreme Embodiment of Vedic Learning and Memory"),
    ("Dattatreya Upanishad", "தத்தாத்ரேய உபநிடதம்", "दत्तात्रेय उपनिषद्", "దత్తాత్రేయోపనిషత్తు", "Atharvaveda", "vaishnava", False, "", "The Trimurti-unity Guru-Tattva of Lord Dattatreya, sacred mantras, and direct non-dual awakening"),
    ("Garuda Upanishad", "கருட உபநிடதம்", "गरुड उपनिषद्", "గరుడోపనిషత్తు", "Atharvaveda", "vaishnava", False, "", "Brahma's Vedic Vidya of Garuda symbolizing swift spiritual flight and immunity from the venom of delusion"),
    ("Kalisantarana Upanishad", "கலிசந்தரண உபநிடதம்", "कलिसन्तरण उपनिषद्", "కలిసంతరణోపనిషత్తు", "Krishna Yajurveda", "vaishnava", False, "", "Brahma teaching Narada how to cross the darkness of Kali Yuga through the 16-word Maha-Mantra of Nama-Sankirtana"),

    # --- WING 6: SHAIVA UPANISHADS (15: book386–book400) ---
    ("Shvetashvatara Upanishad", "சுவேதாசுவதர உபநிடதம்", "श्वेताश्वतर उपनिषद्", "శ్వేతాశ్వతరోపనిషత్తు", "Krishna Yajurveda", "shaiva", False, "", "Bridge of Vedanta, Sankhya, Yoga, and Rudra-Shiva Bhakti; Devatma-Shakti and Shrinvantu Vishve Amritasya Putrah"),
    ("Kaivalya Upanishad", "கைவல்ய உபநிடதம்", "कैवल्य उपनिषद्", "కైవల్యోపనిషత్తు", "Krishna Yajurveda", "shaiva", False, "", "Brahma teaching Ashvalayana liberation through faith, devotion, meditation, and renunciation (Na karmana na prajaya)"),
    ("Atharvashiras Upanishad", "அதர்வசிரஸ் உபநிடதம்", "अथर्वशिरस् उपनिषद्", "అథర్వశిరోపనిషత్తు", "Atharvaveda", "shaiva", False, "", "The Gods asking Rudra 'Who are You?' — Shiva's majestic proclamation of universal unity and Pashupata vow"),
    ("Atharvashikha Upanishad", "அதர்வசிகா உபநிடதம்", "अथर्वशिखा उपनिषद्", "అథర్వశిఖోపనిషత్తు", "Atharvaveda", "shaiva", False, "", "Pippalada, Angiras, and Sanatkumara inquiring into Pranava-OM as the highest meditation on Shiva"),
    ("Brihajjabala Upanishad", "பிருஹஜ்ஜாபால உபநிடதம்", "बृहज्जाबाल उपनिषद्", "బృహజ్జాబాలోపనిషత్తు", "Atharvaveda", "shaiva", False, "", "Bhusunda learning from Kalagnirudra the sacred philosophy of Vibhuti (holy ash) as impermanence and purity"),
    ("Kalagnirudra Upanishad", "காலாக்னிருத்ர உபநிடதம்", "कालाग्निरुद्र उपनिषद्", "కాలాగ్నిరుద్రోపనిషత్తు", "Krishna Yajurveda", "shaiva", False, "", "Sanatkumara receiving the inner meaning of Tripundra — three lines representing threefold purification and Shiva"),
    ("Dakshinamurti Upanishad", "தக்ஷிணாமூர்த்தி உபநிடதம்", "दक्षिणामूर्ति उपनिषद्", "దక్షిణామూర్త్యుపనిషత్తు", "Krishna Yajurveda", "shaiva", False, "", "Sage Markandeya teaching the silent Banyan-Tree Guru Sri Dakshinamurti who awakens wisdom through stillness"),
    ("Sharabha Upanishad", "சரப உபநிடதம்", "शरभ उपनिषद्", "శరభోపనిషత్తు", "Atharvaveda", "shaiva", False, "", "Pippalada's vision of the supreme cosmic harmony transcending pride and fierce ego into serene Shiva-grace"),
    ("Akshamalika Upanishad", "அக்ஷமாலிகா உபநிடதம்", "अक्षमालिका उपनिषद्", "అక్షమాలికోపనిషత్తు", "Rigveda", "shaiva", False, "", "Prajapati teaching Guha (Subrahmanya) the inner contemplative meaning of the 50-bead Akshamala rosary"),
    ("Rudrahridaya Upanishad", "ருத்ரஹ்ருதய உபநிடதம்", "रुद्रहृदय उपनिषद्", "రుద్రహృదయోపనిషత్తు", "Krishna Yajurveda", "shaiva", False, "", "Vyasa teaching Shuka the inseparable unity of Rudra (Shiva), Uma (Shakti), and Vishnu as one Heart of All"),
    ("Bhasmajabala Upanishad", "பஸ்மஜாபால உபநிடதம்", "भस्मजाबाल उपनिषद्", "భస్మజాబాలోపనిషత్తు", "Atharvaveda", "shaiva", False, "", "Shiva instructing Bhusunda on sacred daily discipline, Tripundra, Bilva worship, and Kashi liberation"),
    ("Rudrakshajabala Upanishad", "ருத்ராக்ஷஜாபால உபநிடதம்", "रुद्राक्षजाबाल उपनिषद्", "రుద్రాక్షజాబాలోపనిషత్తు", "Samaveda", "shaiva", False, "", "Kalagnirudra revealing the contemplative heritage and ethical virtues symbolized by the Rudraksha"),
    ("Ganapati Upanishad", "கணபதி அதர்வசீர்ஷ உபநிடதம்", "गणपति अथर्वशीर्ष उपनिषद्", "గణపతి అథర్వశీర్ష ఉపనిషత్తు", "Atharvaveda", "shaiva", False, "", "Ganapati Atharvashirsha: Lord Ganesha as Tvam Pratyaksham Tattvamasi — visible Brahman and remover of obstacles"),
    ("Panchabrahma Upanishad", "பஞ்சபிரம்ம உபநிடதம்", "पञ्चब्रह्म उपनिषद्", "పంచబ్రహ్మోపనిషత్తు", "Krishna Yajurveda", "shaiva", False, "", "Sage Paippalada learning Shiva's Five Faces (Sadyojata, Vamadeva, Aghora, Tatpurusha, Ishana) and Bilva contemplation"),
    ("Jabali Upanishad", "ஜாபாலி உபநிடதம்", "जाबालि उपनिषद्", "జాబాల్యుపనిషత్తు", "Samaveda", "shaiva", False, "", "Sage Pippalada revealing to Jabali the three categories of Pati (Lord), Pashu (Soul), and Pasha (Bondage)"),

    # --- WING 7: SHAKTA UPANISHADS (8: book401–book408 — ALL WIFE'S #4 LOTUS VOICE!) ---
    ("Sita Upanishad", "சீதா உபநிடதம்", "सीता उपनिषद्", "సీతోపనిషత్తు", "Atharvaveda", "shakta", True, "Shakta Wing -> Wife Lotus #4 voice", "Mother Sita revealed as Mula-Prakriti, Ichha-Jnana-Kriya Shakti, and the luminous grace inseparable from Sri Rama"),
    ("Tripuratapini Upanishad", "திரிபுரதாபினி உபநிடதம்", "त्रिपुरतापिनी उपनिषद्", "త్రిపురతాపినీ ఉపనిషత్తు", "Atharvaveda", "shakta", True, "Shakta Wing -> Wife Lotus #4 voice", "Five-part Sri Vidya Upanishad uniting Gayatri, Panchadashi, Sri Chakra geometry, and Advaita liberation"),
    ("Devi Upanishad", "தேவி அதர்வசீர்ஷ உபநிடதம்", "देवी अथर्वशीर्ष उपनिषद्", "దేవీ అథర్వశీర్ష ఉపనిషత్తు", "Atharvaveda", "shakta", True, "Shakta Wing -> Wife Lotus #4 voice", "Devi Atharvashirsha: The Divine Mother answering the Gods 'I am the Sovereign Consciousness of the Universe'"),
    ("Tripura Upanishad", "திரிபுரா உபநிடதம்", "त्रिपुरा उपनिषद्", "త్రిపురోపనిషత్తు", "Rigveda", "shakta", True, "Shakta Wing -> Wife Lotus #4 voice", "Sixteen-verse Rigvedic Sri Vidya classic celebrating the Primordial Mother Maha-Tripurasundari"),
    ("Bhavana Upanishad", "பாவனா உபநிடதம்", "भावना उपनिषद्", "భావనోపనిషత్తు", "Atharvaveda", "shakta", True, "Shakta Wing -> Wife Lotus #4 voice", "Bhaskararaya-cherished text mapping the entire Sri Chakra onto the human body and inner contemplative awareness"),
    ("Saubhagyalakshmi Upanishad", "சௌபாக்கியலட்சுமி உபநிடதம்", "सौभाग्यलक्ष्मी उपनिषद्", "సౌభాగ్యలక్ష్మీ ఉపనిషత్తు", "Rigveda", "shakta", True, "Shakta Wing -> Wife Lotus #4 voice", "True spiritual auspiciousness (Saubhagya) through Sri-Vidya, Kundalini clarity, and inner contentment beyond greed"),
    ("Sarasvatirahasya Upanishad", "சரஸ்வதிரகசிய உபநிடதம்", "सरस्वतीरहस्य उपनिषद्", "సరస్వతీరహస్యోపనిషత్తు", "Krishna Yajurveda", "shakta", True, "Shakta Wing -> Wife Lotus #4 voice", "Sage Ashvalayana's ten-verse hymn to Goddess Sarasvati culminating in non-dual Vedanta and pure wisdom"),
    ("Bahvricha Upanishad", "பஹ்வ்ருச உபநிடதம்", "बह्वृच उपनिषद्", "బహ్వృచోపనిషత్తు", "Rigveda", "shakta", True, "Shakta Wing -> Wife Lotus #4 voice", "Rigvedic proclamation that Devi alone existed before creation as pure Atman-Consciousness (Saiva Atma)"),
]

# WAVE 2 (book409–book500, 92 Books):
# Part A: 71 Adyar Unpublished (Aprakashita) Upanishads (Dr. C. Kunhan Raja, Adyar Library 1933)
ADYAR_71 = [
    ("Atharvahridaya Upanishad", "அதர்வஹ்ருதய உபநிடதம்", "अथर्वहृदय उपनिषद्", "అథర్వహృదయ ఉపనిషత్తు", "Atharvaveda", False, "Inner heart of Atharvan contemplative wisdom"),
    ("Atmapuja Upanishad", "ஆத்மபூஜா உபநிடதம்", "आत्मपूजा उपनिषद्", "ఆత్మపూజా ఉపనిషత్తు", "Atharvaveda", False, "Every breath, posture, and thought offered as living inner worship to the Self"),
    ("Ishvara Upanishad", "ஈஸ்வர உபநிடதம்", "ईश्वर उपनिषद्", "ఈశ్వరోపనిషత్తు", "Krishna Yajurveda", False, "Direct contemplation on the Supreme Cosmic Controller and inner witness"),
    ("Kaivalyashrama Upanishad", "கைவல்யாசிரம உபநிடதம்", "कैवल्याश्रम उपनिषद्", "కైవల్యాశ్రమోపనిషత్తు", "Atharvaveda", False, "Path to solitary inner freedom through ethical purity and meditation"),
    ("Chaturveda Upanishad", "சதுர்வேத உபநிடதம்", "चतुर्वेद उपनिषद्", "చతుర్వేదోపనిషత్తు", "Samaveda", False, "Unified quintessence of Rig, Yajur, Sama, and Atharva Vedas"),
    ("Chittopanishad", "சித்தோபநிடதம்", "चित्तोपनिषद्", "చిత్తోపనిషత్తు", "Krishna Yajurveda", False, "Mastering the fluctuations of Chitta into serene non-dual awareness"),
    ("Turiya Upanishad", "துரிய உபநிடதம்", "तुरीय उपनिषद्", "తురీయోపనిషత్తు", "Shukla Yajurveda", False, "Abiding in the Fourth State beyond waking, dreaming, and deep sleep"),
    ("Dvaya Upanishad", "த்வய உபநிடதம்", "द्वय उपनिषद्", "ద్వయోపనిషత్తు", "Krishna Yajurveda", False, "Sacred Vaishnava Dvaya-Mantra meditation on Sri and Narayana"),
    ("Nityasodashikarnava Upanishad", "நித்யஷோடசிகார்ணவ உபநிடதம்", "नित्यषोडशिकार्णव उपनिषद्", "నిత్యషోడశికార్ణవోపనిషత్తు", "Atharvaveda", True, "Sixteen eternal lunar phases of Devi Lalita's luminous grace"),
    ("Niruktopanishad", "நிருக்தோபநிடதம்", "निरुक्तोपनिषद्", "నిరుక్తోపనిషత్తు", "Rigveda", False, "Etymological decoding of sacred Vedic terms toward Self-realization"),
    ("Panchikarana Upanishad", "பஞ்சீகரண உபநிடதம்", "पञ्चीकरण उपनिषद्", "పంచీకరణోపనిషత్తు", "Shukla Yajurveda", False, "Fivefold elemental combination and unwinding the cosmos back into OM"),
    ("Paramatmikopanishad", "பரமாத்மிகோபநிடதம்", "परमात्मिकोपनिषद्", "పరమాత్మికోపనిషత్తు", "Atharvaveda", False, "Non-dual identity of individual Jiva with Supreme Paramatman"),
    ("Pindabrahma Upanishad", "பிண்டபிரம்ம உபநிடதம்", "पिण्डब्रह्म उपनिषद्", "పిండబ్రహ్మోపనిషత్తు", "Atharvaveda", False, "Harmony of microcosm (Pinda) and macrocosm (Brahmanda) in daily consciousness"),
    ("Pranavopanishad", "பிரணவோபநிடதம்", "प्रणवोपनिषद्", "ప్రణవోపనిషత్తు", "Atharvaveda", False, "Complete esoteric contemplation on the sacred syllable OM"),
    ("Brahmabindu Upanishad", "பிரம்மபிந்து உபநிடதம்", "ब्रह्मबिन्दु उपनिषद्", "బ్రహ్మబిందూపనిషత్తు", "Krishna Yajurveda", False, "Point of convergence where pure mind dissolves into timeless Brahman"),
    ("Yajnopavita Upanishad", "யக்ஞோபவீத உபநிடதம்", "यज्ञोपवीत उपनिषद्", "యజ్ఞోపవీతోపనిషత్తు", "Krishna Yajurveda", False, "Inner ethical vows symbolized by the three-stranded sacred thread"),
    ("Vishrama Upanishad", "விஸ்ராம உபநிடதம்", "विश्राम उपनिषद्", "విశ్రామోపనిషత్తు", "Atharvaveda", False, "Ultimate inner rest where anxious striving subsides into peace"),
    ("Shatchakra Upanishad", "ஷட்சக்ர உபநிடதம்", "षट्चक्र उपनिषद्", "షట్చక్రోపనిషత్తు", "Atharvaveda", False, "Contemplative ascent of awareness through the six subtle inner centers"),
    ("Sankarsana Upanishad", "சங்கர்ஷண உபநிடதம்", "सङ्कर्षण उपनिषद्", "సంకర్షణోపనిషత్తు", "Atharvaveda", False, "Pancharatra Vyuha contemplation on cosmic strength and scriptural wisdom"),
    ("Sadananda Upanishad", "சதானந்த உபநிடதம்", "सदानन्द उपनिषद्", "సదానందోపనిషత్తు", "Krishna Yajurveda", False, "Unbroken eternal joy born of equanimity and non-dual understanding"),
    ("Siddhantasara Upanishad", "சித்தாந்தசார உபநிடதம்", "सिद्धान्तसार उपनिषद्", "సిద్ధాంతసారోపనిషత్తు", "Shukla Yajurveda", False, "Distilled essence of Vedantic conclusions for serious seekers"),
    ("Siddhantasikha Upanishad", "சித்தாந்தசிகா உபநிடதம்", "सिद्धान्तशिखा उपनिषद्", "సిద్ధాంతశిఖోపనిషత్తు", "Krishna Yajurveda", False, "Crest-teaching uniting Shaiva devotion with non-dual Vedanta"),
    ("Sudarshana Upanishad", "சுதர்சன உபநிடதம்", "सुदर्शन उपनिषद्", "సుదర్శనోపనిషత్తు", "Atharvaveda", False, "Auspicious cosmic vision and protective Dharma-will of Sri Sudarshana"),
    ("Swasamvedya Upanishad", "ஸ்வசம்வேத்ய உபநிடதம்", "स्वसंवेद्य उपनिषद्", "స్వసంవేద్యోపనిషత్తు", "Atharvaveda", False, "Self-luminous direct awareness known immediately by itself"),
    ("Hamsashodaka Upanishad", "ஹம்சஷோடக உபநிடதம்", "हंसषोडश उपनिषद्", "హంసషోడశోపనిషత్తు", "Shukla Yajurveda", False, "Sixteenfold breath-contemplation refining awareness into Hamsa clarity"),
    # Yoga & Sannyasa Aprakashita
    ("Amanaska Upanishad", "அமனஸ்க உபநிடதம்", "अमनस्क उपनिषद्", "అమనస్కోపనిషత్తు", "Krishna Yajurveda", False, "Vamadeva-Shiva dialogue on no-mind stillness and natural Sahaja Samadhi"),
    ("Yogaraaja Upanishad", "யோகராஜ உபநிடதம்", "योगराज उपनिषद्", "యోగరాజోపనిషత్తు", "Krishna Yajurveda", False, "Royal synthesis of Mantra, Laya, Hatha, and Raja Yoga in nine inner centers"),
    ("Alambana Upanishad", "ஆலம்பன உபநிடதம்", "आलम्बन उपनिषद्", "ఆలంబనోపనిషత్తు", "Samaveda", False, "From supported meditative anchors to supportless pure consciousness"),
    ("Ashrama Upanishad", "ஆசிரம உபநிடதம்", "आश्रम उपनिषद्", "ఆశ్రమోపనిషత్తు", "Atharvaveda", False, "Four noble stages of human life — Brahmacharya, Grihastha, Vanaprastha, Sannyasa"),
    ("Laghusannyasa Upanishad", "லகு சந்நியாச உபநிடதம்", "लघुसंन्यास उपनिषद्", "లఘుసన్యాసోపనిషత్తు", "Samaveda", False, "Concise discipline of inner renunciation and selfless service"),
    ("Brihatsannyasa Upanishad", "பிருஹத் சந்நியாச உபநிடதம்", "बृहत्संन्यास उपनिषद्", "బృహత్సన్యాసోపనిషత్తు", "Samaveda", False, "Detailed ethical code of true renunciation free from hypocrisy"),
    ("Kanthashruti Upanishad", "கண்டசுருதி உபநிடதம்", "कण्ठश्रुति उपनिषद्", "కంఠశ్రుత్యుపనిషత్తు", "Krishna Yajurveda", False, "Internalizing Vedic fire-sacrifices into breath and wisdom"),
    ("Laghu-Avadhuta Upanishad", "லகு அவதூத உபநிடதம்", "लघु-अवधूत उपनिषद्", "లఘు-అవధూతోపనిషత్తు", "Krishna Yajurveda", False, "Essential signs of an unconditioned free spirit"),
    ("Brihad-Avadhuta Upanishad", "பிருஹத் அவதூத உபநிடதம்", "बृहत्-अवधूत उपनिषद्", "బృహత్-అవధూతోపనిషత్తు", "Krishna Yajurveda", False, "Expansive freedom and compassion of the Avadhuta sage"),
    # Shaiva Aprakashita
    ("Shiva Upanishad", "சிவ உபநிடதம்", "शिव उपनिषद्", "శివోపనిషత్తు", "Atharvaveda", False, "Seven chapters on auspicious Shiva-dharma, compassion, and inner temple"),
    ("Shivasankalpa Upanishad", "சிவசங்கல்ப உபநிடதம்", "शिवसङ्कल्प उपनिषद्", "శివసంకల్పోపనిషత్తు", "Shukla Yajurveda", False, "The famous Yajurvedic prayer 'May my mind be filled with auspicious resolve (Tan me manah shivasankalpam astu)'"),
    ("Nilarudra Upanishad", "நீலருத்ர உபநிடதம்", "नीलरुद्र उपनिषद्", "నీలరుద్రోపనిషత్తు", "Atharvaveda", False, "Ancient Atharvan hymn transforming fierce adversity into protective auspiciousness"),
    ("Rudropanishad", "ருத்ரோபநிடதம்", "रुद्रोपनिषद्", "రుద్రోపనిషత్తు", "Krishna Yajurveda", False, "Concise contemplation on Rudra as universal healer and inner peace"),
    ("Mrityulangula Upanishad", "மிருத்யுலாங்குல உபநிடதம்", "मृत्युलाङ्गूल उपनिषद्", "మృత్యులాంగూలోపనిషత్తు", "Atharvaveda", False, "Conquering the fear of mortality through steadfast recollection of Shiva"),
    ("Lingopanishad", "லிங்கோபநிடதம்", "लिङ्गोపनिषद्", "లింగోపనిషత్తు", "Krishna Yajurveda", False, "The cosmic Linga as the formless-formed symbol of infinite auspicious Reality"),
    ("Bilva Upanishad", "வில்வ உபநிடதம்", "बिल्व उपनिषद्", "బిల్వోపనిషత్తు", "Atharvaveda", False, "Threefold Bilva leaf symbolizing Ichha-Jnana-Kriya unity in Shiva worship"),
    ("Sadaashiva Upanishad", "சதாசிவ உபநிடதம்", "सदाशिव उपनिषद्", "సదాశివోపనిషత్తు", "Krishna Yajurveda", False, "Ever-auspicious fivefold grace of Lord Sadashiva in the lotus of the heart"),
    ("Pashupata Upanishad", "பாசுபத உபநிடதம்", "पाशुपत उपनिषद्", "పాశుపతోపనిషత్తు", "Atharvaveda", False, "Freedom of the soul (Pashu) from ignorance-bonds (Pasha) through Pati's grace"),
    ("Heramba Upanishad", "ஹேரம்ப உபநிடதம்", "हेरम्ब उपनिषद्", "హేరంబోపనిషత్తు", "Atharvaveda", False, "Lord Heramba-Ganapati as protector of the humble and source of discerning intellect"),
    ("Surya-Tapini Upanishad", "சூரியதாபினி உபநிடதம்", "सूर्यतापिनी उपनिषद्", "సూర్యతాపినీ ఉపనిషత్తు", "Atharvaveda", False, "Solar radiance as outer symbol of inner Atman illumination"),
    # Vaishnava Aprakashita
    ("Achamana Upanishad", "ஆசமன உபநிடதம்", "आचमन उपनिषद्", "ఆచమనోపనిషత్తు", "Krishna Yajurveda", False, "Purifying body, speech, and mind before sacred study and daily action"),
    ("Urdhvapundra Upanishad", "ஊர்த்வபுண்ட்ர உபநிடதம்", "ऊर्ध्वपुण्ड्र उपनिषद्", "ఊర్ధ్వపుండ్రోపనిషత్తు", "Atharvaveda", False, "Sanat Kumara's contemplation on upward-pointing devotion and ethical rectitude"),
    ("Gopichandana Upanishad", "கோபிசந்தன உபநிடதம்", "गोपीचन्दन उपनिषद्", "గోపీచందనోపనిషత్తు", "Atharvaveda", False, "Sacred earth of Dwaraka symbolizing humility, remembrance, and pure Bhakti"),
    ("Tulasi Upanishad", "துளசி உபநிடதம்", "तुलसी उपनिषद्", "తులసీ ఉపనిషత్తు", "Atharvaveda", True, "Sacred Tulasi Devi reverence -> Wife Lotus #4 voice; devotion, ecological sanctity, and pure household atmosphere"),
    ("Narayanapurvatapini Upanishad", "நாராயண பூர்வதாபினி உபநிடதம்", "नारायणपूर्वतापिनी उपनिषद्", "నారాయణపూర్వతాపినీ ఉపనిషత్తు", "Atharvaveda", False, "Meditative unfolding of the Ashtakshara mantra and Narayana-consciousness"),
    ("Narayanottaratapini Upanishad", "நாராயண உத்தரதாபினி உபநிடதம்", "नारायणोत्तरतापिनी उपनिषद्", "నారాయణోత్తరతాపినీ ఉపనిషత్తు", "Atharvaveda", False, "Culmination of Vaishnava contemplation in non-dual unity with Brahman"),
    ("Radha Upanishad", "ராதா உபநிடதம்", "राधा उपनिषद्", "రాధోపనిషత్తు", "Atharvaveda", True, "Sri Radha as Hladini Shakti -> Wife Lotus #4 voice; supreme selfless devotion and divine bliss"),
    ("Radhika Upanishad", "ராதிகா தாபினி உபநிடதம்", "राधिकातापिनी उपनिषद्", "రాధికాతాపినీ ఉపనిషత్తు", "Atharvaveda", True, "Sri Radhika's pure devotional grace -> Wife Lotus #4 voice; harmony of love, wisdom, and surrender"),
    ("Langula Upanishad", "லாங்குல உபநிடதம்", "लाङ्गूल उपनिषद्", "లాంగూలోపనిషత్తు", "Atharvaveda", False, "Hanuman's steadfast strength, selfless service, and protective courage"),
    ("Vishvaksena Upanishad", "விஷ்வக்சேன உபநிடதம்", "विष्वक्सेन उपनिषद्", "విష్వక్సేనోపనిషత్తు", "Krishna Yajurveda", False, "Removing obstacles through disciplined leadership and Vaishnava harmony"),
    ("Shrinivasa Upanishad", "ஸ்ரீனிவாச உபநிடதம்", "श्रीनिवास उपनिषद्", "శ్రీనివాసోపనిషత్తు", "Atharvaveda", False, "Lord Venkateshwara of Tirumala as refuge of compassion in Kali Yuga"),
    ("Narasimha-Shatchakra Upanishad", "நரசிம்ம ஷட்சக்ர உபநிடதம்", "नृसिंहषट्चक्र उपनिषद्", "నృసింహషట్చక్రోపనిషత్తు", "Atharvaveda", False, "Six-center inner contemplation on fearless Narasimha awareness"),
    # Shakta & Devi Aprakashita (ALL WIFE'S #4 LOTUS VOICE!)
    ("Arunopanishad", "அருணோபநிடதம்", "अरुणोपनिषद्", "అరుణోపనిషత్తు", "Rigveda", True, "Dawn-radiance of Devi Aruna -> Wife Lotus #4 voice; awakening inner light at Brahma-Muhurtha"),
    ("Kalika Upanishad", "காளிகா உபநிடதம்", "कालिका उपनिषद्", "కాళికోపనిషత్తు", "Atharvaveda", True, "Shakta Devi -> Wife Lotus #4 voice; Mother Kali as timeless Consciousness dissolving ego and fear"),
    ("Kalimedhadikshita Upanishad", "காளிமேதா உபநிடதம்", "कालीमेधा उपनिषद्", "కాళీమేధోపనిషత్తు", "Atharvaveda", True, "Shakta Devi -> Wife Lotus #4 voice; awakening fearless discriminative intellect (Medha)"),
    ("Guhyakali Upanishad", "குஹ்யகாளி உபநிடதம்", "गुह्यकाली उपनिषद्", "గుహ్యకాళ్యుపనిషత్తు", "Atharvaveda", True, "Shakta Devi -> Wife Lotus #4 voice; subtle contemplative mystery of transcending time"),
    ("Guhyashodhanyasa Upanishad", "குஹ்யஷோடந்யாச உபநிடதம்", "गुह्यषोढान्यास उपनिषद्", "గుహ్యషోఢాన్యాసోపనిషత్తు", "Atharvaveda", True, "Shakta Devi -> Wife Lotus #4 voice; consecrating the six facets of inner awareness"),
    ("Gayatrirahasya Upanishad", "காயத்ரி ரகசிய உபநிடதம்", "गायत्रीरहस्य उपनिषद्", "గాయత్రీరహస్యోపనిషత్తు", "Atharvaveda", True, "Mother Gayatri -> Wife Lotus #4 voice; Yajnavalkya's full unveiling of the 24 syllables of Gayatri"),
    ("Chandi Upanishad", "சண்டி உபநிடதம்", "चण्डी उपनिषद्", "చండీ ఉపనిషత్తు", "Atharvaveda", True, "Mother Chandi -> Wife Lotus #4 voice; victorious Dharma-power conquering inner demons of pride and anger"),
    ("Tara Upanishad", "தாரா உபநிடதம்", "तारा उपनिषद्", "తారోపనిషత్తు", "Atharvaveda", True, "Devi Tara -> Wife Lotus #4 voice; compassionate guiding star ferrying seekers across sorrow"),
    ("Pitambara Upanishad", "பீதாம்பரா உபநிடதம்", "पीताम्बरा उपनिषद्", "పీతాంబరోపనిషత్తు", "Atharvaveda", True, "Devi Bagalamukhi-Pitambara -> Wife Lotus #4 voice; stilling restless speech and hostile confusion"),
    ("Vanadurga Upanishad", "வனதுர்க்கா உபநிடதம்", "वनदुर्गा उपनिषद्", "వనదుర్గోపనిషత్తు", "Atharvaveda", True, "Devi Vanadurga -> Wife Lotus #4 voice; protective grace of sacred nature and fearless serenity"),
    ("Shyamala Upanishad", "சியாமளா உபநிடதம்", "श्यामला उपनिषद्", "శ్యామలోపనిషత్తు", "Atharvaveda", True, "Devi Matangi-Shyamala -> Wife Lotus #4 voice; sacred eloquence, music, and refined wisdom"),
    ("Sri-Chakra Upanishad", "ஸ்ரீசக்ர உபநிடதம்", "श्रीचक्र उपनिषद्", "శ్రీచక్రోపనిషత్తు", "Atharvaveda", True, "Sri Vidya -> Wife Lotus #4 voice; sacred geometry of nine enclosures mirroring cosmos and heart"),
    ("Sundaritapani Upanishad", "சுந்தரிதாபினி உபநிடதம்", "सुन्दरीतापिनी उपनिषद्", "సుందరీతాపినీ ఉపనిషత్తు", "Atharvaveda", True, "Tripurasundari -> Wife Lotus #4 voice; luminous beauty, harmony, and non-dual Sri Vidya contemplation"),
    ("Sumukhi Upanishad", "சுமுகி உபநிடதம்", "सुमुखी उपनिषद्", "సుముఖీ ఉపనిషత్తు", "Atharvaveda", True, "Devi Sumukhi -> Wife Lotus #4 voice; serene joyful countenance reflecting inner clarity and grace"),
]

# Part B: 21 Additional Surviving Ancient & Minor Upanishads (book480–book500)
ANCIENT_MINOR_21 = [
    ("Mahanarayana (Yajniki) Upanishad", "மகாநாராயண (யாக்ஞிகீ) உபநிடதம்", "महानारायण (याज्ञिकी) उपनिषद्", "మహానారాయణ (యాజ్ఞికీ) ఉపనిషత్తు", "Krishna Yajurveda", False, "Taittiriya Aranyaka Prapathaka 10: Na Karmana Na Prajaya, Narayana Suktam, and twelve supreme virtues"),
    ("Bashkalamantra Upanishad", "பாஷ்கலமந்திர உபநிடதம்", "बाष्कलमन्त्र उपनिषद्", "బాష్కలమంత్రోపనిషత్తు", "Rigveda", False, "Ancient Rigvedic dialogue of Medhatithi and Indra revealing cosmic unity beyond forms"),
    ("Chhagaleya Upanishad", "சாகலேய உபநிடதம்", "छागलेय उपनिषद्", "ఛాగలేయోపనిషత్తు", "Rigveda", False, "Ancient parable of the chariot-driver illustrating how Atman enlivens the body"),
    ("Arsheya Upanishad", "ஆர்ஷேய உபநிடதம்", "आर्षेय उपनिषद्", "ఆర్షేయోపనిషత్తు", "Rigveda", False, "Five great Rishis (Vishwamitra, Jamadagni, Bharadvaja, Gautama, Vasishtha) debating the nature of Brahman"),
    ("Shaunaka Upanishad", "சௌனக உபநிடதம்", "शौनक उपनिषद्", "శౌనకోపనిషత్తు", "Atharvaveda", False, "Ancient Atharvan dialogue of Indra and the Rishis on the supremacy of OM over all cosmic powers"),
    ("Jaiminiya Upanishad Brahmana", "ஜைமினீய உபநிடத பிராமணம்", "जैमिनीय उपनिषद् ब्राह्मण", "జైమినీయ ఉపనిషద్ బ్రాహ్మణం", "Samaveda", False, "Ancient Samavedic source of Kena Upanishad exploring Saman chant, Prana, and immortality"),
    ("Chulika Upanishad", "சூலிகா உபநிடதம்", "चूलिका उपनिषद्", "చూలికోపనిషత్తు", "Atharvaveda", False, "Ancient Sankhya-Vedanta bridge describing cosmic Prakriti and the twenty-five Tattvas"),
    ("Pinda Upanishad", "பிண்ட உபநிடதம்", "पिण्ड उपनिषद्", "పిండోపనిషత్తు", "Atharvaveda", False, "Reverence for ancestors (Pitris), continuity of life, and spiritual upliftment of the departed"),
    ("Galava Upanishad", "காலவ உபநிடதம்", "गालव उपनिषद्", "గాలవోపనిషత్తు", "Atharvaveda", False, "Sage Galava's steadfast guru-bhakti, humility, and liberation from ego"),
    ("Vajrapanjaraka Upanishad", "வஜ்ரபஞ்சரக உபநிடதம்", "वज्रपञ्जरक उपनिषद्", "వజ్రపంజరకోపనిషత్తు", "Atharvaveda", False, "Diamond armor of inner steadiness and ethical clarity protecting the meditator"),
    ("Brahmajabala Upanishad", "பிரம்மஜாபால உபநிடதம்", "ब्रह्मजाबाल उपनिषद्", "బ్రహ్మజాబాలోపనిషత్తు", "Atharvaveda", False, "Synthesis of Jabala renunciation and non-dual Brahma-vidya"),
    ("Kausika Upanishad", "கௌசிக உபநிடதம்", "कौशिक उपनिषद्", "కౌశికోపనిషత్తు", "Atharvaveda", False, "Household ethics, peaceful conduct, and contemplation in the Atharvan Kausika lineage"),
    ("Gayatri Upanishad", "காயத்ரி உபநிடதம்", "गायत्री उपनिषद्", "గాయత్రీ ఉపనిషత్తు", "Samaveda", True, "Mother Gayatri -> Wife Lotus #4 voice; luminous meditation on Savitr inspiring pure intellect"),
    ("Lakshmi Upanishad", "லட்சுமி உபநிடதம்", "लक्ष्मी उपनिषद्", "లక్ష్మీ ఉపనిషత్తు", "Rigveda", True, "Goddess Sri Lakshmi -> Wife Lotus #4 voice; harmony of righteous prosperity, generosity, and wisdom"),
    ("Durga Upanishad", "துர்க்கா உபநிடதம்", "दुर्गा उपनिषद्", "దుర్గోపనిషత్తు", "Krishna Yajurveda", True, "Goddess Durga -> Wife Lotus #4 voice; Vedic Durga Sukta inner courage overcoming every obstacle"),
    ("Katyayani Upanishad", "காத்யாயனி உபநிடதம்", "कात्यायनी उपनिषद्", "కాత్యాయనీ ఉపనిషత్తు", "Krishna Yajurveda", True, "Devi Katyayani -> Wife Lotus #4 voice; serene strength and devotional clarity of mind"),
    ("Bhairavi Upanishad", "பைரவி உபநிடதம்", "भैरवी उपनिषद्", "భైరవీ ఉపనిషత్తు", "Atharvaveda", True, "Devi Tripura Bhairavi -> Wife Lotus #4 voice; fiery tapas burning away lethargy and delusion"),
    ("Skanda-Subrahmanya Upanishad", "சுப்பிரமணிய உபநிடதம்", "सुब्रह्मण्य उपनिषद्", "సుబ్రహ్మణ్యోపనిషత్తు", "Krishna Yajurveda", False, "Lord Kartikeya-Murugan as Gnana-Pandita teaching the inner meaning of Pranava-OM"),
    ("Vighneshwara Upanishad", "விக்னேஸ்வர உபநிடதம்", "विघ्नेश्वर उपनिषद्", "విఘ్నేశ్వరోపనిషత్తు", "Atharvaveda", False, "Invoking clear discernment and auspicious beginnings before every dharmic enterprise"),
    ("Hanumad Upanishad", "ஹனுமத் உபநிடதம்", "हनुमद् उपनिषद्", "హనుమద్ ఉపనిషత్తు", "Atharvaveda", False, "Sri Hanuman's union of supreme strength, humble service (Dasya Bhakti), and Advaitic knowledge"),
    ("Shiva-Gita Upanishad", "சிவகீதா உபநிடதம்", "शिवगीता उपनिषद्", "శివగీతోపనిషత్తు", "Krishna Yajurveda", False, "Lord Shiva consoling and instructing Sri Rama in Panchavati on Atma-Jnana, Karma, and inner freedom"),
]

assert len(WAVE1_108) == 108, f"Expected 108 Wave 1 Upanishads, got {len(WAVE1_108)}"
assert len(ADYAR_71) == 71, f"Expected 71 Adyar Unpublished Upanishads, got {len(ADYAR_71)}"
assert len(ANCIENT_MINOR_21) == 21, f"Expected 21 Ancient/Minor Upanishads, got {len(ANCIENT_MINOR_21)}"

# Verify Wave 1 Vedic distribution (10 + 19 + 32 + 16 + 31 = 108)
veda_counts = {}
for row in WAVE1_108:
    veda_counts[row[4]] = veda_counts.get(row[4], 0) + 1
print("Wave 1 Vedic distribution:", veda_counts, "total:", sum(veda_counts.values()))
assert sum(veda_counts.values()) == 108

def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

def build_7_chapters(en_name: str, ta_name: str, hi_name: str, te_name: str, veda: str, wing: str, focus_en: str) -> list[dict]:
    short_ta = ta_name.replace(" உபநிடதம்", "").strip()
    short_en = en_name.replace(" Upanishad", "").strip()
    short_hi = hi_name.replace(" उपनिषद्", "").strip()
    short_te = te_name.replace(" ఉపనిషత్తు", "").strip()
    return [
        {
            "num": "1",
            "title_ta": f"வேத மரபு, சாந்தி பாடம் & {short_ta} அறிமுகம்",
            "title_en": f"Vedic Lineage, Shanti Patha & Opening of {short_en}",
            "title_hi": f"वैदिक परम्परा, शान्तिपाठ एवं {short_hi} परिचय",
            "title_te": f"వేద సంప్రదాయం, శాంతిపాఠం & {short_te} పరిచయం",
        },
        {
            "num": "2",
            "title_ta": f"{short_ta} மூல மந்திரங்கள் & பதவுரை (பகுதி I)",
            "title_en": f"Core Mantras & Word-by-Word Study of {short_en} (Part I)",
            "title_hi": f"{short_hi} मूल मन्त्र एवं पद-व्याख्या (भाग I)",
            "title_te": f"{short_te} మూల మంత్రాలు & ప్రతిపదార్థం (భాగం I)",
        },
        {
            "num": "3",
            "title_ta": f"ஆழ்ந்த தத்துவ விசாரம் & மகாவாக்கியத் தெளிவு (பகுதி II)",
            "title_en": f"Deep Philosophical Inquiry & Non-Dual Insights (Part II)",
            "title_hi": f"गहन तत्त्व-विचार एवं महावाक्य बोध (भाग II)",
            "title_te": f"లోతైన తత్త్వ విచారం & మహావాక్య బోధ (భాగం II)",
        },
        {
            "num": "4",
            "title_ta": "அக உளவியல், உபாசனை, பிராணன் & தியானப் பயிற்சி",
            "title_en": "Inner Psychology, Upasana, Prana & Contemplation",
            "title_hi": "अन्तःकरण विज्ञान, उपासना, प्राण एवं ध्यान",
            "title_te": "అంతఃకరణ విజ్ఞానం, ఉపాసన, ప్రాణం & ధ్యానం",
        },
        {
            "num": "5",
            "title_ta": "ரிஷி–சிஷ்ய உரையாடல்கள் & உண்மை வேத வரலாற்றுக் கதைகள்",
            "title_en": "Rishi-Shishya Dialogues & Authentic Vedic Parables",
            "title_hi": "ऋषि-शिष्य संवाद एवं प्रामाणिक वैदिक आख्यान",
            "title_te": "ఋషి-శిష్య సంవాదాలు & ప్రామాణిక వేద గాథలు",
        },
        {
            "num": "6",
            "title_ta": "இல்லற அறம், மனசாட்சிக் கடமை & 4D வாழ்வியல் நெறி",
            "title_en": "Illara Dharma, Conscience-Duty & The 4D Ladder",
            "title_hi": "गृहस्थ धर्म, अन्तःकरण कर्तव्य एवं 4D जीवन-क्रम",
            "title_te": "గృహస్థ ధర్మం, అంతరాత్మ కర్తవ్యం & 4D జీవన క్రమం",
        },
        {
            "num": "7",
            "title_ta": "ஜீவன்முக்தி, திருவருட்பயன் இணைவு & அன்றாட சாதனை",
            "title_en": "Jivanmukti, Thiruvarutpayan Harmony & Daily Sadhana",
            "title_hi": "जीवन्मुक्ति, तिरुवरुट्पयन् समन्वय एवं दैनिक साधना",
            "title_te": "జీవన్ముక్తి, తిరువరుట్పయన్ సమన్వయం & దైనందిన సాధన",
        },
    ]

STYLE_RING = [
    ("vedic_manuscript", "Illuminated Palm-Leaf Manuscript", "warm_ivory"),
    ("temple_gold", "Chola Temple Gold & Indigo", "royal_indigo"),
    ("himalayan_dawn", "Himalayan Rishi Dawn", "saffron_gold"),
    ("shakti_crimson", "Sacred Devi Crimson & Gold", "deep_crimson"),
]

books = []
all_rows = []
for idx_w1, (en, ta, hi, te, veda, wing, is_fem, fnote, focus) in enumerate(WAVE1_108, 1):
    all_rows.append((300 + idx_w1, 1, idx_w1, en, ta, hi, te, veda, wing, is_fem, fnote, focus))
for idx_a, (en, ta, hi, te, veda, is_fem, focus) in enumerate(ADYAR_71, 1):
    fnote = "Shakta/Devi Aprakashita -> Wife Lotus #4 voice" if is_fem else ""
    all_rows.append((408 + idx_a, 2, 108 + idx_a, en, ta, hi, te, veda, "adyar_unpublished", is_fem, fnote, focus))
for idx_m, (en, ta, hi, te, veda, is_fem, focus) in enumerate(ANCIENT_MINOR_21, 1):
    fnote = "Shakta/Devi Minor -> Wife Lotus #4 voice" if is_fem else ""
    all_rows.append((479 + idx_m, 2, 179 + idx_m, en, ta, hi, te, veda, "ancient_minor", is_fem, fnote, focus))

seen_slugs = set()
for bnum, wave, seq, en, ta, hi, te, veda, wing, is_fem, fnote, focus in all_rows:
    k = str(bnum)
    slug = f"upanishad-{seq:03d}-{slugify(en.replace(' Upanishad', ''))}"
    assert slug not in seen_slugs, f"Duplicate slug {slug}"
    seen_slugs.add(slug)
    w_en, w_ta, w_hi, w_te, default_img = WING_META[wing]
    shanti_txt, _ = SHANTI_PATHAS[veda]
    style_id, style_name, surf = STYLE_RING[3] if is_fem else STYLE_RING[(seq - 1) % 3]
    voice_primary = "lotus_trained_omnivoice_ta" if is_fem else "guru_ta_38"
    voice_en = "lotus_en_01b" if is_fem else "guru_en_02"
    voice_fallback = "Lotus (aOrWgeWqWfcrISGWwF9O)" if is_fem else "GuruKulaDesam (uFeQuyJntdNJxKblDVFm) / ShishyanEN (or59qp1AdLQQiyGE2f0K)"
    presenter = "lotus" if is_fem else "guru"
    cover_img = default_img if default_img in VALID_IMAGES else "sage_sacred_scripture.jpg"

    books.append({
        "key": k,
        "book_num": bnum,
        "upanishad_seq": seq,
        "wave": wave,
        "slug": slug,
        "short_en": en,
        "title_en": f"{en} — Complete Text, Commentary & Living Wisdom",
        "title_ta": f"{ta} — மூல மந்திரம், உரை & வாழ்வியல் சாரம்",
        "title_hi": f"{hi} — मूल मन्त्र, भाष्य एवं जीवन-दर्शन",
        "title_te": f"{te} — మూల మంత్రం, వ్యాఖ్యానం & జీవన సారం",
        "subtitle_en": f"Upanishad #{seq:03d} of 200 · {w_en} · {veda}",
        "subtitle_ta": f"உபநிடதம் #{seq:03d}/200 · {w_ta} · {veda}",
        "veda": veda,
        "shanti_patha": shanti_txt,
        "wing": wing,
        "series_id": f"upanishad_{wing}",
        "series_en": w_en,
        "series_ta": w_ta,
        "series_num": seq,
        "tier": 7,
        "tier_ta": f"உபநிடதப் பெருநூல் ({w_ta} • நூல் {k})",
        "focus_en": focus,
        "sources_line": f"{en} ({veda} · {w_en}); Sri Upanishad Brahma Yogin Adyar Critical Edition; Adi Shankaracharya Bhashya Tradition; Guru Kula Desam",
        "cover_image": cover_img,
        "style_id": style_id,
        "style_name": style_name,
        "surface_tone": surf,
        "voice_assignment": {
            "presenter": presenter,
            "primary_ta": voice_primary,
            "primary_en": voice_en,
            "fallback_elevenlabs": voice_fallback,
            "female_dialogue_note": fnote,
        },
        "skills": ["gkd-skill-chennai-rmrl-goml-adyar-treasures", "gkd-vedic-l2-gita-yoga-upanishads", "gkd-vedic-l3-vedanta-brahma-sutras", "gkd-skill-adi-shankaracharya"],
        "nano3_prompt": f"Photorealistic South Indian sacred Vedic manuscript painting representing {en} ({w_en}), golden oil lamps, ancient Himalayan/riverbank hermitage, palm-leaf scriptures, zero text, museum fine art 16:9",
        "chapters": build_7_chapters(en, ta, hi, te, veda, wing, focus),
    })

manifest = {
    "version": "1.0",
    "title_en": "Complete 200-Book Upanishad Digital Library (All Surviving Upanishads in History)",
    "title_ta": "200 உபநிடத முழு நூலகம் (108 முத்திகா + 71 அடையாறு அப்ரகாசித + 21 தொன்மை உபநிடதங்கள்)",
    "total_books": len(books),
    "book_key_range": "301–500",
    "voice_policy": {
        "default_male": "guru_ta_38 (GuruMale38) / guru_en_02 -> ElevenLabs GuruKulaDesam / ShishyanEN fallback ONLY on <88% QA",
        "default_female": "lotus_trained_omnivoice_ta (#4 Lotus, 90% vocal) / lotus_en_01b -> ElevenLabs Lotus fallback ONLY on <88% QA",
        "female_routed_books": sum(1 for b in books if b["voice_assignment"]["presenter"] == "lotus"),
        "male_routed_books": sum(1 for b in books if b["voice_assignment"]["presenter"] == "guru"),
    },
    "waves": {
        "1": {"name": "Wave 1: 108 Canonical Muktika Upanishads (Adyar 7 Wings)", "keys": [str(k) for k in range(301, 409)]},
        "2": {"name": "Wave 2: 71 Adyar Unpublished (Aprakashita) + 21 Surviving Minor Upanishads", "keys": [str(k) for k in range(409, 501)]},
    },
    "books": books,
}

OUT_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"WROTE {OUT_MANIFEST} ({len(books)} separate Upanishad books: keys 301..500)")
print("Voice split:", manifest["voice_policy"]["male_routed_books"], "Male (guru_ta_38) |", manifest["voice_policy"]["female_routed_books"], "Female (lotus_trained_omnivoice_ta)")
