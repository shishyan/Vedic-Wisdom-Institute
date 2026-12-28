#!/usr/bin/env python3
"""Build `/thirukkural-classes/index.html` and sync recorded audio/video metadata.

Uses `scripts/build_academy_site.py`'s `render_shell`, `bi`, `rel_root`, and `e` helpers
so `/thirukkural-classes/` shares the exact 4-language (EN/TA/HI/TE) chrome, mega-menu,
dark/light theme tokens, and footer of https://gurukuladesam.org.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
sys.path.insert(0, str(ROOT / "scripts"))

import build_academy_site as bas  # noqa: E402

DATA_PATH = ROOT / "data/thirukkural_classes.json"
AUDIO_OUT_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Audio/Thirukkural_Online_Classes/mp3")
VIDEO_OUT_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Videos/Thirukkural_Online_Classes/mp4")


def fmt_mmss(sec: float) -> str:
    s = max(0, int(round(sec)))
    return f"{s // 60}:{s % 60:02d}"


def sync_recorded_media(data: dict) -> dict:
    """Populate `data/thirukkural_classes.json` with latest audio/video Drive links & durations."""
    audio_links_p = AUDIO_OUT_DIR / "gdrive_links.json"
    remix_report_p = AUDIO_OUT_DIR / "lotus_omni_remix_report.json"
    video_links_p = VIDEO_OUT_DIR / "gdrive_video_links.json"

    audio_links = json.loads(audio_links_p.read_text(encoding="utf-8")) if audio_links_p.exists() else {}
    remix_report = json.loads(remix_report_p.read_text(encoding="utf-8")) if remix_report_p.exists() else {}
    video_links = json.loads(video_links_p.read_text(encoding="utf-8")) if video_links_p.exists() else {}
    mastered = remix_report.get("mastered_lessons", {})

    if "lotus_omni_remix_preview.mp3" in audio_links:
        data["voice_studio"]["voice_preview_url"] = audio_links["lotus_omni_remix_preview.mp3"]
    if "lotus_omni_remix_report.json" in audio_links:
        data["voice_studio"]["remix_report_url"] = audio_links["lotus_omni_remix_report.json"]
    if "lotus_omni_remix_preview" in mastered:
        m = mastered["lotus_omni_remix_preview"]
        data["voice_studio"]["preview_duration"] = fmt_mmss(m["duration_sec"])
        data["voice_studio"]["similarity_score"] = m["lotus_pvc_mfcc_similarity"]
        data["voice_studio"]["f0_hz"] = m["remixed_f0_hz"]

    for lesson in data["lessons"]:
        lid = lesson["id"]
        au = lesson.setdefault("audio", {})
        vi = lesson.setdefault("video", {})

        ta_mp3 = f"{lid}.mp3"
        if ta_mp3 in audio_links:
            au["drive_url_ta"] = audio_links[ta_mp3]
            au["web_mp3_ta"] = f"assets/audio/thirukkural-classes/{ta_mp3}"
            lesson["status"] = "recorded"
        if lid in mastered:
            au["duration_ta"] = fmt_mmss(mastered[lid]["duration_sec"])
            au["similarity_ta"] = mastered[lid]["lotus_pvc_mfcc_similarity"]

        en_id = f"{lid.split('_')[0]}_{lid.split('_')[1]}_en_first_letter"
        en_mp3 = f"{en_id}.mp3"
        if en_mp3 in audio_links:
            au["drive_url_en"] = audio_links[en_mp3]
        if en_id in mastered:
            au["duration_en"] = fmt_mmss(mastered[en_id]["duration_sec"])

        mp4_name = f"{lid}.mp4"
        if mp4_name in video_links:
            vinfo = video_links[mp4_name]
            vi["drive_url"] = vinfo.get("drive_url", "")
            vi["drive_id"] = vinfo.get("drive_id", "")
            vi["drive_embed_url"] = vinfo.get("drive_embed_url", "")
            if lid in mastered:
                vi["duration"] = fmt_mmss(mastered[lid]["duration_sec"] + 5.5)

    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data


def build_page() -> Path:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    data = sync_recorded_media(data)
    academy = json.loads((ROOT / "data/academy_levels.json").read_text(encoding="utf-8"))

    rel_path = "thirukkural-classes/index.html"
    r = bas.rel_root(rel_path)
    bi = bas.bi
    e = bas.e

    vs = data["voice_studio"]
    samples = [l for l in data["lessons"] if l.get("is_sample")]
    all_lessons = data["lessons"]

    # Render featured sample lesson cards (Video + Audio + Illustrated Story + Script)
    sample_cards_html = []
    for idx, l in enumerate(samples, 1):
        au = l.get("audio") or {}
        vi = l.get("video") or {}
        duty = l.get("duty_3ds") or {}
        embed_url = vi.get("drive_embed_url", "")
        drive_v_url = vi.get("drive_url", "")
        poster_src = f"{r}/{vi.get('poster') or l['images']['verse']}"
        web_mp3_ta = f"{r}/{au.get('web_mp3_ta', '')}" if au.get("web_mp3_ta") else ""
        web_mp3_en = f"{r}/{au.get('web_mp3_en', '')}" if au.get("web_mp3_en") else ""
        dur_ta = au.get("duration_ta") or "2:15"
        dur_vid = vi.get("duration") or dur_ta
        sim_pct = f"{(au.get('similarity_ta', 0.996) * 100):.1f}%"

        if embed_url:
            video_block = f'''
            <div class="vwa-video-frame" style="margin-bottom:14px;">
              <button type="button" class="vwa-video-poster" data-vwa-embed="{e(embed_url)}">
                <img src="{e(poster_src)}" alt="{e(l['title_en'])}">
                <span class="vwa-video-badge">{bi(f"1080p Class · {l['code']}", f"1080p வகுப்பு · {l['code']}")}</span>
                <span class="vwa-play-pill">{bi(f"▶ Watch Video Class ({dur_vid})", f"▶ காணொளி வகுப்பு ({dur_vid})")}</span>
              </button>
            </div>'''
        else:
            video_block = f'''
            <div class="tk-poster-box">
              <img src="{e(poster_src)}" alt="{e(l['title_en'])}" loading="lazy">
              <span class="tk-badge-pill">{bi(f"Sample Lesson {idx} · {l['code']}", f"மாதிரி பாடம் {idx} · {l['code']}")}</span>
            </div>'''

        en_audio_html = ""
        if web_mp3_en:
            en_dur = au.get("duration_en") or "1:36"
            en_dl = f'<a class="tk-mini-link" href="{e(au.get("drive_url_en",""))}" target="_blank" rel="noopener">Drive MP3 ↗</a>' if au.get("drive_url_en") else ""
            en_audio_html = f'''
            <div class="tk-audio-box" style="margin-top:10px;background:rgba(30,58,138,0.06);border-color:rgba(30,58,138,0.2);">
              <div class="tk-audio-head">
                <strong>🎧 {bi(f"English Companion Audio ({en_dur})", f"ஆங்கில துணை ஒலிப்பாடம் ({en_dur})")}</strong>
                {en_dl}
              </div>
              <audio controls preload="none" src="{e(web_mp3_en)}" style="width:100%;height:36px;"></audio>
            </div>'''

        story_ta_html = "".join(f"<p>{e(p)}</p>" for p in l.get("story_paragraphs_ta", []))
        story_en_html = "".join(f"<p>{e(p)}</p>" for p in l.get("story_paragraphs_en", []))
        drive_audio_btn = f'<a class="tk-mini-link" href="{e(au.get("drive_url_ta",""))}" target="_blank" rel="noopener">HD 192k MP3 ↗</a>' if au.get("drive_url_ta") else ""
        drive_video_btn = f'<a class="tk-mini-link" href="{e(drive_v_url)}" target="_blank" rel="noopener">HD 1080p MP4 ↗</a>' if drive_v_url else ""

        sample_cards_html.append(f'''
        <article class="vwa-card tk-sample-card">
          {video_block}
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px;">
            <span class="vwa-eyebrow" style="margin:0;">{bi(f"Adhikaram {l['adhikaram_num']} · Kural #{l['kural_num']}", f"அதிகாரம் {l['adhikaram_num']} · குறள் {l['kural_num']}")}</span>
            <span class="tk-voice-chip">🎙️ {bi(f"Lotus Remix · {sim_pct} match", f"தாமரை கலவை · {sim_pct}")}</span>
          </div>
          <h3 class="vwa-h3" style="margin:4px 0 8px;">{bi(l['title_en'], l['title_ta'])}</h3>
          <blockquote class="tk-kural-quote">
            <div class="tk-kural-ta">{e(l['verse_ta']).replace(chr(10), '<br>')}</div>
            <div class="tk-kural-tr">{e(l['translit'])}</div>
          </blockquote>
          <p style="font-size:0.9rem;color:var(--ink-2);line-height:1.62;margin:0 0 12px;">
            {bi(l['meaning_en'], l['meaning_ta'])}
          </p>
          <div class="tk-audio-box">
            <div class="tk-audio-head">
              <strong>🎙️ {bi(f"Tamil Audio Class — Teacher Lotus ({dur_ta})", f"தமிழ் ஒலி வகுப்பு — ஆசிரியை தாமரை ({dur_ta})")}</strong>
              <span style="display:flex;gap:10px;">{drive_audio_btn}{drive_video_btn}</span>
            </div>
            <audio controls preload="none" src="{e(web_mp3_ta)}" style="width:100%;height:36px;"></audio>
          </div>
          {en_audio_html}
          <details class="tk-drawer">
            <summary>{bi("📖 Read Living Story, 3D Practice & Teacher Script", "📖 வாழ்வியல் கதை, 3D பயிற்சி & ஆசிரியை உரை")}</summary>
            <div class="tk-drawer-body">
              <div class="tk-story-split">
                <div>
                  <h4>{bi(l['story_title_en'], l['story_title_ta'])}</h4>
                  <div class="t-ta">{story_ta_html}</div>
                  <div class="t-en">{story_en_html}</div>
                  <p class="tk-moral-box"><strong>{bi("Key Takeaway:", "நீதி:")}</strong> {bi(l['story_moral_en'], l['story_moral_ta'])}</p>
                </div>
                <img src="{e(r + '/' + l['images']['story'])}" alt="{e(l['story_title_en'])}" class="tk-story-img" loading="lazy">
              </div>
              <div class="tk-3d-grid">
                <div><strong>கடமை (Duty):</strong> {e(duty.get('kadamai',''))}</div>
                <div><strong>கட்டுப்பாடு (Discipline):</strong> {e(duty.get('kattuppadu',''))}</div>
                <div><strong>கண்ணியம் (Dignity):</strong> {e(duty.get('kanniyam',''))}</div>
              </div>
              <details style="margin-top:12px;">
                <summary style="cursor:pointer;font-weight:600;font-size:0.84rem;color:var(--crimson);">{bi("View Directed Recording Script (OmniVoice Tags)", "ஒலிப்பதிவு உரை வடிவம் காண்க")}</summary>
                <pre class="tk-script-pre">{e(l['script_ta'])}</pre>
              </details>
            </div>
          </details>
        </article>''')

    # Live batch cards
    live_cards_html = []
    for b in data["live_classes"]["batches"]:
        live_cards_html.append(f'''
        <div class="vwa-card">
          <div class="vwa-eyebrow" style="margin-bottom:6px;">{bi(b['mode_en'], b['mode_ta'])}</div>
          <h3 class="vwa-h3" style="margin-bottom:6px;">{bi(b['region_en'], b['region_ta'])}</h3>
          <p style="font-weight:700;color:var(--crimson);font-size:0.9rem;margin:0 0 8px;">🗓️ {bi(b['schedule_en'], b['schedule_ta'])}</p>
          <p style="font-size:0.86rem;color:var(--ink-2);margin:0;">{bi(b['teacher_en'], b['teacher_ta'])}</p>
        </div>''')

    # Live blueprint steps
    blueprint_html = "".join(
        f'<div class="tk-bp-step"><span class="tk-bp-min">{e(st["mins"])} min</span><span>{bi(st["en"], st["ta"])}</span></div>'
        for st in data["live_classes"]["session_blueprint"]
    )

    # 3-Tier / 12-Module Curriculum Roadmap
    tiers_html = []
    for t in data["tiers"]:
        mods = "".join(
            f'<li><strong>{e(m["code"])} (Adh {e(m["adhikarams"])}):</strong> {bi(m["title_en"], m["title_ta"])}</li>'
            for m in t["modules"]
        )
        tiers_html.append(f'''
        <div class="vwa-card tk-tier-card" style="border-top:4px solid {e(t['color'])};">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
            <span class="vwa-eyebrow" style="color:{e(t['color'])};margin:0;">{e(t['range'])}</span>
            <span class="tk-age-pill">{bi(t['age_en'], t['age_ta'])}</span>
          </div>
          <h3 class="vwa-h3" style="margin:8px 0 12px;">{bi(t['paal_en'], t['paal_ta'])}</h3>
          <ul class="tk-mod-list">{mods}</ul>
        </div>''')

    # Full 8-Lesson Story & Script Library Table/Grid
    library_cards_html = []
    for l in all_lessons:
        is_rec = l.get("status") == "recorded"
        au = l.get("audio") or {}
        vi = l.get("video") or {}
        status_pill = (
            f'<span class="tk-status-live">● {bi("Audio & Video Live", "ஒலி & காணொளி தயார்")}</span>'
            if is_rec else
            f'<span class="tk-status-queue">○ {bi("Story & Script Ready", "கதை & உரை தயார்")}</span>'
        )
        media_block = ""
        if is_rec and au.get("web_mp3_ta"):
            dur_t = au.get("duration_ta") or ""
            dur_v = vi.get("duration") or dur_t
            vid_btn = (
                f'<button type="button" class="vwa-btn vwa-btn-crimson vwa-btn-sm" style="margin-top:8px;" data-vwa-embed="{e(vi["drive_embed_url"])}">{bi(f"▶ Watch 1080p Video ({dur_v})", f"▶ 1080p காணொளி ({dur_v})")}</button>'
                if vi.get("drive_embed_url") else ""
            )
            dl_a = f'<a class="tk-mini-link" href="{e(au.get("drive_url_ta",""))}" target="_blank" rel="noopener">HD MP3 ↗</a>' if au.get("drive_url_ta") else ""
            dl_v = f'<a class="tk-mini-link" href="{e(vi.get("drive_url",""))}" target="_blank" rel="noopener">HD MP4 ↗</a>' if vi.get("drive_url") else ""
            media_block = f'''
            <div class="tk-audio-box" style="margin:10px 0;">
              <div class="tk-audio-head">
                <strong>🎙️ {bi(f"Teacher Lotus ({dur_t})", f"ஆசிரியை தாமரை ({dur_t})")}</strong>
                <span style="display:flex;gap:8px;">{dl_a}{dl_v}</span>
              </div>
              <audio controls preload="none" src="{e(r + '/' + au['web_mp3_ta'])}" style="width:100%;height:34px;"></audio>
              {vid_btn}
            </div>'''
        library_cards_html.append(f'''
        <div class="vwa-card tk-lib-card" data-tier="{l['tier']}">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px;">
            <span class="vwa-eyebrow" style="margin:0;">{e(l['code'])} · {bi(f"Adh {l['adhikaram_num']} · Kural #{l['kural_num']}", f"அதிகாரம் {l['adhikaram_num']} · குறள் {l['kural_num']}")}</span>
            {status_pill}
          </div>
          <h4 style="margin:4px 0 6px;font-size:1.02rem;line-height:1.35;">{bi(l['title_en'], l['title_ta'])}</h4>
          <p style="font-family:var(--font-serif-ta,'Noto Serif Tamil',serif);color:var(--crimson);font-size:0.88rem;margin:0 0 8px;line-height:1.55;">{e(l['verse_ta']).replace(chr(10), '<br>')}</p>
          <p style="font-size:0.85rem;color:var(--ink-2);margin:0 0 10px;line-height:1.55;"><strong>{bi("Story:", "கதை:")}</strong> {bi(l['story_title_en'], l['story_title_ta'])} — {bi(l['story_moral_en'], l['story_moral_ta'])}</p>
          {media_block}
          <details>
            <summary style="cursor:pointer;font-size:0.82rem;font-weight:600;color:var(--crimson);">{bi("Read Story & Script", "கதை & ஒலிப்பதிவு உரை")}</summary>
            <p style="font-size:0.84rem;margin:8px 0;line-height:1.6;">{bi(" ".join(l.get('story_paragraphs_en',[])), " ".join(l.get('story_paragraphs_ta',[])))}</p>
            <pre class="tk-script-pre">{e(l['script_ta'])}</pre>
          </details>
        </div>''')

    # Companion Books (Already Exist on gurukuladesam.org!)
    books_html = []
    for bk in data["companion_books"]:
        atlas_btn = f'<a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="{e(bk["atlas_href"])}" target="_blank" rel="noopener">{bi("Scroll Atlas PDF", "அட்லஸ் PDF")}</a>' if bk.get("atlas_href") else ""
        books_html.append(f'''
        <div class="vwa-card" style="display:flex;flex-direction:column;justify-content:space-between;gap:12px;">
          <div>
            <img src="{e(bk['cover'])}" alt="{e(bk['title_en'])}" style="width:100%;height:150px;object-fit:cover;border-radius:10px;margin-bottom:12px;" loading="lazy">
            <div class="vwa-eyebrow" style="margin-bottom:6px;">{bi(bk['badge_en'], bk['badge_ta'])}</div>
            <h3 class="vwa-h3" style="font-size:1.06rem;margin-bottom:8px;">{bi(bk['title_en'], bk['title_ta'])}</h3>
            <p style="font-size:0.86rem;color:var(--ink-2);margin:0;line-height:1.6;">{bi(bk['desc_en'], bk['desc_ta'])}</p>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;padding-top:6px;">
            <a class="vwa-btn vwa-btn-primary vwa-btn-sm" href="{e(bk['href'])}">{bi("Open Book →", "நூலைப் படி →")}</a>
            {atlas_btn}
          </div>
        </div>''')

    preview_mp3 = f"{r}/{vs['voice_preview_web_mp3']}"
    preview_dl = f'<a class="tk-mini-link" href="{e(vs.get("voice_preview_url",""))}" target="_blank" rel="noopener" style="color:#FDE68A;">Drive HD MP3 ↗</a>' if vs.get("voice_preview_url") else ""
    sim_val = f"{(vs.get('similarity_score', 0.9965) * 100):.2f}%"

    extra_head = '''
  <style>
    .tk-hero-grid{display:grid;grid-template-columns:1.35fr 0.95fr;gap:32px;align-items:center}
    @media(max-width:900px){.tk-hero-grid{grid-template-columns:1fr}}
    .tk-teacher-panel{background:linear-gradient(145deg,#1E1136,#3B1036 60%,#1B1433);color:#F8FAFC;border-radius:20px;padding:24px;border:1px solid rgba(245,196,81,0.38);box-shadow:0 18px 42px rgba(24,10,46,0.28)}
    .tk-medallion{width:92px;height:92px;border-radius:50%;object-fit:cover;border:3px solid #F5C451;box-shadow:0 0 0 6px rgba(245,196,81,0.18)}
    .tk-stat-row{display:flex;gap:14px;flex-wrap:wrap;margin:18px 0 22px}
    .tk-stat-pill{background:var(--card-bg,#FFF);border:1px solid var(--border);border-radius:999px;padding:7px 14px;font-size:0.82rem;font-weight:600;color:var(--ink)}
    .tk-samples-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:24px}
    .tk-poster-box{position:relative;border-radius:14px;overflow:hidden;margin-bottom:14px;aspect-ratio:16/9;background:#111}
    .tk-poster-box img{width:100%;height:100%;object-fit:cover;display:block}
    .tk-badge-pill{position:absolute;top:12px;left:12px;background:rgba(15,23,42,0.82);color:#FDE68A;padding:4px 11px;border-radius:999px;font-size:0.75rem;font-weight:700}
    .tk-voice-chip{background:rgba(109,40,217,0.1);color:#5B21B6;border:1px solid rgba(109,40,217,0.22);border-radius:999px;padding:3px 10px;font-size:0.73rem;font-weight:700}
    .tk-kural-quote{margin:10px 0 12px;padding:12px 14px;border-left:4px solid var(--crimson);background:rgba(124,45,18,0.05);border-radius:0 10px 10px 0}
    .tk-kural-ta{font-family:var(--font-serif-ta,'Noto Serif Tamil',serif);font-size:0.97rem;font-weight:700;color:var(--crimson);line-height:1.6}
    .tk-kural-tr{font-size:0.79rem;color:var(--ink-2);font-style:italic;margin-top:4px}
    .tk-audio-box{background:rgba(124,45,18,0.05);border:1px solid rgba(124,45,18,0.18);border-radius:12px;padding:10px 12px}
    .tk-audio-head{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;font-size:0.82rem;margin-bottom:6px}
    .tk-mini-link{font-size:0.76rem;font-weight:700;color:var(--crimson);text-decoration:none}
    .tk-mini-link:hover{text-decoration:underline}
    .tk-drawer{margin-top:14px;border-top:1px solid var(--border);padding-top:10px}
    .tk-drawer > summary{cursor:pointer;font-weight:700;font-size:0.88rem;color:var(--crimson);list-style:none}
    .tk-drawer-body{margin-top:12px;font-size:0.88rem;line-height:1.68}
    .tk-story-split{display:grid;grid-template-columns:1.35fr 0.85fr;gap:14px;align-items:start}
    @media(max-width:680px){.tk-story-split{grid-template-columns:1fr}}
    .tk-story-img{width:100%;border-radius:10px;object-fit:cover;aspect-ratio:4/3}
    .tk-moral-box{background:rgba(245,196,81,0.16);border-left:3px solid #D97706;padding:8px 12px;border-radius:0 8px 8px 0;margin-top:10px}
    .tk-3d-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin-top:12px;padding:10px;background:var(--bg-soft);border-radius:10px;font-size:0.82rem}
    .tk-script-pre{white-space:pre-wrap;font-family:inherit;font-size:0.8rem;line-height:1.6;background:var(--bg-soft);border:1px solid var(--border);border-radius:10px;padding:12px;margin-top:8px;max-height:240px;overflow:auto}
    .tk-bp-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-top:16px}
    .tk-bp-step{display:flex;flex-direction:column;gap:4px;background:var(--card-bg,#FFF);border:1px solid var(--border);border-radius:12px;padding:14px;font-size:0.86rem}
    .tk-bp-min{font-weight:800;color:var(--crimson);font-size:0.78rem;text-transform:uppercase;letter-spacing:0.05em}
    .tk-mod-list{margin:0;padding-left:18px;font-size:0.87rem;line-height:1.68;color:var(--ink-2)}
    .tk-age-pill{font-size:0.75rem;font-weight:600;padding:3px 9px;border-radius:999px;background:var(--bg-soft);color:var(--ink-2)}
    .tk-filter-bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:18px}
    .tk-filter-btn{border:1px solid var(--border);background:var(--card-bg,#FFF);color:var(--ink);border-radius:999px;padding:7px 14px;font-size:0.84rem;font-weight:600;cursor:pointer}
    .tk-filter-btn.active{background:var(--crimson);color:#FFF;border-color:var(--crimson)}
    .tk-status-live{font-size:0.74rem;font-weight:700;color:#047857;background:#D1FAE5;padding:2px 9px;border-radius:999px}
    .tk-status-queue{font-size:0.74rem;font-weight:700;color:#92400E;background:#FEF3C7;padding:2px 9px;border-radius:999px}
  </style>'''

    body_html = f'''
    <section class="vwa-section-sm" style="border-bottom:1px solid var(--border);background:var(--bg-soft);">
      <div class="vwa-container">
        <nav class="vwa-breadcrumb"><a href="{r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <a href="{r}/classroom/">{bi("Classes", "வகுப்புகள்")}</a> <span>/</span> <span>{bi("Thirukkural Online Classes", "திருக்குறள் இணைய வகுப்புகள்")}</span></nav>
        <div class="tk-hero-grid" style="margin-top:14px;">
          <div>
            <div class="vwa-invocation"><strong>{bi("Thirukkural Living Academy · Live + Pre-Recorded", "திருக்குறள் வாழ்வியல் வகுப்பறை · நேரலை + முன்பதிவு")}</strong></div>
            <h1 class="vwa-h1" style="margin-top:8px;">{bi(data['title']['en'], data['title']['ta'], data['title']['hi'], data['title']['te'])}</h1>
            <p class="vwa-lead">{bi(data['subtitle']['en'], data['subtitle']['ta'], data['subtitle']['hi'], data['subtitle']['te'])}</p>
            <div class="tk-stat-row">
              <span class="tk-stat-pill">📜 {bi("133 Adhikarams · 1,330 Kurals", "133 அதிகாரங்கள் · 1,330 குறள்கள்")}</span>
              <span class="tk-stat-pill">🎬 {bi("Pre-Recorded 1080p Video & Audio", "1080p காணொளி & ஒலி வகுப்புகள்")}</span>
              <span class="tk-stat-pill">📡 {bi("4 Global Live Q&A Circles", "4 உலகளாவிய நேரலை வட்டங்கள்")}</span>
              <span class="tk-stat-pill">📚 {bi("4 Live Companion Books Included", "4 பாடநூல்கள் இணைக்கப்பட்டுள்ளன")}</span>
            </div>
            <div style="display:flex;gap:12px;flex-wrap:wrap;">
              <a class="vwa-btn vwa-btn-crimson" href="#sample-classes">{bi("▶ Play Sample Lessons", "▶ மாதிரி வகுப்புகளைக் காண்க")}</a>
              <a class="vwa-btn vwa-btn-primary" href="#live-classes">{bi("📡 Join Weekly Live Classes", "📡 நேரலை வகுப்புகளில் இணைக")}</a>
              <a class="vwa-btn vwa-btn-outline" href="#companion-books">{bi("📚 Open Thirukkural Books", "📚 திருக்குறள் நூல்கள்")}</a>
            </div>
          </div>
          <div class="tk-teacher-panel">
            <div style="display:flex;align-items:center;gap:16px;margin-bottom:14px;">
              <img src="{r}/{e(vs['teacher_avatar'])}" alt="Teacher Lotus" class="tk-medallion">
              <div>
                <div style="font-size:0.75rem;color:#FDE68A;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;">{bi("Lead Instructor · Open-Source Voice Remix", "முதன்மை ஆசிரியை · திறந்தநிலை குரல் கலவை")}</div>
                <div style="font-size:1.3rem;font-weight:800;color:#FFF;margin:2px 0;">{bi("Teacher Lotus (ஆசிரியை தாமரை)", "ஆசிரியை தாமரை (Teacher Lotus)")}</div>
                <div style="font-size:0.8rem;color:#CBD5E1;">{bi(f"Lotus PVC × OmniVoice Studio Remix · {sim_val} acoustic timbre match · $0 API", f"தாமரை PVC × OmniVoice கலவைக் குரல் · {sim_val} குரல் ஒற்றுமை")}</div>
              </div>
            </div>
            <div style="background:rgba(255,255,255,0.08);border:1px solid rgba(255,255,255,0.16);border-radius:12px;padding:12px;">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px;font-size:0.8rem;">
                <strong style="color:#FDE68A;">🎙️ {bi("Hear Teacher Lotus Remix Preview", "ஆசிரியை தாமரை கலவைக் குரல் மாதிரி")}</strong>
                {preview_dl}
              </div>
              <audio controls preload="none" src="{e(preview_mp3)}" style="width:100%;height:36px;"></audio>
            </div>
            <div style="margin-top:12px;display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;font-size:0.78rem;color:#E2E8F0;">
              <span>✅ {bi("Zero subscription fees · Open to every family", "கட்டணமில்லா திறந்த கல்வி · அனைத்துக் குடும்பங்களுக்கும்")}</span>
              <a href="{r}/gurus/" style="color:#FDE68A;font-weight:700;text-decoration:none;">{bi("Ask Live AI Guru →", "நேரலை AI குருவிடம் கேள் →")}</a>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="vwa-section" id="sample-classes">
      <div class="vwa-container">
        <div class="vwa-section-head">
          <div>
            <div class="vwa-eyebrow">{bi("Pre-Recorded Sample Lessons · Video + Audio + Living Stories", "முன்பதிவு மாதிரி வகுப்புகள் · காணொளி + ஒலி + வாழ்வியல் கதைகள்")}</div>
            <h2 class="vwa-h2">{bi("Watch & Listen to Sample Thirukkural Classes", "திருக்குறள் மாதிரி வகுப்புகளைக் காணுங்கள் & கேளுங்கள்")}</h2>
            <p class="vwa-lead" style="margin-top:6px;">{bi("Each class pairs clear Tamil chanting, plain-language meaning, an illustrated story, 3D daily practice, and a full classroom video narrated in Teacher Lotus's OmniVoice remix.", "ஒவ்வொரு வகுப்பும் தெளிவான குறள் பாராயணம், எளிய பொருள், வாழ்வியல் கதை, 3D அன்றாடப் பயிற்சி மற்றும் ஆசிரியை தாமரையின் கலவைக் குரலுடன் அமைந்துள்ளது.")}</p>
          </div>
        </div>
        <div class="tk-samples-grid">
          {"".join(sample_cards_html)}
        </div>
      </div>
    </section>

    <section class="vwa-section vwa-section-tint" id="live-classes">
      <div class="vwa-container">
        <div class="vwa-section-head">
          <div>
            <div class="vwa-eyebrow">{bi("Live Weekly Classes & Family Q&A Circles", "வாராந்திர நேரலை வகுப்புகள் & குடும்ப கேள்வி–பதில்")}</div>
            <h2 class="vwa-h2">{bi("Join a Live Interactive Thirukkural Circle", "வாராந்திர நேரலை திருக்குறள் வட்டத்தில் இணையுங்கள்")}</h2>
            <p class="vwa-lead" style="margin-top:6px;">{bi("Parent-visible 45-minute weekly live sessions across four global timezones, plus 24×7 AI Thirukkural tutoring and YouTube Livestream replays.", "நான்கு உலகளாவிய நேர மண்டலங்களில் பெற்றோர் முன்னிலையில் நடைபெறும் 45 நிமிட நேரலை வகுப்புகள் மற்றும் யூடியூப் நேரலைப் பதிவுகள்.")}</p>
          </div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;">
            <a class="vwa-btn vwa-btn-crimson" href="{e(data['live_classes']['youtube_live_url'])}" target="_blank" rel="noopener">{bi("📺 YouTube Live Channel", "📺 யூடியூப் நேரலை")}</a>
            <a class="vwa-btn vwa-btn-outline" href="{r}/gurus/">{bi("🧘 24×7 Live AI Guru", "🧘 24×7 நேரலை AI குரு")}</a>
          </div>
        </div>
        <div class="vwa-book-grid">
          {"".join(live_cards_html)}
        </div>
        <div style="margin-top:24px;">
          <h3 class="vwa-h3">{bi("Every 45-Minute Live Class Follows 4 Calm Steps", "ஒவ்வொரு 45 நிமிட நேரலை வகுப்பின் 4 அமைதியான நிலைகள்")}</h3>
          <div class="tk-bp-grid">{blueprint_html}</div>
        </div>
        <div class="vwa-card" style="margin-top:22px;">
          <div style="display:grid;grid-template-columns:1.2fr 1fr;gap:20px;align-items:center;">
            <div>
              <div class="vwa-eyebrow" style="margin-bottom:4px;">{bi("Instant Calendar Invite · Free & Optional", "உடனடி நாட்காட்டி நினைவூட்டல் · இலவசம்")}</div>
              <h3 class="vwa-h3" style="margin-bottom:6px;">{bi("Reserve Your Weekly Live Thirukkural Seat", "வாராந்திர நேரலை வகுப்பு நினைவூட்டலைப் பெறுக")}</h3>
              <p style="font-size:0.88rem;color:var(--ink-2);margin:0;">{bi("Pick your preferred timezone batch and download a recurring weekly `.ics` calendar reminder immediately — no payment or mandatory login.", "உங்கள் நேர மண்டலத்தைத் தேர்ந்தெடுத்து வாராந்திர நாட்காட்டி நினைவூட்டலை உடனே பதிவிறக்கம் செய்யுங்கள்.")}</p>
            </div>
            <form id="tkLiveReserveForm" style="display:flex;flex-direction:column;gap:10px;">
              <input id="tkLearnerName" type="text" placeholder="Learner / Family Name (e.g. Ananya & Family)" required style="padding:10px 12px;border:1px solid var(--border);border-radius:10px;">
              <select id="tkBatchPick" style="padding:10px 12px;border:1px solid var(--border);border-radius:10px;">
                <option value="americas">Americas — Sat 10:30 AM EST / 7:30 AM PST</option>
                <option value="india">India, SL &amp; Gulf — Sat 7:30 PM IST &amp; Sun 4:00 PM IST</option>
                <option value="europe">UK &amp; Europe — Sun 11:00 AM GMT / 12:00 PM CET</option>
                <option value="apac">SG, MY &amp; ANZ — Sun 11:00 AM SGT / 2:00 PM AEST</option>
              </select>
              <button type="submit" class="vwa-btn vwa-btn-primary">{bi("📅 Download Weekly Live Class Reminder (.ics)", "📅 வாராந்திர நேரலை நினைவூட்டல் (.ics) பதிவிறக்கு")}</button>
              <div id="tkLiveStatus" style="font-size:0.82rem;color:#047857;font-weight:600;" aria-live="polite"></div>
            </form>
          </div>
        </div>
      </div>
    </section>

    <section class="vwa-section" id="curriculum-roadmap">
      <div class="vwa-container">
        <div class="vwa-section-head">
          <div>
            <div class="vwa-eyebrow">{bi("Complete 3-Tier · 12-Module Syllabus", "முழு 3-பால் · 12-தொகுதி பாடத்திட்டம்")}</div>
            <h2 class="vwa-h2">{bi("All 133 Adhikarams & 1,330 Kurals Roadmap", "133 அதிகாரங்கள் & 1,330 குறள்களுக்கான வகுப்புப் பாதை")}</h2>
          </div>
        </div>
        <div class="vwa-book-grid" style="grid-template-columns:repeat(auto-fit,minmax(300px,1fr));margin-bottom:28px;">
          {"".join(tiers_html)}
        </div>
        <h3 class="vwa-h3" style="margin-bottom:12px;">{bi("Lesson Stories & Recording Scripts Library (Filter by Paal)", "வகுப்புக் கதைகள் & ஒலிப்பதிவு உரைகள் நூலகம்")}</h3>
        <div class="tk-filter-bar">
          <button type="button" class="tk-filter-btn active" data-tk-filter="all">{bi("All Lessons (8)", "அனைத்தும் (8)")}</button>
          <button type="button" class="tk-filter-btn" data-tk-filter="1">{bi("Arathuppal · Virtue (4)", "அறத்துப்பால் (4)")}</button>
          <button type="button" class="tk-filter-btn" data-tk-filter="2">{bi("Porutpal · Learning & Leadership (4)", "பொருட்பால் (4)")}</button>
        </div>
        <div class="vwa-book-grid" id="tkLessonGrid">
          {"".join(library_cards_html)}
        </div>
      </div>
    </section>

    <section class="vwa-section vwa-section-tint" id="companion-books">
      <div class="vwa-container">
        <div class="vwa-section-head">
          <div>
            <div class="vwa-eyebrow">{bi("Already Live in the Gurukulam Library", "குருகுல நூலகத்தில் ஏற்கனவே வெளியிடப்பட்ட நூல்கள்")}</div>
            <h2 class="vwa-h2">{bi("Companion Thirukkural Textbooks, Atlases & Musical Albums", "திருக்குறள் பாடநூல்கள், அட்லஸ் & 125 இசை அதிகாரங்கள்")}</h2>
            <p class="vwa-lead" style="margin-top:6px;">{bi("Every online class connects directly to our existing illustrated Thirukkural textbooks, illuminated Scroll Atlas PDF, 3-Edition Research Notebook, and 125 musical Thirukkural chapters.", "ஒவ்வொரு வகுப்பும் நம் தளத்தில் உள்ள திருவள்ளுவர் பாடநூல், ஒப்பீட்டு உரை நூல், ஆட்சியியல் நூல், ஆராய்ச்சி நோட்புக் மற்றும் 125 இசைப் பாடல் அதிகாரங்களுடன் இணைக்கப்பட்டுள்ளது.")}</p>
          </div>
          <div style="display:flex;gap:10px;flex-wrap:wrap;">
            <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="{r}/audio/">{bi("🎵 125 Musical Chapters", "🎵 125 இசை அதிகாரங்கள்")}</a>
            <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="{r}/videos/">{bi("🎬 8 Thirukkural Video Playlists", "🎬 8 திருக்குறள் காணொளித் தொகுப்புகள்")}</a>
          </div>
        </div>
        <div class="vwa-book-grid">
          {"".join(books_html)}
        </div>
      </div>
    </section>
    '''

    extra_scripts = '''
  <script>
    (function(){
      document.querySelectorAll("[data-tk-filter]").forEach(function(btn){
        btn.addEventListener("click", function(){
          document.querySelectorAll("[data-tk-filter]").forEach(function(b){ b.classList.remove("active"); });
          btn.classList.add("active");
          var f = btn.getAttribute("data-tk-filter");
          document.querySelectorAll("#tkLessonGrid .tk-lib-card").forEach(function(card){
            card.style.display = (f === "all" || card.getAttribute("data-tier") === f) ? "" : "none";
          });
        });
      });
      var form = document.getElementById("tkLiveReserveForm");
      if (form) {
        form.addEventListener("submit", function(ev){
          ev.preventDefault();
          var name = (document.getElementById("tkLearnerName").value || "Learner").trim();
          var batch = document.getElementById("tkBatchPick").value;
          var meta = {
            americas: {day:"SA", dt:"20270102T153000Z", label:"Americas (Sat 10:30 AM EST)"},
            india:    {day:"SA", dt:"20270102T140000Z", label:"India, SL & Gulf (Sat 7:30 PM IST)"},
            europe:   {day:"SU", dt:"20270103T110000Z", label:"UK & Europe (Sun 11:00 AM GMT)"},
            apac:     {day:"SU", dt:"20270103T030000Z", label:"SG, MY & ANZ (Sun 11:00 AM SGT)"}
          }[batch] || {day:"SA", dt:"20270102T140000Z", label:"Weekly Circle"};
          var ics = [
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//Guru Kula Desam//Thirukkural Online Classes//EN",
            "BEGIN:VEVENT",
            "SUMMARY:Thirukkural Live Online Class — Teacher Lotus (" + meta.label + ")",
            "DTSTART:" + meta.dt,
            "DURATION:PT45M",
            "RRULE:FREQ=WEEKLY;BYDAY=" + meta.day,
            "DESCRIPTION:Registered for " + name + ". Watch live at https://www.youtube.com/@guru-kula-desam/streams and study lessons at https://gurukuladesam.org/thirukkural-classes/",
            "URL:https://gurukuladesam.org/thirukkural-classes/",
            "END:VEVENT",
            "END:VCALENDAR"
          ].join("\\r\\n");
          var blob = new Blob([ics], {type:"text/calendar;charset=utf-8"});
          var a = document.createElement("a");
          a.href = URL.createObjectURL(blob);
          a.download = "thirukkural-live-class-" + batch + ".ics";
          a.click();
          var st = document.getElementById("tkLiveStatus");
          if (st) st.textContent = "✓ Seat reminder downloaded for " + name + " (" + meta.label + ")!";
        });
      }
    })();
  </script>'''

    html = bas.render_shell(
        rel_path=rel_path,
        title="Thirukkural Online Classes — Live & Pre-Recorded Audio, Video & Stories | Guru Kula Desam",
        description="Free structured Thirukkural Online Classes with Teacher Lotus audio, 1080p video classes, illustrated stories, weekly live circles, and 4 companion books.",
        active_nav="classroom",
        body_html=body_html,
        academy=academy,
        extra_head=extra_head,
        extra_scripts=extra_scripts,
    )
    out_file = ROOT / rel_path
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(html, encoding="utf-8")
    print(f"Wrote {out_file} ({len(html):,} bytes)")
    return out_file


if __name__ == "__main__":
    build_page()
