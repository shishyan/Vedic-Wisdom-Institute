#!/usr/bin/env python3
"""Export Thirukkural Online Classes directed scripts & OmniVoice batch manifests.

Reads `data/thirukkural_classes.json` and generates:
  1. `scripts/thirukkural_classes/lesson_scripts/<lesson_id>.md` — readable Teacher Lotus scripts
     (Kural, meaning, story, 3D practice, reflection Q&A, directed Tamil/English recording cues).
  2. `scripts/thirukkural_classes/manifests/sample_lessons_manifest.json` — ready for
     `lotus_omnivoice_remix_colab.py` ($0 Open-Source Lotus × OmniVoice Remix).
  3. `scripts/thirukkural_classes/manifests/all_lessons_manifest.json` — full batch queue.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
DATA_PATH = ROOT / "data/thirukkural_classes.json"
OUT_BASE = ROOT / "scripts/thirukkural_classes"
SCRIPTS_DIR = OUT_BASE / "lesson_scripts"
MANIFESTS_DIR = OUT_BASE / "manifests"


def build_md(lesson: dict) -> str:
    duty = lesson.get("duty_3ds") or {}
    story_ta = "\n\n".join(lesson.get("story_paragraphs_ta") or [])
    story_en = "\n\n".join(lesson.get("story_paragraphs_en") or [])
    lines = [
        f"# {lesson['code']} — {lesson['title_ta']}",
        f"**English Title:** {lesson['title_en']}  ",
        f"**Adhikaram:** {lesson['adhikaram_num']} — {lesson['adhikaram_ta']} ({lesson['adhikaram_en']}) | **Kural:** #{lesson['kural_num']}  ",
        f"**Teacher:** {lesson['teacher_ta']} ({lesson['teacher_en']}) | **Voice Preset:** `{lesson['voice_preset']}` (Lotus PVC × OmniVoice Professional Remix, $0)  ",
        "",
        "---",
        "",
        "## 1. திருக்குறள் (Kural & Meaning)",
        "```text",
        lesson["verse_ta"],
        "```",
        f"*{lesson['translit']}*",
        "",
        f"- **தமிழ் பொருள்:** {lesson['meaning_ta']}",
        f"- **English Meaning:** {lesson['meaning_en']}",
        "",
        f"## 2. வாழ்வியல் கதை — {lesson['story_title_ta']} ({lesson['story_title_en']})",
        story_ta,
        "",
        "### English Story Summary",
        story_en,
        "",
        f"**நீதி (Moral):** {lesson['story_moral_ta']}  ",
        f"**Moral (EN):** {lesson['story_moral_en']}",
        "",
    ]
    if duty:
        lines += [
            "## 3. 3D அறப் பயிற்சி (Duty · Discipline · Dignity)",
            f"- **கடமை (Duty):** {duty.get('kadamai', '')}",
            f"- **கட்டுப்பாடு (Discipline):** {duty.get('kattuppadu', '')}",
            f"- **கண்ணியம் (Dignity):** {duty.get('kanniyam', '')}",
            f"- **இன்றைய செயல்:** {lesson.get('daily_action_ta', '')}",
            f"- **சிந்தனைக் கேள்வி:** {lesson.get('reflect_q_ta', '')}",
            "",
        ]
    lines += [
        "## 4. Directed Tamil Recording Script (`lotus_omni_remix_ta`)",
        "```text",
        lesson["script_ta"],
        "```",
        "",
    ]
    if lesson.get("script_en"):
        lines += [
            "## 5. Directed English Companion Script (`lotus_omni_remix_en`)",
            "```text",
            lesson["script_en"],
            "```",
            "",
        ]
    return "\n".join(lines)


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
    MANIFESTS_DIR.mkdir(parents=True, exist_ok=True)

    sample_jobs: list[dict] = []
    all_jobs: list[dict] = []

    for lesson in data["lessons"]:
        (SCRIPTS_DIR / f"{lesson['id']}.md").write_text(build_md(lesson), encoding="utf-8")
        ta_job = {
            "id": lesson["id"],
            "code": lesson["code"],
            "adhikaram": lesson["adhikaram_num"],
            "kural": lesson["kural_num"],
            "lang": "ta",
            "voice": "lotus_omni_remix_ta",
            "title_ta": lesson["title_ta"],
            "title_en": lesson["title_en"],
            "text": lesson["script_ta"],
        }
        all_jobs.append(ta_job)
        if lesson.get("is_sample"):
            sample_jobs.append(ta_job)

        if lesson.get("script_en"):
            en_job = {
                "id": f"{lesson['id'].split('_')[0]}_{lesson['id'].split('_')[1]}_en_first_letter",
                "code": f"{lesson['code']}-EN",
                "adhikaram": lesson["adhikaram_num"],
                "kural": lesson["kural_num"],
                "lang": "en",
                "voice": "lotus_omni_remix_en",
                "title_ta": lesson["title_ta"],
                "title_en": lesson["title_en"],
                "text": lesson["script_en"],
            }
            all_jobs.append(en_job)
            if lesson.get("is_sample"):
                sample_jobs.append(en_job)

    (MANIFESTS_DIR / "sample_lessons_manifest.json").write_text(
        json.dumps(sample_jobs, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (MANIFESTS_DIR / "all_lessons_manifest.json").write_text(
        json.dumps(all_jobs, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Exported {len(data['lessons'])} lesson scripts -> {SCRIPTS_DIR}")
    print(f"Sample manifest: {len(sample_jobs)} jobs | Full manifest: {len(all_jobs)} jobs")


if __name__ == "__main__":
    main()
