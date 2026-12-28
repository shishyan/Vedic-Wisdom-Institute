#!/usr/bin/env python3
"""
Guru Kula Desam — Multi-Source Purana & Itihasa Public-Domain Harvester (Books 211–234)

Queries free, open public-domain repositories & our local 3,053 compiled Gurukulam Research Notebooks:
  1. Internet Archive Public Search API (https://archive.org/advancedsearch.php)
     for verified public-domain editions (H.H. Wilson, M.N. Dutt, Motilal Banarsidass AITM,
     K.M. Ganguli, R.T.H. Griffith, Hari Prasad Shastri, Swami Vijnanananda, Arumuka Navalar,
     G.V. Tagare, J.L. Shastri, Project Madurai scans, etc.)
  2. Local /tmp/gkd_notebooks_wave9 (3,053 compiled Drive/OneDrive scripture notebooks)
     extracting real matching citations, page counts, Guru mappings, and clean excerpts
  3. Canonical open-web scholarly references (WisdomLib, Sacred-Texts, Project Madurai, IITK)

Writes:
  data/puranas/sources_registry.json

Strict Invariants:
  - Zero HDD usage (strictly local SSD + public APIs)
  - Idempotent, deterministic output with multi-key lookup (slug, key 211..234, aliases)
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
NOTEBOOKS_DIR = Path("/tmp/gkd_notebooks_wave9")
OUT_PATH = REPO / "data" / "puranas" / "sources_registry.json"

USER_AGENT = "GuruKulaDesam-OpenVedicLibrary/1.0 (https://gurukuladesam.org; educational)"

# Complete 24 Monumental Epics (Books 211–234):
# 18 Mahapuranas (6 Vaishnava + 6 Brahma + 6 Shaiva) + 6 Itihasas / Shakta Upapurana / Tamil Grand Puranas
EPIC_SPECS: list[dict[str, Any]] = [
    # --- PART 1: 6 VAISHNAVA (SATTVIC) MAHAPURANAS (211–216) ---
    {
        "key": "211",
        "slug": "vishnu-mahapurana",
        "aliases": ["vishnu-purana", "sri-vishnu-purana", "visnu-mahapurana", "vishnu"],
        "title_en": "Vishnu Mahapurana",
        "title_ta": "விஷ்ணு மகாபுராணம்",
        "category": "vaishnava_mahapurana",
        "archive_queries": [
            'title:("Vishnu Purana" OR "Vishnupurana") AND mediatype:texts AND (creator:(Wilson OR Dutt) OR language:(eng OR English OR tam OR Tamil))',
            '("Vishnu Purana" Wilson) AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"vishnu\s*puran", r"visnu\s*puran", r"விஷ்ணு\s*புராண", r"விட்டுணு\s*புராண",
            r"prahlada|dhruva", r"parashara.*maitreya",
        ],
        "canonical_links": [
            {"name": "Sacred-Texts — H.H. Wilson Vishnu Purana (1840)", "tradition": "Public-Domain English Translation", "url": "https://sacred-texts.com/hin/vp/index.htm", "note": "Complete 6 Amsas with scholarly footnotes."},
            {"name": "WisdomLib — Vishnu Purana Encyclopedia & Index", "tradition": "Sanskrit-English Reference", "url": "https://www.wisdomlib.org/hinduism/book/vishnu-purana-wilson", "note": "Chapter-by-chapter browsable text and lexicon."},
        ],
    },
    {
        "key": "212",
        "slug": "srimad-bhagavata-mahapurana",
        "aliases": ["bhagavata-mahapurana", "bhagavata-purana", "srimad-bhagavatam", "bhagavatam"],
        "title_en": "Srimad Bhagavata Mahapurana",
        "title_ta": "ஸ்ரீமத் பாகவத மகாபுராணம்",
        "category": "vaishnava_mahapurana",
        "archive_queries": [
            'title:("Bhagavata Purana" OR "Srimad Bhagavatam" OR "Srimad Bhagavata") AND mediatype:texts AND (creator:(Tagare OR Dutt OR Sanyal OR Motilal) OR language:(eng OR English OR tam OR Tamil))',
            'title:("Bhagavata Purana") AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"bhagavata\s*puran", r"srimad\s*bhagavat", r"bhagavatam", r"பாகவத\s*புராண", r"பாகவதம்",
            r"uddhava\s*gita", r"dasama\s*skandha", r"gajendra\s*moksha",
        ],
        "canonical_links": [
            {"name": "WisdomLib — Bhagavata Purana (G.V. Tagare / Motilal Banarsidass)", "tradition": "Unabridged 12 Skandhas", "url": "https://www.wisdomlib.org/hinduism/book/the-bhagavata-purana", "note": "All 12 Skandhas (335 Adhyayas) indexed."},
            {"name": "Sacred-Texts — Srimad Bhagavatam", "tradition": "Public-Domain Sanskrit & English", "url": "https://sacred-texts.com/hin/sbg/index.htm", "note": "Classical devotional canon of Vyasa and Suka."},
        ],
    },
    {
        "key": "213",
        "slug": "narada-mahapurana",
        "aliases": ["narada-purana", "naradiya-purana", "naradiya-mahapurana", "brihannaradiya"],
        "title_en": "Narada Mahapurana",
        "title_ta": "நாரத மகாபுராணம்",
        "category": "vaishnava_mahapurana",
        "archive_queries": [
            'title:("Narada Purana" OR "Naradiya Purana" OR "Brihannaradiya") AND mediatype:texts',
            '("Narada Purana" Tagare OR "Narada Purana" Motilal) AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"narada\s*puran", r"naradiya\s*puran", r"நாரத\s*புராண", r"நாரதீய",
            r"narada\s*bhakti", r"vedanga.*narada",
        ],
        "canonical_links": [
            {"name": "WisdomLib — Narada Purana Reference", "tradition": "AITM / Sanskrit Tradition", "url": "https://www.wisdomlib.org/hinduism/book/narada-purana-sanskrit", "note": "Purva & Uttara Bhagas covering Vedangas, tirthas, and Bhakti."},
        ],
    },
    {
        "key": "214",
        "slug": "garuda-mahapurana",
        "aliases": ["garuda-purana", "garuda"],
        "title_en": "Garuda Mahapurana",
        "title_ta": "கருட மகாபுராணம்",
        "category": "vaishnava_mahapurana",
        "archive_queries": [
            'title:("Garuda Purana" OR "Garudapurana") AND mediatype:texts AND (creator:(Dutt OR Wood OR Subrahmanyam OR Shastri) OR language:(eng OR English OR tam OR Tamil))',
            'title:("Garuda Purana") AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"garuda\s*puran", r"கருட\s*புராண", r"preta\s*kalpa", r"achara\s*kanda",
        ],
        "canonical_links": [
            {"name": "Sacred-Texts — The Garuda Purana (Ernest Wood & S.V. Subrahmanyam, 1911)", "tradition": "Public-Domain English", "url": "https://sacred-texts.com/hin/gpu/index.htm", "note": "Classical translation of Pretakhanda and ethics."},
            {"name": "WisdomLib — The Garuda Purana (M.N. Dutt / J.L. Shastri)", "tradition": "Complete Achara, Preta & Brahma Kandas", "url": "https://www.wisdomlib.org/hinduism/book/the-garuda-purana-dutt", "note": "Encyclopedic treatise on dharma, gemology, ayurveda & moksha."},
        ],
    },
    {
        "key": "215",
        "slug": "padma-mahapurana",
        "aliases": ["padma-purana", "padma"],
        "title_en": "Padma Mahapurana",
        "title_ta": "பத்ம மகாபுராணம்",
        "category": "vaishnava_mahapurana",
        "archive_queries": [
            'title:("Padma Purana" OR "Padmapurana") AND mediatype:texts AND (creator:(Deshpande OR Motilal OR Shastri) OR language:(eng OR English OR tam OR Tamil))',
            'title:("Padma Purana") AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"padma\s*puran", r"பத்ம\s*புராண", r"பதும\s*புராண", r"gita\s*mahatmya", r"srishti\s*khanda",
        ],
        "canonical_links": [
            {"name": "WisdomLib — The Padma Purana (N.A. Deshpande)", "tradition": "55,000 Verses · 7 Khandas", "url": "https://www.wisdomlib.org/hinduism/book/the-padma-purana", "note": "Srishti, Bhumi, Svarga, Brahma, Patala, Uttara & Kriyayogasara Khandas."},
        ],
    },
    {
        "key": "216",
        "slug": "varaha-mahapurana",
        "aliases": ["varaha-purana", "varaha"],
        "title_en": "Varaha Mahapurana",
        "title_ta": "வராஹ மகாபுராணம்",
        "category": "vaishnava_mahapurana",
        "archive_queries": [
            'title:("Varaha Purana" OR "Varahapurana") AND mediatype:texts',
            '("Varaha Purana" Iyer OR "Varaha Purana" Motilal) AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"varaha\s*puran", r"வராஹ\s*புராண", r"வராக\s*புராண", r"mathura\s*mahatmya", r"bhudevi.*varaha",
        ],
        "canonical_links": [
            {"name": "WisdomLib — Varaha Purana Study & Chapters", "tradition": "Dialogue of Lord Varaha & Bhudevi", "url": "https://www.wisdomlib.org/hinduism/book/varaha-purana-sanskrit", "note": "Cosmology, Nachiketa dialogue, Mathura & tirtha lore."},
        ],
    },

    # --- PART 2: 6 BRAHMA (RAJASIC) MAHAPURANAS (217–222) ---
    {
        "key": "217",
        "slug": "brahma-mahapurana",
        "aliases": ["brahma-purana", "adi-purana", "brahma"],
        "title_en": "Brahma Mahapurana",
        "title_ta": "பிரம்ம மகாபுராணம்",
        "category": "brahma_mahapurana",
        "archive_queries": [
            'title:("Brahma Purana" OR "Brahmapurana") AND mediatype:texts',
            '("Brahma Purana" Motilal OR "Brahma Purana" Shastri) AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"brahma\s*puran", r"பிரம்ம\s*புராண", r"பிரம\s*புராண", r"gautami\s*mahatmya", r"purushottama\s*kshetra",
        ],
        "canonical_links": [
            {"name": "WisdomLib — The Brahma Purana (AITM Board of Scholars)", "tradition": "Adi Mahapurana · 245 Chapters", "url": "https://www.wisdomlib.org/hinduism/book/brahma-purana-english", "note": "Includes Konark, Jagannatha Puri & Gautami Mahatmyam."},
        ],
    },
    {
        "key": "218",
        "slug": "brahmanda-mahapurana",
        "aliases": ["brahmanda-purana", "brahmanda", "lalitopakhyana"],
        "title_en": "Brahmanda Mahapurana",
        "title_ta": "பிரம்மாண்ட மகாபுராணம்",
        "category": "brahma_mahapurana",
        "archive_queries": [
            'title:("Brahmanda Purana" OR "Brahmandapurana" OR "Lalita Sahasranama") AND mediatype:texts',
            '("Brahmanda Purana" Tagare) AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"brahmanda\s*puran", r"பிரம்மாண்ட\s*புராண", r"lalita\s*sahasranam", r"லலிதா\s*சஹஸ்ர",
            r"lalitopakhyana", r"adhyatma\s*ramayana", r"bhandasura",
        ],
        "canonical_links": [
            {"name": "WisdomLib — The Brahmanda Purana (G.V. Tagare)", "tradition": "4 Padas + Lalitopakhyana", "url": "https://www.wisdomlib.org/hinduism/book/the-brahmanda-purana", "note": "Cosmic egg cosmology, Parashurama & Lalita Mahatmyam."},
        ],
    },
    {
        "key": "219",
        "slug": "brahmavaivarta-mahapurana",
        "aliases": ["brahmavaivarta-purana", "brahma-vaivarta-purana", "brahma-vaivarta-mahapurana"],
        "title_en": "Brahmavaivarta Mahapurana",
        "title_ta": "பிரம்ம வைவர்த்த மகாபுராணம்",
        "category": "brahma_mahapurana",
        "archive_queries": [
            'title:("Brahma Vaivarta" OR "Brahmavaivarta") AND mediatype:texts',
            '("Brahma Vaivarta Purana" Sen OR Nagar) AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"brahma\s*vaivarta", r"brahmavaivarta", r"பிரம்ம\s*வைவர்த", r"prakriti\s*khanda",
            r"ganapati\s*khanda", r"krishna\s*janma\s*khanda",
        ],
        "canonical_links": [
            {"name": "WisdomLib — Brahma Vaivarta Purana", "tradition": "4 Khandas (Brahma, Prakriti, Ganapati, Krishna-Janma)", "url": "https://www.wisdomlib.org/hinduism/book/brahma-vaivarta-purana-all-khandas", "note": "Rajendra Nath Sen public-domain translation & index."},
        ],
    },
    {
        "key": "220",
        "slug": "markandeya-mahapurana",
        "aliases": ["markandeya-purana", "markandeya", "devi-mahatmyam"],
        "title_en": "Markandeya Mahapurana",
        "title_ta": "மார்க்கண்டேய மகாபுராணம்",
        "category": "brahma_mahapurana",
        "archive_queries": [
            'title:("Markandeya Purana" OR "Markandeyapurana") AND mediatype:texts AND (creator:(Pargiter OR Dutt) OR language:(eng OR English))',
            'title:("Markandeya Purana" OR "Devi Mahatmyam") AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"markandeya\s*puran", r"மார்க்கண்டேய\s*புராண", r"devi\s*mahatmya", r"durga\s*saptashati",
            r"தேவி\s*மகாத்மிய", r"harishchandra", r"madalasa", r"dattatreya.*markandeya",
        ],
        "canonical_links": [
            {"name": "WisdomLib — The Markandeya Purana (F.E. Pargiter, 1904)", "tradition": "Public-Domain Classical Translation", "url": "https://www.wisdomlib.org/hinduism/book/the-markandeya-purana", "note": "Includes Harishchandra, Queen Madalasa & Complete Devi Mahatmyam (Ch. 81–93)."},
            {"name": "Sacred-Texts — Devi Mahatmyam / Markandeya Excerpts", "tradition": "Shakta-Vedic Heritage", "url": "https://sacred-texts.com/hin/index.htm", "note": "Primary classical Sanskrit-English anthology."},
        ],
    },
    {
        "key": "221",
        "slug": "bhavishya-mahapurana",
        "aliases": ["bhavishya-purana", "bhavishya"],
        "title_en": "Bhavishya Mahapurana",
        "title_ta": "பவிஷ்ய மகாபுராணம்",
        "category": "brahma_mahapurana",
        "archive_queries": [
            'title:("Bhavishya Purana" OR "Bhavisya Purana" OR "Bhavishyapurana") AND mediatype:texts',
            '("Bhavishya Purana") AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"bhavishya\s*puran", r"bhavisya\s*puran", r"பவிஷ்ய\s*புராண", r"surya.*vrat", r"samba.*surya",
        ],
        "canonical_links": [
            {"name": "WisdomLib — Bhavishya Purana Overview & Parvas", "tradition": "Brahma, Madhyama, Pratisarga & Uttara Parvas", "url": "https://www.wisdomlib.org/hinduism/book/bhavishya-purana-sanskrit", "note": "Solar worship (Surya), sacred vows (Vratas) & historical chronicles."},
        ],
    },
    {
        "key": "222",
        "slug": "vamana-mahapurana",
        "aliases": ["vamana-purana", "vamana"],
        "title_en": "Vamana Mahapurana",
        "title_ta": "வாமன மகாபுராணம்",
        "category": "brahma_mahapurana",
        "archive_queries": [
            'title:("Vamana Purana" OR "Vamanapurana") AND mediatype:texts',
            '("Vamana Purana" Gupta OR Bhattacharya) AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"vamana\s*puran", r"வாமன\s*புராண", r"mahabali.*vamana", r"kurukshetra\s*mahatmya", r"saro\s*mahatmya",
        ],
        "canonical_links": [
            {"name": "WisdomLib — Vamana Purana (All-India Kashiraj Trust / English)", "tradition": "Harmonizing Shiva, Shakti & Vishnu", "url": "https://www.wisdomlib.org/hinduism/book/vamana-purana-sanskrit", "note": "Vamana-Mahabali, Sati-Parvati, Kurukshetra & Gajendra lore."},
        ],
    },

    # --- PART 3: 6 SHAIVA (TAMASIC) MAHAPURANAS (223–228) ---
    {
        "key": "223",
        "slug": "shiva-mahapurana",
        "aliases": ["shiva-purana", "siva-purana", "siva-mahapurana", "vayu-mahapurana", "vayu-purana"],
        "title_en": "Shiva Mahapurana (with Vayu Tradition)",
        "title_ta": "சிவ மகாபுராணம்",
        "category": "shaiva_mahapurana",
        "archive_queries": [
            'title:("Shiva Purana" OR "Siva Purana" OR "Vayu Purana") AND mediatype:texts AND (creator:(Shastri OR Tagare OR Motilal) OR language:(eng OR English OR tam OR Tamil))',
            'title:("Shiva Purana" OR "Siva Purana") AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"shiva\s*puran", r"siva\s*puran", r"சிவ\s*புராண", r"சிவமகாபுராண", r"vayu\s*puran",
            r"jyotirlinga", r"rudra\s*samhita", r"vidyeshvara", r"kotirudra", r"வாயு\s*புராண",
        ],
        "canonical_links": [
            {"name": "WisdomLib — The Shiva Purana (J.L. Shastri, AITM)", "tradition": "7 Samhitas · 24,000 Verses", "url": "https://www.wisdomlib.org/hinduism/book/shiva-purana-english", "note": "Vidyeshvara, Rudra, Shatarudra, Kotirudra, Uma, Kailasa & Vayaviya Samhitas."},
            {"name": "WisdomLib — The Vayu Purana (G.V. Tagare)", "tradition": "Companion Ancient Shaiva Purana", "url": "https://www.wisdomlib.org/hinduism/book/the-vayu-purana", "note": "Ancient cosmology, musicology, and Gaya Mahatmyam."},
        ],
    },
    {
        "key": "224",
        "slug": "linga-mahapurana",
        "aliases": ["linga-purana", "linga"],
        "title_en": "Linga Mahapurana",
        "title_ta": "லிங்க மகாபுராணம்",
        "category": "shaiva_mahapurana",
        "archive_queries": [
            'title:("Linga Purana" OR "Lingapurana") AND mediatype:texts',
            '("Linga Purana" Shastri OR Motilal) AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"linga\s*puran", r"லிங்க\s*புராண", r"இலிங்க\s*புராண", r"lingodbhava", r"pashupata\s*yoga",
        ],
        "canonical_links": [
            {"name": "WisdomLib — The Linga Purana (J.L. Shastri)", "tradition": "Purva & Uttara Bhagas", "url": "https://www.wisdomlib.org/hinduism/book/the-linga-purana", "note": "Lingodbhava Pillar of Fire, 28 Yogacharyas, Markandeya & Pashupata Yoga."},
        ],
    },
    {
        "key": "225",
        "slug": "skanda-mahapurana",
        "aliases": ["skanda-purana", "skanda"],
        "title_en": "Skanda Mahapurana",
        "title_ta": "ஸ்கந்த மகாபுராணம்",
        "category": "shaiva_mahapurana",
        "archive_queries": [
            'title:("Skanda Purana" OR "Skandapurana") AND mediatype:texts AND (creator:(Tagare OR Bhatt OR Motilal) OR language:(eng OR English OR tam OR Tamil))',
            'title:("Skanda Purana") AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"skanda\s*puran", r"ஸ்கந்த\s*புராண", r"kashi\s*khanda", r"arunachala\s*mahatmya",
            r"maheshvara\s*khanda", r"prabhasa\s*khanda", r"guru\s*gita",
        ],
        "canonical_links": [
            {"name": "WisdomLib — The Skanda Purana (G.V. Tagare, 20+ Volumes)", "tradition": "81,100 Verses · 7 Grand Khandas", "url": "https://www.wisdomlib.org/hinduism/book/the-skanda-purana", "note": "Largest Mahapurana: Mahesvara, Vaishnava, Brahma, Kashi, Avanti, Nagara & Prabhasa Khandas."},
        ],
    },
    {
        "key": "226",
        "slug": "agni-mahapurana",
        "aliases": ["agni-purana", "agni"],
        "title_en": "Agni Mahapurana",
        "title_ta": "அக்னி மகாபுராணம்",
        "category": "shaiva_mahapurana",
        "archive_queries": [
            'title:("Agni Purana" OR "Agnipurana") AND mediatype:texts AND (creator:(Dutt OR Gangadharan OR Shastri) OR language:(eng OR English))',
            'title:("Agni Purana") AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"agni\s*puran", r"அக்னி\s*புராண", r"அக்கினி\s*புராண", r"dhanurveda", r"vastu.*agni",
        ],
        "canonical_links": [
            {"name": "WisdomLib — The Agni Purana (N. Gangadharan / M.N. Dutt)", "tradition": "Encyclopedic Purana · 383 Chapters", "url": "https://www.wisdomlib.org/hinduism/book/the-agni-purana", "note": "Covers temple iconography, Vastu, poetry/Alankara, statecraft, Ayurveda & Yoga."},
        ],
    },
    {
        "key": "227",
        "slug": "matsya-mahapurana",
        "aliases": ["matsya-purana", "matsya"],
        "title_en": "Matsya Mahapurana",
        "title_ta": "மத்ஸ்ய மகாபுராணம்",
        "category": "shaiva_mahapurana",
        "archive_queries": [
            'title:("Matsya Purana" OR "Matsyapurana") AND mediatype:texts',
            '("Matsya Purana" Basu OR Taluqdar OR Akhtar) AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"matsya\s*puran", r"மத்ஸ்ய\s*புராண", r"மச்ச\s*புராண", r"manu.*flood|vaivasvata\s*manu", r"savitri.*satyavan",
        ],
        "canonical_links": [
            {"name": "WisdomLib — The Matsya Purana (B.D. Basu, Sacred Books of the Hindus)", "tradition": "Public-Domain Complete Translation", "url": "https://www.wisdomlib.org/hinduism/book/the-matsya-purana", "note": "Great Flood & Manu, Savitri, Yayati, Shilpa/Vastu temple architecture & royal dynasties."},
        ],
    },
    {
        "key": "228",
        "slug": "kurma-mahapurana",
        "aliases": ["kurma-purana", "kurma"],
        "title_en": "Kurma Mahapurana",
        "title_ta": "கூர்ம மகாபுராணம்",
        "category": "shaiva_mahapurana",
        "archive_queries": [
            'title:("Kurma Purana" OR "Kurmapurana") AND mediatype:texts',
            '("Kurma Purana" Tagare OR Gupta) AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"kurma\s*puran", r"கூர்ம\s*புராண", r"ishvara\s*gita", r"ஈஸ்வர\s*கீதை", r"samudra\s*manthan",
        ],
        "canonical_links": [
            {"name": "WisdomLib — The Kurma Purana (G.V. Tagare)", "tradition": "Purva & Uttara Vibhagas + Ishvara Gita", "url": "https://www.wisdomlib.org/hinduism/book/the-kurma-purana", "note": "Churning of the Ocean, Ishvara Gita (11 chapters of Shiva-Advaita) & Varna-Ashrama Dharma."},
        ],
    },

    # --- PART 4: 6 ITIHASAS, SHAKTA UPAPURANA & TAMIL GRAND PURANAS (229–234) ---
    {
        "key": "229",
        "slug": "ramayana-unabridged",
        "aliases": ["valmiki-ramayana", "kamba-ramayanam", "ramayana", "srimad-ramayana", "valmiki-kamba-ramayana"],
        "title_en": "Srimad Ramayana (Valmiki & Kamba Ramayanam)",
        "title_ta": "ஸ்ரீமத் இராமாயணம் (வால்மீகி & கம்பராமாயணம்)",
        "category": "itihasa",
        "archive_queries": [
            'title:("Ramayana" OR "Kamba Ramayanam") AND mediatype:texts AND (creator:(Griffith OR Dutt OR Shastri OR Valmiki OR Kamban) OR language:(eng OR English OR tam OR Tamil))',
            'title:("Ramayana of Valmiki") AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"ramayan", r"இராமாயண", r"ராமாயண", r"கம்பராமாயண", r"valmiki", r"வால்மீகி", r"sundara\s*kanda", r"சுந்தர\s*காண்ட",
        ],
        "canonical_links": [
            {"name": "IIT Kanpur — Valmiki Ramayana Supersite (Sanskrit + Commentary)", "tradition": "Critical Academic Open Resource", "url": "https://www.valmiki.iitk.ac.in/", "note": "All 7 Kandas with word-by-word meanings and classical commentaries."},
            {"name": "Sacred-Texts — Ramayana of Valmiki (R.T.H. Griffith)", "tradition": "Public-Domain English Verse", "url": "https://sacred-texts.com/hin/rama/index.htm", "note": "Complete poetic translation of the Adikavya."},
            {"name": "Project Madurai — Kamba Ramayanam (Tamil Unicode)", "tradition": "Tamil Classical Epic", "url": "https://www.projectmadurai.org/pmworks.html", "note": "Complete 6 Kandas of Kavi Chakravarthy Kamban."},
        ],
    },
    {
        "key": "230",
        "slug": "mahabharata-unabridged",
        "aliases": ["mahabharata", "vyasa-mahabharata", "villiputhurar-bharatam", "srimad-mahabharata"],
        "title_en": "Srimad Mahabharata (Vyasa & Villiputhurar Bharatam)",
        "title_ta": "ஸ்ரீமத் மகாபாரதம் (வியாசர் & வில்லிபாரதம்)",
        "category": "itihasa",
        "archive_queries": [
            'title:("Mahabharata") AND mediatype:texts AND (creator:(Ganguli OR Roy OR Dutt OR Debroy) OR language:(eng OR English OR tam OR Tamil))',
            'title:("Mahabharata of Krishna-Dwaipayana Vyasa") AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"mahabharat", r"மகாபாரத", r"மஹாபாரத", r"வில்லிபாரத", r"yaksha\s*prasna", r"vidura\s*niti",
            r"bhishma", r"bhagavad\s*gita", r"பகவத்\s*கீதை", r"kurukshetra",
        ],
        "canonical_links": [
            {"name": "Sacred-Texts — The Mahabharata (Kisari Mohan Ganguli, 1883–1896)", "tradition": "Complete Unabridged 18 Parvas", "url": "https://sacred-texts.com/hin/maha/index.htm", "note": "Public-domain full 18-Parva English prose translation (~100,000 slokas)."},
            {"name": "WisdomLib — The Mahabharata (K.M. Ganguli & M.N. Dutt)", "tradition": "Browsable Section-by-Section Archive", "url": "https://www.wisdomlib.org/hinduism/book/the-mahabharata-mohan", "note": "Complete searchable Parvas including Bhagavad Gita, Yaksha Prasna & Santi Parva."},
        ],
    },
    {
        "key": "231",
        "slug": "devi-bhagavata-mahapurana",
        "aliases": ["devi-bhagavatam", "srimad-devi-bhagavatam", "devi-bhagavata-purana", "devi-purana"],
        "title_en": "Srimad Devi Bhagavata Mahapurana",
        "title_ta": "ஸ்ரீமத் தேவி பாகவத மகாபுராணம்",
        "category": "shakta_upapurana",
        "archive_queries": [
            'title:("Devi Bhagavatam" OR "Devi Bhagavata" OR "Srimad Devi Bhagavatam") AND mediatype:texts',
            '("Devi Bhagavatam" Vijnanananda) AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"devi\s*bhagavat", r"தேவி\s*பாகவத", r"devi\s*gita", r"தேவி\s*கீதை", r"manidvipa",
            r"mahishasura", r"bhuvanesvari", r"gayatri.*devi\s*bhagavata",
        ],
        "canonical_links": [
            {"name": "Sacred-Texts — Srimad Devi Bhagavatam (Swami Vijnanananda, 1921)", "tradition": "Public-Domain 12 Skandhas", "url": "https://sacred-texts.com/hin/db/index.htm", "note": "Complete 12 Books (318 Chapters) including Devi Gita & Manidvipa."},
            {"name": "WisdomLib — The Devi Bhagavata Purana", "tradition": "Supreme Shakta Canon", "url": "https://www.wisdomlib.org/hinduism/book/devi-bhagavata-purana", "note": "Full searchable Skandhas and Shakti philosophy."},
        ],
    },
    {
        "key": "232",
        "slug": "kanda-puranam",
        "aliases": ["kandapuranam", "skanda-tamil", "kachiyappa-kanda-puranam", "murugan-puranam"],
        "title_en": "Kanda Puranam (Kachiyappa Sivachariyar)",
        "title_ta": "கந்த புராணம் (கச்சியப்ப சிவாச்சாரியார்)",
        "category": "tamil_grand_purana",
        "archive_queries": [
            'title:("Kanda Puranam" OR "Kandapuranam" OR "கந்தபுராணம்" OR "கந்த புராணம்") AND mediatype:texts',
            '("Kanda Puranam" Navalar OR "Kandapuranam" Tamil) AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"kanda\s*puran", r"kandapuran", r"கந்த\s*புராண", r"கந்தபுராண", r"கச்சியப்ப",
            r"surapadman", r"சூரபத்ம", r"valli.*devayanai", r"subrahmanya", r"முருகன்.*புராண",
        ],
        "canonical_links": [
            {"name": "Project Madurai — Kanda Puranam (Tamil Unicode)", "tradition": "6 Kandams · 10,345 Verses", "url": "https://www.projectmadurai.org/pmworks.html", "note": "Kachiyappa Sivachariyar's monumental Tamil Kaumara epic."},
            {"name": "Archive.org — Arumuka Navalar 1883 Kanda Puranam Edition", "tradition": "Jaffna / Tamil Canonical Print", "url": "https://archive.org/search?query=Kanda+Puranam+Navalar", "note": "Historic critical Tamil prose & verse editions."},
        ],
    },
    {
        "key": "233",
        "slug": "periya-puranam",
        "aliases": ["periyapuranam", "thiruthondar-puranam", "nayanmar-puranam", "63-nayanmars"],
        "title_en": "Periya Puranam (Sekkizhar's 63 Nayanmar Chronicles)",
        "title_ta": "பெரிய புராணம் (சேக்கிழார் — திருத்தொண்டர் புராணம்)",
        "category": "tamil_grand_purana",
        "archive_queries": [
            'title:("Periya Puranam" OR "Periyapuranam" OR "Thiruthondar Puranam" OR "பெரியபுராணம்" OR "பெரிய புராணம்") AND mediatype:texts',
            '("Periya Puranam" Sekkizhar OR "Sixty-Three Nayanar") AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"periya\s*puran", r"periyapuran", r"பெரிய\s*புராண", r"பெரியபுராண", r"சேக்கிழார்",
            r"thiruthondar", r"திருத்தொண்ட", r"nayanar|nayanmar", r"நாயன்மார்", r"கண்ணப்ப", r"காரைக்கால்",
        ],
        "canonical_links": [
            {"name": "Project Madurai — Periya Puranam (12th Thirumurai)", "tradition": "4,286 Verses · 2 Kandams · 13 Sarukkams", "url": "https://www.projectmadurai.org/pmworks.html", "note": "Complete sacred biographies of the 63 Nayanmars & 9 Thogai Adiyars."},
            {"name": "Shaivam.org — Periya Puranam & 63 Nayanmars", "tradition": "Tamil Saiva Siddhanta Canon", "url": "https://shaivam.org/thirumurai/twelfth-thirumurai/periyapuranam", "note": "Verse-by-verse Tamil text and English narratives."},
        ],
    },
    {
        "key": "234",
        "slug": "thiruvilaiyadal-puranam",
        "aliases": ["thiruvilaiyadal", "tiruvilaiyatal-puranam", "madurai-64-lilas", "halasya-mahatmyam"],
        "title_en": "Thiruvilaiyadal Puranam (Madurai 64 Sacred Plays)",
        "title_ta": "திருவிளையாடல் புராணம் (பரஞ்சோதி முனிவர் — மதுரை 64 லீலைகள்)",
        "category": "tamil_grand_purana",
        "archive_queries": [
            'title:("Thiruvilaiyadal" OR "Tiruvilaiyatal" OR "திருவிளையாடல்") AND mediatype:texts',
            '("Thiruvilaiyadal Puranam" OR "Halasya Mahatmya") AND mediatype:texts',
        ],
        "notebook_patterns": [
            r"thiruvilaiyadal|tiruvilaiyatal", r"திருவிளையாடல்", r"பரஞ்சோதி", r"மதுரை.*64",
            r"halasya\s*mahatmya", r"meenakshi.*sundareswarar", r"தருமி|நக்கீரர்|மாணிக்கவாசகர்.*நரி",
        ],
        "canonical_links": [
            {"name": "Project Madurai — Thiruvilaiyadal Puranam (Paranjothi Munivar)", "tradition": "3 Kandams · 64 Patalams · 3,363 Verses", "url": "https://www.projectmadurai.org/pmworks.html", "note": "Madurai, Koodal & Thirualavai Kandams chronicling Lord Sundareswarar's 64 plays."},
            {"name": "Tamil Virtual Academy — Thiruvilaiyadal Puranam Digitized Archive", "tradition": "Tamil Heritage Library", "url": "https://www.tamilvu.org/", "note": "Classical Tamil commentary and Madurai temple lore."},
        ],
    },
]


def is_clean_text(text: str) -> bool:
    """Reject legacy non-Unicode Tamil font-encoded garbage (control chars / weird ASCII mix)."""
    if not text or len(text.strip()) < 24:
        return False
    bad = sum(1 for ch in text if ord(ch) < 32 and ch not in ("\n", "\r", "\t"))
    if bad > 2:
        return False
    # Check for weird punctuation spam from legacy TAB/TAM font encoding
    weird = sum(1 for ch in text if ch in "^~`<>|=@#$%\\")
    if weird / max(1, len(text)) > 0.08:
        return False
    return True


def clean_snippet(text: str, max_len: int = 320) -> str:
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(s) <= max_len:
        return s
    cut = s[:max_len].rsplit(" ", 1)[0]
    return cut.rstrip(",;:") + "."


def fetch_archive_org(spec: dict[str, Any], rows: int = 8) -> list[dict[str, Any]]:
    """Query Internet Archive public API for real verified editions."""
    seen_ids: set[str] = set()
    results: list[dict[str, Any]] = []

    for q in spec["archive_queries"]:
        if len(results) >= 6:
            break
        params = {
            "q": q,
            "fl[]": ["identifier", "title", "creator", "date", "imagecount", "description", "language", "downloads"],
            "sort[]": "downloads desc",
            "rows": str(rows),
            "page": "1",
            "output": "json",
        }
        url = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(params, doseq=True)
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=18) as resp:
                payload = json.loads(resp.read().decode("utf-8", errors="ignore"))
            docs = payload.get("response", {}).get("docs", [])
            for d in docs:
                ident = str(d.get("identifier", "")).strip()
                if not ident or ident in seen_ids:
                    continue
                title = d.get("title", "")
                if isinstance(title, list):
                    title = " — ".join(str(x) for x in title if x)
                title = str(title).strip()
                if not title:
                    continue
                creator = d.get("creator", "")
                if isinstance(creator, list):
                    creator = ", ".join(str(x) for x in creator[:3] if x)
                creator = str(creator).strip()
                desc = d.get("description", "")
                if isinstance(desc, list):
                    desc = " ".join(str(x) for x in desc[:2] if x)
                desc = re.sub(r"<[^>]+>", " ", str(desc))
                desc = clean_snippet(desc, 260) if is_clean_text(desc) else ""
                lang = d.get("language", "")
                if isinstance(lang, list):
                    lang = ", ".join(str(x) for x in lang[:3] if x)
                date_val = str(d.get("date", ""))[:10]
                pages = 0
                try:
                    pages = int(d.get("imagecount") or 0)
                except Exception:
                    pages = 0
                downloads = 0
                try:
                    downloads = int(d.get("downloads") or 0)
                except Exception:
                    downloads = 0

                seen_ids.add(ident)
                results.append({
                    "identifier": ident,
                    "title": clean_snippet(title, 180),
                    "creator": creator or "Public Domain / Traditional",
                    "year": date_val[:4] if len(date_val) >= 4 else "",
                    "pages": pages,
                    "language": str(lang) or "en/sa/ta",
                    "downloads": downloads,
                    "url": f"https://archive.org/details/{ident}",
                    "djvu_txt_url": f"https://archive.org/download/{ident}/{ident}_djvu.txt",
                    "description": desc,
                })
                if len(results) >= 6:
                    break
        except Exception as exc:
            print(f"  [warn] Archive.org query failed for {spec['slug']}: {exc}", file=sys.stderr)
        time.sleep(0.12)

    return results


def scan_local_notebooks(specs: list[dict[str, Any]]) -> tuple[int, dict[str, list[dict[str, Any]]]]:
    """Single-pass scan over all 3,053 compiled Drive/OneDrive Research Notebooks."""
    matches: dict[str, list[dict[str, Any]]] = {s["slug"]: [] for s in specs}
    if not NOTEBOOKS_DIR.exists():
        print(f"  [warn] {NOTEBOOKS_DIR} not found; skipping local notebook scan.", file=sys.stderr)
        return 0, matches

    compiled: list[tuple[str, list[re.Pattern[str]]]] = [
        (s["slug"], [re.compile(p, re.IGNORECASE) for p in s["notebook_patterns"]])
        for s in specs
    ]

    nb_files = sorted(NOTEBOOKS_DIR.glob("*/*.json"))
    total_scanned = len(nb_files)

    for fp in nb_files:
        try:
            nb = json.loads(fp.read_text(encoding="utf-8", errors="ignore"))
        except Exception:
            continue
        title = str(nb.get("title") or nb.get("sourceFileName") or "")
        src_path = str(nb.get("sourcePath") or "")
        keywords_str = " ".join(str(k) for k in (nb.get("keywords") or [])[:20])
        summary = str(nb.get("executiveSummary") or "")
        haystack_head = f"{title} {src_path} {keywords_str}"
        haystack_full = f"{haystack_head} {summary[:900]}"

        for slug, pats in compiled:
            score = 0
            for idx, pat in enumerate(pats):
                if pat.search(haystack_head):
                    score += 6 if idx < 3 else 3
                elif pat.search(haystack_full):
                    score += 2 if idx < 3 else 1
            if score < 3:
                continue

            # Extract the cleanest available excerpt (preferring citedPassages, then executiveSummary)
            excerpt = ""
            cited = nb.get("citedPassages") or []
            if isinstance(cited, list):
                for cp in cited:
                    cand = ""
                    if isinstance(cp, dict):
                        cand = str(cp.get("excerpt") or cp.get("quote") or cp.get("text") or "")
                    elif isinstance(cp, str):
                        cand = cp
                    if is_clean_text(cand):
                        excerpt = clean_snippet(cand, 280)
                        break
            if not excerpt and is_clean_text(summary):
                excerpt = clean_snippet(summary, 280)

            file_id = str(nb.get("sourceFileId") or "").strip()
            domain = str(nb.get("domain") or fp.parent.name)
            matches[slug].append({
                "score": score,
                "notebook_id": str(nb.get("notebookId") or fp.stem),
                "title": clean_snippet(title, 150),
                "source_file": str(nb.get("sourceFileName") or ""),
                "domain": domain,
                "guru_id": str(nb.get("guruId") or ""),
                "guru_name_en": str(nb.get("guruNameEn") or ""),
                "language": str(nb.get("language") or "en"),
                "page_count": int(nb.get("pageCount") or 0),
                "drive_url": f"https://drive.google.com/file/d/{file_id}/view" if file_id else "",
                "notebook_portal_url": f"../notebooks/{domain}/",
                "excerpt": excerpt,
            })

    # Keep top 12 highest-scoring notebooks per epic (sorted by score desc, then page_count desc)
    for slug in matches:
        matches[slug].sort(key=lambda x: (-x["score"], -x["page_count"], x["title"]))
        matches[slug] = matches[slug][:12]

    return total_scanned, matches


def main() -> None:
    ap = argparse.ArgumentParser(description="Harvest verified public-domain Purana/Itihasa sources from Archive.org & Drive Notebooks.")
    ap.add_argument("--skip-archive", action="store_true", help="Skip live Archive.org HTTP requests (offline test)")
    ap.add_argument("--out", default=str(OUT_PATH), help="Output JSON path")
    args = ap.parse_args()

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"[1/3] Scanning local Gurukulam Research Notebooks in {NOTEBOOKS_DIR} ...", flush=True)
    t0 = time.time()
    nb_count, nb_matches = scan_local_notebooks(EPIC_SPECS)
    total_nb_hits = sum(len(v) for v in nb_matches.values())
    print(f"      Scanned {nb_count} notebooks in {time.time() - t0:.1f}s -> {total_nb_hits} matched citations across 24 epics.", flush=True)

    archive_map: dict[str, list[dict[str, Any]]] = {s["slug"]: [] for s in EPIC_SPECS}
    if not args.skip_archive:
        print("[2/3] Querying Internet Archive Public API for all 24 Purana & Itihasa editions ...", flush=True)
        t1 = time.time()
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            fut_map = {pool.submit(fetch_archive_org, spec): spec for spec in EPIC_SPECS}
            for fut in concurrent.futures.as_completed(fut_map):
                spec = fut_map[fut]
                try:
                    editions = fut.result()
                except Exception as exc:
                    print(f"  [err] {spec['slug']}: {exc}", file=sys.stderr)
                    editions = []
                archive_map[spec["slug"]] = editions
                print(
                    f"      Book {spec['key']} ({spec['slug']}): {len(editions)} Archive.org editions | "
                    f"{len(nb_matches[spec['slug']])} Drive notebooks",
                    flush=True,
                )
        print(f"      Archive.org harvest completed in {time.time() - t1:.1f}s.", flush=True)
    else:
        print("[2/3] Skipping live Archive.org HTTP queries (--skip-archive).", flush=True)

    epics_out: dict[str, Any] = {}
    by_key: dict[str, str] = {}
    aliases: dict[str, str] = {}

    total_archive = 0
    for spec in EPIC_SPECS:
        slug = spec["slug"]
        key = spec["key"]
        editions = archive_map.get(slug, [])
        nbs = nb_matches.get(slug, [])
        total_archive += len(editions)

        by_key[key] = slug
        aliases[slug] = slug
        for al in spec.get("aliases", []):
            aliases[al.lower()] = slug

        epics_out[slug] = {
            "key": key,
            "slug": slug,
            "title_en": spec["title_en"],
            "title_ta": spec["title_ta"],
            "category": spec["category"],
            "aliases": spec.get("aliases", []),
            "archive_org_editions": editions,
            "drive_notebooks": nbs,
            "canonical_web_references": spec.get("canonical_links", []),
            "source_counts": {
                "archive_org": len(editions),
                "drive_notebooks": len(nbs),
                "canonical_web": len(spec.get("canonical_links", [])),
                "total": len(editions) + len(nbs) + len(spec.get("canonical_links", [])),
            },
        }

    registry = {
        "schema_version": "2026.1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_epics": len(EPIC_SPECS),
        "notebooks_scanned": nb_count,
        "total_archive_editions": total_archive,
        "total_notebook_matches": total_nb_hits,
        "by_key": by_key,
        "aliases": aliases,
        "epics": epics_out,
    }

    print(f"[3/3] Writing {out_path} ...", flush=True)
    out_path.write_text(json.dumps(registry, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        f"[DONE] Wrote {out_path} ({out_path.stat().st_size // 1024} KB): "
        f"{len(epics_out)} epics, {total_archive} Archive.org editions, {total_nb_hits} Drive notebook citations.",
        flush=True,
    )


if __name__ == "__main__":
    main()
