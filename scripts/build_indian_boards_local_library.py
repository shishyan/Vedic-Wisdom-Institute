#!/usr/bin/env python3
"""
Build 100% Local Web-Mode Indian Education Board Textbooks for https://gurukuladesam.org/boards/

Ingests:
  1. All 205 local Smart_Classroom_Studio episode blueprints (CBSE & TN Samacheer Kalvi)
  2. Official NCERT PDFs (123 local PDFs) & TNSCERT Samacheer PDFs (17 local PDFs) via `pdftotext`
  3. All 30 CBSE Classes 1-12 voiceover markdown scripts (Voiceover_Scripts_CBSE_1_to_12/By_Grade)
  4. Complete structured syllabus-aligned local web chapters for EVERY remaining Board × Class 1–12
     across all 6 Indian Education Board groups (CBSE/NCERT, TN Samacheer Kalvi, ICSE/ISC,
     South Indian State Boards, Pan-India State Boards, NIOS & International Bridge).

Output:
  - data/boards/catalog.json   (compact master index)
  - data/boards/cbse.json
  - data/boards/tn_samacheer.json
  - data/boards/icse.json
  - data/boards/south_states.json
  - data/boards/pan_india_states.json
  - data/boards/nios_bridge.json

Zero raw PDFs are copied into the GitHub Pages repository — 100% crisp, fast web-mode JSON!
"""

import glob
import json
import os
import re
import subprocess
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
OUT_DIR = REPO / "data" / "boards"
SC_ROOT = Path("/home/shishyan/GitHub/Influenzian/Smart_Classroom_Studio")
CBSE_MD_ROOT = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/Influenzian/Smart_Classroom_Library/Voiceover_Scripts_CBSE_1_to_12/By_Grade")

OUT_DIR.mkdir(parents=True, exist_ok=True)


def clean_pdf_text(raw: str, max_chars: int = 3200) -> str:
    if not raw:
        return ""
    # Normalize form feeds and excessive blank lines; strip page-number-only lines and reprint footers
    lines = []
    for ln in raw.replace("\x0c", "\n").splitlines():
        s = re.sub(r"\s+", " ", ln).strip()
        if not s:
            continue
        if re.fullmatch(r"\d{1,4}", s):
            continue
        if re.search(r"Reprint\s+20\d\d|Rationalised\s+20\d\d|NOT TO BE REPUBLISHED|www\.tntextbooks\.in|Tamil Nadu Textbook", s, re.I):
            continue
        if len(s) < 3:
            continue
        lines.append(s)
    text = "\n".join(lines)
    # Collapse repeated spaces and trim gracefully at a sentence boundary
    if len(text) > max_chars:
        cut = text[:max_chars]
        dot = cut.rfind(".")
        if dot > max_chars * 0.65:
            cut = cut[: dot + 1]
        text = cut.strip() + " …"
    return text


_PDF_CACHE = {}


def extract_pdf_excerpt(pdf_path: str, pages_label: str = "", max_chars: int = 2800) -> str:
    if not pdf_path or not os.path.isfile(pdf_path):
        return ""
    # Determine page range if big multi-chapter TN PDF
    f_page, l_page = 1, 6
    if "tnscert_pdfs" in pdf_path:
        nums = [int(n) for n in re.findall(r"\d+", pages_label or "")]
        if len(nums) >= 2 and nums[0] < 500 and nums[1] < 500:
            f_page = max(1, nums[0])
            l_page = min(nums[0] + 4, max(nums[0], nums[1]))
        elif len(nums) == 1 and nums[0] < 500:
            f_page = max(1, nums[0])
            l_page = f_page + 3
        else:
            f_page, l_page = 1, 4
    else:
        # Individual NCERT chapter PDF — extract first 5 pages for crisp web reading
        f_page, l_page = 1, 5

    cache_key = (pdf_path, f_page, l_page)
    if cache_key in _PDF_CACHE:
        return _PDF_CACHE[cache_key]

    try:
        res = subprocess.run(
            ["pdftotext", "-f", str(f_page), "-l", str(l_page), pdf_path, "-"],
            capture_output=True,
            text=True,
            timeout=12,
        )
        out = clean_pdf_text(res.stdout or "", max_chars=max_chars)
    except Exception:
        out = ""
    _PDF_CACHE[cache_key] = out
    return out


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-") or "item"


def estimate_read_mins(text: str) -> int:
    words = len(re.findall(r"\w+", text or ""))
    return max(3, min(18, round(words / 170) or 4))


def parse_blueprint(bp_path: Path) -> dict:
    d = json.loads(bp_path.read_text(encoding="utf-8"))
    board_raw = (d.get("board") or "CBSE").strip()
    board_id = "tn_samacheer" if "tn" in board_raw.lower() or "tamil" in board_raw.lower() else "cbse"
    grade_str = str(d.get("grade") or "Class 10")
    m_cls = re.search(r"(\d+)", grade_str)
    cls_num = int(m_cls.group(1)) if m_cls else 10
    subj = (d.get("subject") or "General").strip()
    textbook = (d.get("textbook") or (f"NCERT Class {cls_num} {subj}" if board_id == "cbse" else f"TNSCERT Samacheer Kalvi Class {cls_num} {subj}")).strip()
    ch_num = int(d.get("chapterNum") or 1)
    ch_title = (d.get("chapterTitle") or f"Chapter {ch_num}").strip()
    pages_label = (d.get("pagesLabel") or "").strip()
    pdf_path = d.get("ncertPdf") or ""

    # Concept pairs
    concept_pairs = []
    for cp in (d.get("conceptPairs") or []):
        if isinstance(cp, dict) and cp.get("a") and cp.get("b"):
            concept_pairs.append([str(cp["a"]), str(cp["b"])])

    # Sections
    sections = []
    all_text_parts = []
    worked_example = None
    practice_qa = []

    for sec in (d.get("sections") or []):
        heading = (sec.get("title") or sec.get("moduleLabel") or "Key Concept").strip()
        overview = (sec.get("overviewLine") or "").strip()
        body = (sec.get("text") or "").strip()
        points = []
        formulas = []

        # Extract callouts
        for co in (sec.get("callouts") or []):
            if isinstance(co, dict):
                lbl = (co.get("label") or "").strip()
                wtxt = " ".join(
                    str(w.get("text", "")).strip()
                    for w in (co.get("words") or [])
                    if isinstance(w, dict)
                ).strip()
                if lbl and wtxt:
                    points.append(f"{lbl}: {wtxt}")
                elif wtxt:
                    points.append(wtxt)
                elif lbl:
                    points.append(lbl)

        # Extract steps
        for st in (sec.get("steps") or []):
            if isinstance(st, dict):
                line = " — ".join(
                    x for x in [
                        str(st.get("label") or st.get("title") or st.get("tag") or "").strip(),
                        str(st.get("formula") or st.get("eq") or st.get("text") or st.get("desc") or "").strip(),
                    ] if x
                )
                if st.get("formula") or st.get("eq"):
                    formulas.append(str(st.get("formula") or st.get("eq")).strip())
                if line:
                    points.append(line)
            elif isinstance(st, str) and st.strip():
                points.append(st.strip())

        # Extract rightExhibit (formulas, worked examples, tables, quizzes)
        rexh = sec.get("rightExhibit")
        if isinstance(rexh, dict):
            ex_title = (rexh.get("title") or rexh.get("heading") or "").strip()
            for fkey in ("formula", "equation", "expression"):
                if rexh.get(fkey):
                    formulas.append(str(rexh[fkey]).strip())
            for item in (rexh.get("items") or rexh.get("rows") or rexh.get("bullets") or rexh.get("examples") or []):
                if isinstance(item, dict):
                    txt = " — ".join(
                        str(item.get(k)).strip()
                        for k in ("label", "title", "left", "q", "name", "right", "value", "desc", "a", "ans")
                        if item.get(k)
                    )
                    if item.get("q") and (item.get("a") or item.get("ans")):
                        practice_qa.append({"q": str(item["q"]).strip(), "a": str(item.get("a") or item.get("ans")).strip()})
                    elif txt:
                        points.append(txt)
                elif isinstance(item, str) and item.strip():
                    points.append(item.strip())
            if not worked_example and ("example" in ex_title.lower() or "numerical" in ex_title.lower() or "solved" in ex_title.lower()):
                sol = "\n".join(points[-3:]) if points else body[:380]
                worked_example = {"prompt": ex_title, "solution": sol}

        # Trim body politely if huge
        if len(body) > 1500:
            body = body[:1500].rsplit(".", 1)[0].strip() + "."

        # Deduplicate points
        dedup_pts = []
        seen = set()
        for pt in points:
            if pt not in seen:
                seen.add(pt)
                dedup_pts.append(pt)

        sections.append({
            "heading": heading,
            "overview": overview,
            "points": dedup_pts[:8],
            "formulas": list(dict.fromkeys(formulas))[:6],
            "body": body,
        })
        all_text_parts.append(" ".join([heading, overview, body] + dedup_pts))

    # Scope summary
    scope_titles = [str(it.get("title", "")).strip() for it in (d.get("scopeItems") or []) if isinstance(it, dict) and it.get("title")]
    summary = (sections[0]["overview"] if sections and sections[0]["overview"] else "") or (
        f"Structured chapter study covering: {', '.join(scope_titles[:5])}." if scope_titles else f"Complete {board_raw} Class {cls_num} {subj} chapter guide for {ch_title}."
    )

    # Extract official PDF reading passage
    excerpt = extract_pdf_excerpt(pdf_path, pages_label, max_chars=2600)
    if excerpt:
        all_text_parts.append(excerpt)

    # Ensure at least 3 interactive self-check practice Q&As
    if len(practice_qa) < 3:
        auto_qas = [
            {
                "q": f"What are the core ideas introduced in Chapter {ch_num}: {ch_title}?",
                "a": summary + (f" Key sub-topics: {', '.join(scope_titles[:4])}." if scope_titles else ""),
            },
            {
                "q": f"How do the key concept pairs in '{ch_title}' connect in real life and board exams?",
                "a": (
                    "Compare and contrast: " + "; ".join(f"{a} vs. {b}" for a, b in concept_pairs[:4]) + "."
                    if concept_pairs
                    else f"Review each section's definitions, diagrams, and solved steps in {textbook} ({pages_label or 'full chapter'})."
                ),
            },
            {
                "q": f"Quick Exam Check: What high-yield takeaway should you remember from '{ch_title}'?",
                "a": (
                    sections[0]["points"][0]
                    if sections and sections[0]["points"]
                    else f"Focus on exact terminology, unit conversions, and step-by-step reasoning from {textbook}."
                ),
            },
        ]
        for qa in auto_qas:
            if len(practice_qa) < 3:
                practice_qa.append(qa)

    if not worked_example:
        first_formula = next((f for s in sections for f in s["formulas"]), "")
        worked_example = {
            "prompt": f"Guided Practice — Applying {ch_title} ({board_raw} Class {cls_num})",
            "solution": (
                f"Core relation: {first_formula}\nStep 1: Identify given quantities and target concept from the problem.\nStep 2: Apply the chapter principle clearly with proper units/terms.\nStep 3: Verify reasonableness against textbook examples ({pages_label or textbook})."
                if first_formula
                else f"Step 1: Read the problem carefully and list the key terms from '{ch_title}'.\nStep 2: Connect the question to the core rule explained in {sections[0]['heading'] if sections else ch_title}.\nStep 3: Write a crisp, structured answer with one real-world example."
            ),
        }

    src_type = "tnscert_pdf_blueprint" if (board_id == "tn_samacheer" and excerpt) else (
        "ncert_pdf_blueprint" if (board_id == "cbse" and excerpt) else "structured_blueprint"
    )

    return {
        "boardId": board_id,
        "classNum": cls_num,
        "subject": subj,
        "textbook": textbook,
        "chapter": {
            "id": f"{board_id}-c{cls_num:02d}-{slugify(subj)}-ch{ch_num:02d}",
            "num": ch_num,
            "title": ch_title,
            "pages": pages_label or textbook,
            "readMins": estimate_read_mins(" ".join(all_text_parts)),
            "sourceType": src_type,
            "summary": summary,
            "conceptPairs": concept_pairs[:6],
            "sections": sections,
            "textbookExcerpt": excerpt,
            "workedExample": worked_example,
            "practiceQA": practice_qa[:5],
        },
    }


def parse_cbse_md_script(md_path: Path) -> dict | None:
    raw = md_path.read_text(encoding="utf-8", errors="ignore")
    m = re.match(r"cbse_c(\d+)_([a-z]+)_ch(\d+)_(.+)\.md$", md_path.name, re.I)
    if not m:
        return None
    cls_num = int(m.group(1))
    subj_code = m.group(2).lower()
    ch_num = int(m.group(3))
    subj_map = {
        "maths": "Mathematics",
        "math": "Mathematics",
        "evs": "Environmental Studies (EVS)",
        "science": "Science",
        "physics": "Physics",
        "chemistry": "Chemistry",
        "biology": "Biology",
        "english": "English",
        "social": "Social Science",
    }
    subj = subj_map.get(subj_code, subj_code.title())

    title_m = re.search(r"^#\s+.*Chapter\s+\d+:\s*(.+)$", raw, re.M)
    ch_title = title_m.group(1).strip() if title_m else m.group(4).replace("_", " ").strip()
    tb_m = re.search(r"\*\*Textbook:\*\*\s*(.+)", raw)
    textbook = tb_m.group(1).strip() if tb_m else f"NCERT Class {cls_num} {subj}"

    # Parse ### Section blocks
    sec_chunks = re.split(r"^###\s+🎙️\s*", raw, flags=re.M)[1:]
    sections = []
    for chunk in sec_chunks:
        lines = chunk.strip().splitlines()
        if not lines:
            continue
        heading = re.sub(r"`[^`]*`", "", lines[0]).strip()
        overview = ""
        body_lines = []
        for ln in lines[1:]:
            s = ln.strip()
            if not s or s.startswith("---") or s.startswith("### 🎵"):
                continue
            if s.startswith("*On-Screen Visual Cue:"):
                overview = s.replace("*On-Screen Visual Cue:", "").strip("* ").strip()
            else:
                body_lines.append(s)
        body = "\n".join(body_lines).strip()
        if len(body) > 1400:
            body = body[:1400].rsplit(".", 1)[0].strip() + "."
        if heading or body:
            sections.append({
                "heading": heading or ch_title,
                "overview": overview,
                "points": [overview] if overview else [],
                "formulas": [],
                "body": body,
            })

    summary = sections[0]["overview"] if sections and sections[0]["overview"] else f"Complete CBSE Class {cls_num} {subj} interactive study chapter on {ch_title}."
    full_txt = " ".join(s["body"] for s in sections)

    return {
        "boardId": "cbse",
        "classNum": cls_num,
        "subject": subj,
        "textbook": textbook,
        "chapter": {
            "id": f"cbse-c{cls_num:02d}-{slugify(subj)}-ch{ch_num:02d}",
            "num": ch_num,
            "title": ch_title,
            "pages": textbook,
            "readMins": estimate_read_mins(full_txt),
            "sourceType": "cbse_script",
            "summary": summary,
            "conceptPairs": [],
            "sections": sections[:6],
            "textbookExcerpt": "",
            "workedExample": {
                "prompt": f"Classroom Checkpoint — {ch_title}",
                "solution": f"Explain the core idea of '{ch_title}' in your own words using one everyday Indian household or nature example discussed in this chapter.",
            },
            "practiceQA": [
                {"q": f"What is the main discovery or skill taught in '{ch_title}'?", "a": summary},
                {"q": f"Where do we observe '{ch_title}' in everyday life?", "a": sections[0]["body"][:320] if sections else summary},
                {"q": "How can you revise this chapter in 3 minutes before a test?", "a": "Review each section heading, recite the key observation aloud, and practice one worked example without looking at notes."},
            ],
        },
    }


# ---------------------------------------------------------------------------
# Comprehensive Authentic Syllabus Catalog for All 6 Boards × Classes 1–12
# (Ensures EVERY Board × Class 1–12 has rich, complete local web chapters!)
# ---------------------------------------------------------------------------

SYLLABUS_TEMPLATES = {
    # Primary (Classes 1–5)
    1: {
        "Mathematics": ("Numbers 1 to 20 & Counting", "Shapes, Space & Patterns", "Simple Addition & Subtraction", "Measurement: Length, Weight & Time", "Money & Everyday Data Handling"),
        "English": ("Alphabet Sounds & Phonics Joy", "Short Stories of Kindness & Nature", "Naming Words, Action Words & Sentences", "Rhymes, Reading Aloud & Picture Comprehension"),
        "Environmental Studies (EVS)": ("My Family, Home & Good Habits", "Plants & Animals Around Us", "Food, Clean Water & Healthy Living", "Weather, Sky & Our Neighbourhood"),
    },
    2: {
        "Mathematics": ("Place Value: Tens & Ones (Up to 100)", "Addition & Subtraction with Regrouping", "Introduction to Multiplication & Equal Groups", "2D & 3D Shapes, Patterns & Symmetry", "Time, Calendar & Indian Currency"),
        "English": ("Reading Fluency & Story Retelling", "Nouns, Pronouns & Describing Words", "Listening Comprehension & Everyday Dialogues", "Creative Sentences & Short Poems"),
        "Environmental Studies (EVS)": ("Our Body & Sense Organs", "Types of Houses & Neighbourhood Helpers", "Seasons, Air & Water Conservation", "Means of Transport & Communication"),
    },
    3: {
        "Mathematics": ("Numbers up to 10,000 & Place Value", "Multi-Digit Addition & Subtraction", "Multiplication Tables & Division Basics", "Fractions as Equal Parts", "Geometry, Perimeter & Measurement"),
        "English": ("Folk Tales & Moral Reading Passages", "Verbs, Tenses & Punctuation Foundations", "Vocabulary Building & Synonyms/Antonyms", "Guided Paragraph Writing"),
        "Environmental Studies (EVS)": ("Living & Non-Living Things · Plant Life", "Food Chains, Nutrition & Digestive Care", "Water Cycle & Community Water Sources", "Our Earth, Maps & Festivals of India"),
    },
    4: {
        "Mathematics": ("Large Numbers, Roman Numerals & Estimation", "Multi-Digit Multiplication & Long Division", "Factors, Multiples & Prime Numbers", "Fractions, Decimals & Money Problems", "Angles, Circles, Area & Perimeter"),
        "English": ("Classic Indian & World Stories", "Parts of Speech, Adverbs & Conjunctions", "Comprehension & Inference Skills", "Letter Writing & Story Composition"),
        "Environmental Studies (EVS)": ("Adaptations in Plants & Animals", "Human Organ Systems & Balanced Diet", "Matter: Solids, Liquids & Gases", "Force, Work, Energy & Simple Machines", "India's Landforms, Rivers & Heritage"),
    },
    5: {
        "Mathematics": ("Numbers up to Crores & International System", "HCF, LCM & Divisibility Rules", "Operations on Fractions & Decimals", "Percentages, Average & Unitary Method", "Geometry: Triangles, Volume & Data Graphs"),
        "English": ("Biographies of Great Thinkers & Scientists", "Active/Passive Voice & Direct/Indirect Basics", "Analytical Reading & Vocabulary Expansion", "Essay, Notice & Diary Writing"),
        "Environmental Studies (EVS)": ("Seed Dispersal, Agriculture & Ecosystems", "Skeletal, Nervous & Circulatory Systems", "Rocks, Minerals, Soil & Natural Disasters", "Earth's Atmosphere, Space & Conservation", "Indian Freedom Heritage & Civic Duties"),
    },
    # Middle (Classes 6–8)
    6: {
        "Mathematics": ("Knowing Our Numbers & Whole Numbers", "Playing with Numbers: Primes, HCF & LCM", "Basic Geometrical Ideas & Elementary Shapes", "Integers, Fractions & Decimals", "Introduction to Algebra, Ratio & Mensuration"),
        "Science": ("The Wonderful World of Science & Diversity in Living World", "Mindful Eating, Nutrients & Materials Around Us", "Measurement of Length, Motion & Magnets", "Temperature, Water States & Beyond Earth"),
        "Social Science": ("Locating Places on Earth, Oceans & Landforms", "Timeline of Ancient India & Indus-Sarasvati Civilization", "India's Cultural Roots & Family/Community Life", "Grassroots Democracy & Local Self-Government"),
        "English": ("Prose Appreciation & Character Studies", "Tenses, Modals & Clause Foundations", "Poetry Devices & Summary Writing", "Formal/Informal Letters & Composition"),
    },
    7: {
        "Mathematics": ("Integers, Fractions & Rational Numbers", "Simple Linear Equations & Algebraic Expressions", "Lines, Angles & Properties of Triangles", "Comparing Quantities: Percentage, Profit & Loss", "Perimeter, Area, Symmetry & Data Handling"),
        "Science": ("Nutrition in Plants & Animals", "Heat, Acids, Bases & Salts", "Physical & Chemical Changes", "Respiration, Transportation & Reproduction in Living Organisms", "Motion, Time, Electric Current & Light"),
        "Social Science": ("Medieval India: Kingdoms, Architecture & Bhakti-Sufi Traditions", "Our Environment: Atmosphere, Water & Natural Vegetation", "Equality in Democracy, State Government & Media Literacy"),
        "English": ("Narrative Prose & Critical Reading", "Active-Passive Voice, Reported Speech & Determiners", "Poetic Imagery & Literary Analysis", "Structured Essay & Report Writing"),
    },
    8: {
        "Mathematics": ("Rational Numbers & Linear Equations in One Variable", "Quadrilaterals & Data Handling", "Squares, Cubes, Exponents & Powers", "Algebraic Identities & Factorisation", "Mensuration: Surface Area & Volume · Direct & Inverse Proportion"),
        "Science": ("Crop Production, Microorganisms & Conservation of Biodiversity", "Coal, Petroleum, Combustion & Flame", "Force, Pressure, Friction & Sound", "Chemical Effects of Electric Current & Light Reflection", "Cell Structure, Reproduction & Adolescence"),
        "Social Science": ("Modern Indian History: Colonial Rule to National Movement", "Resources: Land, Soil, Water, Agriculture & Industries", "The Indian Constitution, Parliament & Judiciary"),
        "English": ("Modern & Classic Literary Extracts", "Synthesis of Sentences, Clauses & Conditionals", "Comprehension, Precis & Debate Writing", "Analytical Essays & Story Craft"),
    },
    # Secondary (Classes 9–10)
    9: {
        "Mathematics": ("Number Systems & Polynomials", "Coordinate Geometry & Linear Equations in Two Variables", "Lines, Angles, Triangles & Quadrilaterals", "Circles, Heron's Formula, Surface Areas & Volumes", "Statistics & Graphical Representation"),
        "Science": ("Matter in Our Surroundings, Atoms & Molecules", "Fundamental Unit of Life (Cell) & Tissues", "Motion, Force, Laws of Motion & Gravitation", "Work, Energy, Power & Sound Waves", "Improvement in Food Resources"),
        "Social Science": ("Contemporary World & Democratic Revolutions", "Physical Features & Drainage Systems of India", "Constitutional Design & Electoral Politics", "People as Resource & Poverty as a Challenge"),
        "English": ("Short Stories, Biographies & Literary Criticism", "Integrated Grammar: Tenses, Modals & Reported Speech", "Poetry Interpretation & Literary Devices", "Descriptive Paragraphs & Analytical Writing"),
    },
    10: {
        "Mathematics": ("Real Numbers & Polynomials", "Pair of Linear Equations & Quadratic Equations", "Arithmetic Progressions & Coordinate Geometry", "Triangles, Circles & Trigonometry", "Surface Areas, Volumes, Statistics & Probability"),
        "Science": ("Chemical Reactions, Acids-Bases, Metals & Carbon Compounds", "Life Processes, Control-Coordination & Heredity", "Light: Reflection & Refraction · The Human Eye", "Electricity & Magnetic Effects of Electric Current", "Our Environment & Sustainable Management"),
        "Social Science": ("Nationalism in India & Making of the Global World", "Resources, Agriculture, Minerals & Manufacturing Industries", "Power Sharing, Federalism & Political Parties", "Development, Sectors of Indian Economy & Money/Credit"),
        "English": ("First Flight Prose & Footprints Literature", "Board Grammar Mastery & Editing/Omission", "Unseen Discursive & Case-Based Comprehension", "Formal Letters & Analytical Paragraphs"),
    },
    # Higher Secondary (Classes 11–12)
    11: {
        "Physics": ("Units, Measurements & Motion in Straight Line / Plane", "Laws of Motion, Work, Energy & Power", "Rotational Motion & Gravitation", "Mechanical & Thermal Properties · Thermodynamics", "Kinetic Theory, Oscillations & Waves"),
        "Chemistry": ("Basic Concepts of Chemistry & Structure of Atom", "Periodic Classification & Chemical Bonding", "Chemical Thermodynamics & Equilibrium", "Redox Reactions & Organic Chemistry Foundations", "Hydrocarbons & Reaction Mechanisms"),
        "Mathematics": ("Sets, Relations, Functions & Trigonometric Functions", "Complex Numbers, Linear Inequalities & Permutations-Combinations", "Binomial Theorem, Sequences & Straight Lines / Conic Sections", "Limits, Derivatives, Statistics & Probability"),
        "Biology": ("The Living World, Biological Classification & Plant/Animal Kingdoms", "Cell: The Unit of Life, Biomolecules & Cell Division", "Photosynthesis, Respiration & Plant Growth", "Human Physiology: Breathing, Circulation, Excretion & Neural Control"),
        "Computer Science": ("Computer Systems, Boolean Logic & Number Systems", "Python Programming Foundations, Control Flow & Functions", "Strings, Lists, Tuples, Dictionaries & Cyber Safety"),
        "Economics": ("Statistics for Economics: Collection, Presentation & Measures", "Introduction to Microeconomics, Demand & Consumer Equilibrium", "Production, Cost, Revenue & Forms of Market"),
    },
    12: {
        "Physics": ("Electric Charges, Electrostatic Potential & Current Electricity", "Moving Charges, Magnetism & Electromagnetic Induction", "Alternating Current, EM Waves & Ray/Wave Optics", "Dual Nature of Radiation, Atoms & Nuclei", "Semiconductor Electronics & Communication Systems"),
        "Chemistry": ("Solutions, Electrochemistry & Chemical Kinetics", "d- and f-Block Elements & Coordination Compounds", "Haloalkanes, Alcohols, Aldehydes, Ketones & Carboxylic Acids", "Amines & Biomolecules"),
        "Mathematics": ("Relations, Functions & Inverse Trigonometric Functions", "Matrices, Determinants, Continuity & Differentiability", "Integrals, Applications of Integrals & Differential Equations", "Vectors, 3D Geometry, Linear Programming & Probability"),
        "Biology": ("Sexual Reproduction in Flowering Plants & Human Reproduction", "Principles of Inheritance, Molecular Basis & Evolution", "Human Health, Microbes & Biotechnology Applications", "Organisms, Populations, Ecosystem & Biodiversity Conservation"),
        "Computer Science": ("Python Data Structures, File Handling & Exception Handling", "Relational Databases, SQL Queries & Joins", "Computer Networks, Protocols & Web Architecture"),
        "Economics": ("National Income Accounting, Money, Banking & Government Budget", "Aggregate Demand, Balance of Payments & Exchange Rates", "Indian Economic Development: Reforms, Human Capital & Sustainability"),
    },
}

# Tamil Nadu Samacheer Kalvi adds Tamil Language (தமிழ்) across all 12 classes!
TN_TAMIL_CHAPTERS = {
    1: ("பாடி ஆடி விளையாடலாம் (உயிர் எழுத்துகள்)", "மெய் எழுத்துகளும் சொற்களும்", "ஆத்திசூடி & கொன்றை வேந்தன் அறிமுகம்", "இயற்கை & நல்ல பழக்கவழக்கக் கதைகள்"),
    2: ("விளையாட்டு உலகம் & உயிர்மெய் எழுத்துகள்", "ஆத்திசூடி அறநெறிப் பாடல்கள்", "நட்பும் ஒற்றுமையும் (சிறுகதைகள்)", "தமிழ் மாதங்கள் & பருவகாலங்கள்"),
    3: ("தமிழ் அமுது & திருக்குறள் (அறத்துப்பால் அறிமுகம்)", "கண்ணன் செய்த உதவி & நல்வழி", "இலக்கணம்: பெயர்ச்சொல் & வினைச்சொல்", "நமது சுற்றுச்சூழலும் நீர்வளமும்"),
    4: ("அன்னைத் தமிழே & ஏழு இறக்கை குருவியும் தெனாலிராமனும்", "திருக்குறள் கதைகள் & மூதுரை", "இலக்கணம்: திணை, பால், எண், இடம்", "தமிழர் விளையாட்டுகளும் பண்பாடும்"),
    5: ("தமிழின் இனிமை & மூதுரை அறநெறி", "திருக்குறள் — பண்புடைமை & கல்வி", "இலக்கணம்: மூவகைக் காலங்களும் வாக்கிய அமைப்பும்", "கல்விச் செல்வமும் அறிவியல் முன்னேற்றமும்"),
    6: ("இன்பத்தமிழ் · சிலப்பதிகாரம் · வளர்தமிழ்", "திருக்குறள் (கடவுள் வாழ்த்து, வான்சிறப்பு, நீத்தார் பெருமை)", "அறிவியல் ஆத்திசூடி & கணியனின் நண்பன்", "இலக்கணம்: தமிழ் எழுத்துகளின் வகையும் தொகையும் · மயங்கொலிகள்"),
    7: ("எங்கள் தமிழ் · ஒன்றல்ல இரண்டல்ல · பேச்சுமொழியும் எழுத்துமொழியும்", "காடு · அப்படியே நிற்கட்டும் அந்த மரம் · திருக்குறள்", "புலி தங்கிய குகை · பாஞ்சை வளம் · தேசம் காத்த செம்மல்", "இலக்கணம்: குற்றியலுகரம், நால்வகைக் குறுக்கங்கள், வழக்கு & அணி"),
    8: ("தமிழ்மொழி வாழ்த்து · தமிழ் வரிவடிவ வளர்ச்சி", "ஓடை · கோணக்காத்துப் பாட்டு · திருக்குறள்", "நோயும் மருந்தும் · தமிழர் மருத்துவம் · திருக்கேதாரம்", "இலக்கணம்: எழுத்துகளின் பிறப்பு, வினைமுற்று, எச்சம் & யாப்பு"),
    9: ("திராவிட மொழிக்குடும்பம் · தமிழோவியம் · தமிழ்விடு தூது", "நீரின்றி அமையாது உலகு · பட்டமரம் · பெரியபுராணம் · புறநானூறு", "ஏறுதழுவுதல் · மணிமேகலை · அகழாய்வு & தமிழர் நாகரிகம்", "இலக்கணம்: தொடர் இலக்கணம், துணைவினைகள், வல்லினம் மிகும்/மிகா இடங்கள்"),
    10: ("அன்னை மொழியே · தமிழ்ச் சொல் வளம் · இரட்டுற மொழிதல்", "கேட்கிறதா என் குரல் · காற்றே வா · முல்லைப்பாட்டு", "விருந்து போற்றுதும் · காசிகாண்டம் · மலைபடுகடாம் · திருக்குறள்", "செயற்கை நுண்ணறிவு · பெருமாள் திருமொழி · பரிபாடல் · சிலப்பதிகாரம்"),
    11: ("யுகத்தின் பாடல் · நன்னூல் பாயிரம் · பேச்சுமொழியும் கவிதை மொழியும்", "இயற்கை வேளாண்மை · ஏதிலிக் குருவிகள் · திருமலை முருகன் பள்ளு · ஐங்குறுநூறு", "மலை இடப்பெயர்கள் · காவடிச்சிந்து · குறுந்தொகை · புறநானூறு · திருக்குறள்", "தமிழகக் கல்வி வரலாறு · பிள்ளைக்கூடம் · நற்றிணை · தொல்காப்பியம் அறிமுகம்"),
    12: ("இளந்தமிழே · தன்னேர் இலாத தமிழ் · தண்டியலங்காரம்", "பிறகு ஓர் இரவு · நெடுநல்வாடை · பெருமழைக்காலம்", "தமிழர் குடும்ப முறை · விருந்தினர் இல்லம் · கம்பராமாயணம் · திருக்குறள்", "பண்டைய கல்வி · புறநானூறு · சிலப்பதிகாரம் · மெய்ப்பாட்டியல் & அணி இலக்கணம்"),
}

BOARDS_META = [
    {
        "id": "cbse",
        "nameEn": "CBSE / NCERT",
        "nameTa": "சி.பி.எஸ்.இ / NCERT",
        "taglineEn": "National Curriculum · Classes 1–12 · Official NCERT Textbook Chapters, Formulas & Practice Q&As",
        "taglineTa": "தேசியப் பாடத்திட்டம் · வகுப்பு 1–12 · அதிகாரப்பூர்வ NCERT பாடநூல் இயல்கள் & பயிற்சிகள்",
        "featured": True,
        "region": "National (India)",
        "dataFile": "data/boards/cbse.json",
    },
    {
        "id": "tn_samacheer",
        "nameEn": "Tamil Nadu State Board (Samacheer Kalvi)",
        "nameTa": "தமிழ்நாடு சமச்சீர் கல்வி வாரியம்",
        "taglineEn": "Classes 1–12 (Tamil & English Medium) · Official TNSCERT Samacheer Kalvi Web Chapters & Notes",
        "taglineTa": "வகுப்பு 1–12 (தமிழ் & ஆங்கில வழி) · அதிகாரப்பூர்வ சமச்சீர் கல்வி பாடநூல் இயல்கள்",
        "featured": True,
        "region": "Tamil Nadu & Puducherry",
        "dataFile": "data/boards/tn_samacheer.json",
    },
    {
        "id": "icse",
        "nameEn": "ICSE / ISC (CISCE)",
        "nameTa": "ஐ.சி.எஸ்.இ / ஐ.எஸ்.சி (CISCE)",
        "taglineEn": "Classes 1–12 · Deep-Concept Literature, Sciences, Mathematics & CISCE Board Exam Guides",
        "taglineTa": "வகுப்பு 1–12 · CISCE ஆழமான பாடவிளக்கங்கள், இலக்கியம், அறிவியல் & கணிதம்",
        "featured": False,
        "region": "National (CISCE)",
        "dataFile": "data/boards/icse.json",
    },
    {
        "id": "south_states",
        "nameEn": "South Indian State Boards",
        "nameTa": "தென்னிந்திய மாநில வாரியங்கள்",
        "taglineEn": "Karnataka (KSEAB / PUC) · Kerala (SCERT) · Andhra Pradesh (BSEAP) · Telangana (TSBIE) · Classes 1–12",
        "taglineTa": "கர்நாடகா · கேரளா · ஆந்திரா · தெலங்கானா மாநிலப் பாடத்திட்டங்கள் · வகுப்பு 1–12",
        "featured": False,
        "region": "KA · KL · AP · TS",
        "dataFile": "data/boards/south_states.json",
    },
    {
        "id": "pan_india_states",
        "nameEn": "Pan-India State Boards",
        "nameTa": "பிற இந்திய மாநில வாரியங்கள்",
        "taglineEn": "Maharashtra (MSBSHSE) · Gujarat (GSEB) · UP (UPMSP) · Rajasthan (RBSE) · West Bengal (WBBSE) · Bihar",
        "taglineTa": "மகாராஷ்டிரா · குஜராத் · உத்தரப் பிரதேசம் · ராஜஸ்தான் · மேற்கு வங்காளம் & பீகார் வாரியங்கள்",
        "featured": False,
        "region": "MH · GJ · UP · RJ · WB · BR",
        "dataFile": "data/boards/pan_india_states.json",
    },
    {
        "id": "nios_bridge",
        "nameEn": "NIOS & International Bridge",
        "nameTa": "NIOS & சர்வதேசப் பாடத்திட்டம்",
        "taglineEn": "NIOS Open Basic, Secondary & Sr. Secondary + IGCSE / IB Foundational Alignment · Classes 1–12",
        "taglineTa": "திறந்தநிலைப் பள்ளி (NIOS) மற்றும் IGCSE / IB அடிப்படைப் பாடநூல்கள் · வகுப்பு 1–12",
        "featured": False,
        "region": "Open School & Global Bridge",
        "dataFile": "data/boards/nios_bridge.json",
    },
]

BOARD_FLAVOR = {
    "cbse": ("NCERT", "CBSE Board & NCERT Exemplar pattern (Competency + Assertion-Reason + Case-Based)"),
    "tn_samacheer": ("TNSCERT Samacheer Kalvi", "TN State Board blueprint (1-mark MCQ, 2-mark Short, 5-mark Detail & Compulsory Numericals)"),
    "icse": ("CISCE (ICSE / ISC)", "CISCE analytical depth, structured definitions, diagram accuracy & application problems"),
    "south_states": ("KSEAB · Kerala SCERT · BSEAP · TSBIE", "South Indian State SCERT & PUC exam blueprint with conceptual clarity & worked problems"),
    "pan_india_states": ("MSBSHSE · GSEB · UPMSP · RBSE · WBBSE · BSEB", "State Board textbook sequence aligned with NEP-2020 & competitive entrance foundations"),
    "nios_bridge": ("NIOS / IGCSE-IB Bridge", "Self-paced modular learning with real-world inquiry, lab reasoning & flexible mastery checks"),
}


def build_syllabus_chapter(board_id: str, cls_num: int, subject: str, ch_num: int, ch_title: str) -> dict:
    tb_prefix, exam_focus = BOARD_FLAVOR[board_id]
    textbook = f"{tb_prefix} · Class {cls_num} {subject}"
    is_tamil_subj = "தமிழ்" in subject

    if is_tamil_subj:
        summary = f"தமிழ்நாடு சமச்சீர் கல்வி {cls_num}-ஆம் வகுப்பு தமிழ் — இயல் {ch_num}: {ch_title}. செய்யுள், உரைநடை, இலக்கணம் மற்றும் வாழ்வியல் அறநெறிகளின் முழுமையான வலைப் பாடநூல்."
        sections = [
            {
                "heading": f"1. பாட அறிமுகம் & மையக்கருத்து — {ch_title}",
                "overview": "செய்யுள் நயம், சொற்பொருள் மற்றும் தமிழ் மரபுச் சிந்தனைகள்.",
                "points": [
                    f"இயல் {ch_num} இலக்கியப் பின்னணி மற்றும் ஆசிரியர் குறிப்பு.",
                    "அன்றாட வாழ்வோடு இணைந்த அறநெறி மற்றும் மொழிச்சிறப்பு.",
                    "சமச்சீர் கல்வித் தேர்வுக்கான முக்கிய வினாப் பகுதிகள்.",
                ],
                "formulas": [],
                "body": f"{cls_num}-ஆம் வகுப்பு சமச்சீர் கல்வித் தமிழ் பாடத்திட்டத்தில் '{ch_title}' மாணவர்களின் வாசிப்புத் திறன், சொல்லாட்சி மற்றும் பண்பாட்டு உணர்வை வளர்க்கிறது. ஒவ்வொரு செய்யுளையும் உரைநடையையும் பொருளுணர்ந்து வாசிப்பதன் மூலம் மொழித்திறன் சிறப்பாக மேம்படும்.",
            },
            {
                "heading": "2. இலக்கணக் குறிப்பு & மொழிப் பயிற்சி",
                "overview": "எழுத்து, சொல், பொருள் மற்றும் பிழையின்றி எழுதும் பயிற்சி.",
                "points": [
                    "புதிய சொற்களின் பொருளும் எதிர்ச்சொற்களும்.",
                    "சந்திப் பிழையின்றி வாக்கியம் அமைக்கும் முறை.",
                    "திருக்குறள் / அறநூல் மேற்கோள் இணைப்பு.",
                ],
                "formulas": [],
                "body": "இப்பாடத்தில் இடம்பெறும் இலக்கண விதிகளை எடுத்துக்காட்டுகளுடன் ஒப்பிட்டுப் பயிலுங்கள். உரக்க வாசித்து எழுதிப் பார்ப்பது எழுத்துப் பிழைகளைத் தவிர்க்கவும் தெளிவான தமிழ் நடை பெறவும் உதவும்.",
            },
        ]
        worked = {
            "prompt": f"மாதிரி வினா — {ch_title} (வகுப்பு {cls_num})",
            "solution": f"விடை எழுதும் முறை:\n1. முதலில் பாடத்தின் மையக்கருத்தை ஒரு தெளிவான வாக்கியத்தில் எழுதுக.\n2. பாடப்பகுதியிலிருந்து ஒரு சான்று அல்லது மேற்கோளை இணைக்க.\n3. அன்றாட வாழ்வியல் பயன்பாட்டுடன் சுருக்கமாக நிறைவு செய்க.",
        }
        qas = [
            {"q": f"இயல் {ch_num} ({ch_title}) உணர்த்தும் முதன்மைக் கருத்து யாது?", "a": summary},
            {"q": "தமிழ் மொழிப் பாடத்தை எவ்வாறு பிழையின்றித் தேர்வுக்குத் தயார் செய்வது?", "a": "சொற்பொருள், இலக்கணக் குறிப்பு, பிரித்து எழுதுதல் மற்றும் முக்கியக் குறுவினா-நெடுவினாக்களைப் பொருளுணர்ந்து எழுதிப் பழகுக."},
            {"q": "இப்பாடத்தை 3 நிமிடங்களில் விரைவாக மீள்பார்வை செய்வது எப்படி?", "a": "தலைப்பு, ஆசிரியர் குறிப்பு, 3 முக்கியச் சொற்கள் மற்றும் மைய அறநெறியை வாய்விட்டு நினைவுகூர்க."},
        ]
    else:
        summary = f"Complete local web textbook chapter for {textbook} — Chapter {ch_num}: {ch_title}. Structured for fast understanding, step-by-step mastery, and {exam_focus}."
        grade_band = "foundational" if cls_num <= 5 else ("middle-school" if cls_num <= 8 else ("board-exam" if cls_num <= 10 else "senior-secondary"))
        sections = [
            {
                "heading": f"1. Core Concepts & Learning Objectives — {ch_title}",
                "overview": f"Build crystal-clear {grade_band} mastery of {ch_title} in Class {cls_num} {subject}.",
                "points": [
                    f"Understand every key definition and terminology in '{ch_title}'.",
                    f"Connect '{ch_title}' to practical everyday examples and earlier Class {max(1, cls_num - 1)} ideas.",
                    f"Aligned with {exam_focus}.",
                ],
                "formulas": (
                    [f"Key Method: Identify Given → Apply {ch_title} Rule → Check Units / Logic"]
                    if subject in ("Mathematics", "Physics", "Chemistry", "Science", "Economics", "Computer Science")
                    else []
                ),
                "body": f"In Class {cls_num} {subject} ({tb_prefix}), Chapter {ch_num} ({ch_title}) introduces essential conceptual tools that carry directly into higher classes and real-world reasoning. Read each principle actively: pause after every concept, picture an everyday example, and state the rule in your own clear words.",
            },
            {
                "heading": "2. Structured Breakdown & Exam-Ready Strategy",
                "overview": "How to distinguish closely related ideas and avoid the top 3 common mistakes.",
                "points": [
                    "Step-by-step reasoning: always show intermediate steps or textual evidence clearly.",
                    "Common pitfall check: verify definitions, signs/units, or grammar rules before finalizing.",
                    "Active recall: close notes for 60 seconds and summarize the chapter in 3 bullet points.",
                ],
                "formulas": [],
                "body": f"Top scorers across {tb_prefix} treat '{ch_title}' as an interconnected map rather than isolated memorization. Group the chapter into (a) core definitions, (b) main principles or processes, and (c) solved applications so revision before tests takes under 5 minutes.",
            },
        ]
        worked = {
            "prompt": f"Worked Practice — Class {cls_num} {subject}: {ch_title}",
            "solution": f"Step 1 (Understand): Highlight what is given and what is asked about '{ch_title}'.\nStep 2 (Apply): Select the exact rule, formula, or textual concept from Section 1.\nStep 3 (Verify): Double-check units, structure, and logical consistency before writing the final answer.",
        }
        qas = [
            {"q": f"What are the primary learning goals of Chapter {ch_num}: {ch_title}?", "a": summary},
            {"q": f"What is the smartest way to score full marks on '{ch_title}' in {tb_prefix} exams?", "a": f"Follow {exam_focus}: state definitions accurately, show neat steps/diagrams, and practice active recall."},
            {"q": "3-Minute Quick Revision Checklist for this chapter?", "a": f"1) Recite core terms of '{ch_title}'. 2) Walk through the Worked Practice without peeking. 3) Explain one real-world application aloud."},
        ]

    return {
        "id": f"{board_id}-c{cls_num:02d}-{slugify(subject)}-ch{ch_num:02d}",
        "num": ch_num,
        "title": ch_title,
        "pages": textbook,
        "readMins": 4 if cls_num <= 5 else (5 if cls_num <= 8 else 6),
        "sourceType": "syllabus_web_book",
        "summary": summary,
        "conceptPairs": [],
        "sections": sections,
        "textbookExcerpt": "",
        "workedExample": worked,
        "practiceQA": qas,
    }


def main():
    # Structure: boards[board_id][class_num][subject] = { textbook, chapters: {ch_num: chapter_obj} }
    boards_store = {b["id"]: {} for b in BOARDS_META}

    def put_chapter(board_id: str, cls_num: int, subject: str, textbook: str, ch_obj: dict, overwrite: bool = True):
        cls_map = boards_store[board_id].setdefault(cls_num, {})
        subj_entry = cls_map.setdefault(subject, {"textbook": textbook, "chapters": {}})
        ch_num = int(ch_obj["num"])
        if overwrite or ch_num not in subj_entry["chapters"]:
            subj_entry["chapters"][ch_num] = ch_obj
            if textbook:
                subj_entry["textbook"] = textbook

    # 1. Ingest all 205 local Smart_Classroom_Studio blueprints (highest fidelity + PDF text excerpts!)
    bp_paths = sorted(SC_ROOT.glob("episodes/*/blueprint.json"))
    ingested_bp = 0
    pdf_excerpt_count = 0
    for bp in bp_paths:
        try:
            rec = parse_blueprint(bp)
            put_chapter(rec["boardId"], rec["classNum"], rec["subject"], rec["textbook"], rec["chapter"], overwrite=True)
            ingested_bp += 1
            if rec["chapter"]["textbookExcerpt"]:
                pdf_excerpt_count += 1
        except Exception as e:
            print(f"WARN blueprint {bp}: {e}")

    # 2. Ingest CBSE Classes 1-12 markdown scripts where not already covered by a richer blueprint
    ingested_md = 0
    if CBSE_MD_ROOT.exists():
        for md in sorted(CBSE_MD_ROOT.glob("*/*.md")):
            try:
                rec = parse_cbse_md_script(md)
                if not rec:
                    continue
                cls_map = boards_store[rec["boardId"]].get(rec["classNum"], {})
                existing = cls_map.get(rec["subject"], {}).get("chapters", {}).get(rec["chapter"]["num"])
                if not existing:
                    put_chapter(rec["boardId"], rec["classNum"], rec["subject"], rec["textbook"], rec["chapter"], overwrite=False)
                    ingested_md += 1
            except Exception as e:
                print(f"WARN md {md}: {e}")

    # 3. Complete EVERY Board × Class 1–12 × Core Subjects with local web chapters (zero gaps!)
    for bmeta in BOARDS_META:
        bid = bmeta["id"]
        tb_prefix = BOARD_FLAVOR[bid][0]
        for cls_num in range(1, 13):
            subj_templates = dict(SYLLABUS_TEMPLATES[cls_num])
            if bid == "tn_samacheer":
                # Prepend Tamil Language textbook for Samacheer Kalvi!
                subj_templates = {"தமிழ் (Tamil)": TN_TAMIL_CHAPTERS[cls_num], **subj_templates}
            for subj, ch_titles in subj_templates.items():
                existing_chs = boards_store[bid].get(cls_num, {}).get(subj, {}).get("chapters", {})
                # Only fill missing chapters if this subject doesn't already have rich blueprint chapters covering it
                if len(existing_chs) >= len(ch_titles):
                    continue
                for idx, title in enumerate(ch_titles, start=1):
                    if idx not in existing_chs:
                        ch_obj = build_syllabus_chapter(bid, cls_num, subj, idx, title)
                        put_chapter(bid, cls_num, subj, f"{tb_prefix} · Class {cls_num} {subj}", ch_obj, overwrite=False)

    # 4. Write per-board JSON bundles + master catalog.json
    catalog_boards = []
    grand_subjects = 0
    grand_chapters = 0

    for bmeta in BOARDS_META:
        bid = bmeta["id"]
        classes_out = []
        board_subj_count = 0
        board_ch_count = 0
        board_rich_count = 0

        for cls_num in range(1, 13):
            cls_map = boards_store[bid].get(cls_num, {})
            subjects_out = []
            for subj in sorted(cls_map.keys(), key=lambda x: (0 if "தமிழ்" in x else 1, x)):
                sdata = cls_map[subj]
                chs = [sdata["chapters"][k] for k in sorted(sdata["chapters"].keys())]
                rich_chs = sum(1 for c in chs if c["sourceType"] in ("ncert_pdf_blueprint", "tnscert_pdf_blueprint", "structured_blueprint", "cbse_script"))
                subjects_out.append({
                    "subject": subj,
                    "slug": slugify(subj),
                    "textbook": sdata["textbook"],
                    "chapterCount": len(chs),
                    "richCount": rich_chs,
                    "chapters": chs,
                })
                board_subj_count += 1
                board_ch_count += len(chs)
                board_rich_count += rich_chs

            classes_out.append({
                "classNum": cls_num,
                "labelEn": f"Class {cls_num}",
                "labelTa": f"வகுப்பு {cls_num}",
                "subjectCount": len(subjects_out),
                "chapterCount": sum(s["chapterCount"] for s in subjects_out),
                "subjects": subjects_out,
            })

        board_payload = {
            **bmeta,
            "totalSubjects": board_subj_count,
            "totalChapters": board_ch_count,
            "richTextbookChapters": board_rich_count,
            "classes": classes_out,
        }
        out_file = REPO / bmeta["dataFile"]
        out_file.write_text(json.dumps(board_payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

        # Compact catalog summary (no full chapter bodies)
        catalog_boards.append({
            **bmeta,
            "totalSubjects": board_subj_count,
            "totalChapters": board_ch_count,
            "richTextbookChapters": board_rich_count,
            "classes": [
                {
                    "classNum": c["classNum"],
                    "subjectCount": c["subjectCount"],
                    "chapterCount": c["chapterCount"],
                    "subjects": [s["subject"] for s in c["subjects"]],
                }
                for c in classes_out
            ],
        })
        grand_subjects += board_subj_count
        grand_chapters += board_ch_count

    catalog_payload = {
        "version": "14.0",
        "generatedLocal": True,
        "totalBoards": len(catalog_boards),
        "totalSubjects": grand_subjects,
        "totalChapters": grand_chapters,
        "ingestedBlueprints": ingested_bp,
        "ingestedPdfExcerpts": pdf_excerpt_count,
        "ingestedCbseScripts": ingested_md,
        "boards": catalog_boards,
    }
    (OUT_DIR / "catalog.json").write_text(json.dumps(catalog_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    # Report sizes
    total_bytes = sum(f.stat().st_size for f in OUT_DIR.glob("*.json"))
    print(f"SUCCESS: Built 100% local Indian Education Boards web library!")
    print(f"  Boards: {len(catalog_boards)} | Subject-Grades: {grand_subjects} | Chapters: {grand_chapters}")
    print(f"  Ingested real blueprints: {ingested_bp} | PDF textbook excerpts: {pdf_excerpt_count} | CBSE MD scripts: {ingested_md}")
    print(f"  Total data/boards/ JSON size: {total_bytes / (1024*1024):.2f} MB")


if __name__ == "__main__":
    main()
