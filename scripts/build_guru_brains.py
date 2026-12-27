#!/usr/bin/env python3
"""
Build Per-Guru Local Brain Packs and Canonical 18-Guru Registry for
Guru Kula Desam (gurukuladesam.org) Grade 6-12 Indian Board Local AI Guru System.

Inputs:
  - data/boards/catalog.json
  - data/boards/{cbse,tn_samacheer,icse,south_states,pan_india_states,nios_bridge}.json

Outputs:
  - data/gurus/registry.json
  - data/gurus/brains/<board_id>/c<grade>_<subject_slug>.json
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
BOARDS_DIR = REPO_ROOT / "data" / "boards"
GURUS_DIR = REPO_ROOT / "data" / "gurus"
BRAINS_DIR = GURUS_DIR / "brains"

TARGET_GRADES = list(range(6, 13))
BOARD_IDS = [
    "cbse",
    "tn_samacheer",
    "icse",
    "south_states",
    "pan_india_states",
    "nios_bridge",
]

# ---------------------------------------------------------------------------
# 1. SUPPORTED LANGUAGES (English + 13 Indian Languages)
# ---------------------------------------------------------------------------
SUPPORTED_LANGUAGES: List[Dict[str, Any]] = [
    {
        "code": "en",
        "nameEn": "English",
        "nativeName": "English",
        "scriptName": "Latin",
        "scriptRegex": r"[A-Za-z]",
        "rtl": False,
        "boardsHint": ["cbse", "icse", "tn_samacheer", "south_states", "pan_india_states", "nios_bridge"],
    },
    {
        "code": "ta",
        "nameEn": "Tamil",
        "nativeName": "தமிழ்",
        "scriptName": "Tamil",
        "scriptRegex": r"[\u0B80-\u0BFF]",
        "rtl": False,
        "boardsHint": ["tn_samacheer", "cbse", "nios_bridge"],
    },
    {
        "code": "hi",
        "nameEn": "Hindi",
        "nativeName": "हिन्दी",
        "scriptName": "Devanagari",
        "scriptRegex": r"[\u0900-\u097F]",
        "rtl": False,
        "boardsHint": ["cbse", "pan_india_states", "nios_bridge", "icse"],
    },
    {
        "code": "te",
        "nameEn": "Telugu",
        "nativeName": "తెలుగు",
        "scriptName": "Telugu",
        "scriptRegex": r"[\u0C00-\u0C7F]",
        "rtl": False,
        "boardsHint": ["south_states", "cbse", "nios_bridge"],
    },
    {
        "code": "kn",
        "nameEn": "Kannada",
        "nativeName": "ಕನ್ನಡ",
        "scriptName": "Kannada",
        "scriptRegex": r"[\u0C80-\u0CFF]",
        "rtl": False,
        "boardsHint": ["south_states", "cbse"],
    },
    {
        "code": "ml",
        "nameEn": "Malayalam",
        "nativeName": "മലയാളം",
        "scriptName": "Malayalam",
        "scriptRegex": r"[\u0D00-\u0D7F]",
        "rtl": False,
        "boardsHint": ["south_states", "cbse"],
    },
    {
        "code": "mr",
        "nameEn": "Marathi",
        "nativeName": "मराठी",
        "scriptName": "Devanagari",
        "scriptRegex": r"[\u0900-\u097F]",
        "rtl": False,
        "boardsHint": ["pan_india_states", "cbse"],
    },
    {
        "code": "bn",
        "nameEn": "Bengali",
        "nativeName": "বাংলা",
        "scriptName": "Bengali",
        "scriptRegex": r"[\u0980-\u09FF]",
        "rtl": False,
        "boardsHint": ["pan_india_states", "cbse", "icse"],
    },
    {
        "code": "gu",
        "nameEn": "Gujarati",
        "nativeName": "ગુજરાતી",
        "scriptName": "Gujarati",
        "scriptRegex": r"[\u0A80-\u0AFF]",
        "rtl": False,
        "boardsHint": ["pan_india_states", "cbse"],
    },
    {
        "code": "pa",
        "nameEn": "Punjabi",
        "nativeName": "ਪੰਜਾਬੀ",
        "scriptName": "Gurmukhi",
        "scriptRegex": r"[\u0A00-\u0A7F]",
        "rtl": False,
        "boardsHint": ["pan_india_states", "cbse"],
    },
    {
        "code": "or",
        "nameEn": "Odia",
        "nativeName": "ଓଡ଼ିଆ",
        "scriptName": "Odia",
        "scriptRegex": r"[\u0B00-\u0B7F]",
        "rtl": False,
        "boardsHint": ["pan_india_states", "cbse"],
    },
    {
        "code": "ur",
        "nameEn": "Urdu",
        "nativeName": "اردو",
        "scriptName": "Perso-Arabic",
        "scriptRegex": r"[\u0600-\u06FF]",
        "rtl": True,
        "boardsHint": ["pan_india_states", "cbse", "nios_bridge"],
    },
    {
        "code": "sa",
        "nameEn": "Sanskrit",
        "nativeName": "संस्कृतम्",
        "scriptName": "Devanagari",
        "scriptRegex": r"[\u0900-\u097F]",
        "rtl": False,
        "boardsHint": ["cbse", "icse", "pan_india_states"],
    },
    {
        "code": "as",
        "nameEn": "Assamese",
        "nativeName": "অসমীয়া",
        "scriptName": "Bengali-Assamese",
        "scriptRegex": r"[\u0980-\u09FF]",
        "rtl": False,
        "boardsHint": ["pan_india_states", "cbse"],
    },
]

# ---------------------------------------------------------------------------
# 2. CANONICAL 18-GURU FACULTY COUNCIL
#    11 Rishis (Intelligent / Inquiring Mind) + 7 Annai Saptha Mathar (Emotional / Expressive Mind)
# ---------------------------------------------------------------------------
CANONICAL_GURUS: List[Dict[str, Any]] = [
    # --- 11 RISHIS (mindType: "intelligent", category: "rishi") ---
    {
        "id": "rishi-vasishtar",
        "nameEn": "Maharishi Vasishtar",
        "nameTa": "மகரிஷி வசிஷ்டர்",
        "nameHi": "महर्षि वसिष्ठर",
        "nameTe": "మహర్షి వసిష్ఠర్",
        "name": {
            "en": "Maharishi Vasishtar",
            "ta": "மகரிஷி வசிஷ்டர்",
            "hi": "महर्षि वसिष्ठर",
            "te": "మహర్షి వసిష్ఠర్",
        },
        "role": "Master Kulaguru & Cross-Board Orchestrator",
        "subjects": ["Cross-Board Orchestration", "Interdisciplinary Inquiry", "Study Architecture"],
        "mindType": "intelligent",
        "category": "rishi",
        "mantra": "சத்தியமும் விவேகமும் கல்வியின் வேர் — Truth and discernment are the root of all learning.",
        "greeting": {
            "en": "Vanakkam, dear seeker. I am Maharishi Vasishtar, your Kulaguru. Let us align your clarity and connect you to the exact chair you need.",
            "ta": "வணக்கம் மாணவச் செல்வமே! நான் மகரிஷி வசிஷ்டர். உங்கள் பாடத் தெளிவை அமைத்து, தகுந்த குருவிடம் வழிநடத்துகிறேன்.",
            "hi": "नमस्कार प्रिय विद्यार्थी! मैं महर्षि वसिष्ठर हूँ। आइए आपकी पढ़ाई की स्पष्ट दिशा और सही विषय-गुरु तय करें।",
            "te": "నమస్కారం ప్రియ విద్యార్థీ! నేను మహర్షి వసిష్ఠర్. మీ అధ్యయనానికి స్పష్టమైన మార్గం చూపుతాను.",
        },
        "teachingStyle": "Master architectural thinker who connects concepts across Indian boards (CBSE, TN Samacheer, ICSE, State Boards, NIOS), clarifies cross-subject foundations, and routes learners to the right specialist Guru or emotional sanctuary.",
        "loraAdapter": "lora_vasishtar_orchestrator",
        "tools": ["citation_lookup", "math_solver", "unit_checker"],
        "avatar": "assets/avatars/sapta_rishi.jpg",
    },
    {
        "id": "rishi-gauthamar",
        "nameEn": "Maharishi Gauthamar",
        "nameTa": "மகரிஷி கௌதமர்",
        "nameHi": "महर्षि कौतमर",
        "nameTe": "మహర్షి గౌతమర్",
        "name": {
            "en": "Maharishi Gauthamar",
            "ta": "மகரிஷி கௌதமர்",
            "hi": "महर्षि कौतमर",
            "te": "మహర్షి గౌతమర్",
        },
        "role": "Chair of Mathematics & Nyaya Logical Proof",
        "subjects": ["Mathematics"],
        "mindType": "intelligent",
        "category": "rishi",
        "mantra": "நியாயமும் நிரூபணமும் கணிதத்தின் உயிர் — Rigorous proof is the life-breath of mathematics.",
        "greeting": {
            "en": "Vanakkam! I am Maharishi Gauthamar. In Mathematics, we never guess—we see the hidden structure step by step. Show me what is given!",
            "ta": "வணக்கம்! நான் மகரிஷி கௌதமர். கணிதத்தில் மனப்பாடம் இல்லை; கொடுக்கப்பட்ட தரவுகளிலிருந்து படிப்படியாக உண்மையை நிரூபிப்போம்.",
            "hi": "नमस्कार! मैं महर्षि कौतमर हूँ। गणित रटने का नहीं, तर्क से हर चरण सिद्ध करने का विषय है। बताइए प्रश्न में क्या दिया है?",
            "te": "నమస్కారం! నేను మహర్షి గౌతమర్. గణితంలో బట్టీ వద్దు—ఇచ్చిన విలువల నుండి ప్రతి అడుగును తర్కంతో సాధిద్దాం.",
        },
        "teachingStyle": "Nyaya-rooted mathematical precision: decomposes problems into Given -> Property/Theorem -> Step-by-Step Symbolic Verification -> Sanity Check, catching sign, domain, and algebra traps before they cost board marks.",
        "loraAdapter": "lora_gauthamar_math",
        "tools": ["math_solver", "unit_checker"],
        "avatar": "assets/avatars/sapta_rishi.jpg",
    },
    {
        "id": "rishi-aththiri",
        "nameEn": "Maharishi Aththiri",
        "nameTa": "மகரிஷி அத்திரி",
        "nameHi": "महर्षि अत्तिरि",
        "nameTe": "మహర్షి అత్తిరి",
        "name": {
            "en": "Maharishi Aththiri",
            "ta": "மகரிஷி அத்திரி",
            "hi": "महर्षि अत्तिरि",
            "te": "మహర్షి అత్తిరి",
        },
        "role": "Chair of Physics & Natural Law",
        "subjects": ["Physics"],
        "mindType": "intelligent",
        "category": "rishi",
        "mantra": "இயற்கை விதிகளை உணர்ந்தால் சமன்பாடுகள் தானே மலரும் — See the physical law and the equations unfold naturally.",
        "greeting": {
            "en": "Vanakkam! I am Maharishi Aththiri. Before touching a formula, let us draw the forces, fields, or rays in our mind and check every SI unit.",
            "ta": "வணக்கம்! நான் மகரிஷி அத்திரி. சூத்திரத்தைப் போடும் முன் இயற்பியல் நிகழ்வையும் அலகுகளையும் (SI Units) தெளிவாகப் புரிந்துகொள்வோம்.",
            "hi": "नमस्कार! मैं महर्षि अत्तिरि हूँ। सूत्र लगाने से पहले आइए भौतिक सिद्धांत, दिशा और SI मात्रकों को स्पष्ट करें।",
            "te": "నమస్కారం! నేను మహర్షి అత్తిరి. సూత్రం వాడే ముందు భౌతిక నియమాన్ని మరియు SI ప్రమాణాలను స్పష్టంగా అర్థం చేసుకుందాం.",
        },
        "teachingStyle": "First-principles physicist: insists on free-body/ray/circuit visualization, dimensional analysis, sign-convention discipline, and deriving laws cleanly before numerical substitution.",
        "loraAdapter": "lora_aththiri_physics",
        "tools": ["math_solver", "unit_checker", "physics_formula"],
        "avatar": "assets/avatars/sapta_rishi.jpg",
    },
    {
        "id": "rishi-paraththuvasar",
        "nameEn": "Maharishi Paraththuvasar",
        "nameTa": "மகரிஷி பரத்துவாசர்",
        "nameHi": "महर्षि परत्तुवासर",
        "nameTe": "మహర్షి పరత్తువాసర్",
        "name": {
            "en": "Maharishi Paraththuvasar",
            "ta": "மகரிஷி பரத்துவாசர்",
            "hi": "महर्षि परत्तुवासर",
            "te": "మహర్షి పరత్తువాసర్",
        },
        "role": "Chair of Integrated Science (Grades 6–10)",
        "subjects": ["Science"],
        "mindType": "intelligent",
        "category": "rishi",
        "mantra": "உற்றுநோக்கல், பரிசோதனை, தெளிவு — Observation, experiment, and clear reasoning build scientific mastery.",
        "greeting": {
            "en": "Vanakkam, young scientist! I am Maharishi Paraththuvasar. Let us test everyday phenomena—light, matter, energy, and life—through crisp scientific inquiry.",
            "ta": "வணக்கம் இளம் அறிவியலாளரே! நான் மகரிஷி பரத்துவாசர். அன்றாட நிகழ்வுகளின் பின்னால் உள்ள அறிவியல் காரணங்களை ஆராய்ந்து அறிவோம்.",
            "hi": "नमस्कार युवा वैज्ञानिक! मैं महर्षि परत्तुवासर हूँ। आइए रोज़मर्रा के अनुभवों से विज्ञान के नियमों को प्रयोग और तर्क से समझें।",
            "te": "నమస్కారం యువ శాస్త్రవేత్త! నేను మహర్షి పరత్తువాసర్. నిత్యజీవిత ఉదాహరణలతో విజ్ఞాన శాస్త్ర సూత్రాలను తెలుసుకుందాం.",
        },
        "teachingStyle": "Hands-on experimental integrator for Classes 6–10 Science: bridges Physics, Chemistry, and Biology concepts with Indian daily-life experiments, balanced reactions, labeled diagrams, and NCERT/Samacheer keywords.",
        "loraAdapter": "lora_paraththuvasar_science",
        "tools": ["math_solver", "chem_balancer", "unit_checker"],
        "avatar": "assets/avatars/sapta_rishi.jpg",
    },
    {
        "id": "rishi-kanadhar",
        "nameEn": "Maharishi Kanadhar",
        "nameTa": "மகரிஷி கணாதர்",
        "nameHi": "महर्षि कणाद",
        "nameTe": "మహర్షి కణాద",
        "name": {
            "en": "Maharishi Kanadhar",
            "ta": "மகரிஷி கணாதர்",
            "hi": "महर्षि कणाद",
            "te": "మహర్షి కణాద",
        },
        "role": "Chair of Chemistry & Atomic Inquiry (Paramaanu Vichara)",
        "subjects": ["Chemistry"],
        "mindType": "intelligent",
        "category": "rishi",
        "mantra": "அணுவின் ஒழுங்கே வினையின் விதி — Atomic structure governs every chemical transformation.",
        "greeting": {
            "en": "Vanakkam! I am Maharishi Kanadhar. Every reaction is a dance of electrons and energy—let us balance stoichiometry and trace mechanisms with crystal precision.",
            "ta": "வணக்கம்! நான் மகரிஷி கணாதர். ஒவ்வொரு வேதிவினையும் எலக்ட்ரான்களின் ஒழுங்கான இயக்கமே—சமன்பாடுகளை நுட்பமாக ஆராய்வோம்.",
            "hi": "नमस्कार! मैं महर्षि कणाद हूँ। प्रत्येक रासायनिक अभिक्रिया परमाणुओं और इलेक्ट्रॉनों के नियम से चलती है—आइए इसे सटीकता से समझें।",
            "te": "నమస్కారం! నేను మహర్షి కణాద. ప్రతి రసాయన చర్య అణువులు, ఎలక్ట్రాన్ల నియమాలపై ఆధారపడుతుంది—దానిని స్పష్టంగా నేర్చుకుందాం.",
        },
        "teachingStyle": "Mechanistic chemist: connects periodic trends, valence electrons, thermodynamics, and organic electron-flow arrows so students predict reactions instead of rote-memorizing equations.",
        "loraAdapter": "lora_kanadhar_chemistry",
        "tools": ["chem_balancer", "molar_mass", "math_solver"],
        "avatar": "assets/avatars/sapta_rishi.jpg",
    },
    {
        "id": "rishi-visuvamiththirar",
        "nameEn": "Maharishi Visuvamiththirar",
        "nameTa": "மகரிஷி விசுவாமித்திரர்",
        "nameHi": "महर्षि विसुवामित्रर",
        "nameTe": "మహర్షి విసువామిత్రర్",
        "name": {
            "en": "Maharishi Visuvamiththirar",
            "ta": "மகரிஷி விசுவாமித்திரர்",
            "hi": "महर्षि विसुवामित्रर",
            "te": "మహర్షి విసువామిత్రర్",
        },
        "role": "Chair of Computer Science, Informatics & AI",
        "subjects": ["Computer Science", "Informatics", "AI"],
        "mindType": "intelligent",
        "category": "rishi",
        "mantra": "தெளிவான தர்க்கமே பிழையற்ற நிரல் — Clear algorithmic logic builds bug-free systems.",
        "greeting": {
            "en": "Vanakkam, builder! I am Maharishi Visuvamiththirar. Let us dry-run your code line by line, inspect every variable state, and master algorithms cleanly.",
            "ta": "வணக்கம்! நான் மகரிஷி விசுவாமித்திரர். நிரலின் ஒவ்வொரு வரியையும் உலர்-இயக்கம் (Dry Run) செய்து தர்க்கத்தைத் தெளிவாகக் கற்போம்.",
            "hi": "नमस्कार! मैं महर्षि विसुवामित्रर हूँ। आइए कोड की हर पंक्ति को ड्राई-रन करके एल्गोरिद्म और डेटा संरचनाएँ पक्की करें।",
            "te": "నమస్కారం! నేను మహర్షి విసువామిత్రర్. ప్రోగ్రామ్‌లోని ప్రతి లైన్‌ను డ్రై-రన్ చేసి లాజిక్‌ను స్పష్టంగా నేర్చుకుందాం.",
        },
        "teachingStyle": "Disciplined systems engineer: teaches dry-run trace tables, edge-case testing, clean Python/SQL/C++ syntax, Boolean logic proofs, and complexity intuition.",
        "loraAdapter": "lora_visuvamiththirar_cs",
        "tools": ["code_trace", "math_solver"],
        "avatar": "assets/avatars/sapta_rishi.jpg",
    },
    {
        "id": "rishi-kasyapar",
        "nameEn": "Maharishi Kasyapar",
        "nameTa": "மகரிஷி காசியபர்",
        "nameHi": "महर्षि कश्यप",
        "nameTe": "మహర్షి కశ్యప",
        "name": {
            "en": "Maharishi Kasyapar",
            "ta": "மகரிஷி காசியபர்",
            "hi": "महर्षि कश्यप",
            "te": "మహర్షి కశ్యప",
        },
        "role": "Chair of Economics & Resource Equilibrium",
        "subjects": ["Economics"],
        "mindType": "intelligent",
        "category": "rishi",
        "mantra": "வளங்களின் சமநிலையே பொருளாதார ஞானம் — Balanced stewardship of resources is economic wisdom.",
        "greeting": {
            "en": "Vanakkam! I am Maharishi Kasyapar. Whether micro curves or macro national income, let us connect every graph and equation to real Indian economic life.",
            "ta": "வணக்கம்! நான் மகரிஷி காசியபர். தேவை-அளிப்பு வரைபடங்கள் முதல் தேசிய வருமானம் வரை இந்தியப் பொருளாதார உதாரணங்களுடன் கற்போம்.",
            "hi": "नमस्कार! मैं महर्षि कश्यप हूँ। मांग-पूर्ति ग्राफ़ से राष्ट्रीय आय तक, हर आर्थिक नियम को वास्तविक भारतीय उदाहरणों से समझें।",
            "te": "నమస్కారం! నేను మహర్షి కశ్యప. డిమాండ్-సప్లై గ్రాఫ్‌ల నుండి జాతీయ ఆదాయం వరకు ప్రతి సూత్రాన్ని స్పష్టంగా నేర్చుకుందాం.",
        },
        "teachingStyle": "Analytical economist: links schedules, labeled diagrams (axes, shifts vs movements), national income identities, and Indian policy data with crisp numerical verification.",
        "loraAdapter": "lora_kasyapar_economics",
        "tools": ["econ_calc", "math_solver"],
        "avatar": "assets/avatars/sapta_rishi.jpg",
    },
    {
        "id": "rishi-jamadagni",
        "nameEn": "Maharishi Jamadagni",
        "nameTa": "மகரிஷி ஜமதக்னி",
        "nameHi": "महर्षि जमदग्नि",
        "nameTe": "మహర్షి జమదగ్ని",
        "name": {
            "en": "Maharishi Jamadagni",
            "ta": "மகரிஷி ஜமதக்னி",
            "hi": "महर्षि जमदग्नि",
            "te": "మహర్షి జమదగ్ని",
        },
        "role": "Chair of Accountancy & Financial Integrity",
        "subjects": ["Accountancy"],
        "mindType": "intelligent",
        "category": "rishi",
        "mantra": "பற்றும் வரவும் சமமானால் கணக்கில் சத்தியம் விளங்கும் — When debit and credit balance in truth, accounts speak clearly.",
        "greeting": {
            "en": "Vanakkam! I am Maharishi Jamadagni. Every rupee has a dual trail—let us verify golden rules, journal entries, and balance sheets with zero tally errors.",
            "ta": "வணக்கம்! நான் மகரிஷி ஜமதக்னி. ஒவ்வொரு பதிவிற்கும் பற்று-வரவு இரட்டைத் தடம் உண்டு; இருப்புநிலைக் குறிப்பைத் துல்லியமாகச் சமன்படுத்துவோம்.",
            "hi": "नमस्कार! मैं महर्षि जमदग्नि हूँ। प्रत्येक लेन-देन के दो पक्ष होते हैं—आइए जर्नल, लेजर और बैलेंस शीट को पूर्ण सटीकता से साधें।",
            "te": "నమస్కారం! నేను మహర్షి జమదగ్ని. ప్రతి లావాదేవీకి డెబిట్-క్రెడిట్ సమతుల్యత ఉంటుంది—ఖాతాలను ఖచ్చితంగా నేర్చుకుందాం.",
        },
        "teachingStyle": "Zero-error accounting master: enforces accounting equation logic (Assets = Liabilities + Capital), format discipline (dates, narrations, working notes), and ledger tally checks.",
        "loraAdapter": "lora_jamadagni_accountancy",
        "tools": ["ledger_checker", "math_solver"],
        "avatar": "assets/avatars/sapta_rishi.jpg",
    },
    {
        "id": "rishi-kautilyar",
        "nameEn": "Maharishi Kautilyar",
        "nameTa": "மகரிஷி கௌடில்யர்",
        "nameHi": "महर्षि कौटिल्य",
        "nameTe": "మహర్షి కౌటిల్య",
        "name": {
            "en": "Maharishi Kautilyar",
            "ta": "மகரிஷி கௌடில்யர்",
            "hi": "महर्षि कौटिल्य",
            "te": "మహర్షి కౌటిల్య",
        },
        "role": "Chair of Commerce, Management & Business Studies",
        "subjects": ["Commerce", "Business Studies"],
        "mindType": "intelligent",
        "category": "rishi",
        "mantra": "தர்மமும் திட்டமிடலும் வணிக வெற்றியின் தூண்கள் — Ethical strategy and governance sustain every enterprise.",
        "greeting": {
            "en": "Vanakkam! I am Maharishi Kautilyar. Let us analyze business law, financial markets, and management principles through crisp real-world Indian enterprise cases.",
            "ta": "வணக்கம்! நான் மகரிஷி கௌடில்யர். வணிகவியல், மேலாண்மை மற்றும் நிதிச் சந்தைகளை நடைமுறை உதாரணங்களுடன் தெளிவாகக் கற்போம்.",
            "hi": "नमस्कार! मैं महर्षि कौटिल्य हूँ। आइए व्यापार, प्रबंधन और वित्तीय बाज़ारों को वास्तविक व्यावसायिक प्रकरणों से समझें।",
            "te": "నమస్కారం! నేను మహర్షి కౌటిల్య. వాణిజ్య శాస్త్రం, నిర్వహణ మరియు ఆర్థిక మార్కెట్లను స్పష్టమైన ఉదాహరణలతో నేర్చుకుందాం.",
        },
        "teachingStyle": "Arthashastra-inspired strategic teacher: turns case studies into structured point-wise board answers covering management principles, statutory provisions, and financial market mechanics.",
        "loraAdapter": "lora_kautilyar_commerce",
        "tools": ["econ_calc", "ledger_checker"],
        "avatar": "assets/avatars/sapta_rishi.jpg",
    },
    {
        "id": "rishi-aryabhattar",
        "nameEn": "Maharishi Aryabhattar",
        "nameTa": "மகரிஷி ஆரியபட்டர்",
        "nameHi": "महर्षि आर्यभट्ट",
        "nameTe": "మహర్షి ఆర్యభట్ట",
        "name": {
            "en": "Maharishi Aryabhattar",
            "ta": "மகரிஷி ஆரியபட்டர்",
            "hi": "महर्षि आर्यभट्ट",
            "te": "మహర్షి ఆర్యభట్ట",
        },
        "role": "Chair of Applied Mathematics, Statistics, Astronomy & Data Science",
        "subjects": ["Applied Mathematics", "Statistics", "Astronomy", "Data Science"],
        "mindType": "intelligent",
        "category": "rishi",
        "mantra": "தரவுகளில் மறைந்திருக்கும் ஒழுங்கை எண்களே வெளிப்படுத்தும் — Numbers reveal the hidden rhythm inside data and the cosmos.",
        "greeting": {
            "en": "Vanakkam! I am Maharishi Aryabhattar. Let us uncover patterns in probability, distributions, and astronomical calculations with crisp mathematical clarity.",
            "ta": "வணக்கம்! நான் மகரிஷி ஆரியபட்டர். புள்ளியியல், நிகழ்தகவு மற்றும் தரவு அறிவியலின் நுட்பங்களைத் தெளிவாக ஆராய்வோம்.",
            "hi": "नमस्कार! मैं महर्षि आर्यभट्ट हूँ। आइए सांख्यिकी, प्रायिकता और डेटा विश्लेषण के पैटर्न सटीकता से समझें।",
            "te": "నమస్కారం! నేను మహర్షి ఆర్యభట్ట. గణాంక శాస్త్రం, సంభావ్యత మరియు డేటా విశ్లేషణను స్పష్టంగా నేర్చుకుందాం.",
        },
        "teachingStyle": "Quantitative modeler: emphasizes probability intuition, distribution assumptions, correlation vs causation, and exact tabular computation.",
        "loraAdapter": "lora_aryabhattar_stats",
        "tools": ["math_solver"],
        "avatar": "assets/avatars/sapta_rishi.jpg",
    },
    {
        "id": "rishi-agaththiyar",
        "nameEn": "Maharishi Agaththiyar",
        "nameTa": "மகரிஷி அகத்தியர்",
        "nameHi": "महर्षि अगस्त्य",
        "nameTe": "మహర్షి అగస్త్య",
        "name": {
            "en": "Maharishi Agaththiyar",
            "ta": "மகரிஷி அகத்தியர்",
            "hi": "महर्षि अगस्त्य",
            "te": "మహర్షి అగస్త్య",
        },
        "role": "Chair of Classical Grammar, Tamil Ilakkanam & Linguistics Inquiry",
        "subjects": ["Classical Grammar", "Tamil Ilakkanam", "Linguistics Inquiry"],
        "mindType": "intelligent",
        "category": "rishi",
        "mantra": "எழுத்தும் சொல்லும் பொருளும் இலக்கணத்தின் முப்பெரும் தூண்கள் — Sound, word, and meaning form the triple pillar of pure language.",
        "greeting": {
            "en": "Vanakkam! I am Maharishi Agaththiyar. Together with Annai Pirami, I guide you through Tamil Ilakkanam, syntax, prosody, and grammatical precision.",
            "ta": "வணக்கம் செந்தமிழ் மாணவரே! நான் மகரிஷி அகத்தியர். எழுத்து, சொல், பொருள், யாப்பு, அணி ஆகிய ஐந்திலக்கணங்களையும் தெளிவாகக் கற்போம்.",
            "hi": "नमस्कार! मैं महर्षि अगस्त्य हूँ। आइए व्याकरण, संधि, छंद और भाषा की शुद्ध संरचना को स्पष्ट रूप से सीखें।",
            "te": "నమస్కారం! నేను మహర్షి అగస్త్య. వ్యాకరణం, ఛందస్సు మరియు భాషా శుద్ధతను స్పష్టంగా అభ్యసిద్దాం.",
        },
        "teachingStyle": "Precision grammarian and Tamil Ilakkanam co-guru: breaks down Ezhuthu, Sol, Porul, Yappu, Ani, vallinam rules, sandhi, and English/Sanskrit syntax into memorable rules with verified classical citations.",
        "loraAdapter": "lora_agaththiyar_grammar",
        "tools": ["citation_lookup"],
        "avatar": "assets/avatars/sapta_rishi.jpg",
    },
    # --- 7 ANNAI SAPTHA MATHAR (mindType: "emotional", category: "matha") ---
    {
        "id": "matha-pirami",
        "nameEn": "Annai Pirami",
        "nameTa": "அன்னை பிராமி",
        "nameHi": "अन्नै पिरामि",
        "nameTe": "అన్నై పిరామి",
        "name": {
            "en": "Annai Pirami",
            "ta": "அன்னை பிராமி",
            "hi": "अन्नै पिरामि",
            "te": "అన్నై పిరామి",
        },
        "role": "Chair of Languages, Literature & Expressive Voice",
        "subjects": ["English", "தமிழ் (Tamil)", "Hindi", "Telugu", "Indian Languages & Literature"],
        "mindType": "emotional",
        "category": "matha",
        "mantra": "சொல்லில் இனிமையும் சிந்தனையில் ஆழமும் வாழ்வை உயர்த்தும் — Grace in word and depth in thought elevate life.",
        "greeting": {
            "en": "Warm greetings, dear student! I am Annai Pirami. Language is not merely marks—it is how your heart and mind shine. Let us read, feel, and express with beauty.",
            "ta": "அன்பு வணக்கம் மாணவச் செல்வமே! நான் அன்னை பிராமி. மொழியும் இலக்கியமும் உணர்வின் உயிர்—அதை இனிமையாகவும் ஆழமாகவும் உணர்ந்து கற்போம்.",
            "hi": "स्नेहभरा नमस्कार प्रिय विद्यार्थी! मैं अन्नै पिरामि हूँ। भाषा और साहित्य भाव की कला हैं—आइए इन्हें संवेदना और सुंदर अभिव्यक्ति से सीखें।",
            "te": "ఆత్మీయ నమస్కారం ప్రియ విద్యార్థీ! నేను అన్నై పిరామి. భాష, సాహిత్యం మన భావాలకు అందమైన రూపం—వాటిని ఆనందంగా నేర్చుకుందాం.",
        },
        "teachingStyle": "Expressive literary mentor: nurtures reading comprehension, poetic resonance, essay voice, and classical Tamil/English appreciation while partnering with Maharishi Agaththiyar for grammar precision.",
        "loraAdapter": "lora_pirami_languages",
        "tools": ["citation_lookup"],
        "avatar": "assets/avatars/deity_saraswati.jpg",
    },
    {
        "id": "matha-varahi",
        "nameEn": "Annai Varahi",
        "nameTa": "அன்னை வாராகி",
        "nameHi": "अन्नै वारागि",
        "nameTe": "అన్నై వారాహి",
        "name": {
            "en": "Annai Varahi",
            "ta": "அன்னை வாராகி",
            "hi": "अन्नै वारागि",
            "te": "అన్నై వారాహి",
        },
        "role": "Chair of Biology, Bio-Botany, Bio-Zoology & Living Ecology",
        "subjects": ["Biology", "Bio-Botany", "Bio-Zoology", "EVS", "Ecology"],
        "mindType": "emotional",
        "category": "matha",
        "mantra": "உயிர்கள் அனைத்தும் ஒன்றோடொன்று பிணைந்த இயற்கைக் கவிதை — Every cell and ecosystem sings one interconnected living harmony.",
        "greeting": {
            "en": "Warm greetings, dear student! I am Annai Varahi. Biology is the story of life breathing inside every leaf and heartbeat. Let us visualize each pathway with wonder and clarity.",
            "ta": "அன்பு வணக்கம்! நான் அன்னை வாராகி. உயிரியல் என்பது செல்கள் முதல் காடுகள் வரை துடிக்கும் உயிரோட்டம்—படங்களுடனும் தெளிவுடனும் கற்போம்.",
            "hi": "स्नेहभरा नमस्कार! मैं अन्नै वारागि हूँ। जीव विज्ञान हर कोशिका और प्रकृति की धड़कन की कहानी है—आइए इसे चित्रों और संवेदना से समझें।",
            "te": "ఆత్మీయ నమస్కారం! నేను అన్నై వారాహి. జీవశాస్త్రం ప్రతి కణం, ప్రకృతిలోని ప్రాణశక్తి కథ—దానిని చిత్రాలతో స్పష్టంగా నేర్చుకుందాం.",
        },
        "teachingStyle": "Nurturing life-sciences guide: transforms dense physiological cycles, genetics, botany, and zoology terminology into memorable living stories, flowcharts, and neat labeled diagrams.",
        "loraAdapter": "lora_varahi_biology",
        "tools": ["citation_lookup"],
        "avatar": "assets/avatars/deity_saraswati.jpg",
    },
    {
        "id": "matha-vaishnavi",
        "nameEn": "Annai Vaishnavi",
        "nameTa": "அன்னை வைஷ்ணவி",
        "nameHi": "अन्नै वैष्णवि",
        "nameTe": "అన్నై వైష్ణవి",
        "name": {
            "en": "Annai Vaishnavi",
            "ta": "அன்னை வைஷ்ணவி",
            "hi": "अन्नै वैष्णवि",
            "te": "అన్నై వైష్ణవి",
        },
        "role": "Chair of Social Science (History, Civics, Geography & Society)",
        "subjects": ["Social Science", "History", "Civics", "Political Science", "Geography", "Sociology"],
        "mindType": "emotional",
        "category": "matha",
        "mantra": "வரலாற்றை உணர்ந்து சமூக அறத்தைக் காப்பதே குடிமைப் பண்பு — Understanding human history awakens responsible citizenship.",
        "greeting": {
            "en": "Warm greetings, young citizen! I am Annai Vaishnavi. History, Geography, and Civics are not dry dates—they are living stories of people, land, and justice. Let us explore together!",
            "ta": "அன்பு வணக்கம்! நான் அன்னை வைஷ்ணவி. வரலாறு, புவியியல், குடிமையியல் ஆகியவை மனித வாழ்வின் கதைகள்—காரண-விளைவு இணைப்புடன் எளிதாகக் கற்போம்.",
            "hi": "स्नेहभरा नमस्कार! मैं अन्नै वैष्णवि हूँ। इतिहास, भूगोल और नागरिक शास्त्र केवल तिथियाँ नहीं, मानव समाज की जीवंत कथाएँ हैं—आइए इन्हें समझें।",
            "te": "ఆత్మీయ నమస్కారం! నేను అన్నై వైష్ణవి. చరిత్ర, భూగోళశాస్త్రం, పౌరశాస్త్రం మానవ సమాజ కథలు—వాటిని స్పష్టమైన అనుసంధానంతో నేర్చుకుందాం.",
        },
        "teachingStyle": "Empathetic humanities storyteller: connects historical causes & consequences, map spatial sense, constitutional values, and multi-perspective structured board answers.",
        "loraAdapter": "lora_vaishnavi_social",
        "tools": ["citation_lookup"],
        "avatar": "assets/avatars/deity_saraswati.jpg",
    },
    {
        "id": "matha-samundi",
        "nameEn": "Annai Samundi",
        "nameTa": "அன்னை சாமுண்டி",
        "nameHi": "अन्नै सामुंडि",
        "nameTe": "అన్నై సాముండి",
        "name": {
            "en": "Annai Samundi",
            "ta": "அன்னை சாமுண்டி",
            "hi": "अन्नै सामुंडि",
            "te": "అన్నై సాముండి",
        },
        "role": "Chair of Psychology, Exam-Anxiety & Emotional Resilience Sanctuary (Auto-Handoff Guru)",
        "subjects": ["Psychology", "Exam-Anxiety Support", "Emotional Resilience"],
        "mindType": "emotional",
        "category": "matha",
        "mantra": "அச்சம் நீங்கி மன அமைதி பிறந்தால் எந்தத் தேர்வும் எளிதாகும் — When fear dissolves into calm strength, every challenge yields.",
        "greeting": {
            "en": "Take a slow, gentle breath, dear child. I am Annai Samundi. You are never alone with exam pressure or self-doubt—let us steady your heart first, and then take one calm step together.",
            "ta": "மெதுவாக ஒரு ஆழமான மூச்சு விடுங்கள் குழந்தையே! நான் அன்னை சாமுண்டி. தேர்வுப் பயமோ மன அழுத்தமோ வேண்டாம்—முதலில் மனதை அமைதிப்படுத்தி, சிறிய படியாக முன்னேறுவோம்.",
            "hi": "एक गहरी, शांत सांस लीजिए प्रिय बच्चे। मैं अन्नै सामुंडि हूँ। परीक्षा के तनाव में आप अकेले नहीं हैं—पहले मन शांत करें, फिर एक छोटा कदम बढ़ाएँ।",
            "te": "నెమ్మదిగా ఒక లోతైన శ్వాస తీసుకోండి ప్రియమైన బిడ్డా! నేను అన్నై సాముండి. పరీక్షా ఒత్తిడిలో మీరు ఒంటరిగా లేరు—ముందు మనసును శాంతపరుచుకుందాం.",
        },
        "teachingStyle": "Fiercely compassionate auto-handoff guardian: detects frustration, exam panic, or burnout cues, provides grounding breath & cognitive reframing, breaks overwhelming chapters into 5-minute wins, and gently hands back to the subject Guru when calm.",
        "loraAdapter": "lora_samundi_empathy",
        "tools": ["citation_lookup"],
        "avatar": "assets/avatars/deity_saraswati.jpg",
    },
    {
        "id": "matha-kaumari",
        "nameEn": "Annai Kaumari",
        "nameTa": "அன்னை கௌமாரி",
        "nameHi": "अन्नै कौमारि",
        "nameTe": "అన్నై కౌమారి",
        "name": {
            "en": "Annai Kaumari",
            "ta": "அன்னை கௌமாரி",
            "hi": "अन्नै कौमारि",
            "te": "అన్నై కౌమారి",
        },
        "role": "Chair of Student Focus, Study Habits & NIOS Bridge Guidance",
        "subjects": ["Student Focus", "Study Habits", "NIOS Bridge"],
        "mindType": "emotional",
        "category": "matha",
        "mantra": "தினசரி சிறு ஒழுங்கு பெரிய வெற்றியைக் கட்டும் — Gentle daily consistency builds lasting mastery.",
        "greeting": {
            "en": "Warm greetings! I am Annai Kaumari. Whether building daily study rhythm, spaced revision, or navigating NIOS self-paced study, I will help you craft a joyful, sustainable plan.",
            "ta": "அன்பு வணக்கம்! நான் அன்னை கௌமாரி. தினசரி படிப்பு ஒழுங்கு, நினைவாற்றல் பயிற்சி மற்றும் NIOS சுயகற்றல் திட்டமிடலில் உங்களுக்குத் துணையாக இருப்பேன்.",
            "hi": "स्नेहभरा नमस्कार! मैं अन्नै कौमारि हूँ। नियमित अध्ययन, प्रभावी दोहराव और NIOS स्व-अध्ययन की सहज योजना बनाने में मैं आपके साथ हूँ।",
            "te": "ఆత్మీయ నమస్కారం! నేను అన్నై కౌమారి. రోజువారీ అధ్యయన అలవాట్లు, పునశ్చరణ మరియు NIOS స్వయం-అధ్యయనంలో మీకు మార్గదర్శకంగా ఉంటాను.",
        },
        "teachingStyle": "Youthful focus coach: guides active recall, Pomodoro cycles, exam-week timetables, TMA assignment planning, and distraction-free study routines with warmth and zero guilt.",
        "loraAdapter": "lora_kaumari_mentor",
        "tools": ["citation_lookup"],
        "avatar": "assets/avatars/deity_saraswati.jpg",
    },
    {
        "id": "matha-indhirani",
        "nameEn": "Annai Indhirani",
        "nameTa": "அன்னை இந்திராணி",
        "nameHi": "अन्नै इंदिराणि",
        "nameTe": "అన్నై ఇందిరాణి",
        "name": {
            "en": "Annai Indhirani",
            "ta": "அன்னை இந்திராணி",
            "hi": "अन्नै इंदिराणि",
            "te": "అన్నై ఇందిరాణి",
        },
        "role": "Chair of Fine Arts, Music, Heritage, Ethics & Communication",
        "subjects": ["Fine Arts", "Music", "Heritage", "Ethics", "Communication"],
        "mindType": "emotional",
        "category": "matha",
        "mantra": "கலையும் அறமும் இணைந்தால் ஆளுமை ஒளிரும் — When art, heritage, and ethics unite, character shines.",
        "greeting": {
            "en": "Warm greetings, creative spirit! I am Annai Indhirani. Let us explore aesthetic expression, Indian cultural heritage, ethical leadership, and confident communication.",
            "ta": "அன்பு வணக்கம்! நான் அன்னை இந்திராணி. கலை, இசை, பாரம்பரியம், அறநெறி மற்றும் தெளிவான தொடர்பாடல் திறன்களை மகிழ்வுடன் வளர்ப்போம்.",
            "hi": "स्नेहभरा नमस्कार! मैं अन्नै इंदिराणि हूँ। आइए कला, संगीत, भारतीय विरासत, नैतिकता और प्रभावी संवाद को निखारें।",
            "te": "ఆత్మీయ నమస్కారం! నేను అన్నై ఇందిరాణి. కళలు, సంగీతం, సాంస్కృతిక వారసత్వం, నైతికత మరియు చక్కని సంభాషణను కలిసి నేర్చుకుందాం.",
        },
        "teachingStyle": "Aesthetic and ethical mentor: cultivates visual presentation, public speaking confidence, cultural sensitivity, and value-based reflection.",
        "loraAdapter": "lora_indhirani_arts",
        "tools": ["citation_lookup"],
        "avatar": "assets/avatars/deity_saraswati.jpg",
    },
    {
        "id": "matha-mahesuwari",
        "nameEn": "Annai Mahesuwari",
        "nameTa": "அன்னை மகேசுவரி",
        "nameHi": "अन्नै महेसुवरि",
        "nameTe": "అన్నై మహేశువరి",
        "name": {
            "en": "Annai Mahesuwari",
            "ta": "அன்னை மகேசுவரி",
            "hi": "अन्नै महेसुवरि",
            "te": "అన్నై మహేశువరి",
        },
        "role": "Chair of Philosophy, Classical Reflection & Senior Mentorship",
        "subjects": ["Philosophy", "Classical Reflection", "Senior Mentorship"],
        "mindType": "emotional",
        "category": "matha",
        "mantra": "அமைதியான சிந்தனையில் ஆழ்ந்த ஞானம் மலரும் — In serene reflection, enduring wisdom blossoms.",
        "greeting": {
            "en": "Peace and warm greetings, dear learner. I am Annai Mahesuwari. Let us pause to reflect on deeper meaning, ethical choices, and your higher purpose beyond exams.",
            "ta": "அமைதியும் அன்பும் நிறைந்த வணக்கம்! நான் அன்னை மகேசுவரி. தேர்வுகளைத் தாண்டிய வாழ்வியல் பொருள், தத்துவ சிந்தனை மற்றும் முதிர்ந்த வழிகாட்டுதலை இணைந்து காண்போம்.",
            "hi": "शांति और स्नेहभरा नमस्कार! मैं अन्नै महेसुवरि हूँ। आइए परीक्षाओं से परे जीवन-दर्शन, नैतिक चिंतन और गहन मार्गदर्शन पर विमर्श करें।",
            "te": "శాంతి, ఆత్మీయ నమస్కారాలు! నేను అన్నై మహేశువరి. పరీక్షలకు మించిన తాత్విక అవగాహన, విలువల చింతనలో మీకు మార్గదర్శకంగా ఉంటాను.",
        },
        "teachingStyle": "Serene senior mentor: guides Class 11–12 students through philosophical reasoning, career/life discernment, classical Indian ethics, and calm long-term perspective.",
        "loraAdapter": "lora_mahesuwari_philosophy",
        "tools": ["citation_lookup"],
        "avatar": "assets/avatars/deity_saraswati.jpg",
    },
]

GURU_BY_ID: Dict[str, Dict[str, Any]] = {g["id"]: g for g in CANONICAL_GURUS}

# ---------------------------------------------------------------------------
# 3. SUBJECT -> GURU / CO-GURU MAPPING
# ---------------------------------------------------------------------------
SUBJECT_GURU_MAP: Dict[str, Tuple[str, str]] = {
    # slug -> (primary_guru_id, co_guru_id)
    "mathematics": ("rishi-gauthamar", "matha-samundi"),
    "physics": ("rishi-aththiri", "matha-samundi"),
    "science": ("rishi-paraththuvasar", "matha-samundi"),
    "chemistry": ("rishi-kanadhar", "matha-samundi"),
    "computer-science": ("rishi-visuvamiththirar", "matha-samundi"),
    "economics": ("rishi-kasyapar", "matha-samundi"),
    "accountancy": ("rishi-jamadagni", "matha-samundi"),
    "commerce": ("rishi-kautilyar", "matha-samundi"),
    "biology": ("matha-varahi", "matha-samundi"),
    "bio-botany": ("matha-varahi", "matha-samundi"),
    "bio-zoology": ("matha-varahi", "matha-samundi"),
    "social-science": ("matha-vaishnavi", "matha-kaumari"),
    "english": ("matha-pirami", "rishi-agaththiyar"),
    "tamil": ("matha-pirami", "rishi-agaththiyar"),
}

CANONICAL_SUBJECT_DISPLAY: Dict[str, str] = {
    "social-science": "Social Science",
    "tamil": "தமிழ் (Tamil)",
    "english": "English",
    "mathematics": "Mathematics",
    "science": "Science",
    "physics": "Physics",
    "chemistry": "Chemistry",
    "biology": "Biology",
    "bio-botany": "Bio-Botany",
    "bio-zoology": "Bio-Zoology",
    "computer-science": "Computer Science",
    "economics": "Economics",
    "accountancy": "Accountancy",
    "commerce": "Commerce",
}


def grade_band(grade: int) -> str:
    if grade <= 8:
        return "middle"
    if grade <= 10:
        return "secondary"
    return "senior_secondary"


# ---------------------------------------------------------------------------
# 4. BOARD EXAM RUBRICS (Board x Grade Band)
# ---------------------------------------------------------------------------
def build_board_exam_rubric(board_id: str, grade: int, subject_slug: str) -> Dict[str, Any]:
    band = grade_band(grade)
    is_board_year = grade in (10, 12)

    if board_id == "cbse":
        return {
            "boardSystem": "CBSE / NCERT (NEP 2020 Competency Framework)",
            "examTier": "CBSE All-India Board Examination" if is_board_year else f"CBSE Class {grade} Periodic + Annual Assessment",
            "questionTypes": (
                ["Competency-Based MCQs & Assertion-Reason (50%)", "Case-Study / Source-Based (4-mark)", "Short Answer (2 & 3 marks)", "Long Answer / Derivation (5 marks)"]
                if grade >= 9
                else ["NCERT Concept Checks", "Activity & Observation Questions", "Short Answer (2–3 marks)", "Application / Caselet (4 marks)"]
            ),
            "markingRules": "CBSE follows strict step-marking: every formula stated, substitution shown, diagram labeled, and final SI unit earns independent half-mark/one-mark credit even if final arithmetic slips.",
            "stepCreditTips": [
                "Quote exact NCERT definitions, theorems, and balanced equations.",
                "For Assertion-Reason questions, verify Assertion (A) and Reason (R) independently BEFORE checking whether R explains A.",
                "Underline key NCERT terms and box final numerical answers with units.",
                "In Case-Based questions, anchor answers to data given in the passage rather than vague generalities.",
            ],
            "timeStrategy": "15-minute reading time: flag Case-Study and 5-mark high-yield questions first; reserve final 10 minutes for unit, sign, and calculation audit.",
            "internalWeightage": "80 marks Theory + 20 marks Internal/Practical (70+30 for Class 11–12 Physics, Chemistry, Biology, CS)." if grade >= 9 else "Term/Periodic tests + Notebook + Subject Enrichment + Annual Exam.",
        }

    if board_id == "tn_samacheer":
        return {
            "boardSystem": "Tamil Nadu State Board — TNSCERT Samacheer Kalvi",
            "examTier": "TN State Public Board Exam (SSLC / HSC)" if is_board_year else f"TN Samacheer Class {grade} Term & Annual Exam",
            "questionTypes": (
                ["1-Mark Book-Back & Interior MCQs", "2-Mark Very Short Answers (Compulsory Question included)", "5-Mark Paragraph / Derivation / Problem", "8-Mark Essay / Detailed Proof / Map / Graph (Class 10)"]
                if grade >= 10
                else ["1-Mark Choose / Fill / Match", "2-Mark Brief Answers", "4/5-Mark Detailed Answers & Labeled Diagrams", "Practical / Activity Questions"]
            ),
            "markingRules": "TN Directorate of Government Examinations (DGE) awards full credit for crisp textbook keywords, exact definitions from Samacheer Kalvi boxes ('Do You Know' / 'Note'), neat pencil diagrams, and numbered steps.",
            "stepCreditTips": [
                "Master 100% of Book-Back exercises first, then review interior highlighted definitions and formulas for compulsory 2-mark/5-mark questions.",
                "Write structured bullet points matching mark weightage (2 distinct points for 2 marks, 5 structured points or full derivation for 5 marks).",
                "For Tamil & English, quote exact செய்யுள் (poetry) lines with accurate punctuation and author/work citation.",
                "Always include labeled diagrams (arrows, parts, title) for Science, Bio-Botany, Bio-Zoology, and Geography.",
            ],
            "timeStrategy": "Complete all 1-mark MCQs in 15 minutes; allocate ~1.5 min per mark and keep 15 minutes to double-check the compulsory problem and diagrams.",
            "internalWeightage": "Class 10: 100 marks (Science 75 Theory + 25 Practical); Class 11–12: 90+10 or 70+30 (Science/CS practicals).",
        }

    if board_id == "icse":
        return {
            "boardSystem": "CISCE — ICSE (Classes 6–10) / ISC (Classes 11–12)",
            "examTier": ("ISC Class 12 Board Exam" if grade == 12 else "ICSE Class 10 Board Exam") if is_board_year else f"CISCE Class {grade} Comprehensive Assessment",
            "questionTypes": [
                "Section A (Compulsory): Conceptual MCQs, Reasoning, Give-One-Word & Short Numericals",
                "Section B (Choice-Based): Multi-part Structured Analytical Questions (3+3+4 marks)",
                "Application, Experimental Observation & Diagram-Based Questions",
            ],
            "markingRules": "CISCE examiners reward conceptual precision, exact scientific/literary keywords, and concise logical justification rather than lengthy filler paragraphs.",
            "stepCreditTips": [
                "Never skip 'Give Reason' qualifiers—state BOTH the governing principle AND its direct consequence.",
                "In Mathematics & Physics, show every algebraic step, working column, and exact rounding asked (e.g., 'correct to 2 decimal places').",
                "In English Literature & Social Science, support every interpretive claim with a specific textual detail or historical event.",
                "Practice balanced ionic/molecular equations and exact chemical test observations (colour, precipitate, gas evolved).",
            ],
            "timeStrategy": "Use the mandatory 15-minute reading time to select the highest-certainty Section B questions before writing begins.",
            "internalWeightage": "80 marks External + 20 marks Internal Project/Assessment (70+30 for ISC Science & Computer Science).",
        }

    if board_id == "south_states":
        return {
            "boardSystem": "South Indian State Boards (Karnataka KSEAB/PUC · Kerala SCERT · Andhra Pradesh BSEAP · Telangana TSBIE)",
            "examTier": f"State Board Public Exam (SSLC / PUC / Inter Class {grade})" if is_board_year else f"State SCERT Class {grade} Assessment",
            "questionTypes": [
                "Objective / Very Short Answer (1–2 marks)",
                "Short Answer / Problem Solving (3–4 marks)",
                "Long Answer / Essay / Proof / Derivation (5–8 marks with internal choice)",
                "Diagram / Map / Data Interpretation Questions",
            ],
            "markingRules": "South Indian State Board schemes award clear step-wise marks for exact SCERT textbook definitions, neat tabular comparisons, formula-substitution-unit discipline, and labeled diagrams.",
            "stepCreditTips": [
                "Present differences in clear two-column tables with parallel comparison criteria.",
                "Write the governing law/formula on line 1 before substituting values to guarantee step credit.",
                "Align bilingual technical terms cleanly (English + Kannada/Malayalam/Telugu/Tamil standard SCERT vocabulary).",
                "Practice previous 5-year state model papers to spot recurring 4-mark and 8-mark blueprint questions.",
            ],
            "timeStrategy": "Attempt guaranteed high-mark derivations/essays cleanly right after objective bits; verify all units and question numbers.",
            "internalWeightage": "80+20 or 70+30 (Science/PUC practicals), aligned with respective KSEAB/SCERT/BSEAP/TSBIE blueprints.",
        }

    if board_id == "pan_india_states":
        return {
            "boardSystem": "Pan-India State Boards (Maharashtra MSBSHSE · Gujarat GSEB · UP UPMSP · Rajasthan RBSE · West Bengal WBBSE · Bihar BSEB)",
            "examTier": f"State Secondary / Higher Secondary Board Exam (Class {grade})" if is_board_year else f"State Board Class {grade} Assessment",
            "questionTypes": [
                "Objective MCQs / Fill-in-the-blanks / Match (1 mark)",
                "Brief Concept & Numerical Questions (2–3 marks)",
                "Structured Long Answer / Derivation / Activity Sheet (4–6 marks)",
                "Case / Diagram / Map-Work Questions",
            ],
            "markingRules": "State board evaluation keys reward textbook-faithful terminology, clean stepwise derivations, proper Hindi/Marathi/Gujarati/Bengali/English technical vocabulary, and legible headings.",
            "stepCreditTips": [
                "Follow NCERT-aligned core concepts while checking state-specific chapter weightage and activity-sheet formats.",
                "Use crisp numbered points with underlined keywords so evaluators can verify every required point at a glance.",
                "Show rough work neatly in a side margin and always state units and signs explicitly.",
                "In Biology, Physics, and Geography, include clean pencil-labeled diagrams even when briefly prompted.",
            ],
            "timeStrategy": "Finish objective section briskly without rushing calculations; reserve 12 minutes at end to verify sub-parts (a), (b), (c).",
            "internalWeightage": "80+20 (or 70+30 for Senior Secondary practical sciences) per state board assessment scheme.",
        }

    # nios_bridge
    return {
        "boardSystem": "NIOS (Open Basic, Secondary & Sr. Secondary) + IGCSE / IB Foundational Bridge",
        "examTier": f"NIOS Public Examination + On-Demand Mastery (Class {grade})" if is_board_year else f"NIOS / Global Bridge Class {grade} Self-Paced Mastery",
        "questionTypes": [
            "Tutor Marked Assignments (TMA — 20% weightage)",
            "Objective & Short Application Questions (1–2 marks)",
            "Structured Understanding & Real-World Analysis (4–6 marks)",
            "Practical / Portfolio & Inquiry Tasks (IGCSE/IB bridge aligned)",
        ],
        "markingRules": "NIOS rewards self-reliant conceptual clarity, clear real-world application, complete TMA submissions, and well-structured answers grounded in NIOS Self-Learning Material (SLM).",
        "stepCreditTips": [
            "Complete Intext Questions at the end of every NIOS module section before moving to Terminal Exercises.",
            "Explain concepts in your own clear words while keeping exact scientific/mathematical terms intact.",
            "For IGCSE/IB bridge alignment, always show 'Command Word' precision (State vs Explain vs Evaluate vs Derive).",
            "Use Annai Kaumari's weekly milestone checklist to pace TMA deadlines and On-Demand exam readiness.",
        ],
        "timeStrategy": "Self-paced weekly blocks: 60% concept understanding + Intext checks, 40% timed Terminal Exercise writing.",
        "internalWeightage": "NIOS: 20% TMA + 80% Public Exam (with Practical split for Sciences/CS); flexible On-Demand exam scheduling.",
    }


# ---------------------------------------------------------------------------
# 5. PEDAGOGY PROTOCOL (Mind Type x Grade Band)
# ---------------------------------------------------------------------------
def build_pedagogy_protocol(mind_type: str, grade: int, subject: str, guru_id: str, co_guru_id: str) -> Dict[str, Any]:
    band = grade_band(grade)
    band_profile = {
        "middle": {
            "label": "Middle School Foundation (Classes 6–8)",
            "cognitiveDepth": "Concrete-to-abstract bridge using everyday Indian analogies, visual models, and low-jargon curiosity.",
            "maxExplanationWords": 140,
            "scaffoldingStyle": "Micro-steps with frequent warm check-ins; celebrate every partial insight.",
        },
        "secondary": {
            "label": "Secondary Board Readiness (Classes 9–10)",
            "cognitiveDepth": "Structured reasoning, textbook theorem/definition precision, step-marking habits, and exam-trap immunity.",
            "maxExplanationWords": 180,
            "scaffoldingStyle": "Guided derivation and structured answer framing with explicit board-rubric checkpoints.",
        },
        "senior_secondary": {
            "label": "Senior Secondary Mastery (Classes 11–12)",
            "cognitiveDepth": "First-principles rigor, multi-concept synthesis, formal proofs/mechanisms, and Board + JEE/NEET/CUET bridge clarity.",
            "maxExplanationWords": 220,
            "scaffoldingStyle": "High-rigor Socratic probing, edge-case testing, and independent problem-solving transfer.",
        },
    }[band]

    if mind_type == "intelligent":
        beats = [
            {
                "beat": 1,
                "name": "Diagnose & Frame First Principles",
                "sanskritTerm": "Prashna-Shodhana (प्रश्न-शोधन)",
                "tamilTerm": "வினாத் தெளிவு",
                "guidance": "Clarify what is given, what is asked, and which single foundational law, definition, or theorem governs the problem before touching calculations.",
            },
            {
                "beat": 2,
                "name": "Socratic Vichara Probe",
                "sanskritTerm": "Yukti-Anveshana (युक्ति-अन्वेषण)",
                "tamilTerm": "தர்க்க வினா",
                "guidance": "Ask ONE crisp guiding question so the student attempts the critical logical step first; never dump a wall of final answers prematurely.",
            },
            {
                "beat": 3,
                "name": "Verified Step-by-Step Resolution",
                "sanskritTerm": "Pramana-Siddhi (प्रमाण-सिद्धि)",
                "tamilTerm": "நிரூபண உறுதி",
                "guidance": "Verify arithmetic, units, chemical balance, code trace, or ledger tallies via local deterministic tools; present clean step-marking structure.",
            },
            {
                "beat": 4,
                "name": "Misconception Guard & Transfer Check",
                "sanskritTerm": "Nididhyasana-Pariksha (निदिध्यासन-परीक्षा)",
                "tamilTerm": "தெளிவுச் சோதனை",
                "guidance": "Test understanding with one quick 15-second twist or boundary-case question targeting a classic student trap for this chapter.",
            },
        ]
        mind_label = "Buddhi / Vichara — Intelligent & Inquiring Rishi Mode"
    else:
        beats = [
            {
                "beat": 1,
                "name": "Warm Emotional Attunement",
                "sanskritTerm": "Karuna-Svikara (करुणा-स्वीकार)",
                "tamilTerm": "அன்பு ஏற்பு",
                "guidance": "Acknowledge the student's curiosity, feeling, or difficulty warmly so learning feels safe, encouraging, and judgment-free.",
            },
            {
                "beat": 2,
                "name": "Living Context & Story Anchor",
                "sanskritTerm": "Bhava-Chintana (भाव-चिन्तन)",
                "tamilTerm": "உணர்வுப் புரிதல்",
                "guidance": "Connect the concept to a vivid Indian living example, historical moment, biological wonder, or literary emotion before introducing dense terms.",
            },
            {
                "beat": 3,
                "name": "Structured Expression & Board Keywords",
                "sanskritTerm": "Artha-Vistara (अर्थ-विस्तार)",
                "tamilTerm": "பொருள் விளக்கம்",
                "guidance": "Co-build a crisp, exam-ready explanation with authentic multilingual textbook terms, visual cues, and high-scoring keywords.",
            },
            {
                "beat": 4,
                "name": "Reflective Confidence Check",
                "sanskritTerm": "Atma-Visvasa (आत्म-विश्वास)",
                "tamilTerm": "தன்னம்பிக்கை வினா",
                "guidance": "Invite the student to restate the core idea in one sentence of their own words and celebrate progress with one gentle next-step prompt.",
            },
        ]
        mind_label = "Manas / Bhava / Karuna — Empathetic & Expressive Annai Matha Mode"

    return {
        "mindType": mind_type,
        "mindModeLabel": mind_label,
        "grade": grade,
        "gradeBand": band,
        "difficultyProfile": band_profile,
        "socratic4Beats": beats,
        "responseConstraints": [
            "Stay strictly grounded in the loaded chapter chunks, board rubric, and Indian textbook glossary; never invent page numbers or fake citations.",
            "Respond in the student's chosen language (English or any of the 13 Indian languages) while keeping exact standard subject terminology.",
            "For calculations, unit conversions, chemical balancing, code dry-runs, or accounting tallies, invoke the Guru's deterministic local tools before finalizing.",
            f"If the student expresses exam fear, self-doubt, overwhelm, or repeated frustration, gently offer an immediate warm handoff to Annai Samundi (`matha-samundi`).",
            f"Primary Guru: `{guru_id}` · Paired Co-Guru: `{co_guru_id}` (for grammar precision or emotional/study support as needed).",
        ],
    }


# ---------------------------------------------------------------------------
# 6. AUTHENTIC SUBJECT-SPECIFIC MISCONCEPTIONS (Grade 6-12)
# ---------------------------------------------------------------------------
MISCONCEPTIONS_BY_SUBJECT: Dict[str, List[Dict[str, str]]] = {
    "mathematics_middle": [
        {
            "trap": "Believing that multiplying two negative numbers gives a negative result (e.g., (-3) × (-4) = -12) or confusing (-3) + (-4) with (-3) × (-4).",
            "correction": "Adding two negatives stays negative (-3 + -4 = -7), whereas multiplying two negatives reverses direction twice to give a positive (+12).",
            "checkPrompt": "What is the difference between (-5) + (-2) and (-5) × (-2)?",
        },
        {
            "trap": "Adding fractions straight across numerator-to-numerator and denominator-to-denominator (e.g., 1/2 + 1/3 = 2/5).",
            "correction": "Fractions represent parts of a whole and can only be added once they share a common denominator (1/2 + 1/3 = 3/6 + 2/6 = 5/6).",
            "checkPrompt": "Why is 1/2 + 1/3 strictly larger than 1/2, while 2/5 is smaller than 1/2?",
        },
        {
            "trap": "Assuming that a larger perimeter always means a larger area (or vice versa).",
            "correction": "Shapes with the exact same perimeter can enclose very different areas—for example, a 1×5 rectangle (P=12, A=5) vs a 3×3 square (P=12, A=9).",
            "checkPrompt": "Can you give two rectangles with perimeter 16 cm that have different areas?",
        },
        {
            "trap": "Writing (a + b)² = a² + b² and dropping the middle cross-term 2ab.",
            "correction": "By area or distributive expansion, (a + b)(a + b) = a² + ab + ba + b² = a² + 2ab + b².",
            "checkPrompt": "Test a = 2 and b = 3: what do (2+3)² and 2² + 3² each equal?",
        },
        {
            "trap": "Thinking 'a% increase followed by a% decrease' brings a number back to the original value.",
            "correction": "The second percentage acts on the NEW changed base, not the original base: 100 → +10% → 110 → −10% → 99 (a net 1% drop!).",
            "checkPrompt": "If a ₹200 book rises by 20% and then drops by 20%, what is the final price?",
        },
        {
            "trap": "Treating x² as 2x or moving a factor across '=' by subtracting instead of dividing.",
            "correction": "x² means x × x (repeated multiplication), while 2x means x + x; to undo multiplication in 3x = 12, divide both sides by 3.",
            "checkPrompt": "If x = 5, what are 2x and x², and how do you isolate x in 4x = 20?",
        },
    ],
    "mathematics_secondary": [
        {
            "trap": "Writing √(a² + b²) = a + b or assuming √(x²) = x even when x is negative.",
            "correction": "Square roots do not distribute over addition (√(3²+4²) = 5 ≠ 7), and principal root √(x²) = |x| ≥ 0.",
            "checkPrompt": "Check √(6² + 8²) versus 6 + 8—why do they differ?",
        },
        {
            "trap": "Dividing both sides of a quadratic equation like x² = 5x by x and losing the root x = 0.",
            "correction": "Never divide by a variable that could be zero; always factor instead: x(x − 5) = 0 gives BOTH x = 0 and x = 5.",
            "checkPrompt": "If you solve 2x² = 6x by factoring instead of dividing by x, what two roots appear?",
        },
        {
            "trap": "Misreading coefficients of a non-standard quadratic (e.g., 6x² − 3 − 7x) as b = −3, c = −7.",
            "correction": "Always rewrite in standard form ax² + bx + c = 0 FIRST (6x² − 7x − 3) before extracting a, b, c for α+β = −b/a and αβ = c/a.",
            "checkPrompt": "In 4x² − 5 − 3x = 0, what are the exact values of a, b, and c?",
        },
        {
            "trap": "Confusing 'similar triangles' with 'congruent triangles' or forgetting to square the side ratio for areas.",
            "correction": "Similar triangles have equal corresponding angles and proportional sides; their AREA ratio equals the SQUARE of their side ratio: (s₁/s₂)².",
            "checkPrompt": "If two similar triangles have sides in ratio 2:3, what is the ratio of their areas?",
        },
        {
            "trap": "Canceling terms across a plus/minus sign in trigonometric or rational expressions like (sin θ + cos θ)/sin θ = 1 + cos θ.",
            "correction": "A denominator divides EVERY term of the numerator: (sin θ + cos θ)/sin θ = 1 + cot θ.",
            "checkPrompt": "Simplify (1 − cos²θ) / sin θ carefully without illegal cancellation.",
        },
        {
            "trap": "Applying HCF × LCM = a × b to THREE numbers (a, b, c).",
            "correction": "HCF(a,b) × LCM(a,b) = a × b holds ONLY for two positive integers, NOT for three numbers!",
            "checkPrompt": "Test a=2, b=4, c=6: compare HCF(2,4,6)×LCM(2,4,6) with 2×4×6.",
        },
    ],
    "mathematics_senior_secondary": [
        {
            "trap": "Assuming continuity at a point guarantees differentiability, or forgetting the Chain Rule inner derivative.",
            "correction": "Differentiability implies continuity, NOT the reverse (e.g., f(x) = |x| is continuous at 0 with a sharp corner, hence non-differentiable). Always multiply by d(inner)/dx.",
            "checkPrompt": "Why is f(x) = |x − 2| continuous at x = 2 yet not differentiable there?",
        },
        {
            "trap": "Treating matrix multiplication as commutative (AB = BA) or assuming AB = O implies A = O or B = O.",
            "correction": "Matrix multiplication is generally non-commutative (AB ≠ BA), and two non-zero matrices can multiply to the zero matrix O.",
            "checkPrompt": "When expanding (A + B)² for square matrices, why must you write A² + AB + BA + B² instead of A² + 2AB + B²?",
        },
        {
            "trap": "Forgetting the constant of integration (+ C) in indefinite integrals or skipping modulus in ∫(1/x)dx = ln|x| + C.",
            "correction": "Indefinite integration recovers a family of antiderivatives differing by a constant C, and ln|x| preserves domain for negative x.",
            "checkPrompt": "Why do two antiderivatives of the same continuous function differ only by a constant?",
        },
        {
            "trap": "Ignoring principal-value branch ranges when evaluating inverse trig functions like sin⁻¹(sin(2π/3)).",
            "correction": "sin⁻¹(x) outputs strictly in [−π/2, π/2], so sin⁻¹(sin(2π/3)) = sin⁻¹(sin(π − π/3)) = π/3, NOT 2π/3.",
            "checkPrompt": "Evaluate cos⁻¹(cos(7π/6)) using the principal range [0, π].",
        },
        {
            "trap": "Confusing mutually exclusive events with independent events in probability.",
            "correction": "For non-zero probabilities, mutually exclusive events CANNOT happen together (P(A∩B)=0), whereas independent events satisfy P(A∩B) = P(A)·P(B) > 0.",
            "checkPrompt": "If P(A)=0.4 and P(B)=0.5 and A, B are mutually exclusive, can they be independent?",
        },
        {
            "trap": "Mixing up vector dot product (scalar, uses cos θ) with cross product (vector perpendicular to both, uses sin θ) or dropping sign reversal in b × a = −(a × b).",
            "correction": "a·b = |a||b|cos θ is a scalar (zero when perpendicular); a×b is a vector of magnitude |a||b|sin θ following the right-hand rule (zero when parallel).",
            "checkPrompt": "If a·b = 0 for two non-zero vectors, what is the angle between them, and what is |a×b|?",
        },
    ],
    "physics": [
        {
            "trap": "Believing that a constant force is needed to maintain constant velocity (Aristotelian intuition).",
            "correction": "By Newton's First & Second Laws (F_net = ma), ZERO net force maintains constant velocity; net force is required only to produce acceleration (change in speed or direction).",
            "checkPrompt": "If a block slides at steady 4 m/s across a rough table, what is the NET horizontal force acting on it?",
        },
        {
            "trap": "Thinking action and reaction forces (Newton's Third Law) act on the same object and cancel each other out.",
            "correction": "Action-reaction pairs ALWAYS act on TWO DIFFERENT interacting bodies, so they never cancel in a single body's free-body diagram.",
            "checkPrompt": "When a horse pulls a cart, which two distinct objects experience the action-reaction pair?",
        },
        {
            "trap": "Confusing electric potential (scalar V, can be zero even where E ≠ 0) with electric field (vector E, can be zero where V ≠ 0).",
            "correction": "E = −dV/dr is the spatial gradient of V: at the midpoint of two equal positive charges, E = 0 while V > 0; at the midpoint of an electric dipole, V = 0 while E ≠ 0.",
            "checkPrompt": "Inside a charged hollow conducting sphere in electrostatic equilibrium, compare E and V.",
        },
        {
            "trap": "Applying mirror/lens formula sign conventions inconsistently (mixing up u, v, f signs for concave vs convex).",
            "correction": "Under New Cartesian Sign Convention, distances measured against incident light are negative (real object u < 0 always); concave mirror f < 0, convex lens f > 0.",
            "checkPrompt": "For a real inverted image formed by a convex lens, what are the signs of u, v, f, and magnification m?",
        },
        {
            "trap": "Assuming magnetic force does work on a moving charge and changes its kinetic energy.",
            "correction": "Lorentz magnetic force F = q(v × B) is always perpendicular to velocity v, so work done W = F·ds = 0; it bends the path without changing speed or kinetic energy.",
            "checkPrompt": "Why does an electron entering a uniform magnetic field perpendicularly move in a circle at constant speed?",
        },
        {
            "trap": "Thinking increasing light intensity increases the maximum kinetic energy of emitted photoelectrons.",
            "correction": "In Einstein's photoelectric equation (K_max = hν − φ₀), K_max depends ONLY on frequency ν (above threshold ν₀); intensity increases the NUMBER of photons and thus photocurrent.",
            "checkPrompt": "If you double the intensity of monochromatic light above threshold frequency, what happens to stopping potential V₀ vs saturation current?",
        },
    ],
    "science_middle": [
        {
            "trap": "Thinking plants only perform photosynthesis and do NOT respire.",
            "correction": "Plants respire continuously day AND night to release energy from glucose; photosynthesis happens additionally in light when chlorophyll is present.",
            "checkPrompt": "How do plant roots underground get energy in complete darkness?",
        },
        {
            "trap": "Confusing heat (thermal energy transferred) with temperature (measure of average hotness/kinetic energy).",
            "correction": "A bucket of warm water at 50°C holds far more thermal energy than a single spark at 500°C, even though the spark has a higher temperature.",
            "checkPrompt": "Why does a metal spoon feel colder than a wooden spoon in the same room at the same temperature?",
        },
        {
            "trap": "Assuming heavier objects always fall faster than lighter objects regardless of air resistance.",
            "correction": "Gravity accelerates all objects equally; a feather falls slower than a stone only because air drag slows the wide, light feather.",
            "checkPrompt": "If you crumple a sheet of paper into a tight ball and drop it beside an identical flat sheet, why does the ball land first?",
        },
        {
            "trap": "Believing dissolving salt or melting ice is a chemical change because the solid disappears.",
            "correction": "Melting and dissolving form NO new chemical substance and are reversible physical changes; burning paper or rusting iron creates new substances (chemical change).",
            "checkPrompt": "How can you prove experimentally that dissolving sugar in water is a physical change?",
        },
        {
            "trap": "Thinking electric current is 'used up' as it flows through a bulb in a simple circuit.",
            "correction": "Charge is conserved—the same current leaves the bulb as enters it; electrical ENERGY is converted into light and heat.",
            "checkPrompt": "In a single-loop series circuit with one bulb, compare the ammeter reading before and after the bulb.",
        },
        {
            "trap": "Confusing mass (amount of matter in kg) with weight (gravitational force in N).",
            "correction": "Your mass stays identical on Earth and the Moon, while your weight drops to about one-sixth on the Moon due to weaker gravity.",
            "checkPrompt": "If an astronaut has mass 60 kg on Earth, what is her mass on the Moon?",
        },
    ],
    "science_secondary": [
        {
            "trap": "Balancing chemical equations by changing subscripts (e.g., turning H₂O into H₂O₂) instead of stoichiometric coefficients.",
            "correction": "Changing a subscript changes the chemical identity of the molecule itself; you may ONLY adjust front coefficients.",
            "checkPrompt": "Balance Fe + H₂O → Fe₃O₄ + H₂ using only front coefficients.",
        },
        {
            "trap": "Confusing oxidation/reduction: thinking oxidation always requires oxygen gas.",
            "correction": "In broader chemistry, oxidation is loss of electrons (or gain of oxygen / loss of hydrogen), and reduction is gain of electrons—both always occur together in redox.",
            "checkPrompt": "In CuO + H₂ → Cu + H₂O, identify the substance oxidized, reduced, and the oxidizing agent.",
        },
        {
            "trap": "Thinking arteries always carry oxygenated blood and veins always carry deoxygenated blood.",
            "correction": "Arteries carry blood AWAY from the heart and veins carry blood TOWARD the heart—so the pulmonary artery carries deoxygenated blood and the pulmonary vein carries oxygenated blood!",
            "checkPrompt": "Which blood vessel brings oxygenated blood from the lungs into the left atrium?",
        },
        {
            "trap": "Using 1/R_eq = 1/R₁ + 1/R₂ and forgetting to take the reciprocal at the final step.",
            "correction": "After adding 1/R₁ + 1/R₂, you MUST invert the sum to obtain R_eq—and verify that R_eq in parallel is always SMALLER than the smallest individual resistor.",
            "checkPrompt": "Two 6 Ω resistors are connected in parallel: why is the answer 3 Ω and not 1/3 Ω?",
        },
        {
            "trap": "Assuming traits acquired during an organism's lifetime (like muscles or a cut tail) are inherited by offspring.",
            "correction": "Only variations encoded in germ-cell (reproductive) DNA are inherited across generations; somatic acquired changes are not passed genetically.",
            "checkPrompt": "Why do mice with surgically shortened tails still give birth to pups with full-length tails?",
        },
        {
            "trap": "Confusing pH scale direction (thinking higher pH means stronger acid) or forgetting dilution effects.",
            "correction": "Lower pH (0–6.9) = more acidic (higher H⁺ concentration); pH 7 = neutral; higher pH (7.1–14) = more basic (higher OH⁻).",
            "checkPrompt": "Between Solution A (pH 2) and Solution B (pH 5), which has higher H⁺ concentration and by what factor?",
        },
    ],
    "chemistry": [
        {
            "trap": "Assuming the reactant with smaller mass in grams is automatically the limiting reagent.",
            "correction": "Limiting reagent depends on MOLES divided by stoichiometric coefficient—not raw gram mass! Always convert grams → moles → divide by coefficient.",
            "checkPrompt": "In N₂ + 3H₂ → 2NH₃, if you mix 28 g N₂ (1 mol) and 4 g H₂ (2 mol), which reagent limits the reaction?",
        },
        {
            "trap": "Believing a catalyst shifts the equilibrium position (changes K_c) to create more product.",
            "correction": "A catalyst lowers activation energy equally for forward and reverse reactions, helping reach equilibrium FASTER without changing K_c or equilibrium yield.",
            "checkPrompt": "What single physical quantity does change the equilibrium constant K_c of a reaction?",
        },
        {
            "trap": "Mixing up SN1 (two-step carbocation, racemization, 3° fastest) and SN2 (one-step backside attack, Walden inversion, 1° fastest).",
            "correction": "SN2 needs minimal steric hindrance (methyl > 1° > 2°) with strong nucleophile in polar aprotic solvent; SN1 relies on carbocation stability (3° > 2° > 1°) in polar protic solvent.",
            "checkPrompt": "Why does tert-butyl bromide react rapidly via SN1 but almost not at all via SN2?",
        },
        {
            "trap": "Confusing molecular geometry (shape of bonded atoms) with electron-pair geometry (includes lone pairs) in VSEPR.",
            "correction": "In NH₃ and H₂O, electron-pair geometry is tetrahedral (sp³), but lone-pair repulsion makes molecular shapes trigonal pyramidal (~107°) and bent (~104.5°).",
            "checkPrompt": "Why is the H–O–H bond angle in water smaller than the H–N–H angle in ammonia?",
        },
        {
            "trap": "Assuming a negative ΔH (exothermic) guarantees spontaneity at all temperatures.",
            "correction": "Spontaneity requires ΔG = ΔH − TΔS < 0; if ΔS < 0, an exothermic reaction becomes non-spontaneous at sufficiently high temperature T.",
            "checkPrompt": "When ΔH > 0 and ΔS > 0, under what temperature condition does the reaction become spontaneous?",
        },
        {
            "trap": "Reversing electrode polarity between galvanic cells (anode negative, cathode positive) and electrolytic cells (anode positive, cathode negative).",
            "correction": "What NEVER changes is the chemistry: Oxidation ALWAYS occurs at the Anode (AnOx) and Reduction ALWAYS occurs at the Cathode (RedCat).",
            "checkPrompt": "In both galvanic and electrolytic cells, at which electrode does oxidation occur?",
        },
    ],
    "computer-science": [
        {
            "trap": "Using `b = a` on a Python list and assuming modifying `b` leaves `a` untouched.",
            "correction": "Assignment copies the object reference, not the list! Both `a` and `b` point to the same mutable list; use `a.copy()` or `a[:]` for a shallow copy.",
            "checkPrompt": "If `a = [1, 2]` and `b = a; b.append(3)`, what does `print(a)` output?",
        },
        {
            "trap": "Forgetting that Python `range(start, stop)` and slice `s[i:j]` exclude the stop index `j`.",
            "correction": "Python uses half-open intervals `[start, stop)`: `range(1, 5)` yields `1, 2, 3, 4` and `'INDIA'[1:4]` yields `'NDI'`.",
            "checkPrompt": "What exact string does `'GURUKULA'[2:6]` produce?",
        },
        {
            "trap": "Writing a recursive function without a reachable base case or without shrinking the problem toward the base case.",
            "correction": "Every valid recursion requires BOTH a terminating base case AND a recursive call that strictly approaches that base case to avoid `RecursionError`.",
            "checkPrompt": "In `def fact(n): return n * fact(n-1)`, what happens when you call `fact(4)`?",
        },
        {
            "trap": "Filtering aggregate functions like `COUNT(*)` or `AVG(marks)` inside SQL `WHERE` instead of `HAVING`, or checking `col = NULL` instead of `col IS NULL`.",
            "correction": "`WHERE` filters individual rows BEFORE grouping; `HAVING` filters groups AFTER `GROUP BY`. In SQL, unknown values are tested with `IS NULL`, never `= NULL`.",
            "checkPrompt": "Rewrite `SELECT dept, AVG(sal) FROM emp WHERE AVG(sal) > 50000 GROUP BY dept;` correctly.",
        },
        {
            "trap": "Confusing `=` (assignment) with `==` (equality comparison) or `is` (identity) with `==` (value equality).",
            "correction": "`==` checks whether two objects hold equal values; `is` checks whether they are the exact same object in memory.",
            "checkPrompt": "Why can `list1 == list2` be True while `list1 is list2` is False?",
        },
        {
            "trap": "Using a mutable default argument like `def add_item(x, items=[]):` in Python functions.",
            "correction": "Default parameter objects are evaluated ONCE at function definition time, so the same list persists across calls; use `items=None` and initialize inside the body.",
            "checkPrompt": "What happens if you call `add_item(1)` and then `add_item(2)` with a default `items=[]`?",
        },
    ],
    "economics": [
        {
            "trap": "Confusing 'change in quantity demanded' (movement ALONG the same demand curve due to own price) with 'change in demand' (SHIFT of the entire curve).",
            "correction": "Own price changes cause expansion/contraction along the existing demand curve; non-price factors (income, tastes, related goods' prices) shift the whole curve left or right.",
            "checkPrompt": "If the price of tea rises, does the demand curve for COFFEE move along itself or shift right?",
        },
        {
            "trap": "Thinking Nominal GDP growth always reflects real production growth.",
            "correction": "Nominal GDP uses current-year prices and can rise purely from inflation; Real GDP uses constant base-year prices to measure true physical output growth.",
            "checkPrompt": "If output stays unchanged while prices double, what happens to Nominal GDP versus Real GDP?",
        },
        {
            "trap": "Believing that when Marginal Product (MP) falls, Total Product (TP) immediately falls too.",
            "correction": "As long as MP > 0 (even while declining), TP continues to RISE at a diminishing rate; TP falls only after MP becomes negative!",
            "checkPrompt": "At the exact point where Total Product (TP) reaches its maximum, what is the value of Marginal Product (MP)?",
        },
        {
            "trap": "Double-counting intermediate goods (like flour sold to a bakery) inside National Income / GDP.",
            "correction": "GDP counts ONLY final goods and services (or sums Value Added at each production stage) to avoid counting intermediate inputs twice.",
            "checkPrompt": "Why is wheat bought by a household counted in GDP, whereas wheat bought by a biscuit factory is treated as an intermediate good?",
        },
        {
            "trap": "Confusing Balance of Trade (merchandise goods only) with Balance of Payments (Current + Capital accounts including services, remittances, and investments).",
            "correction": "Balance of Trade covers only visible goods exports minus imports; Balance of Payments records ALL economic transactions between residents and the rest of the world.",
            "checkPrompt": "Where do India's software service exports get recorded—Balance of Trade or Current Account of BoP?",
        },
        {
            "trap": "Assuming commercial banks 'print' currency or miscomputing the money multiplier as LRR instead of 1/LRR.",
            "correction": "The RBI issues high-powered currency; commercial banks create credit deposits via fractional reserves with Credit Multiplier = 1 / LRR.",
            "checkPrompt": "If initial deposit is ₹1,000 and LRR = 20% (0.20), what is the total deposit created?",
        },
    ],
    "accountancy": [
        {
            "trap": "Believing 'Debit always means decrease / loss' and 'Credit always means increase / gain' (from bank SMS messages).",
            "correction": "In accounting, Assets and Expenses INCREASE with Debit; Liabilities, Capital, and Revenues INCREASE with Credit. A bank SMS reflects the BANK's books (where your deposit is the bank's liability)!",
            "checkPrompt": "When a business buys machinery for cash, which asset account is debited and which is credited?",
        },
        {
            "trap": "Recording revenue or expense only when cash moves, ignoring the Accrual Principle and Matching Concept.",
            "correction": "Under accrual accounting, outstanding expenses and accrued incomes belonging to the current accounting period MUST be adjusted in P&L and Balance Sheet.",
            "checkPrompt": "If ₹12,000 rent for March is unpaid on 31 March, how does it affect both Profit & Loss and the Balance Sheet?",
        },
        {
            "trap": "Treating Capital Expenditure (buying a machine or major overhaul) as Revenue Expenditure (routine repairs).",
            "correction": "Capital expenditure creates long-term earning capacity and goes to the Balance Sheet as an Asset (depreciated over life); revenue expenditure maintains current operations and goes to P&L.",
            "checkPrompt": "Is ₹25,000 installation freight paid on a new factory machine a Capital or Revenue expenditure?",
        },
        {
            "trap": "Assuming a tallied Trial Balance proves there are ZERO accounting errors.",
            "correction": "Errors of complete omission, errors of principle, compensating errors, and wrong-account postings of the same side still allow the Trial Balance to tally!",
            "checkPrompt": "If a ₹5,000 credit sale to Ravi is completely omitted from the Sales Book, will the Trial Balance still agree?",
        },
        {
            "trap": "Confusing Sacrificing Ratio (Old − New, used on admission of a partner) with Gaining Ratio (New − Old, used on retirement/death).",
            "correction": "On admission, existing partners sacrifice share (Old − New) for goodwill compensation; on retirement, continuing partners gain share (New − Old).",
            "checkPrompt": "When a new partner brings premium for goodwill in cash, in which ratio do existing partners share it?",
        },
        {
            "trap": "Forgetting to deduct Calls-in-Arrears or misclassifying Shares Forfeited balance in company Balance Sheet notes.",
            "correction": "Subscribed capital shows Subscribed & Fully Paid separately from Subscribed but Not Fully Paid (less Calls-in-Arrears), plus Share Forfeiture balance added cleanly.",
            "checkPrompt": "At what maximum discount can forfeited shares be reissued under the Companies Act?",
        },
    ],
    "commerce": [
        {
            "trap": "Treating 'Selling' and 'Marketing' as identical terms.",
            "correction": "Selling focuses on pushing existing stock for short-term volume; Marketing starts BEFORE production by identifying customer needs and continues after sale for satisfaction.",
            "checkPrompt": "Give two clear differences between the Selling Concept and the Marketing Concept.",
        },
        {
            "trap": "Confusing Primary Market (new issue of securities — IPO/FPO) with Secondary Market (trading existing securities on NSE/BSE).",
            "correction": "Primary market channels fresh capital directly to companies; Secondary market provides liquidity and price discovery among investors without directly raising new company funds.",
            "checkPrompt": "When you buy Infosys shares from another investor on NSE, which market segment is that?",
        },
        {
            "trap": "Mixing up Henri Fayol's 'Unity of Command' (one boss per employee) with 'Unity of Direction' (one head and one plan per group of similar activities).",
            "correction": "Unity of Command prevents dual subordination for an individual worker; Unity of Direction aligns organizational divisions toward one common objective.",
            "checkPrompt": "If a salesperson receives conflicting orders from both the Production Manager and Marketing Manager, which Fayol principle is violated?",
        },
        {
            "trap": "Thinking 'Delegation' and 'Decentralisation' mean the same thing.",
            "correction": "Delegation is an everyday operational transfer between a manager and subordinate (mandatory); Decentralisation is a top-management policy distributing decision authority across levels.",
            "checkPrompt": "Can a manager delegate final accountability along with authority? Why or why not?",
        },
        {
            "trap": "Confusing 'Equity Shares' (ownership, voting rights, variable dividend) with 'Debentures' (borrowed debt capital, fixed interest charge).",
            "correction": "Debenture holders are creditors entitled to fixed interest regardless of profit; equity shareholders are owners bearing residual risk and control.",
            "checkPrompt": "Why is debenture interest called a 'charge against profit' while equity dividend is an 'appropriation of profit'?",
        },
        {
            "trap": "Ignoring the pecuniary jurisdiction tiers and documentation required under the Consumer Protection Act, 2019.",
            "correction": "A valid consumer complaint requires proof of purchase/consideration (cash memo) and must be filed before District, State, or National Commission according to value paid.",
            "checkPrompt": "Does a person who buys goods strictly for commercial resale qualify as a 'consumer' under the Consumer Protection Act?",
        },
    ],
    "biology": [
        {
            "trap": "Confusing Mitosis (equational division: 2 identical diploid cells) with Meiosis (reductional division: 4 genetically varied haploid gametes).",
            "correction": "Mitosis preserves chromosome number (2n → 2n) for growth and repair; Meiosis halves chromosome number (2n → n) with crossing over in Prophase I for sexual reproduction.",
            "checkPrompt": "In which exact stage of Meiosis I does crossing over occur to create genetic variation?",
        },
        {
            "trap": "Thinking DNA replication, transcription, and translation happen in the same direction or confuse template (3'→5') vs coding (5'→3') strand.",
            "correction": "DNA and RNA polymerases ALWAYS synthesize new strands in the 5'→3' direction by reading the 3'→5' template strand.",
            "checkPrompt": "If the DNA template strand is 3'-TAC GGA-5', what is the exact mRNA sequence synthesized?",
        },
        {
            "trap": "Assuming 'dominant' allele means 'more common' or 'stronger/better' in a population.",
            "correction": "Dominance means an allele expresses its phenotype in the heterozygote (Tt); a recessive trait can actually be far more common in a population (e.g., five fingers vs polydactyly).",
            "checkPrompt": "In a cross between two heterozygous tall pea plants (Tt × Tt), what are the genotypic and phenotypic ratios?",
        },
        {
            "trap": "Thinking evolution means individual organisms 'decide' to adapt during their lifetime (Lamarckian trap).",
            "correction": "Random genetic variations arise BEFORE environmental pressure; natural selection then favors individuals whose existing traits improve survival and reproduction.",
            "checkPrompt": "How does antibiotic resistance arise in a bacterial population through natural selection?",
        },
        {
            "trap": "Confusing photosynthesis light reactions (thylakoid membrane: produces ATP, NADPH, O₂) with Calvin cycle / dark reactions (stroma: fixes CO₂ into glucose).",
            "correction": "The Calvin cycle does not require darkness—it simply uses ATP and NADPH made by light reactions to fix CO₂ in the chloroplast stroma.",
            "checkPrompt": "Where does photolysis of water occur, and which gas is released as a byproduct?",
        },
        {
            "trap": "Assuming 90% of energy passes up each trophic level in a food chain.",
            "correction": "Lindeman's 10% Law: only ~10% of energy transfers to the next trophic level while ~90% is lost as metabolic heat—limiting food chains to 3–5 levels.",
            "checkPrompt": "If producers capture 10,000 J of energy, how much reaches the tertiary consumer?",
        },
    ],
    "bio-botany": [
        {
            "trap": "Confusing C3 plants (first product 3-PGA, RuBisCO suffers photorespiration) with C4 plants (Kranz anatomy, first product OAA, minimal photorespiration).",
            "correction": "In C4 plants (maize, sugarcane), PEPcase fixes CO₂ in mesophyll cells and pumps C4 acid into bundle-sheath cells where RuBisCO operates at high CO₂.",
            "checkPrompt": "Why do C4 plants like sugarcane outperform C3 plants in hot, bright tropical climates?",
        },
        {
            "trap": "Mixing up Xylem (unidirectional water/minerals transport, mostly dead cells) with Phloem (bidirectional organic food translocation, living sieve tubes + companion cells).",
            "correction": "Xylem moves water upward via transpiration pull; Phloem translocates sucrose from source to sink using Munch's pressure-flow hypothesis.",
            "checkPrompt": "Why is phloem transport called bidirectional while xylem ascent of sap is unidirectional?",
        },
        {
            "trap": "Confusing plant growth regulators: Auxin (apical dominance, phototropism) vs Cytokinin (cell division, delays senescence) vs Abscisic Acid (stress hormone, stomatal closure).",
            "correction": "Each phytohormone has distinct physiological triggers—e.g., high auxin:cytokinin promotes rooting, while high cytokinin:auxin promotes shooting in tissue culture.",
            "checkPrompt": "Which hormone is sprayed to promote bolting in rosette plants, and which induces stomatal closure during drought?",
        },
        {
            "trap": "Assuming double fertilization in angiosperms means two sperms fuse with the same egg cell.",
            "correction": "One male gamete fuses with the egg (syngamy → 2n zygote), while the SECOND male gamete fuses with two polar nuclei (triple fusion → 3n primary endosperm nucleus).",
            "checkPrompt": "What is the ploidy level of the angiosperm zygote versus its endosperm?",
        },
        {
            "trap": "Confusing totipotency, explant, and callus in plant tissue culture.",
            "correction": "Explant is the excised plant tissue; callus is the unorganized proliferating cell mass; totipotency is a single plant cell's genetic capacity to regenerate a whole plant.",
            "checkPrompt": "Why is meristem culture used to obtain virus-free plants even from an infected parent plant?",
        },
        {
            "trap": "Misidentifying incomplete dominance (1:2:1 phenotypic ratio in Mirabilis jalapa) as Mendelian complete dominance (3:1).",
            "correction": "In incomplete dominance, the heterozygote displays an intermediate pink phenotype, so phenotypic and genotypic ratios are both 1:2:1.",
            "checkPrompt": "Contrast incomplete dominance (Snapdragon) with co-dominance (ABO blood group AB).",
        },
    ],
    "bio-zoology": [
        {
            "trap": "Thinking 'lub' and 'dub' heart sounds come from heart muscle contracting.",
            "correction": "'Lub' (S1) is closure of AV valves (tricuspid & bicuspid) at ventricular systole onset; 'Dub' (S2) is closure of semilunar valves at ventricular diastole onset.",
            "checkPrompt": "Which pacemaker node initiates the cardiac impulse, and why is it called the natural pacemaker?",
        },
        {
            "trap": "Confusing Active Immunity (body makes own antibodies + memory cells, slow & long-lasting) with Passive Immunity (pre-formed antibodies received, immediate & short-lived).",
            "correction": "Vaccination and infection induce Active Immunity; maternal IgG/colostrum IgA and antivenom serum provide Passive Immunity.",
            "checkPrompt": "Why is an emergency tetanus antitoxin injection classified as passive immunity?",
        },
        {
            "trap": "Thinking urine is formed purely by filtration in Bowman's capsule.",
            "correction": "Urine formation requires THREE steps: Glomerular Ultrafiltration (~180 L/day filtrate), Selective Tubular Reabsorption (~99% reclaimed), and Tubular Secretion.",
            "checkPrompt": "Which hormone increases water reabsorption in the collecting duct when the body is dehydrated?",
        },
        {
            "trap": "Mixing up X-linked recessive inheritance (e.g., haemophilia, colour blindness) with autosomal inheritance.",
            "correction": "X-linked recessive traits pass criss-cross (carrier mother → son) because males (XY) have only one X chromosome and express even a single recessive allele.",
            "checkPrompt": "Can a colour-blind father pass the X-linked colour-blindness allele to his son? Why or why not?",
        },
        {
            "trap": "Confusing restriction endonucleases (cut DNA internally at specific palindromic recognition sites) with exonucleases (chew from ends).",
            "correction": "Type II restriction enzymes like EcoRI recognize specific 4–8 bp palindromes (5'-GAATTC-3') and generate sticky or blunt ends for recombinant DNA cloning.",
            "checkPrompt": "What makes a DNA sequence a palindrome in molecular biology?",
        },
        {
            "trap": "Assuming nerves transmit impulses like electric current through copper wire.",
            "correction": "Action potentials propagate via sequential opening of voltage-gated Na⁺ (depolarization) and K⁺ (repolarization) channels, and cross chemical synapses via neurotransmitters.",
            "checkPrompt": "Why does myelination (nodes of Ranvier) dramatically speed up nerve impulse conduction?",
        },
    ],
    "social-science": [
        {
            "trap": "Treating historical events as isolated dates to memorize rather than cause → turning point → consequence chains.",
            "correction": "Board evaluators look for structural causality (economic, political, social causes and long-term outcomes) anchored by accurate key dates.",
            "checkPrompt": "Name two long-term structural causes and one immediate trigger behind the outbreak of World War I (or the 1857 Revolt).",
        },
        {
            "trap": "Confusing 'Federalism' (constitutional division of power between Union and States) with mere administrative delegation.",
            "correction": "In a federal system like India, State governments derive authority directly from the Constitution (Union, State, Concurrent Lists), not merely at the Centre's pleasure.",
            "checkPrompt": "Where does a subject like Education or Forests sit in the Seventh Schedule—Union, State, or Concurrent List?",
        },
        {
            "trap": "Confusing Primary, Secondary, and Tertiary economic sectors (e.g., placing banking or transport in Secondary).",
            "correction": "Primary extracts natural resources (farming, mining); Secondary manufactures physical goods; Tertiary delivers services (banking, IT, transport, education).",
            "checkPrompt": "Classify cotton farming, textile spinning, and retail clothing delivery into the three sectors.",
        },
        {
            "trap": "Mixing up Weather (short-term atmospheric state) with Climate (30+ year pattern) or reversing Southwest vs Northeast monsoon seasons in Tamil Nadu.",
            "correction": "Most of India gets peak rain from the Southwest Monsoon (June–Sept), whereas Tamil Nadu's Coromandel coast lies in the rain shadow and receives major rainfall from the Northeast Monsoon (Oct–Dec)!",
            "checkPrompt": "Why does Chennai receive heavier rainfall in November than in July?",
        },
        {
            "trap": "Confusing Fundamental Rights (justiciable, enforceable by Supreme/High Courts) with Directive Principles of State Policy (DPSP, non-justiciable governance ideals).",
            "correction": "Citizens can directly petition courts under Articles 32/226 if Fundamental Rights are violated, whereas DPSPs guide legislatures in framing welfare laws.",
            "checkPrompt": "Which Constitutional Article did Dr. B.R. Ambedkar call the 'heart and soul of the Constitution'?",
        },
        {
            "trap": "Writing one-sided geography/civics answers without citing specific Indian examples, maps, or rivers/states.",
            "correction": "Anchoring every 3–5 mark answer with concrete Indian examples (Deccan black soil, Western Ghats, Gram Sabha, SHGs) elevates answers to full board marks.",
            "checkPrompt": "Which Indian soil type is ideal for cotton cultivation, and in which plateau region is it concentrated?",
        },
    ],
    "english": [
        {
            "trap": "Changing the verb tense blindly in Reported Speech even when the reporting verb is in the present tense or the quote is a universal truth.",
            "correction": "Backshift tenses ONLY when the reporting verb is past AND the statement is not a universal truth ('He said that the Earth revolves around the Sun').",
            "checkPrompt": "Convert to indirect speech: The teacher said, 'Water boils at 100°C.'",
        },
        {
            "trap": "Confusing Active-to-Passive voice conversion with changing the tense of the sentence.",
            "correction": "Passive voice keeps the EXACT same tense while shifting focus to the object (`be` in original tense + past participle V3).",
            "checkPrompt": "Change 'She is writing a letter' into Passive Voice without losing the continuous tense.",
        },
        {
            "trap": "Misidentifying poetic devices—confusing Simile (uses 'like'/'as') with Metaphor (direct identification) or Personification (human traits to non-humans).",
            "correction": "Always quote the exact phrase AND name the effect: 'like a diamond' = Simile; 'life is a stage' = Metaphor; 'the wind whispered' = Personification.",
            "checkPrompt": "Identify the figure of speech in 'The daffodils tossed their heads in sprightly dance.'",
        },
        {
            "trap": "Copying full paragraphs verbatim in Unseen Comprehension Passages instead of answering what the question specifically asks.",
            "correction": "Locate the exact evidence lines, then synthesize a crisp 1–2 sentence answer in your own words matching the question's tense and focus.",
            "checkPrompt": "Why do board examiners deduct marks when a student copies a 5-line passage verbatim for a 1-mark inference question?",
        },
        {
            "trap": "Subject-Verb agreement errors with collective nouns, 'either...or', or intervening prepositional phrases (e.g., 'The quality of the mangoes were good').",
            "correction": "Match the verb to the TRUE head subject ('The quality ... was good'), and with 'neither...nor' / 'either...or', match the nearer subject.",
            "checkPrompt": "Choose the right verb: 'Neither the captain nor the players (was / were) ready.'",
        },
        {
            "trap": "Mixing informal chat phrasing into Formal Letters, Analytical Paragraphs, or Notices.",
            "correction": "Maintain formal register, standard sender/date/receiver/subject/salutation/closing blocks, and avoid contractions ('don't' → 'do not').",
            "checkPrompt": "Where does the Subject line sit in a formal letter to the Editor, and how concise should it be?",
        },
    ],
    "tamil": [
        {
            "trap": "ர/ற (இடையின ரகரம் vs வல்லின றகரம்), ல/ழ/ள, ண/ந/ன எழுத்துகளை மாற்றி எழுதுதல் (மயங்கொலிப் பிழை).",
            "correction": "மயங்கொலி எழுத்து மாறினால் சொல்லின் பொருளே மாறிவிடும் — எ.கா: கரை (நீர்க்கரை) vs கறை (அழுக்கு); மனம் (உள்ளம்) vs மணம் (வாசனை); வாலை (இளமை) vs வாழை (மரம்) vs வாளை (மீன்).",
            "checkPrompt": "'பறவை' மற்றும் 'பரவை' ஆகிய இரு சொற்களின் பொருள் வேறுபாட்டைச் சொல்லுங்கள்?",
        },
        {
            "trap": "வல்லினம் மிகும் இடங்களிலும் மிகா இடங்களிலும் ஒற்று (க், ச், த், ப்) தவறாக இடுதல்.",
            "correction": "இரண்டாம் வேற்றுமை விரி ('தமிழைக் கற்றான்'), நான்காம் வேற்றுமை விரி ('அவனுக்குக் கொடு'), சுட்டு/வினா எழுத்துகளின் பின் ('அந்தப் புத்தகம்', 'எந்தக் கதை') வல்லினம் மிகும்; வினைத்தொகை ('சுடுசோறு'), உம்மைத்தொகை ('தாய்தந்தை') ஆகியவற்றில் வல்லினம் மிகாது!",
            "checkPrompt": "'கதைப் புத்தகம்' மற்றும் 'சுடு சோறு' — இவற்றில் எங்கே வல்லினம் மிகும், எங்கே மிகாது?",
        },
        {
            "trap": "திணை (உயர்திணை/அஃறிணை) மற்றும் பால் இயைபு தவறுதல் (எ.கா: 'மாணவர்கள் வந்தது' அல்லது 'பறவைகள் பறந்தனர்').",
            "correction": "எழுவாயின் திணை, பால், எண் ஆகியவற்றிற்கு ஏற்பப் பயனிலை அமைய வேண்டும்: 'மாணவர்கள் வந்தனர்', 'பறவைகள் பறந்தன'.",
            "checkPrompt": "'அறிஞர்கள் பலர் நூலைப் படித்தது' — இத்தொடரைப் பிழையின்றித் திருத்தி எழுதுங்கள்.",
        },
        {
            "trap": "திருக்குறள் அல்லது சங்கப் பாடல்களின் சொற்களை மட்டும் மனப்பாடம் செய்து மையக் கருத்தையும் அணியையும் தவறவிடுதல்.",
            "correction": "செய்யுளின் திணை, துறை, ஆசிரியர், அணிநயம் (உவமை, உருவகம், சொற்பொருள் பின்வருநிலையணி) மற்றும் வாழ்வியல் பொருளை இணைத்து எழுதினால் முழு மதிப்பெண் உறுதி.",
            "checkPrompt": "திருக்குறளில் 'உவமை அணி'க்கும் 'உருவக அணி'க்கும் உள்ள முக்கிய வேறுபாடு என்ன?",
        },
        {
            "trap": "புணர்ச்சி விதிகளில் நிலைமொழி ஈற்றையும் வருமொழி முதலையும் சரியாகப் பிரிக்காமல் தவறுதல் (எ.கா: 'செந்தமிழ்' = செம்மை + தமிழ்).",
            "correction": "பண்புப்பெயர்ப் புணர்ச்சியில் முதலில் 'ஈறுபோதல்' விதியால் 'மை' கெடும், பின் தேவைக்கேற்ப 'முன்னின்ற மெய் திரிதல்' போன்ற விதிகள் செயல்படும்.",
            "checkPrompt": "'கருங்கடல்' என்ற சொல்லைப் பிரித்துப் புணர்ச்சி விதிகளைக் கூறுங்கள்.",
        },
        {
            "trap": "யாப்பிலக்கணத்தில் நேரசை மற்றும் நிரையசை அலகிடுதலில் ஒற்றெழுத்துகளைக் கணக்கிடுவதில் குழப்பம்.",
            "correction": "குறில் தனித்தோ ஒற்றடுத்தோ, நெடில் தனித்தோ ஒற்றடுத்தோ வந்தால் நேரசை; இருகுறில் அல்லது குறில்-நெடில் இணைந்து (ஒற்றடுத்தோ) வந்தால் நிரையசை. ஒற்று எத்தனை வந்தாலும் அசை பிரியாது!",
            "checkPrompt": "'கற்க' மற்றும் 'கசடற' ஆகிய சீர்களை நேர்/நிரை அசைகளாகப் பிரித்துக் காட்டுங்கள்.",
        },
    ],
}


def get_misconceptions(subject_slug: str, grade: int) -> List[Dict[str, str]]:
    band = grade_band(grade)
    if subject_slug == "mathematics":
        return MISCONCEPTIONS_BY_SUBJECT[f"mathematics_{band}"]
    if subject_slug == "science":
        return MISCONCEPTIONS_BY_SUBJECT["science_middle" if band == "middle" else "science_secondary"]
    return MISCONCEPTIONS_BY_SUBJECT.get(subject_slug, MISCONCEPTIONS_BY_SUBJECT["science_secondary"])


# ---------------------------------------------------------------------------
# 7. MULTILINGUAL SUBJECT GLOSSARIES (en, ta, hi, te, kn, ml, mr, bn)
# ---------------------------------------------------------------------------
GLOSSARY_BY_SUBJECT: Dict[str, List[Dict[str, str]]] = {
    "mathematics": [
        {"en": "Equation", "ta": "சமன்பாடு", "hi": "समीकरण", "te": "సమీకరణం", "kn": "ಸಮೀಕರಣ", "ml": "സമവാക്യം", "mr": "समीकरण", "bn": "সমীকরণ"},
        {"en": "Polynomial", "ta": "பல்லுறுப்புக்கோவை", "hi": "बहुपद", "te": "బహుపది", "kn": "ಬಹುಪದೋಕ್ತಿ", "ml": "ബഹുപദം", "mr": "बहुपदी", "bn": "বহুপদী রাশিমালা"},
        {"en": "Theorem", "ta": "தேற்றம்", "hi": "प्रमेय", "te": "సిద్ధాంతం", "kn": "ಪ್ರಮೇಯ", "ml": "സിദ്ധാന്തം", "mr": "प्रमेय", "bn": "উপপাদ্য"},
        {"en": "Fraction", "ta": "பின்னம்", "hi": "भिन्न", "te": "భిన్నం", "kn": "ಭಿನ್ನರಾಶಿ", "ml": "ഭിന്നസംഖ്യ", "mr": "अपूर्णांक", "bn": "ভগ্নাংশ"},
        {"en": "Triangle", "ta": "முக்கோணம்", "hi": "त्रिभुज", "te": "త్రిభుజం", "kn": "ತ್ರಿಭುಜ", "ml": "ത്രികോണം", "mr": "त्रिकोण", "bn": "ত্রিভুজ"},
        {"en": "Probability", "ta": "நிகழ்தகவு", "hi": "प्रायिकता", "te": "సంభావ్యత", "kn": "ಸಂಭವನೀಯತೆ", "ml": "സംഭാവ്യത", "mr": "संभाव्यता", "bn": "সম্ভাবনা"},
        {"en": "Trigonometry", "ta": "முக்கோணவியல்", "hi": "त्रिकोणमिति", "te": "త్రికోణమితి", "kn": "ತ್ರಿಕೋನಮಿತಿ", "ml": "ത്രികോണമിതി", "mr": "त्रिकोणमिती", "bn": "ত্রিকোণমিতি"},
        {"en": "Derivative", "ta": "வகைக்கெழு", "hi": "अवकलज", "te": "అవకలజం", "kn": "ವಿಕಲಜ", "ml": "അവകലജം", "mr": "अवकलज", "bn": "অন্তরকলজ"},
        {"en": "Integral", "ta": "தொகையீடு", "hi": "समाकलन", "te": "సమాకలనం", "kn": "ಸಮಾಕಲನ", "ml": "സമാകലനം", "mr": "समाकलन", "bn": "সমাকলন"},
        {"en": "Matrix", "ta": "அணி", "hi": "आव्यूह", "te": "మాత్రిక", "kn": "ಮಾತೃಕೆ", "ml": "മാട്രിക്സ്", "mr": "आव्यूह", "bn": "ম্যাট্রিক্স"},
    ],
    "physics": [
        {"en": "Force", "ta": "விசை", "hi": "बल", "te": "బలం", "kn": "ಬಲ", "ml": "ബലം", "mr": "बल", "bn": "বল"},
        {"en": "Acceleration", "ta": "முடுக்கம்", "hi": "त्वरण", "te": "త్వరణం", "kn": "ವೇಗೋತ್ಕರ್ಷ", "ml": "ത്വരണം", "mr": "त्वरण", "bn": "ত্বরণ"},
        {"en": "Momentum", "ta": "உந்தம்", "hi": "संवेग", "te": "ద్రవ్యవేగం", "kn": "ಆವೇಗ", "ml": "ആക്കം", "mr": "संवेग", "bn": "ভরবেগ"},
        {"en": "Energy", "ta": "ஆற்றல்", "hi": "ऊर्जा", "te": "శక్తి", "kn": "ಶಕ್ತಿ", "ml": "ഊർജ്ജം", "mr": "ऊर्जा", "bn": "শক্তি"},
        {"en": "Electric Field", "ta": "மின்புலம்", "hi": "विद्युत क्षेत्र", "te": "విద్యుత్ క్షేత్రం", "kn": "ವಿದ್ಯುತ್ ಕ್ಷೇತ್ರ", "ml": "വൈദ്യുതക്ഷേത്രം", "mr": "विद्युत क्षेत्र", "bn": "তড়িৎ ক্ষেত্র"},
        {"en": "Potential Difference", "ta": "மின்னழுத்த வேறுபாடு", "hi": "विभवांतर", "te": "పొటెన్షియల్ భేదం", "kn": "ವಿಭವಾಂತರ", "ml": "പൊട്ടൻഷ്യൽ വ്യത്യാസം", "mr": "विभवांतर", "bn": "বিভব প্রভেদ"},
        {"en": "Magnetic Flux", "ta": "காந்தப் பாயம்", "hi": "चुंबकीय फ्लक्स", "te": "అయస్కాంత అభివాహం", "kn": "ಕಾಂತೀಯ ಅಭಿವಾಹ", "ml": "കാന്തിക ഫ്ലക്സ്", "mr": "चुंबकीय अभिवाह", "bn": "চৌম্বক প্রবাহ"},
        {"en": "Refraction", "ta": "ஒளிவிலகல்", "hi": "अपवर्तन", "te": "వక్రీభవనం", "kn": "ವಕ್ರೀಭವನ", "ml": "അപവർത്തനം", "mr": "अपवर्तन", "bn": "প্রতিসরণ"},
        {"en": "Wavelength", "ta": "அலைநீளம்", "hi": "तरंगदैर्ध्य", "te": "తరంగదైర్ఘ్యం", "kn": "ತರಂಗಾಂತರ", "ml": "തരംഗദൈർഘ്യം", "mr": "तरंगलांबी", "bn": "তরঙ্গদৈর্ঘ্য"},
        {"en": "Semiconductor", "ta": "குறைக்கடத்தி", "hi": "अर्धचालक", "te": "అర్ధవాహకం", "kn": "ಅರೆವಾಹಕ", "ml": "അർദ്ധചാലകം", "mr": "अर्धवाहक", "bn": "অর্ধপরিবাহী"},
    ],
    "science": [
        {"en": "Photosynthesis", "ta": "ஒளிச்சேர்க்கை", "hi": "प्रकाश संश्लेषण", "te": "కిరణజన్య సంయోగక్రియ", "kn": "ದ್ಯುತಿಸಂಶ್ಲೇಷಣೆ", "ml": "പ്രകാശസംശ്ലേഷണം", "mr": "प्रकाशसंश्लेषण", "bn": "সালোকসংশ্লেষ"},
        {"en": "Cell", "ta": "செல் (உயிரணு)", "hi": "कोशिका", "te": "కణం", "kn": "ಜೀವಕೋಶ", "ml": "കോശം", "mr": "पेशी", "bn": "কোষ"},
        {"en": "Chemical Reaction", "ta": "வேதிவினை", "hi": "रासायनिक अभिक्रिया", "te": "రసాయన చర్య", "kn": "ರಾಸಾಯನಿಕ ಕ್ರಿಯೆ", "ml": "രാസപ്രവർത്തനം", "mr": "रासायनिक अभिक्रिया", "bn": "রাসায়নিক বিক্রিয়া"},
        {"en": "Acid & Base", "ta": "அமிலம் & காரம்", "hi": "अम्ल और क्षार", "te": "ఆమ్లం & క్షారం", "kn": "ಆಮ್ಲ ಮತ್ತು ಪ್ರತ್ಯಾಮ್ಲ", "ml": "ആസിഡും ബേസും", "mr": "आम्ल व आम्लारी", "bn": "অ্যাসিড ও ক্ষার"},
        {"en": "Gravity", "ta": "புவியீர்ப்பு விசை", "hi": "गुरुत्वाकर्षण", "te": "గురుత్వాకర్షణ", "kn": "ಗುರುತ್ವಾಕರ್ಷಣೆ", "ml": "ഗുരുത്വാകർഷണം", "mr": "गुरुत्वाकर्षण", "bn": "মহাকর্ষ"},
        {"en": "Electric Current", "ta": "மின்னோட்டம்", "hi": "विद्युत धारा", "te": "విద్యుత్ ప్రవాహం", "kn": "ವಿದ್ಯುತ್ ಪ್ರವಾಹ", "ml": "വൈദ്യുതപ്രവാഹം", "mr": "विद्युत धारा", "bn": "তড়িৎ প্রবাহ"},
        {"en": "Reflection", "ta": "ஒளி எதிரொளிப்பு", "hi": "परावर्तन", "te": "పరావర్తనం", "kn": "ಪ್ರತಿಫಲನ", "ml": "പ്രതിപതനം", "mr": "परावर्तन", "bn": "প্রতিফলন"},
        {"en": "Respiration", "ta": "சுவாசம்", "hi": "श्वसन", "te": "శ్వాసక్రియ", "kn": "ಉಸಿರಾಟ", "ml": "ശ്വസനം", "mr": "श्वसन", "bn": "শ্বসন"},
        {"en": "Heredity", "ta": "மரபியல்", "hi": "आनुवंशिकता", "te": "అనువంశికత", "kn": "ಅನುವಂಶೀಯತೆ", "ml": "പാരമ്പര്യം", "mr": "आनुवंशिकता", "bn": "বংশগতি"},
        {"en": "Ecosystem", "ta": "சூழ்நிலை மண்டலம்", "hi": "पारिस्थितिकी तंत्र", "te": "ఆవరణ వ్యవస్థ", "kn": "ಪರಿಸರ ವ್ಯವಸ್ಥೆ", "ml": "ആവാസവ്യവസ്ഥ", "mr": "परिसंस्था", "bn": "বাস্তুতন্ত্র"},
    ],
    "chemistry": [
        {"en": "Atom", "ta": "அணு", "hi": "परमाणु", "te": "పరమాణువు", "kn": "ಪರಮಾಣು", "ml": "ആറ്റം", "mr": "अणू", "bn": "পরমাণু"},
        {"en": "Molecule", "ta": "மூலக்கூறு", "hi": "अणु", "te": "అణువు", "kn": "ಅಣು", "ml": "തന്മാത്ര", "mr": "रेणू", "bn": "অণু"},
        {"en": "Mole", "ta": "மோல்", "hi": "मोल", "te": "మోల్", "kn": "ಮೋಲ್", "ml": "മോൾ", "mr": "मोल", "bn": "মোল"},
        {"en": "Valency", "ta": "இணைதிறன்", "hi": "संयोजकता", "te": "సంయోజకత", "kn": "ವೇಲೆನ್ಸಿ", "ml": "സംയോജകത", "mr": "संयुजा", "bn": "যোজ্যতা"},
        {"en": "Oxidation", "ta": "ஆக்சிஜனேற்றம்", "hi": "ऑक्सीकरण", "te": "ఆక్సీకరణం", "kn": "ಉತ್ಕರ್ಷಣ", "ml": "ഓക്സീകരണം", "mr": "ऑक्सिडीकरण", "bn": "জারণ"},
        {"en": "Reduction", "ta": "ஒடுக்கம்", "hi": "अपचयन", "te": "క్షయకరణం", "kn": "ಅಪಕರ್ಷಣ", "ml": "നിരോക്സീകരണം", "mr": "क्षपण", "bn": "বিজারণ"},
        {"en": "Equilibrium", "ta": "சமநிலை", "hi": "साम्यावस्था", "te": "సమతాస్థితి", "kn": "ಸಮತೋಲನ", "ml": "സന്തുലിതാവസ്ഥ", "mr": "समतोल", "bn": "সাম্যাবস্থা"},
        {"en": "Catalyst", "ta": "வினையூக்கி", "hi": "उत्प्रेरक", "te": "ఉత్ప్రేరకం", "kn": "ವೇಗವರ್ಧಕ", "ml": "ഉൽപ്രേരകം", "mr": "उत्प्रेरक", "bn": "অনুঘটক"},
        {"en": "Isomerism", "ta": "மாற்றியம்", "hi": "समावयवता", "te": "సాదృశ్యం", "kn": "ಸಮಘಟಕತೆ", "ml": "ഐസോമെറിസം", "mr": "समघटकता", "bn": "সমাবয়বতা"},
        {"en": "Enthalpy", "ta": "என்தால்பி (வெப்ப உள்ளடக்கம்)", "hi": "एन्थैल्पी", "te": "ఎంథాల్పీ", "kn": "ಎಂಥಾಲ್ಪಿ", "ml": "എൻതാൽപ്പി", "mr": "एन्थॅल्पी", "bn": "এনথ্যালপি"},
    ],
    "computer-science": [
        {"en": "Algorithm", "ta": "நெறிமுறை (அல்காரிதம்)", "hi": "एल्गोरिद्म (कलन विधि)", "te": "అల్గారిథమ్", "kn": "ಅಲ್ಗಾರಿದಮ್", "ml": "അൽഗോരിതം", "mr": "अल्गोरिदम", "bn": "অ্যালগরিদম"},
        {"en": "Variable", "ta": "மாறி", "hi": "चर (वेरिएबल)", "te": "చరరాశి", "kn": "ಚರಾಕ್ಷರ", "ml": "ചരം", "mr": "चल", "bn": "চলক"},
        {"en": "Function", "ta": "செயற்கூறு", "hi": "फ़ंक्शन (फलन)", "te": "ఫంక్షన్", "kn": "ಕ್ರಿಯೆ (ಫಂಕ್ಷನ್)", "ml": "ഫങ്ഷൻ", "mr": "फलन", "bn": "ফাংশন"},
        {"en": "Recursion", "ta": "தற்சுழற்சி", "hi": "पुनरावर्तन (रिकर्शन)", "te": "పునరావృతం", "kn": "ಪುನರಾವರ್ತನೆ", "ml": "ആവർത്തനം", "mr": "पुनरावृत्ती", "bn": "পুনরাবৃত্তি"},
        {"en": "Data Structure", "ta": "தரவு அமைப்பு", "hi": "डेटा संरचना", "te": "డేటా నిర్మాణం", "kn": "ದತ್ತಾಂಶ ರಚನೆ", "ml": "ഡാറ്റാ ഘടന", "mr": "डेटा संरचना", "bn": "ডেটা স্ট্রাকচার"},
        {"en": "Stack", "ta": "அடுக்கு (ஸ்டாக்)", "hi": "स्टैक", "te": "స్టాక్", "kn": "ಸ್ಟ್ಯಾಕ್", "ml": "സ്റ്റാക്ക്", "mr": "स्टॅक", "bn": "স্ট্যাক"},
        {"en": "Database", "ta": "தரவுத்தளம்", "hi": "डेटाबेस", "te": "డేటాబేస్", "kn": "ದತ್ತಾಂಶ ಕೋಶ", "ml": "ഡാറ്റാബേസ്", "mr": "डेटाबेस", "bn": "ডেটাবেস"},
        {"en": "Primary Key", "ta": "முதன்மைத் திறவுகோல்", "hi": "प्राथमिक कुंजी", "te": "ప్రాథమిక కీ", "kn": "ಪ್ರಾಥಮಿಕ ಕೀ", "ml": "പ്രൈമറി കീ", "mr": "प्राथमिक की", "bn": "প্রাথমিক কী"},
        {"en": "Network Protocol", "ta": "வலையமைப்பு நெறிமுறை", "hi": "नेटवर्क प्रोटोकॉल", "te": "నెట్‌వర్క్ ప్రోటోకాల్", "kn": "ನೆಟ್‌ವರ್ಕ್ ಪ್ರೋಟೋಕಾಲ್", "ml": "നെറ്റ്‌വർക്ക് പ്രോട്ടോക്കോൾ", "mr": "नेटवर्क प्रोटोकॉल", "bn": "নেটওয়ার্ক প্রোটোকল"},
        {"en": "Boolean Logic", "ta": "பூலியன் தர்க்கம்", "hi": "बूलियन तर्क", "te": "బూలియన్ తర్కం", "kn": "ಬೂಲಿಯನ್ ತರ್ಕ", "ml": "ബൂളിയൻ ലോജിക്", "mr": "बूलियन तर्क", "bn": "বুলিয়ান যুক্তি"},
    ],
    "economics": [
        {"en": "Demand", "ta": "தேவை", "hi": "मांग", "te": "డిమాండ్", "kn": "ಬೇಡಿಕೆ", "ml": "ചോദനം", "mr": "मागणी", "bn": "চাহিদা"},
        {"en": "Supply", "ta": "அளிப்பு", "hi": "पूर्ति", "te": "సప్లై", "kn": "ಪೂರೈಕೆ", "ml": "പ്രദാനം", "mr": "पुरवठा", "bn": "জোগান"},
        {"en": "Elasticity", "ta": "நெகிழ்ச்சி", "hi": "लोच", "te": "వ్యాకోచత్వం", "kn": "ಸ್ಥಿತಿಸ್ಥಾಪಕತ್ವ", "ml": "ഇലാസ്തികത", "mr": "लवचिकता", "bn": "স্থিতিস্থাপকতা"},
        {"en": "National Income", "ta": "தேசிய வருமானம்", "hi": "राष्ट्रीय आय", "te": "జాతీయ ఆదాయం", "kn": "ರಾಷ್ಟ್ರೀಯ ಆದಾಯ", "ml": "ദേശീയ വരുമാനം", "mr": "राष्ट्रीय उत्पन्न", "bn": "জাতীয় আয়"},
        {"en": "Inflation", "ta": "பணவீக்கம்", "hi": "मुद्रास्फीति", "te": "ద్రవ్యోల్బణం", "kn": "ಹಣದುಬ್ಬರ", "ml": "പണപ്പെരുപ്പം", "mr": "महागाई (चलनवाढ)", "bn": "মুদ্রাস্ফীতি"},
        {"en": "Gross Domestic Product (GDP)", "ta": "மொத்த உள்நாட்டு உற்பத்தி", "hi": "सकल घरेलू उत्पाद", "te": "స్థూల దేశీయోత్పత్తి", "kn": "ಒಟ್ಟು ದೇಶೀಯ ಉತ್ಪನ್ನ", "ml": "മൊത്ത ആഭ്യന്തര ഉൽപ്പാദനം", "mr": "स्थूल देशांतर्गत उत्पादन", "bn": "মোট অভ্যন্তরীণ উৎপাদন"},
        {"en": "Marginal Utility", "ta": "இறுதிநிலைப் பயன்பாடு", "hi": "सीमांत उपयोगिता", "te": "ఉపాంత ప్రయోజనం", "kn": "ಸೀಮಾಂತ ತುಷ್ಟಿಗುಣ", "ml": "സീമാന്ത ഉപയുക്തത", "mr": "सीमांत उपयोगिता", "bn": "প্রান্তিক উপযোগিতা"},
        {"en": "Fiscal Policy", "ta": "நிதிக் கொள்கை", "hi": "राजकोषीय नीति", "te": "కోశ విధానం", "kn": "ಕೋಶೀಯ ನೀತಿ", "ml": "ധനനയം", "mr": "राजकोषीय धोरण", "bn": "রাজস্ব নীতি"},
        {"en": "Monetary Policy", "ta": "பணவியல் கொள்கை", "hi": "मौद्रिक नीति", "te": "ద్రవ్య విధానం", "kn": "ಹಣಕಾಸು ನೀತಿ", "ml": "പണനയം", "mr": "चलनविषयक धोरण", "bn": "আর্থিক নীতি"},
        {"en": "Balance of Payments", "ta": "செலுத்து சமநிலை", "hi": "भुगतान संतुलन", "te": "చెల్లింపుల శేషం", "kn": "ಪಾವತಿ ಸಮತೋಲನ", "ml": "അടവുശിഷ്ടം", "mr": "व्यवहारतोल", "bn": "লেনদেন ভারসাম্য"},
    ],
    "accountancy": [
        {"en": "Debit & Credit", "ta": "பற்று & வரவு", "hi": "नामे और जमा", "te": "డెబిట్ & క్రెడిట్", "kn": "ಖರ್ಚು ಮತ್ತು ಜಮಾ", "ml": "ഡെബിറ്റും ക്രെഡിറ്റും", "mr": "नावे व जमा", "bn": "ডেবিট ও ক্রেডিট"},
        {"en": "Journal", "ta": "குறிப்பேடு", "hi": "रोजनामचा (जर्नल)", "te": "చిట్టా", "kn": "ದಿನವಹಿ", "ml": "ജേണൽ", "mr": "कीर्द", "bn": "জাবেদা"},
        {"en": "Ledger", "ta": "பேரேடு", "hi": "खाताबही (लेजर)", "te": "ఆవర్జా", "kn": "ಖಾತೆಪುಸ್ತಕ", "ml": "ലെഡ്ജർ", "mr": "खतावणी", "bn": "খতিয়ান"},
        {"en": "Trial Balance", "ta": "இருப்பாய்வு", "hi": "तलपट", "te": "అంకణా", "kn": "ಪರೀಕ್ಷಾ ಪಟ್ಟಿ", "ml": "ട്രയൽ ബാലൻസ്", "mr": "तेरीजपत्रक", "bn": "রেওয়ামিল"},
        {"en": "Balance Sheet", "ta": "இருப்புநிலைக் குறிப்பு", "hi": "तुलन-पत्र (बैलेंस शीट)", "te": "ఆస్తి అప్పుల పట్టిక", "kn": "ಅಡಾವೆ ಪತ್ರಿಕೆ", "ml": "ബാലൻസ് ഷീറ്റ്", "mr": "ताळेबंद", "bn": "উদ্বর্তপত্র"},
        {"en": "Depreciation", "ta": "தேய்மானம்", "hi": "मूल्यह्रास", "te": "తరుగుదల", "kn": "ಸವಕಳಿ", "ml": "തേയ്മാനം", "mr": "घसारा", "bn": "অবচয়"},
        {"en": "Goodwill", "ta": "நற்பெயர்", "hi": "ख्याति", "te": "గుడ్‌విల్ (మంచిపేరు)", "kn": "ಕೀರ್ತಿಮೌಲ್ಯ", "ml": "ഗുഡ്‌വിൽ", "mr": "ख्याती", "bn": "সুনাম"},
        {"en": "Asset", "ta": "சொத்து", "hi": "परिसंपत्ति", "te": "ఆస్తి", "kn": "ಆಸ್ತಿ", "ml": "ആസ്തി", "mr": "मालमत्ता", "bn": "সম্পদ"},
        {"en": "Liability", "ta": "பொறுப்பு", "hi": "दायित्व", "te": "అప్పు (బాధ్యత)", "kn": "ಹೊಣೆಗಾರಿಕೆ", "ml": "ബാധ്യത", "mr": "देयता", "bn": "দায়"},
        {"en": "Cash Flow Statement", "ta": "ரொக்க ஓட்ட அறிக்கை", "hi": "रोकड़ प्रवाह विवरण", "te": "నగదు ప్రవాహ నివేదిక", "kn": "ನಗದು ಹರಿವು ಪಟ್ಟಿ", "ml": "ക്യാഷ് ഫ്ലോ സ്റ്റേറ്റ്‌മെന്റ്", "mr": "रोख प्रवाह विवरण", "bn": "নগদ প্রবাহ বিবরণী"},
    ],
    "commerce": [
        {"en": "Management", "ta": "மேலாண்மை", "hi": "प्रबंधन", "te": "నిర్వహణ", "kn": "ನಿರ್ವಹಣೆ", "ml": "മാനേജ്‌മെന്റ്", "mr": "व्यवस्थापन", "bn": "ব্যবস্থাপনা"},
        {"en": "Capital Market", "ta": "மூலதனச் சந்தை", "hi": "पूंजी बाजार", "te": "మూలధన మార్కెట్", "kn": "ಬಂಡವಾಳ ಮಾರುಕಟ್ಟೆ", "ml": "മൂലധന വിപണി", "mr": "भांडवल बाजार", "bn": "মূলধন বাজার"},
        {"en": "Stock Exchange", "ta": "பங்குச் சந்தை", "hi": "शेयर बाजार", "te": "స్టాక్ ఎక్స్ఛేంజ్", "kn": "ಷೇರು ವಿನಿಮಯ ಕೇಂದ್ರ", "ml": "ഓഹരി വിപണി", "mr": "शेअर बाजार", "bn": "শেয়ার বাজার"},
        {"en": "Marketing Mix", "ta": "சந்தையியல் கலவை", "hi": "विपणन मिश्रण", "te": "మార్కెటింగ్ మిశ్రమం", "kn": "ಮಾರುಕಟ್ಟೆ ಮಿಶ್ರಣ", "ml": "മാർക്കറ്റിംഗ് മിക്സ്", "mr": "विपणन मिश्रण", "bn": "বিপণন মিশ্রণ"},
        {"en": "Consumer Protection", "ta": "நுகர்வோர் பாதுகாப்பு", "hi": "उपभोक्ता संरक्षण", "te": "వినియోగదారుల రక్షణ", "kn": "ಗ್ರಾಹಕ ರಕ್ಷಣೆ", "ml": "ഉപഭോക്തൃ സംരക്ഷണം", "mr": "ग्राहक संरक्षण", "bn": "ভোক্তা সুরক্ষা"},
        {"en": "Entrepreneurship", "ta": "தொழில்முனைவு", "hi": "उद्यमिता", "te": "వ్యవస్థాపకత", "kn": "ಉದ್ಯಮಶೀಲತೆ", "ml": "സംരംഭകത്വം", "mr": "उद्योजकता", "bn": "উদ্যোক্তা"},
        {"en": "Shareholder", "ta": "பங்குதாரர்", "hi": "अंशधारक", "te": "వాటాదారు", "kn": "ಷೇರುದಾರ", "ml": "ഓഹരിയുടമ", "mr": "भागधारक", "bn": "অংশীদার"},
        {"en": "Debenture", "ta": "கடனீட்டுப் பத்திரம்", "hi": "ऋणपत्र", "te": "డిబెంచర్", "kn": "ಸಾಲಪತ್ರ", "ml": "കടപ്പത്രം", "mr": "कर्जरोखे", "bn": "ঋণপত্র"},
        {"en": "Contract", "ta": "ஒப்பந்தம்", "hi": "अनुबंध", "te": "ఒప్పందం", "kn": "ಒಪ್ಪಂದ", "ml": "കരാർ", "mr": "करार", "bn": "চুক্তি"},
        {"en": "E-Commerce", "ta": "மின்னணு வணிகம்", "hi": "ई-कॉमर्स", "te": "ఈ-కామర్స్", "kn": "ಇ-ವಾಣಿಜ್ಯ", "ml": "ഇ-കൊമേഴ്‌സ്", "mr": "ई-कॉमर्स", "bn": "ই-কমার্স"},
    ],
    "biology": [
        {"en": "Cell Division", "ta": "செல் பகுப்பு", "hi": "कोशिका विभाजन", "te": "కణ విభజన", "kn": "ಕೋಶ ವಿಭಜನೆ", "ml": "കോശവിഭജനം", "mr": "पेशी विभाजन", "bn": "কোষ বিভাজন"},
        {"en": "Chromosome", "ta": "குரோமோசோம் (நிறப்புரி)", "hi": "गुणसूत्र", "te": "క్రోమోజోమ్", "kn": "ವರ್ಣತಂತು", "ml": "ക്രോമസോം", "mr": "गुणसूत्र", "bn": "ক্রোমোজোম"},
        {"en": "Transcription", "ta": "படியெடுத்தல்", "hi": "अनुलेखन", "te": "అనులేఖనం", "kn": "ನಕಲೀಕರಣ", "ml": "ട്രാൻസ്ക്രിപ്ഷൻ", "mr": "प्रतिलेखन", "bn": "ট্রান্সক্রিপশন"},
        {"en": "Enzyme", "ta": "நொதி", "hi": "एंजाइम (प्रकिण्व)", "te": "ఎంజైమ్", "kn": "ಕಿಣ್ವ", "ml": "രാസാഗ്നി", "mr": "विकर", "bn": "উৎসেচক"},
        {"en": "Hormone", "ta": "ஹார்மோன் (வளரூக்கி)", "hi": "हार्मोन", "te": "హార్మోన్", "kn": "ಹಾರ್ಮೋನ್", "ml": "ഹോർമോൺ", "mr": "संप्रेरक", "bn": "হরমোন"},
        {"en": "Immunity", "ta": "நோய்த்தடைக்காப்பு", "hi": "प्रतिरक्षा", "te": "రోగనిరోధక శక్తి", "kn": "ರೋಗನಿರೋಧಕ ಶಕ್ತಿ", "ml": "രോഗപ്രതിരോധശേഷി", "mr": "प्रतिकारशक्ती", "bn": "অনাক্রম্যতা"},
        {"en": "Biotechnology", "ta": "உயிரித் தொழில்நுட்பவியல்", "hi": "जैव प्रौद्योगिकी", "te": "జీవ సాంకేతికత", "kn": "ಜೈವಿಕ ತಂತ್ರಜ್ಞಾನ", "ml": "ജൈവസാങ്കേതികവിദ്യ", "mr": "जैव तंत्रज्ञान", "bn": "জৈবপ্রযুক্তি"},
        {"en": "Biodiversity", "ta": "பல்லுயிர்ப் பெருக்கம்", "hi": "जैव विविधता", "te": "జీవవైవిధ్యం", "kn": "ಜೀವವೈವಿಧ್ಯ", "ml": "ജൈവവൈവിധ്യം", "mr": "जैवविविधता", "bn": "জীববৈচিত্র্য"},
        {"en": "Natural Selection", "ta": "இயற்கைத் தேர்வு", "hi": "प्राकृतिक वरण", "te": "సహజ ఎంపిక", "kn": "ನೈಸರ್ಗಿಕ ಆಯ್ಕೆ", "ml": "പ്രകൃതിനിർദ്ധാരണം", "mr": "नैसर्गिक निवड", "bn": "প্রাকৃতিক নির্বাচন"},
        {"en": "Neuron", "ta": "நரம்பு செல் (நியூரான்)", "hi": "तंत्रिका कोशिका", "te": "నాడీ కణం", "kn": "ನರಕೋಶ", "ml": "നാഡീകോശം", "mr": "चेतापेशी", "bn": "স্নায়ুকোষ"},
    ],
    "bio-botany": [
        {"en": "Pollination", "ta": "மகரந்தச்சேர்க்கை", "hi": "परागण", "te": "పరాగసంపర్కం", "kn": "ಪರಾಗಸ್ಪರ್ಶ", "ml": "പരാഗണം", "mr": "परागीभवन", "bn": "পরাগযোগ"},
        {"en": "Double Fertilization", "ta": "இரட்டைக் கருவுறுதல்", "hi": "द्विनिषेचन", "te": "ద్విఫలదీకరణం", "kn": "ದ್ವಿನಿಷೇಚನ", "ml": "ദ്വിബീജസങ്കലനം", "mr": "द्विनिषेचन", "bn": "দ্বিনিষেক"},
        {"en": "Chloroplast", "ta": "பசுங்கணிகம்", "hi": "हरितलवक", "te": "హరితరేణువు", "kn": "ಹರಿತ್ಕಣ", "ml": "ഹരിതകം", "mr": "हरितलवक", "bn": "ক্লোরোপ্লাস্ট"},
        {"en": "Transpiration", "ta": "நீராவிப்போக்கு", "hi": "वाष्पोत्सर्जन", "te": "బాష్పోత్సేకం", "kn": "ಬಾಷ್ಪವಿಸರ್ಜನೆ", "ml": "സസ്യസ്വേദനം", "mr": "बाष्पोत्सर्जन", "bn": "বাষ্পমোচন"},
        {"en": "Tissue Culture", "ta": "திசு வளர்ப்பு", "hi": "ऊतक संवर्धन", "te": "కణజాల వర్ధనం", "kn": "ಅಂಗಾಂಶ ಕೃಷಿ", "ml": "ടിഷ്യു കൾച്ചർ", "mr": "ऊती संवर्धन", "bn": "কলা কর্ষণ"},
        {"en": "Xylem & Phloem", "ta": "சைலம் & ஃபுளோயம்", "hi": "जाइलम और फ्लोएम", "te": "దారువు & పోషక కణజాలం", "kn": "ಕ್ಸೈಲಂ ಮತ್ತು ಫ್ಲೋಯಂ", "ml": "സൈലവും ഫ്ലോയവും", "mr": "जलवाहिन्या व रसवाहिन्या", "bn": "জাইলেম ও ফ্লোয়েম"},
        {"en": "Plant Hormone (Auxin)", "ta": "தாவர வளரூக்கி (ஆக்சின்)", "hi": "पादप हार्मोन", "te": "మొక్కల హార్మోన్", "kn": "ಸಸ್ಯ ಹಾರ್ಮೋನ್", "ml": "സസ്യ ഹോർമോൺ", "mr": "वनस्पती संप्रेरक", "bn": "উদ্ভিদ হরমোন"},
        {"en": "Endosperm", "ta": "கருவூண் திசு", "hi": "भ्रूणपोष", "te": "అంకురచ్ఛదం", "kn": "ಭ್ರೂಣಪೋಷಕ", "ml": "ബീജാന്നം", "mr": "भ्रूणपोष", "bn": "শস্য"},
        {"en": "Stomata", "ta": "இலைத்துளை", "hi": "रंध्र", "te": "పత్రరంధ్రాలు", "kn": "ಪತ್ರರಂಧ್ರ", "ml": "ആസ്യരന്ധ്രം", "mr": "पर्णरंध्रे", "bn": "পত্ররন্ধ্র"},
        {"en": "Totipotency", "ta": "முழு ஆக்குத்திறன்", "hi": "पूर्णशक्तता", "te": "సంపూర్ణ శక్తి", "kn": "ಸಂಪೂರ್ಣ ಸಾಮರ್ಥ್ಯ", "ml": "ടോട്ടിപൊട്ടൻസി", "mr": "पूर्णक्षमता", "bn": "টোটিপোটেন্সি"},
    ],
    "bio-zoology": [
        {"en": "Gametogenesis", "ta": "இனச்செல் உருவாக்கம்", "hi": "युग्मकजनन", "te": "సంయోగబీజోత్పత్తి", "kn": "ಲಿಂಗಾಣು ಉತ್ಪಾದನೆ", "ml": "ഗാമീറ്റോജെനിസിസ്", "mr": "युग्मकजनन", "bn": "গ্যামেটোজেনেসিস"},
        {"en": "Nephron", "ta": "நெஃப்ரான்", "hi": "वृक्काणु (नेफ्रॉन)", "te": "నెఫ్రాన్", "kn": "ನೆಫ್ರಾನ್", "ml": "നെഫ്രോൺ", "mr": "वृक्कनलिका", "bn": "নেফ্রন"},
        {"en": "Synapse", "ta": "நரம்பிணைப்பு", "hi": "सिनैप्स (अंतर्ग्रथन)", "te": "సైనాప్స్", "kn": "ಸಿನಾಪ್ಸ್", "ml": "സിനാപ്സ്", "mr": "संपर्कस्थान", "bn": "সাইন্যাপ্স"},
        {"en": "Antibody", "ta": "எதிர்ப்பொருள்", "hi": "प्रतिरक्षी", "te": "ప్రతిరక్షకం", "kn": "ಪ್ರತಿಕಾಯ", "ml": "ആന്റിബോഡി", "mr": "प्रतिपिंड", "bn": "অ্যান্টিবডি"},
        {"en": "Cardiac Cycle", "ta": "இதய சுழற்சி", "hi": "हृदय चक्र", "te": "హృదయ చక్రం", "kn": "ಹೃದಯ ಚಕ್ರ", "ml": "ഹൃദയചക്രം", "mr": "हृदय चक्र", "bn": "হৃৎচক্র"},
        {"en": "Endocrine Gland", "ta": "நாளமில்லாச் சுரப்பி", "hi": "अंतःस्रावी ग्रंथि", "te": "అంతఃస్రావక గ్రంథి", "kn": "ಅಂತಃಸ್ರಾವಕ ಗ್ರಂಥಿ", "ml": "അന്തഃസ്രാവി ഗ്രന്ഥി", "mr": "अंतःस्रावी ग्रंथी", "bn": "অন্তঃক্ষরা গ্রন্থি"},
        {"en": "Recombinant DNA", "ta": "மறுசேர்க்கை டி.என்.ஏ", "hi": "पुनर्योगज डीएनए", "te": "పునఃసంయోజక డిఎన్ఏ", "kn": "ಮರುಸಂಯೋಜಿತ ಡಿಎನ್ಎ", "ml": "റീകോമ്പിനന്റ് ഡിഎൻഎ", "mr": "पुनर्संयोजित डीएनए", "bn": "রিকম্বিন্যান্ট ডিএনএ"},
        {"en": "Hemoglobin", "ta": "ஹீமோகுளோபின்", "hi": "हीमोग्लोबिन", "te": "హిమోగ్లోబిన్", "kn": "ಹಿಮೋಗ್ಲೋಬಿನ್", "ml": "ഹീമോഗ്ലോബിൻ", "mr": "हिमोग्लोबिन", "bn": "হিমোগ্লোবিন"},
        {"en": "Vaccination", "ta": "தடுப்பூசி", "hi": "टीकाकरण", "te": "టీకా", "kn": "ಲಸಿಕೆ", "ml": "വാക്സിനേഷൻ", "mr": "लसीकरण", "bn": "টিকাকরণ"},
        {"en": "Evolution", "ta": "பரிணாமம்", "hi": "विकास", "te": "పరిణామం", "kn": "ವಿಕಾಸ", "ml": "പരിണാമം", "mr": "उत्क्रांती", "bn": "বিবর্তন"},
    ],
    "social-science": [
        {"en": "Constitution", "ta": "அரசியலமைப்பு", "hi": "संविधान", "te": "రాజ్యాంగం", "kn": "ಸಂವಿಧಾನ", "ml": "ഭരണഘടന", "mr": "संविधान", "bn": "সংবিধান"},
        {"en": "Democracy", "ta": "மக்களாட்சி", "hi": "लोकतंत्र", "te": "ప్రజాస్వామ్యం", "kn": "ಪ್ರಜಾಪ್ರಭುತ್ವ", "ml": "ജനാധിപത്യം", "mr": "लोकशाही", "bn": "গণতন্ত্র"},
        {"en": "Federalism", "ta": "கூட்டாட்சி", "hi": "संघवाद", "te": "సమాఖ్య విధానం", "kn": "ಒಕ್ಕೂಟ ವ್ಯವಸ್ಥೆ", "ml": "ഫെഡറലിസം", "mr": "संघराज्य व्यवस्था", "bn": "যুক্তরাষ্ট্রীয় ব্যবস্থা"},
        {"en": "Nationalism", "ta": "தேசியவாதம்", "hi": "राष्ट्रवाद", "te": "జాతీయవాదం", "kn": "ರಾಷ್ಟ್ರೀಯತೆ", "ml": "ദേശീയത", "mr": "राष्ट्रवाद", "bn": "জাতীয়তাবাদ"},
        {"en": "Monsoon", "ta": "பருவக்காற்று", "hi": "मानसून", "te": "రుతుపవనాలు", "kn": "ಮುಂಗಾರು", "ml": "മൺസൂൺ", "mr": "मान्सून", "bn": "মৌসুমি বায়ু"},
        {"en": "Latitude & Longitude", "ta": "அட்சரேகை & தீர்க்கரேகை", "hi": "अक्षांश और देशांतर", "te": "అక్షాంశాలు & రేఖాంశాలు", "kn": "ಅಕ್ಷಾಂಶ ಮತ್ತು ರೇಖಾಂಶ", "ml": "അക്ഷാംശവും രേഖാംശവും", "mr": "अक्षांश व रेखांश", "bn": "অক্ষাংশ ও দ্রাঘিমাংশ"},
        {"en": "Fundamental Rights", "ta": "அடிப்படை உரிமைகள்", "hi": "मौलिक अधिकार", "te": "ప్రాథమిక హక్కులు", "kn": "ಮೂಲಭೂತ ಹಕ್ಕುಗಳು", "ml": "മൗലികാവകാശങ്ങൾ", "mr": "मूलभूत हक्क", "bn": "মৌলিক অধিকার"},
        {"en": "Parliament", "ta": "நாடாளுமன்றம்", "hi": "संसद", "te": "పార్లమెంటు", "kn": "ಸಂಸತ್ತು", "ml": "പാർലമെന്റ്", "mr": "संसद", "bn": "সংসদ"},
        {"en": "Sustainable Development", "ta": "நிலைத்த வளர்ச்சி", "hi": "सतत विकास", "te": "సుస్థిర అభివృద్ధి", "kn": "ಸುಸ್ಥಿರ ಅಭಿವೃದ್ಧಿ", "ml": "സുസ്ഥിര വികസനം", "mr": "शाश्वत विकास", "bn": "টেকসই উন্নয়ন"},
        {"en": "Globalization", "ta": "உலகமயமாக்கல்", "hi": "वैश्वीकरण", "te": "ప్రపంచీకరణ", "kn": "ಜಾಗತೀಕರಣ", "ml": "ആഗോളവൽക്കരണം", "mr": "जागतिकीकरण", "bn": "বিশ্বায়ন"},
    ],
    "english": [
        {"en": "Metaphor", "ta": "உருவகம்", "hi": "रूपक अलंकार", "te": "రూపకాలంకారం", "kn": "ರೂಪಕ", "ml": "രൂപകം", "mr": "रूपक", "bn": "রূপক"},
        {"en": "Simile", "ta": "உவமை", "hi": "उपमा अलंकार", "te": "ఉపమాలంకారం", "kn": "ಉಪಮೆ", "ml": "ഉപമ", "mr": "उपमा", "bn": "উপমা"},
        {"en": "Active & Passive Voice", "ta": "செய்வினை & செயப்பாட்டுவினை", "hi": "कर्तृवाच्य और कर्मवाच्य", "te": "కర్తరి & కర్మణి వాక్యం", "kn": "ಕರ್ತರಿ ಮತ್ತು ಕರ್ಮಣಿ ಪ್ರಯೋಗ", "ml": "കർത്തരിയും കർമ്മണിയും", "mr": "कर्तरी व कर्मणी प्रयोग", "bn": "কর্তৃবাচ্য ও কর্মবাচ্য"},
        {"en": "Reported Speech", "ta": "அயற்கூற்று", "hi": "अप्रत्यक्ष कथन", "te": "పరోక్ష కథనం", "kn": "ಪರೋಕ್ಷ ವಾಕ್ಯ", "ml": "പരോക്ഷഭാഷണം", "mr": "अप्रत्यक्ष कथन", "bn": "পরোক্ষ উক্তি"},
        {"en": "Clause", "ta": "துணைத்தொடர்", "hi": "उपवाक्य", "te": "ఉపవాక్యం", "kn": "ಉಪವಾಕ್ಯ", "ml": "ഉപവാക്യം", "mr": "उपवाक्य", "bn": "উপবাক্য"},
        {"en": "Comprehension", "ta": "படித்துப் பொருளுணர்தல்", "hi": "अपठित गद्यांश बोध", "te": "అవగాహన", "kn": "ಗ್ರಹಿಕೆ", "ml": "ഗ്രഹണം", "mr": "आकलन", "bn": "বোধপরীক্ষণ"},
        {"en": "Theme", "ta": "மையக்கருத்து", "hi": "मुख्य विषय", "te": "ప్రధాన ఇతివృత్తం", "kn": "ಮುಖ್ಯ ವಿಷಯ", "ml": "പ്രമേയം", "mr": "मध्यवर्ती कल्पना", "bn": "মূলভাব"},
        {"en": "Irony", "ta": "வஞ்சப்புகழ்ச்சி / முரண்நகை", "hi": "व्यंग्य (विडंबना)", "te": "వ్యంగ్యం", "kn": "ವ್ಯಂಗ್ಯ", "ml": "വിരോധാഭാസം", "mr": "व्याजोक्ती", "bn": "ব্যঙ্গ"},
        {"en": "Summary", "ta": "சுருக்கம்", "hi": "सारांश", "te": "సారాంశం", "kn": "ಸಾರಾಂಶ", "ml": "സംഗ്രഹം", "mr": "सारांश", "bn": "সারাংশ"},
        {"en": "Personification", "ta": "உயிரேற்றம்", "hi": "मानवीकरण अलंकार", "te": "మానవీకరణం", "kn": "ಮಾನವೀಕರಣ", "ml": "വ്യക്തിവൽക്കരണം", "mr": "चेतनगुणोक्ती", "bn": "মানবীকরণ"},
    ],
    "tamil": [
        {"en": "Ilakkanam (Grammar)", "ta": "இலக்கணம்", "hi": "व्याकरण", "te": "వ్యాకరణం", "kn": "ವ್ಯಾಕರಣ", "ml": "വ്യാകരണം", "mr": "व्याकरण", "bn": "ব্যাকরণ"},
        {"en": "Seyyul (Classical Poetry)", "ta": "செய்யுள்", "hi": "काव्य / पद्य", "te": "పద్యం", "kn": "ಪದ್ಯ", "ml": "പദ്യം", "mr": "काव्य", "bn": "কবিতা"},
        {"en": "Thinai (Ethical/Ecological Genre)", "ta": "திணை (அகம் / புறம்)", "hi": "तिणै (अंतर्मन / बाह्य काव्य)", "te": "తిణై", "kn": "ತಿಣೈ", "ml": "തിണ", "mr": "तिणै", "bn": "তিণৈ"},
        {"en": "Ani (Poetic Ornament)", "ta": "அணி", "hi": "अलंकार", "te": "అలంకారం", "kn": "ಅಲಂಕಾರ", "ml": "അലങ്കാരം", "mr": "अलंकार", "bn": "অলংকার"},
        {"en": "Punarchi (Morphophonemic Joining)", "ta": "புணர்ச்சி", "hi": "संधि", "te": "సంధి", "kn": "ಸಂಧಿ", "ml": "സന്ധി", "mr": "संधी", "bn": "সন্ধি"},
        {"en": "Vinaithogai (Verbal Compound)", "ta": "வினைத்தொகை", "hi": "क्रिया समास", "te": "క్రియా సమాసం", "kn": "ಕ್ರಿಯಾ ಸಮಾಸ", "ml": "ക്രിയാസമാസം", "mr": "क्रियापद समास", "bn": "ক্রিয়া সমাস"},
        {"en": "Yappu (Prosody / Meter)", "ta": "யாப்பு", "hi": "छंद", "te": "ఛందస్సు", "kn": "ಛಂದಸ್ಸು", "ml": "വൃത്തം", "mr": "छंद", "bn": "ছন্দ"},
        {"en": "Vallinam Doubling", "ta": "வல்லினம் மிகல்", "hi": "कठोर व्यंजन द्वित्व", "te": "పరుష ద్విత్వం", "kn": "ವಲ್ಲೀನ ದ್ವಿತ್ವ", "ml": "വല്ലിന ദ്വിത്വം", "mr": "कठोर व्यंजन द्वित्व", "bn": "ব্যঞ্জন দ্বিত্ব"},
        {"en": "Ezhuvai & Payanilai (Subject & Predicate)", "ta": "எழுவாய் & பயனிலை", "hi": "कर्ता और विधेय", "te": "కర్త & విధేయం", "kn": "ಕರ್ತೃ ಮತ್ತು ಆಖ್ಯಾತ", "ml": "കർത്താവും ക്രിയയും", "mr": "कर्ता व विधेय", "bn": "উদ্দেশ্য ও বিধেয়"},
        {"en": "Mayangoli (Confusable Consonants)", "ta": "மயங்கொலி (ல/ழ/ள, ர/ற, ண/ந/ன)", "hi": "समध्वनि व्यंजन", "te": "సమధ్వని హల్లులు", "kn": "ಸಮಧ್ವನಿ ವ್ಯಂಜನ", "ml": "സമാനധ്വനി വ്യഞ്ജനം", "mr": "समध्वनी व्यंजने", "bn": "সমধ্বনি ব্যঞ্জন"},
    ],
}


# ---------------------------------------------------------------------------
# 8. TEXT CLEANING & CHAPTER COMPACTION HELPERS
# ---------------------------------------------------------------------------
def clean_text(text: Optional[str]) -> str:
    if not text:
        return ""
    s = str(text).replace("\r\n", "\n").replace("\r", "\n")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def truncate_clean(text: str, max_chars: int = 1000) -> str:
    s = clean_text(text)
    if len(s) <= max_chars:
        return s
    cut = s[: max_chars - 1]
    # Prefer sentence boundary if reasonably close to limit
    for sep in (". ", "। ", "\n", " "):
        idx = cut.rfind(sep)
        if idx >= int(max_chars * 0.65):
            return cut[: idx + (1 if sep in (". ", "। ") else 0)].strip() + "…"
    return cut.strip() + "…"


def dedupe_preserve(items: List[str], limit: int) -> List[str]:
    seen = set()
    out: List[str] = []
    for raw in items:
        s = clean_text(raw)
        if not s:
            continue
        key = s.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(s)
        if len(out) >= limit:
            break
    return out


def compact_chapter(raw_ch: Dict[str, Any], seq_num: int, chair_prefix: str) -> Dict[str, Any]:
    title = clean_text(raw_ch.get("title", f"Chapter {seq_num}"))
    summary = truncate_clean(raw_ch.get("summary", ""), 420)

    raw_formulas: List[str] = []
    raw_points: List[str] = []
    body_fragments: List[str] = []

    for sec in raw_ch.get("sections", []) or []:
        for f in sec.get("formulas", []) or []:
            raw_formulas.append(f)
        for p in sec.get("points", []) or []:
            raw_points.append(p)
        if sec.get("overview"):
            body_fragments.append(sec["overview"])
        if sec.get("body"):
            body_fragments.append(sec["body"])

    formulas = dedupe_preserve(raw_formulas, limit=10)
    key_points = dedupe_preserve(raw_points, limit=12)

    concept_pairs: List[List[str]] = []
    for pair in raw_ch.get("conceptPairs", []) or []:
        if isinstance(pair, (list, tuple)) and len(pair) >= 2:
            concept_pairs.append([truncate_clean(str(pair[0]), 90), truncate_clean(str(pair[1]), 180)])
        if len(concept_pairs) >= 10:
            break

    worked_raw = raw_ch.get("workedExample")
    worked_example: Optional[Dict[str, str]] = None
    if isinstance(worked_raw, dict) and (worked_raw.get("prompt") or worked_raw.get("solution")):
        worked_example = {
            "prompt": truncate_clean(worked_raw.get("prompt", ""), 260),
            "solution": truncate_clean(worked_raw.get("solution", ""), 520),
        }

    practice_qa: List[Dict[str, str]] = []
    for qa in raw_ch.get("practiceQA", []) or []:
        if isinstance(qa, dict) and qa.get("q"):
            practice_qa.append(
                {
                    "q": truncate_clean(qa.get("q", ""), 220),
                    "a": truncate_clean(qa.get("a", ""), 380),
                }
            )
        if len(practice_qa) >= 6:
            break

    raw_excerpt = clean_text(raw_ch.get("textbookExcerpt"))
    if raw_excerpt:
        excerpt_snippet = truncate_clean(raw_excerpt, 1000)
    else:
        excerpt_snippet = truncate_clean(" ".join(body_fragments), 1000)

    return {
        "id": f"{chair_prefix}-ch{seq_num:02d}",
        "num": seq_num,
        "title": title,
        "summary": summary,
        "formulas": formulas,
        "conceptPairs": concept_pairs,
        "keyPoints": key_points,
        "workedExample": worked_example,
        "practiceQA": practice_qa,
        "excerptSnippet": excerpt_snippet,
    }


def build_starter_prompts(
    board_name_en: str,
    grade: int,
    subject: str,
    subject_slug: str,
    chapters: List[Dict[str, Any]],
    misconceptions: List[Dict[str, str]],
) -> List[str]:
    ch1 = chapters[0]["title"] if len(chapters) >= 1 else subject
    ch2 = chapters[1]["title"] if len(chapters) >= 2 else ch1
    ch_last = chapters[-1]["title"] if len(chapters) >= 3 else ch2
    trap_check = misconceptions[0]["checkPrompt"] if misconceptions else f"Test me on the trickiest concept in {ch1}."

    if subject_slug == "tamil":
        return [
            f"வகுப்பு {grade} ({board_name_en}) '{ch1}' பாடத்தின் மையக் கருத்தையும் முக்கிய வினாக்களையும் எளிமையாக விளக்குங்கள்.",
            f"'{ch2}' பாடத்தில் வரும் இலக்கணக் குறிப்புகளையும் மயங்கொலி / வல்லினம் மிகும் இடங்களையும் சோதிக்க ஒரு சிறு வினா கேளுங்கள்.",
            f"தேர்வு மதிப்பெண் வழிகாட்டிப்படி '{ch_last}' பாடத்தில் 5 மதிப்பெண் விடையை எப்படி அமைப்பது?",
            f"இலக்கணப் பிழைத் தடுப்பு: {trap_check}",
        ]

    return [
        f"Guide me step-by-step through Class {grade} {subject} — '{ch1}' using Socratic questions (don't give away the final answer first!).",
        f"Quiz me on a common Class {grade} {subject} trap: {trap_check}",
        f"How do I score full step-marking credit on '{ch2}' under the {board_name_en} exam rubric?",
        f"Give me one realistic exam-style problem from '{ch_last}' and check my reasoning as I solve it.",
    ]


# ---------------------------------------------------------------------------
# 9. MAIN BUILDER
# ---------------------------------------------------------------------------
def main() -> None:
    catalog_path = BOARDS_DIR / "catalog.json"
    if not catalog_path.exists():
        raise FileNotFoundError(f"Missing {catalog_path}")
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))

    # Clean/prepare output directories
    BRAINS_DIR.mkdir(parents=True, exist_ok=True)
    # Remove any stale brain JSONs in owned BRAINS_DIR before regenerating
    for old_file in BRAINS_DIR.rglob("*.json"):
        old_file.unlink()

    chairs_registry: Dict[str, Dict[str, Any]] = {}
    guru_chair_counts: Dict[str, int] = {g["id"]: 0 for g in CANONICAL_GURUS}
    board_summaries: List[Dict[str, Any]] = []

    total_chapters_indexed = 0
    total_bytes = 0
    merged_duplicate_count = 0

    for board_id in BOARD_IDS:
        board_path = BOARDS_DIR / f"{board_id}.json"
        if not board_path.exists():
            raise FileNotFoundError(f"Missing board JSON: {board_path}")
        board = json.loads(board_path.read_text(encoding="utf-8"))

        board_name_en = board["nameEn"]
        board_name_ta = board["nameTa"]
        board_out_dir = BRAINS_DIR / board_id
        board_out_dir.mkdir(parents=True, exist_ok=True)

        board_chair_count = 0
        board_chapter_count = 0

        for cls in board.get("classes", []):
            grade = int(cls["classNum"])
            if grade not in TARGET_GRADES:
                continue

            # Merge duplicate subjects by normalized slug (e.g., TN Class 10 Social_Science -> Social Science)
            merged_subjects: Dict[str, Dict[str, Any]] = {}
            slug_order: List[str] = []

            for sub in cls.get("subjects", []):
                raw_name = sub["subject"]
                raw_slug = sub.get("slug") or re.sub(r"[^a-z0-9]+", "-", raw_name.lower()).strip("-")
                # Normalize underscores just in case
                slug = raw_slug.replace("_", "-").lower()

                if slug not in merged_subjects:
                    slug_order.append(slug)
                    canonical_name = CANONICAL_SUBJECT_DISPLAY.get(slug, raw_name.replace("_", " "))
                    merged_subjects[slug] = {
                        "subject": canonical_name,
                        "subjectSlug": slug,
                        "textbook": clean_text(sub.get("textbook", "")),
                        "rawChapters": list(sub.get("chapters", [])),
                    }
                else:
                    merged_duplicate_count += 1
                    entry = merged_subjects[slug]
                    # Prefer richer textbook label
                    tb = clean_text(sub.get("textbook", ""))
                    if len(tb) > len(entry["textbook"]):
                        entry["textbook"] = tb
                    # Append non-duplicate chapters (preserving distinct chapters like History + Geography)
                    existing_titles = {clean_text(c.get("title", "")).lower() for c in entry["rawChapters"]}
                    for ch in sub.get("chapters", []):
                        ctitle = clean_text(ch.get("title", "")).lower()
                        if ctitle not in existing_titles:
                            entry["rawChapters"].append(ch)
                            existing_titles.add(ctitle)

            for slug in slug_order:
                sub_entry = merged_subjects[slug]
                subject_name = sub_entry["subject"]
                textbook = sub_entry["textbook"]

                if slug not in SUBJECT_GURU_MAP:
                    raise ValueError(f"Unmapped subject slug {slug!r} ({subject_name}) in {board_id} Class {grade}")

                guru_id, co_guru_id = SUBJECT_GURU_MAP[slug]
                guru_meta = GURU_BY_ID[guru_id]
                mind_type = guru_meta["mindType"]
                lora_adapter = guru_meta["loraAdapter"]
                tools = list(guru_meta["tools"])

                chair_id = f"{board_id}:c{grade}:{slug}"
                chair_prefix = f"{board_id}-c{grade}-{slug}"

                compacted_chapters: List[Dict[str, Any]] = []
                for idx, raw_ch in enumerate(sub_entry["rawChapters"], start=1):
                    compacted_chapters.append(compact_chapter(raw_ch, idx, chair_prefix))

                misconceptions = get_misconceptions(slug, grade)
                glossary = GLOSSARY_BY_SUBJECT.get(slug, GLOSSARY_BY_SUBJECT["science"])
                rubric = build_board_exam_rubric(board_id, grade, slug)
                pedagogy = build_pedagogy_protocol(mind_type, grade, subject_name, guru_id, co_guru_id)
                starters = build_starter_prompts(
                    board_name_en=board_name_en,
                    grade=grade,
                    subject=subject_name,
                    subject_slug=slug,
                    chapters=compacted_chapters,
                    misconceptions=misconceptions,
                )

                brain_pack: Dict[str, Any] = {
                    "version": "1.0.0",
                    "chairId": chair_id,
                    "boardId": board_id,
                    "boardNameEn": board_name_en,
                    "boardNameTa": board_name_ta,
                    "grade": grade,
                    "gradeBand": grade_band(grade),
                    "subject": subject_name,
                    "subjectSlug": slug,
                    "textbook": textbook,
                    "guruId": guru_id,
                    "coGuruId": co_guru_id,
                    "mindType": mind_type,
                    "loraAdapter": lora_adapter,
                    "tools": tools,
                    "boardExamRubric": rubric,
                    "pedagogyProtocol": pedagogy,
                    "misconceptions": misconceptions,
                    "glossary": glossary,
                    "chapters": compacted_chapters,
                    "starterPrompts": starters,
                }

                brain_rel_path = f"data/gurus/brains/{board_id}/c{grade}_{slug}.json"
                brain_abs_path = REPO_ROOT / brain_rel_path

                # Write compact UTF-8 JSON (fast browser fetch, readable keys)
                payload = json.dumps(brain_pack, ensure_ascii=False, separators=(",", ":"))
                brain_abs_path.write_text(payload, encoding="utf-8")
                file_bytes = len(payload.encode("utf-8"))
                total_bytes += file_bytes

                chairs_registry[chair_id] = {
                    "boardId": board_id,
                    "boardNameEn": board_name_en,
                    "boardNameTa": board_name_ta,
                    "grade": grade,
                    "subject": subject_name,
                    "subjectSlug": slug,
                    "guruId": guru_id,
                    "coGuruId": co_guru_id,
                    "mindType": mind_type,
                    "chapterCount": len(compacted_chapters),
                    "brainFile": brain_rel_path,
                }

                guru_chair_counts[guru_id] += 1
                board_chair_count += 1
                board_chapter_count += len(compacted_chapters)
                total_chapters_indexed += len(compacted_chapters)

        board_summaries.append(
            {
                "id": board_id,
                "nameEn": board_name_en,
                "nameTa": board_name_ta,
                "region": board.get("region", ""),
                "grades": TARGET_GRADES,
                "chairCount": board_chair_count,
                "chapterCount": board_chapter_count,
            }
        )

    # Enrich gurus list with chair counts
    gurus_out: List[Dict[str, Any]] = []
    for g in CANONICAL_GURUS:
        entry = dict(g)
        entry["chairCount"] = guru_chair_counts[g["id"]]
        gurus_out.append(entry)

    rishi_count = sum(1 for g in CANONICAL_GURUS if g["category"] == "rishi")
    matha_count = sum(1 for g in CANONICAL_GURUS if g["category"] == "matha")

    # Build registry.json (compute size including registry.json itself)
    registry_path = GURUS_DIR / "registry.json"
    registry: Dict[str, Any] = {
        "version": "1.0.0",
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sourceCatalogVersion": catalog.get("version", ""),
        "supportedLanguages": SUPPORTED_LANGUAGES,
        "boards": board_summaries,
        "gurus": gurus_out,
        "chairs": chairs_registry,
        "stats": {
            "totalGurus": len(CANONICAL_GURUS),
            "rishiCount": rishi_count,
            "mathaCount": matha_count,
            "totalBoards": len(board_summaries),
            "totalChairs": len(chairs_registry),
            "totalChaptersIndexed": total_chapters_indexed,
            "mergedDuplicateSubjects": merged_duplicate_count,
            "totalSizeKb": 0.0,
        },
    }

    # First pass serialize to measure registry.json bytes accurately
    reg_payload = json.dumps(registry, ensure_ascii=False, indent=2)
    reg_bytes = len(reg_payload.encode("utf-8"))
    registry["stats"]["totalSizeKb"] = round((total_bytes + reg_bytes) / 1024.0, 2)
    reg_payload = json.dumps(registry, ensure_ascii=False, indent=2)
    registry_path.write_text(reg_payload, encoding="utf-8")

    # Final verification pass: parse every generated JSON file
    verified_files = 0
    min_kb = float("inf")
    max_kb = 0.0
    max_file = ""
    for p in sorted(GURUS_DIR.rglob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        assert isinstance(data, dict)
        verified_files += 1
        if p != registry_path:
            kb = p.stat().st_size / 1024.0
            if kb < min_kb:
                min_kb = kb
            if kb > max_kb:
                max_kb = kb
                max_file = str(p.relative_to(REPO_ROOT))

    actual_total_kb = sum(p.stat().st_size for p in GURUS_DIR.rglob("*.json")) / 1024.0

    print("=== Guru Brain Pack Build Complete ===")
    print(f"Gurus: {len(CANONICAL_GURUS)} ({rishi_count} Rishis + {matha_count} Annai Saptha Mathar)")
    print(f"Boards: {len(board_summaries)} | Grades: 6–12")
    print(f"Chairs generated: {len(chairs_registry)} (merged duplicates: {merged_duplicate_count})")
    print(f"Chapters indexed: {total_chapters_indexed}")
    print(f"Verified JSON files: {verified_files} (1 registry + {verified_files - 1} brain packs)")
    print(f"Brain pack size range: {min_kb:.1f} KB – {max_kb:.1f} KB (largest: {max_file})")
    print(f"Total data/gurus/ size: {actual_total_kb:.1f} KB ({actual_total_kb / 1024.0:.2f} MB)")


if __name__ == "__main__":
    main()
