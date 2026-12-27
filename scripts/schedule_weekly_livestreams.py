#!/usr/bin/env python3
"""
Guru Kula Desam — 3-Month Weekly Gatherings Scheduler (DISABLED BY DEFAULT)
Manages:
  1. Saturday Afternoon Weekly Live Q&A Meetup (13 weeks)
  2. Sunday Afternoon Weekly Sacred Chanting YouTube Livestream (13 weeks)

Safety:
  - Runs in --dry-run mode unless BOTH data/weekly_gatherings.json has "enabled": true
    AND --execute is explicitly passed.
  - Also generates a portable .ics calendar file when activated.
"""
import argparse
import json
from pathlib import Path

ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
DATA_FILE = ROOT / "data" / "weekly_gatherings.json"


def build_ics(cfg: dict) -> str:
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Guru Kula Desam//Weekly Gatherings//EN",
        "CALSCALE:GREGORIAN",
    ]
    for row in cfg.get("schedule", []):
        wk = row["week"]
        for kind, ev, title_key in [
            ("qa", row["saturday_qa"], "topic_en"),
            ("chant", row["sunday_chanting"], "chant_en"),
        ]:
            dt = ev["date"].replace("-", "")
            summary = (
                f"Guru Kula Desam Weekly Q&A YouTube Livestream (Wk {wk}): {ev[title_key]}"
                if kind == "qa"
                else f"Guru Kula Desam Sacred Chanting YouTube Livestream (Wk {wk}): {ev[title_key]}"
            )
            lines.extend([
                "BEGIN:VEVENT",
                f"UID:gkd-2027-{kind}-wk{wk}@gurukuladesam.org",
                f"DTSTART;TZID=Asia/Kolkata:{dt}T160000",
                f"DTEND;TZID=Asia/Kolkata:{dt}T170000",
                f"SUMMARY:{summary}",
                "LOCATION:YouTube Livestream (https://www.youtube.com/@guru-kula-desam)",
                "END:VEVENT",
            ])
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


def main():
    ap = argparse.ArgumentParser(description="Schedule 3-month weekly Q&A and Sacred Chanting livestreams.")
    ap.add_argument("--execute", action="store_true", help="Actually activate & schedule (requires enabled=true in JSON).")
    ap.add_argument("--write-ics", action="store_true", help="Write data/weekly_gatherings.ics for calendar import.")
    args = ap.parse_args()

    cfg = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    enabled = bool(cfg.get("enabled"))
    weeks = cfg.get("schedule", [])
    print(f"Status: {'ENABLED' if enabled else 'DISABLED (staged draft)'} | Weeks: {len(weeks)} ({len(weeks)*2} sessions)")

    for row in weeks:
        sat = row["saturday_qa"]
        sun = row["sunday_chanting"]
        print(f"  Wk {row['week']:02d} | Sat {sat['date']} 16:00 IST [Q&A] {sat['topic_en']}")
        print(f"        | Sun {sun['date']} 16:00 IST [Chant] {sun['chant_en']}")

    if args.write_ics:
        ics_path = ROOT / "data" / "weekly_gatherings.ics"
        ics_path.write_text(build_ics(cfg), encoding="utf-8")
        print(f"Wrote {ics_path}")

    if args.execute:
        if not enabled:
            print("BLOCKED: data/weekly_gatherings.json has enabled=false. Flip enabled=true first to activate.")
            return
        print("Ready to register broadcasts on YouTube Data API (liveBroadcasts.insert) when credentials are supplied.")


if __name__ == "__main__":
    main()
