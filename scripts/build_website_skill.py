#!/usr/bin/env python3
"""Compile the entire Vedic Wisdom Institute (gurukuladesam.org) website into a
grounded book-to-skill Agent Skill (gkd-skill-vedic-wisdom-institute-site) + llms.txt.

Reads all 98 HTML pages + data/*.json deterministically so any AI agent (local WebLLM,
zero-model retriever, or external agent) can answer any question about gurukuladesam.org
accurately without a frontier model.
"""
import json
import os
import re
import shutil
from datetime import date
from pathlib import Path

SITE_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = SITE_ROOT / "data"
SKILL_SLUG = "gkd-skill-vedic-wisdom-institute-site"
TODAY = date.today().isoformat()

DESTINATIONS = [
    SITE_ROOT / "skill",
    Path("/home/shishyan/.gemini/config/skills") / SKILL_SLUG,
    Path("/home/shishyan/GitHub/gurukuladesam-ai-agents/skills") / SKILL_SLUG,
]


def clean_text(s):
    return re.sub(r"\s+", " ", str(s or "")).strip()


HIDDEN_BOOK_SLUGS = {
    "vedic-wisdom-series-1", "vedic-wisdom-series-2", "vedic-wisdom-series-3",
    "vedic-wisdom-series-4", "vedic-wisdom-series-5", "vedic-wisdom-series-6",
    "vedic-wisdom-series-7", "vedic-wisdom-series-8", "vedic-wisdom-series-9",
    "vedic-wisdom-series-10", "vedic-wisdom-series-11", "vedic-wisdom-series-12",
    "dharmic-counseling-series-1", "indian-language-bridge-series-1",
    "indian-language-bridge-series-2", "karmic-genie-humantics-series-1",
    "dhammapada-way-of-buddha", "comparative-metaphysics-series-1",
    "comparative-metaphysics-series-2",
}


def scan_html_pages():
    pages = []
    for p in sorted(SITE_ROOT.rglob("*.html")):
        if ".git" in p.parts or "skill" in p.parts or "notebooks" in p.parts or "pdf" in p.parts or "comparative" in p.parts:
            continue
        if len(p.parts) >= 2 and p.parts[0] == "books" and p.parts[1] in HIDDEN_BOOK_SLUGS:
            continue
        rel = p.relative_to(SITE_ROOT).as_posix()
        url_path = "/" if rel == "index.html" else "/" + rel.replace("index.html", "")
        raw = p.read_text(encoding="utf-8", errors="ignore")
        tm = re.search(r"<title>(.*?)</title>", raw, re.I | re.S)
        title = clean_text(re.sub(r"<[^>]+>", "", tm.group(1))) if tm else url_path
        dm = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)["\']', raw, re.I)
        desc = clean_text(dm.group(1)) if dm else ""
        h1m = re.search(r"<h1[^>]*>(.*?)</h1>", raw, re.I | re.S)
        h1 = clean_text(re.sub(r"<[^>]+>", " ", h1m.group(1)))[:140] if h1m else ""
        pages.append({"path": url_path, "rel": rel, "title": title, "desc": desc, "h1": h1})
    return pages


def build_skill():
    academy = json.loads((DATA_DIR / "academy_levels.json").read_text(encoding="utf-8"))
    catalog = json.loads((DATA_DIR / "catalog.json").read_text(encoding="utf-8"))
    certs = json.loads((DATA_DIR / "certification_tracks.json").read_text(encoding="utf-8"))
    courses_data = json.loads((DATA_DIR / "character_courses.json").read_text(encoding="utf-8"))
    pages = scan_html_pages()

    books = catalog.get("books", [])
    def _num_key(b):
        k = str(b.get("key") or b.get("id") or "").replace("book", "")
        return int(k) if k.isdigit() else -1

    k12_books = [b for b in books if str(b.get("id", "")).startswith(("bookA", "bookB", "bookC")) or (1 <= _num_key(b) <= 15)]
    sacred_lives_books = [b for b in books if 99 <= _num_key(b) <= 206]
    univ_books = [b for b in books if b not in k12_books and b not in sacred_lives_books]
    atlas_count = len(list((SITE_ROOT / "assets" / "diagrams" / "scroll_atlas").glob("book_*.jpg"))) if (SITE_ROOT / "assets" / "diagrams" / "scroll_atlas").exists() else 0
    infographic_files = list((DATA_DIR / "chapter_infographics").glob("book_*.json")) if (DATA_DIR / "chapter_infographics").exists() else []
    infographic_count = 0
    for _f in infographic_files:
        try:
            _d = json.loads(_f.read_text(encoding="utf-8"))
            infographic_count += len(_d.get("chapters", _d)) if isinstance(_d, dict) else len(_d)
        except Exception:
            pass

    courses = courses_data.get("courses", [])
    courses_1 = courses[:20]
    courses_2 = courses[20:]

    # Load brief metadata from counseling/*.json
    counseling_meta = {}
    cdir = DATA_DIR / "counseling"
    if cdir.exists():
        for cf in sorted(cdir.glob("*.json")):
            try:
                cd = json.loads(cf.read_text(encoding="utf-8"))
                cid = cd.get("id") or cf.stem
                counseling_meta[cid] = cd
            except Exception:
                pass

    chapters = {}

    # Chapter 1: Mission, Portals & Policies
    ch1 = [
        "# Chapter 1: Mission, Portals, Policies & Platform Architecture",
        "",
        "## Core Idea",
        f"Vedic Wisdom Institute (by Guru Kula Desam, live at `https://gurukuladesam.org`) is a {academy.get('total_maturation_years', 'multi-year')} holistic Vedic education, textbook, and counseling ecosystem with {len(pages)} live pages, {catalog.get('total_books', len(books))} textbooks ({catalog.get('total_lessons', '?')} lessons), {len(courses)} life-coaching & addiction-recovery mini-books, and 11 livelihood certification tracks.",
        "",
        "## Frameworks Introduced",
        f"- **Authority & Vision**: {clean_text(academy.get('authority_statement_en', ''))}",
        f"- **Guru Dakshina & Free Access Policy**: {clean_text(academy.get('guru_dakshina_policy_en', 'Open free learning with voluntary Guru Dakshina support.'))}",
        f"- **Multilingual 4-Language Library**: {', '.join(academy.get('languages_roadmap', ['English', 'Tamil', 'Telugu', 'Hindi']))} — all {len(books)} books have 4-language (`TA`/`EN`/`HI`/`TE`) covers, titles, and `.json.gz` prose overlays.",
        "",
        "## Core Portals & Role Views",
        "- **Home (`/`)**: Unified landing page with 8 Grand Library wooden shelf wings, level finder, and overview of School, College, University, Sacred Lives, and Counseling tracks.",
        "- **108 Sacred Lives Encyclopedia (`/sacred-lives/`)**: Dedicated interactive pavilion for Books `99–206` (Adi Shankara, Maha Periyava, Vallalar, Agastya, Bhrigu, Bharathiyar, Avvaiyar, Thiruvalluvar, Sekkizhar, Nakkeerar, Rishis, Siddhars, 4+ Mathas, 14 Manus, Bhaktas & World Luminaries) with 6-Wave filtering, 4-language live search, Web Reader, Illuminated Scroll Atlases, and Color/B&W PDFs.",
        "- **School (`/school/`)**, **College (`/college/`)**, **University (`/university/`)**, **Academy (`/academy/`)**: Stage-specific portals from Pre-KG through PhD.",
        "- **Levels (`/levels/`)**: Interactive maturation ladder across all academy stages.",
        f"- **Books Library (`/books/`)** & **Web Reader (`/reader/`)** & **PDF Library (`/pdf/`)**: All {len(books)} structured Vedic textbooks ({atlas_count} Illuminated Scroll Atlases, {infographic_count} AntV infographics) readable online in 4 languages or downloadable as Color/B&W PDFs.",
        "- **40 Character & Counseling Courses (`/courses/`)**: 1–3 month self-paced mini-books covering student focus, emotional mastery, addiction recovery, and family harmony.",
        "- **Classroom (`/classroom/`)**, **Study Plan (`/study-plan/`)**, **Assessment (`/assessment/`)**, **Enrollment (`/enroll/`)**: Guided study planning, child assessment, and free student registration.",
        "- **Role Portals**: Student Mode (`/student/`), Parent Mode (`/parent/`), Teacher Mode (`/teacher/`), Admin Mode (`/admin/`), My Learning (`/my-learning/`), and About (`/about/`).",
        "",
        "## Key Takeaways",
        "1. Direct learners first to `/assessment/` or `/levels/` to pick their appropriate age/maturation stage.",
        "2. Direct visitors seeking free enrollment to `/enroll/` and personalized schedules to `/study-plan/`.",
        "3. Direct visitors seeking AI counseling or classical Vedic mentorship to the built-in site AI assistant or `https://ai.gurukuladesam.org`.",
    ]
    chapters["ch01-mission-portals-and-navigation.md"] = "\n".join(ch1) + "\n"

    # Chapter 2: Academy Levels
    ch2 = [
        "# Chapter 2: Academy Levels, Age Stages & Certifications",
        "",
        "## Core Idea",
        "The institute organizes human development into progressive maturation levels spanning early childhood through doctoral Vedic research, paired with formal certifications.",
        "",
        "## Academy Levels",
    ]
    for lvl in academy.get("levels", []):
        num = lvl.get("level", "")
        name_en = clean_text(lvl.get("name_en") or lvl.get("title_en") or f"Level {num}")
        name_ta = clean_text(lvl.get("name_ta") or lvl.get("title_ta") or "")
        ages = clean_text(lvl.get("ages") or lvl.get("age_range") or "")
        slug = lvl.get("slug", "")
        focus = clean_text(lvl.get("focus_en") or lvl.get("summary_en") or lvl.get("description_en") or "")
        ch2.append(f"- **Level {num}: {name_en}** {f'({name_ta})' if name_ta else ''} {f'— Ages {ages}' if ages else ''} → `/levels/{slug}/`")
        if focus:
            ch2.append(f"  - Focus: {focus[:240]}")
    if academy.get("certifications"):
        ch2.append("\n## Institute Certifications")
        for c in academy["certifications"]:
            if isinstance(c, dict):
                ch2.append(f"- **{clean_text(c.get('name_en') or c.get('title_en') or c.get('name'))}**: {clean_text(c.get('summary_en') or c.get('description_en') or c.get('criteria_en') or '')[:200]}")
            else:
                ch2.append(f"- {clean_text(c)}")
    ch2 += [
        "",
        "## Key Takeaways",
        "1. Always match the learner's age and life stage to the exact `/levels/<slug>/` track before assigning textbooks.",
        "2. Progression combines scriptural study, daily character practice, and service.",
    ]
    chapters["ch02-academy-levels-and-maturation.md"] = "\n".join(ch2) + "\n"

    # Chapter 3: K-12 Textbooks
    ch3 = [
        "# Chapter 3: Preschool & K-12 Textbooks (Pre-KG through Grade 12)",
        "",
        "## Core Idea",
        f"The K-12 curriculum comprises {len(k12_books)} structured Vedic textbooks spanning Preschool (Grades A–C) through Grade 12, available as interactive web editions and printable Color/B&W PDFs.",
        "",
        "## Textbook Directory (Pre-KG to Grade 12)",
        "| Book ID | Title | Grade / Stage | Chapters | Lessons | URL |",
        "|---|---|---|---|---|---|",
    ]
    for b in k12_books:
        bid = b.get("id", "")
        slug = b.get("slug") or bid
        title = clean_text(b.get("title_en") or b.get("title") or b.get("title_ta") or bid)
        grade = clean_text(b.get("grade") or b.get("level") or b.get("stage") or "")
        ch_cnt = b.get("chapters_count") or b.get("chapters") or ""
        if isinstance(ch_cnt, list): ch_cnt = len(ch_cnt)
        les_cnt = b.get("lessons_count") or b.get("lessons") or ""
        if isinstance(les_cnt, list): les_cnt = len(les_cnt)
        url = f"/books/{slug}/"
        ch3.append(f"| `{bid}` | {title} | {grade} | {ch_cnt} | {les_cnt} | `{url}` |")
    ch3 += [
        "",
        "## Key Takeaways",
        "1. Preschool (`bookA`, `bookB`, `bookC`) focuses on foundational virtues, stories, and reverence; Grades 1–12 progressively introduce Tamil/Vedic ethics, epics, Yoga, and Upanishadic thinking.",
        "2. Every textbook can be read directly inside `/reader/` or browsed at `/books/<book-id>/`.",
    ]
    chapters["ch03-k12-preschool-to-grade12-books.md"] = "\n".join(ch3) + "\n"

    # Chapter 4: University UG/PG/PhD Textbooks
    ch4 = [
        "# Chapter 4: University Textbooks (Undergraduate, Postgraduate & Doctoral)",
        "",
        "## Core Idea",
        f"The University division provides {len(univ_books)} higher-studies textbooks covering advanced Indian philosophy, Vedanta, ethics, research methodology, and institutional Dharmic leadership.",
        "",
        "## Textbook Directory (UG, PG & PhD)",
        "| Book ID | Title | Stage / Track | Chapters | Lessons | URL |",
        "|---|---|---|---|---|---|",
    ]
    for b in univ_books:
        bid = b.get("id", "")
        slug = b.get("slug") or bid
        title = clean_text(b.get("title_en") or b.get("title") or b.get("title_ta") or bid)
        grade = clean_text(b.get("grade") or b.get("level") or b.get("stage") or "University")
        ch_cnt = b.get("chapters_count") or b.get("chapters") or ""
        if isinstance(ch_cnt, list): ch_cnt = len(ch_cnt)
        les_cnt = b.get("lessons_count") or b.get("lessons") or ""
        if isinstance(les_cnt, list): les_cnt = len(les_cnt)
        ch4.append(f"| `{bid}` | {title} | {grade} | {ch_cnt} | {les_cnt} | `/books/{slug}/` |")
    ch4 += [
        "",
        "## Key Takeaways",
        "1. Pair University textbooks (`/university/`) with our dedicated classical skills (`gkd-skill-brahma-sutras`, `gkd-skill-adi-shankaracharya`, `gkd-skill-yoga-vasishtha`) for deep academic study.",
    ]
    chapters["ch04-university-ug-pg-phd-books.md"] = "\n".join(ch4) + "\n"

    # Chapter 4B: 108 Sacred Lives & Complete Essence Encyclopedia (Books 99–206)
    ch4b = [
        "# Chapter 4B: 108 Sacred Lives & Complete Essence Encyclopedia (Books 99–206)",
        "",
        "## Core Idea",
        f"The **108 Sacred Lives Encyclopedia** (`/sacred-lives/`, Books `99–206`, {len(sacred_lives_books)} volumes × 7 chapters × 7 lessons = {len(sacred_lives_books) * 49:,} lessons) presents hybrid first-person Sacred Autobiographies + Complete Essence of All Works across 6 Waves: Tamil & Vedic Titans (Wave 1, `99–108`), Vedic Rishis & Brahmavadinis (Wave 2, `109–128`), 18+ Siddhars & Yogis (Wave 3, `129–148`), Sacred Mathas & Acharyas (Wave 4, `149–166`), 14 Manus & Dharmic Sovereigns (Wave 5, `167–182`), and Bhaktas, Alwars, Nayanmars & World Luminaries (Wave 6, `183–206`). Every volume includes 4-language (`TA`/`EN`/`HI`/`TE`) covers & `.json.gz` prose overlays, an Illuminated Scroll Atlas, 7 AntV Chapter Infographics, and Color POD + B&W Print PDFs.",
        "",
        "## Complete 108 Sacred Lives Directory",
        "| Key | Title (EN) | Title (TA) | Series / Wave | Book Guide URL | Web Reader URL |",
        "|---|---|---|---|---|---|",
    ]
    for b in sorted(sacred_lives_books, key=_num_key):
        k = b.get("key") or _num_key(b)
        slug = b.get("slug") or f"book{k}"
        t_en = clean_text(b.get("title_en") or b.get("title") or slug)
        t_ta = clean_text(b.get("title_ta") or "")
        ser = clean_text(b.get("series") or "Sacred Lives 108")
        ch4b.append(f"| `{k}` | {t_en} | {t_ta} | {ser} | `/books/{slug}/` | `/reader/?book={k}` |")
    ch4b += [
        "",
        "## Key Takeaways",
        "1. Direct any visitor asking about Adi Shankara, Maha Periyava, Vallalar, Agastya, Bhrigu, Bharathiyar, Avvaiyar, Thiruvalluvar, Sekkizhar, Nakkeerar, Rishis, Siddhars, Mathas, Manus, or great saints straight to `/sacred-lives/` or their exact `/books/<slug>/` & `/reader/?book=<key>` page.",
        "2. All 108 books support instant 4-language switching (`TA`/`EN`/`HI`/`TE`) inside `/reader/` and downloadable Color/B&W PDFs.",
    ]
    chapters["ch04b-sacred-lives-108-encyclopedia.md"] = "\n".join(ch4b) + "\n"

    # Chapters 5 & 6: 40 Counseling & Character Courses
    def format_courses_chapter(num, heading, intro, subset):
        lines = [
            f"# Chapter {num}: {heading}",
            "",
            "## Core Idea",
            intro,
            "",
            "## Courses & Counseling Mini-Books",
        ]
        for c in subset:
            cid = c.get("id") or c.get("slug") or ""
            cm = counseling_meta.get(cid, {})
            title_en = clean_text(c.get("title_en") or cm.get("book_title_en") or c.get("name_en") or cid)
            title_ta = clean_text(c.get("title_ta") or cm.get("book_title_ta") or "")
            dur = clean_text(c.get("duration_label_en") or cm.get("duration_label_en") or f"{c.get('duration_months', '')} months")
            aud = clean_text(c.get("audience_en") or c.get("category_en") or c.get("group") or "")
            sub = clean_text(c.get("summary_en") or c.get("subtitle_en") or cm.get("subtitle_en") or "")
            lines.append(f"- **{title_en}** {f'({title_ta})' if title_ta else ''} [{dur}{f' · {aud}' if aud else ''}] → `/courses/{cid}/`")
            if sub:
                lines.append(f"  - Scope: {sub[:220]}")
        lines += [
            "",
            "## Key Takeaways",
            "1. Match each learner's real-life challenge (exam stress, digital/gaming/substance habits, anger, parenting, marital tension) to the exact `/courses/<slug>/` mini-book.",
            "2. Pair counseling mini-books with the corresponding Counseling AI Avatar (`L1` Student Coach, `L2` Life Counseling, `L3` Addiction Recovery → `L4` Human Counselor).",
        ]
        return "\n".join(lines) + "\n"

    chapters["ch05-youth-and-student-counseling-courses.md"] = format_courses_chapter(
        5,
        "Character, Youth & Student Life-Coaching Mini-Books (Courses 1–20)",
        "The first 20 1–3 month Vedic mini-books address foundational virtues, study focus, exam anxiety, peer pressure, screen/gaming habits, and adolescent-parent bridges.",
        courses_1,
    )
    chapters["ch06-adult-addiction-and-family-counseling-courses.md"] = format_courses_chapter(
        6,
        "Adult, Addiction Recovery & Family Counseling Mini-Books (Courses 21–40)",
        "Courses 21–40 deliver structured 1–3 month Vedic recovery and household-harmony tracks covering substance/behavioral addictions, marital harmony, burnout, elderly care, and ethical wealth.",
        courses_2,
    )

    # Chapter 7: Certification Tracks
    ch7 = [
        "# Chapter 7: Practical Livelihood & Elective Certification Tracks",
        "",
        "## Core Idea",
        "Alongside spiritual and philosophical formation, Vedic Wisdom Institute offers 11 practical livelihood and skill tracks so graduates live with self-reliance and dharmic competence.",
        "",
        "## Certification & Elective Tracks",
    ]
    for t in certs.get("tracks", []):
        ch7.append(f"- **{clean_text(t.get('subject_en') or t.get('subject_ta'))}** ({clean_text(t.get('tier_ta'))} · {clean_text(t.get('status_ta'))})")
        if t.get("scope_ta"):
            ch7.append(f"  - Scope: {clean_text(t.get('scope_ta'))[:220]}")
    ch7 += [
        "",
        "## Key Takeaways",
        "1. Spiritual growth and worldly self-reliance (*Artha* grounded in *Dharma*) are taught together.",
    ]
    chapters["ch07-livelihood-and-certification-tracks.md"] = "\n".join(ch7) + "\n"

    # Chapter 8: Full Live Page URL Directory
    ch8 = [
        f"# Chapter 8: Complete {len(pages)}-Page Website URL Directory (`gurukuladesam.org`)",
        "",
        "## Core Idea",
        f"Exact URL-to-title map of all {len(pages)} live pages on `https://gurukuladesam.org` so any AI agent can link visitors directly to the right page without guessing URLs.",
        "",
        "## Complete Live Page Index",
        "| URL Path | Page Title |",
        "|---|---|",
    ]
    for pg in pages:
        ch8.append(f"| `{pg['path']}` | {pg['title'][:110]} |")
    chapters["ch08-site-directory-and-url-index.md"] = "\n".join(ch8) + "\n"

    # Master SKILL.md (< 4000 tokens)
    skill_md = f"""---
name: {SKILL_SLUG}
description: "Complete knowledge base and navigation skill for the Vedic Wisdom Institute website (https://gurukuladesam.org by Guru Kula Desam). Covers all {len(pages)} live pages, {len(books)} 4-language textbooks (Pre-KG through PhD + the {len(sacred_lives_books)}-Book Sacred Lives & Complete Essence Encyclopedia at /sacred-lives/), {atlas_count} Illuminated Scroll Atlases, {infographic_count} AntV visual infographics, {len(courses)} Vedic life-coaching & addiction-recovery mini-books, academy levels, portals, and 11 livelihood certification tracks. Use when answering any question about gurukuladesam.org without needing external AI search."
---

# Vedic Wisdom Institute (`gurukuladesam.org`) — Complete Website Skill
**Organization**: Guru Kula Desam | **Live Pages**: {len(pages)} | **Textbooks**: {len(books)} (incl. {len(sacred_lives_books)} Sacred Lives) | **Scroll Atlases**: {atlas_count} | **AntV Infographics**: {infographic_count} | **Counseling Courses**: {len(courses)} | **Generated**: {TODAY}

## How to Use This Skill
- Answer any visitor or student question about `gurukuladesam.org` directly from the chapters below, always giving exact clickable paths (e.g., `/sacred-lives/`, `/enroll/`, `/courses/<slug>/`, `/books/<slug>/`, `/reader/?book=<key>`, `/levels/<slug>/`).
- For deep scriptural or counseling questions, combine this website skill with the 14 Vedic & Counseling book skills (`gkd-counselor-l1..l3`, `gkd-vedic-l1..l3`, and the 8 classical masterwork skills).
- **Hard Safety Boundary**: For suicidal ideation, severe addiction withdrawal (seizures, delirium tremens, hallucinations), domestic violence, or acute medical crisis, immediately display the **Level 4 Human Counselor (Founder/Guru)** escalation + India Tele-MANAS (`14416`) / KIRAN (`1800-599-0019`) / Emergency (`112`).

---

## Core Website Frameworks & Routing Rules
- **Start Here / Unsure Where to Begin** → Direct to `/assessment/` (Child & Learner Assessment) or `/levels/` (Academy Maturation Ladder) or `/study-plan/`.
- **108 Sacred Lives & Complete Essence Encyclopedia (Books 99–206)** → Direct to `/sacred-lives/` for interactive 6-Wave filtering, 4-language live search, Web Reader (`/reader/?book=<key>`), Illuminated Scroll Atlases (`/books/<slug>/`), and Color/B&W PDFs (`ch04b`).
- **Free Enrollment & Access Policy** → Open free enrollment at `/enroll/` under voluntary Guru Dakshina principles (`ch01`).
- **K-12 Vedic Schooling (Pre-KG to Grade 12)** → Direct to `/school/`, `/books/` (`bookA`–`bookC`, `book1`–`book15`), and `/reader/` (`ch03`).
- **Higher Vedic Studies (UG, PG & PhD)** → Direct to `/college/`, `/university/`, and `/books/` (`ch04`).
- **1–3 Month Life-Coaching, Addiction & Family Counseling** → Direct to `/courses/` (40 focused mini-books with collectible recovery badges, `ch05` & `ch06`) and pair with Counseling Avatar L1/L2/L3.
- **Role-Based Dashboards** → Students (`/student/`, `/my-learning/`, `/classroom/`), Parents (`/parent/`), Teachers (`/teacher/`), Admins (`/admin/`), Printable PDFs (`/pdf/`).
- **Practical Self-Reliance** → 11 livelihood & elective certification tracks (`ch07`).

---

## Chapter Index

| # | Title | Key Coverage |
|---|---|---|
| [ch01](chapters/ch01-mission-portals-and-navigation.md) | Mission, Portals & Platform Architecture | Vision, Guru Dakshina policy, 4 languages, all portals |
| [ch02](chapters/ch02-academy-levels-and-maturation.md) | Academy Levels & Certifications | Age stages, maturation ladder, certifications |
| [ch03](chapters/ch03-k12-preschool-to-grade12-books.md) | Preschool & K-12 Textbooks | `bookA`–`bookC`, `book1`–`book15` directory |
| [ch04](chapters/ch04-university-ug-pg-phd-books.md) | University UG, PG & PhD Textbooks | Higher-studies, Tamil classics & research volumes |
| [ch04b](chapters/ch04b-sacred-lives-108-encyclopedia.md) | 108 Sacred Lives Encyclopedia (Books 99–206) | Rishis, Siddhars, Mathas, Manus, Saints, 6 Waves, `/sacred-lives/` |
| [ch05](chapters/ch05-youth-and-student-counseling-courses.md) | Youth & Student Counseling Mini-Books (1–20) | Exam stress, focus, virtues, screen/gaming habits |
| [ch06](chapters/ch06-adult-addiction-and-family-counseling-courses.md) | Adult, Addiction & Family Mini-Books (21–40) | Substance/behavioral recovery, marriage, parenting, burnout |
| [ch07](chapters/ch07-livelihood-and-certification-tracks.md) | Livelihood & Certification Tracks | 11 practical self-reliance elective tracks |
| [ch08](chapters/ch08-site-directory-and-url-index.md) | Complete {len(pages)}-Page URL Directory | Exact path-to-title map for all {len(pages)} live pages |

## Topic Index
- **108 Sacred Lives (Adi Shankara, Maha Periyava, Vallalar, Agastya, Bhrigu, Bharathiyar, Avvaiyar, Thiruvalluvar, Sekkizhar, Nakkeerar, Rishis, Siddhars, Mathas, Manus, Saints)** → ch04b, `/sacred-lives/`
- **About & Mission** → ch01, ch08
- **Academy Levels & Age Stages** → ch02
- **Addiction Recovery Courses (Alcohol, Gaming, Pornography, Gambling, Smoking)** → ch05, ch06
- **Assessment & Study Plan** → ch01, ch08
- **Books & PDF Reader (Pre-KG to PhD)** → ch03, ch04, ch04b
- **Certifications & Livelihood Tracks** → ch02, ch07
- **Classroom, Student, Parent, Teacher & Admin Portals** → ch01, ch08
- **Enrollment & Guru Dakshina Policy** → ch01
- **Family, Parenting & Marital Harmony Courses** → ch06
- **Student Focus, Exam Anxiety & Character Courses** → ch05

## Supporting Files
- [glossary.md](glossary.md) — key institute terms, tracks, and portal definitions
- [patterns.md](patterns.md) — visitor concierge, course-matching, and escalation patterns
- [cheatsheet.md](cheatsheet.md) — instant decision table for routing any visitor on `gurukuladesam.org`

---

## Scope & Limits
This skill is deterministically compiled from the live `shishyan/Vedic-Wisdom-Institute` repository (`data/*.json` and all {len(pages)} HTML pages) on {TODAY}. Re-run `scripts/build_website_skill.py` whenever new pages, books, or courses are added to keep the website skill 100% synchronized.
"""

    glossary_md = f"""# Glossary — Vedic Wisdom Institute (`gurukuladesam.org`)

- **108 Sacred Lives Encyclopedia (`/sacred-lives/`)** — Flagship 108-volume series (`Books 99–206`, 6 Waves, 5,292 lessons) presenting hybrid first-person Sacred Autobiographies + Complete Essence of All Works of Rishis, Siddhars, Mathas, Manus, and Tamil/Vedic luminaries in 4 languages (`TA`/`EN`/`HI`/`TE`) with Scroll Atlases, AntV Infographics, and Color/B&W PDFs (Ch 4B)
- **Academy Levels** — Multi-stage maturation ladder from early childhood through doctoral Vedic research (Ch 2)
- **Character & Counseling Mini-Books** — 40 structured 1–3 month self-paced courses addressing youth, addiction, and family life challenges with collectible recovery badges (Ch 5, Ch 6)
- **Classroom (`/classroom/`)** — Interactive learning workspace connecting video/audio lessons and chapter texts (Ch 1)
- **Guru Dakshina** — Voluntary gratitude offering supporting open, free Vedic education without paywalls (Ch 1)
- **Level 4 Human Counselor** — Final human counseling tier (Founder/Guru) + medical/crisis helplines for acute situations beyond AI guidance (Ch 1, Ch 6)
- **PDF Library (`/pdf/`)** — Home-print B&W and Color POD editions of the institute's {len(books)} structured textbooks (Ch 3, Ch 4, Ch 4B)
- **Role Portals** — Dedicated views for Students (`/student/`), Parents (`/parent/`), Teachers (`/teacher/`), and Admins (`/admin/`) (Ch 1)
- **Vedic Wisdom Institute** — Educational and counseling arm of Guru Kula Desam hosted at `https://gurukuladesam.org` (Ch 1, Ch 8)
"""

    patterns_md = f"""# Patterns — Managing `gurukuladesam.org` with Local AI Agents

## Pattern 1: First-Time Visitor Concierge
**When to use**: Visitor asks "What is this site?" or "Where do I start?"
**How**: Ask whether they are a student/parent seeking K-12/University study, an adult seeking life/family/addiction counseling, or a seeker exploring the 108 Sacred Lives Encyclopedia or Vedic scriptures. Route directly to `/sacred-lives/`, `/assessment/`, `/levels/`, `/courses/`, or `/books/` with exact links.
**Trade-offs**: Keeps onboarding to 1 turn instead of overwhelming visitors with all {len(pages)} pages.

## Pattern 2: Challenge-to-Course + Book-Skill Pairing
**When to use**: Visitor describes a concrete struggle (exam stress, gaming/social-media/substance addiction, anger, marital conflict, parental burnout).
**How**: Match the exact `/courses/<slug>/` mini-book from `ch05`/`ch06` AND load the corresponding grounded book skill (`gkd-counselor-l1`, `l2`, or `l3`) for immediate Vedic + practical guidance.
**Trade-offs**: Delivers immediate actionable help while enrolling the visitor in a structured 1–3 month recovery path.

## Pattern 3: Zero-Model Offline Fallback
**When to use**: Visitor is on a low-end phone without WebGPU and online API quota is unavailable.
**How**: Run client-side keyword/BM25 retrieval over the 15-skill index (`skills-index.json`) and render the exact matching chapter excerpts, cheatsheet rules, and clickable `/sacred-lives/`, `/courses/`, or `/books/` URLs directly.
**Trade-offs**: 100% deterministic, zero hallucination, zero server cost, works on every device.
"""

    cheatsheet_md = """# Cheatsheet — Instant `gurukuladesam.org` Visitor Router

## Quick Decision Rules
| Visitor Intent | Immediate Action / Exact Link | Companion Book Skill |
|---|---|---|
| Acute crisis, self-harm, severe withdrawal, abuse | **STOP → Level 4 Human Counselor + Tele-MANAS 14416 / KIRAN 1800-599-0019 / 112** | `gkd-counselor-l3-addiction-recovery` |
| Sacred Lives of Rishis, Siddhars, Mathas, Manus, Saints (108 books) | Direct to `/sacred-lives/` (`ch04b`) or `/books/<slug>/` & `/reader/?book=<99..206>` | `gkd-skill-vedic-wisdom-institute-site` |
| Wants free enrollment / registration | Direct to `/enroll/` and `/study-plan/` | `gkd-counselor-l1-student-life-coach` |
| Parent evaluating for child (ages 3–18) | Direct to `/assessment/`, `/school/`, and `/parent/` | `gkd-counselor-l1-student-life-coach` |
| College / UG / PG / PhD Vedic studies | Direct to `/college/`, `/university/`, and `/books/` | `gkd-vedic-l2` & `gkd-vedic-l3` |
| Exam anxiety, focus, habits, gaming/screens | Direct to `/courses/` (`ch05` mini-books) | `gkd-counselor-l1-student-life-coach` |
| Anger, fear, grief, marriage, parenting | Direct to `/courses/` (`ch06` mini-books) | `gkd-counselor-l2-life-counseling` |
| Alcohol, smoking, pornography, gambling | Direct to `/courses/` (`ch06` recovery tracks) | `gkd-counselor-l3-addiction-recovery` |
| Wants printable textbooks / web reader | Direct to `/books/`, `/reader/`, and `/pdf/` | `gkd-vedic-l1-sanatana-foundations` |
| Wants pure scriptural study (Gita, Thirukkural, Shankara, Brahma Sutras) | Load matching classical skill directly | `gkd-skill-*` (8 classical masterworks) |
"""

    # Write skill to all 3 destinations
    for dst in DESTINATIONS:
        if dst.exists():
            shutil.rmtree(dst)
        (dst / "chapters").mkdir(parents=True, exist_ok=True)
        (dst / "SKILL.md").write_text(skill_md, encoding="utf-8")
        (dst / "glossary.md").write_text(glossary_md, encoding="utf-8")
        (dst / "patterns.md").write_text(patterns_md, encoding="utf-8")
        (dst / "cheatsheet.md").write_text(cheatsheet_md, encoding="utf-8")
        for fname, content in chapters.items():
            (dst / "chapters" / fname).write_text(content, encoding="utf-8")

    # Cross-agent symlink
    agents_link = Path("/home/shishyan/.agents/skills") / SKILL_SLUG
    agents_link.parent.mkdir(parents=True, exist_ok=True)
    if agents_link.is_symlink() or agents_link.exists():
        agents_link.unlink()
    agents_link.symlink_to(Path("/home/shishyan/.gemini/config/skills") / SKILL_SLUG)

    # Also publish standard llms.txt at site root so ANY AI agent discovers the site skill natively!
    llms_txt = f"""# Vedic Wisdom Institute by Guru Kula Desam (https://gurukuladesam.org)

> Complete self-contained Agent Skill for gurukuladesam.org ({len(pages)} pages, {len(books)} 4-language textbooks Pre-KG–PhD including the {len(sacred_lives_books)}-Book Sacred Lives Encyclopedia at /sacred-lives/, {atlas_count} Scroll Atlases, {infographic_count} AntV infographics, {len(courses)} Vedic life-coaching & addiction-recovery mini-books, 11 livelihood tracks) plus 14 grounded Vedic & Counseling book skills at https://ai.gurukuladesam.org.

## Website Skill Files (Progressive Disclosure)
- [Master Website Skill (SKILL.md)](https://gurukuladesam.org/skill/SKILL.md)
- [Quick Routing Cheatsheet](https://gurukuladesam.org/skill/cheatsheet.md)
- [Visitor Concierge Patterns](https://gurukuladesam.org/skill/patterns.md)
- [Glossary](https://gurukuladesam.org/skill/glossary.md)
- [Ch 1: Mission, Portals & Navigation](https://gurukuladesam.org/skill/chapters/ch01-mission-portals-and-navigation.md)
- [Ch 2: Academy Levels & Certifications](https://gurukuladesam.org/skill/chapters/ch02-academy-levels-and-maturation.md)
- [Ch 3: Preschool & K-12 Textbooks](https://gurukuladesam.org/skill/chapters/ch03-k12-preschool-to-grade12-books.md)
- [Ch 4: University UG/PG/PhD Textbooks](https://gurukuladesam.org/skill/chapters/ch04-university-ug-pg-phd-books.md)
- [Ch 4B: 108 Sacred Lives Encyclopedia (Books 99–206)](https://gurukuladesam.org/skill/chapters/ch04b-sacred-lives-108-encyclopedia.md)
- [Ch 5: Youth & Student Counseling Courses (1-20)](https://gurukuladesam.org/skill/chapters/ch05-youth-and-student-counseling-courses.md)
- [Ch 6: Adult, Addiction & Family Courses (21-40)](https://gurukuladesam.org/skill/chapters/ch06-adult-addiction-and-family-counseling-courses.md)
- [Ch 7: Livelihood & Certification Tracks](https://gurukuladesam.org/skill/chapters/ch07-livelihood-and-certification-tracks.md)
- [Ch 8: Complete {len(pages)}-Page URL Directory](https://gurukuladesam.org/skill/chapters/ch08-site-directory-and-url-index.md)

## Full 15-Skill AI Agent Hub (Open-Weight Qwen/Gemma + WebLLM + Zero-Model)
- [AI Agents Hub](https://ai.gurukuladesam.org/)
- [15-Skill Progressive Disclosure JSON Index](https://ai.gurukuladesam.org/data/skills-index.json)
"""
    (SITE_ROOT / "llms.txt").write_text(llms_txt, encoding="utf-8")

    print(f"Built {SKILL_SLUG}: {len(chapters)} chapters, {len(pages)} pages, {len(books)} books, {len(courses)} courses.")
    print("Written to:", ", ".join(str(d) for d in DESTINATIONS))
    print("Written llms.txt ->", SITE_ROOT / "llms.txt")


if __name__ == "__main__":
    build_skill()
