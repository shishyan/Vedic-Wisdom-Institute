"""Parallel authoring workflow for ALL 133 Thirukkural Adhikaram Chapter Scripts (266 Stories, 1,330 Kurals).

Fans out 14 concurrent authoring agents (10 chapters per batch) so every single Adhikaram
is deeply authored — zero templates, zero shortcuts — grounded in:
  - No blind faith; Illara Dharma (இல்லற அறம்) & discerning inquiry (like the Nayanar series)
  - Exact 4D sequence: Duty -> Dignity -> Discipline -> Divinity
  - True definition of Duty: what your conscience quietly reminds you of with guilt if left undone
  - All 6 Acts of Virtuous Living + 4th Purushartha (Veeduperu / Thiruvarutpayan & Avvaiyar's wisdom)
  - 2 Distinct Stories from 2 Distinct Perspectives per Adhikaram (266 stories total)
  - Warm, natural, easy-to-follow conversational Tamil ready for BOTH live voiceover AND ElevenLabs Lotus
"""
import json
from pathlib import Path

ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
INDEX_PATH = ROOT / "data/thirukkural_133_index.json"
OUT_DIR = ROOT / "data/thirukkural_133_chapters"
OUT_DIR.mkdir(parents=True, exist_ok=True)

index_data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
all_chs = [c["ch"] for c in index_data["chapters"]]

# Build 14 batches of ~10 chapters each; skip chapters already cleanly written
batches = []
for i in range(0, len(all_chs), 10):
    sl = all_chs[i:i + 10]
    todo = [ch for ch in sl if not (OUT_DIR / f"ch_{ch:03d}.json").exists()]
    if todo:
        batches.append((sl[0], sl[-1], todo))

phase("Author 133 Adhikaram Chapter Scripts (266 Distinct Stories)")
log(f"Launching {len(batches)} parallel authoring batches covering {sum(len(b[2]) for b in batches)} Adhikarams...")

SYSTEM_RULES = """You are a master Tamil philosopher, storyteller, and curriculum author for Guru Kula Desam (gurukuladesam.org).

MANDATORY PHILOSOPHICAL & EDITORIAL INVARIANTS (ZERO EXCEPTIONS):
1. NO BLIND FAITH — GROUNDED IN ILLARA DHARMA (இல்லற அறம்):
   - Like our Nayanar series where we thoughtfully question the intention behind devotion, NEVER preach blind faith or mechanical ritual.
   - Show that when a person lives virtuously in daily householder & civic life, grace and everything else follow naturally.
2. EXACT 4D SEQUENCE (IN THIS EXACT ORDER):
   - Duty (கடமை) -> Dignity (கண்ணியம்) -> Discipline (கட்டுப்பாடு) -> Divinity (தெய்வீகம்).
3. TRUE DEFINITION OF DUTY (கடமை):
   - Never treat duty as blind rule-obedience.
   - Duty is defined by CONSCIENCE (மனசாட்சி): "எதைச் செய்யாமல் விட்டால் நம் மனசாட்சி நம்மைக் குற்ற உணர்வோடு தட்டி எழுப்புமோ, அதுவே நம் உண்மையான கடமை." Even divine service is a genuine duty ONLY when one's conscience genuinely calls to it.
4. ALL 6 ACTS OF VIRTUOUS LIVING + 4TH PURUSHARTHA (வீடுபேறு):
   - While current Thirukkural places 3 Purusharthas in our hands (அறம், பொருள், இன்பம்), the 4th — வீடுபேறு (Liberation) — shines through திருவருட்பயன் / ஔவையார் மரபு.
   - Ground every chapter's wisdom naturally in the 6 Acts of Virtuous Living:
     (1) தன் மனசாட்சிக் கடமை (Conscience-Awakened Self-Duty)
     (2) இல்லறம் & தென்புலத்தார் / சுற்றம் பேணல் (Family, Parents & Ancestral Care)
     (3) விருந்தோம்பல் & ஒப்புரவு ஈகை (Hospitality & Compassionate Giving)
     (4) நல்வழி உழைப்பு & சமுதாய நீதி (Righteous Livelihood & Civic Integrity)
     (5) பல்லுயிர் அருள் & இயற்கை அறம் (Compassion for All Creatures & Nature)
     (6) மனசாட்சித் தெய்வத் தொண்டு & வீடுபேறு (Conscience-Born Service & Inner Liberation)
5. TWO DISTINCT STORIES FROM TWO DISTINCT PERSPECTIVES PER ADHIKARAM:
   - Story 1 (Perspective A): e.g., Everyday householder, parent, youth, or modern workplace/home dilemma questioning blind habit/mechanical duty and discovering the Adhikaram's living truth.
   - Story 2 (Perspective B): A completely different human vantage point (e.g., elder, artisan, farmer, merchant, leader, friend, spouse, classical Tamil/village/town character — the opposite side of the human mirror) revealing the EXACT SAME Adhikaram essence!
   - Never repeat character names or plots across chapters. Every story must feel fresh, deeply human, culturally grounded in Tamil life, and 3 rich paragraphs (~130–190 Tamil words each).
6. DUAL VOICEOVER-READY CONVERSATIONAL TAMIL (WIFE'S LIVE VOICEOVER + ELEVENLABS LOTUS):
   - Register: பண்பட்ட எளிய பேச்சுத் தமிழ் — warm, easy-to-follow conversational Tamil (not street slang / not too casual, yet NEVER stiff textbook prose).
   - Punctuation hygiene (CRITICAL for ElevenLabs & human reading):
     * ZERO `...`, ZERO `—`, ZERO `–` inside `voiceover_script_ta`.
     * Place commas and periods ONLY at natural Tamil speaking breath pauses.
     * Include clean pause markers: `[PAUSE:0.55]`, `[PAUSE:0.90]`, `[PAUSE:1.35]`.
     * Every chapter's `voiceover_script_ta` MUST smoothly cover:
       (a) Warm greeting + Adhikaram introduction (naming Paal, Iyal, Adhikaram & key Kurals of the 10)
       (b) Essence of all 10 Kurals through Duty (conscience) -> Dignity -> Discipline -> Divinity & Illara Dharma
       (c) Story 1 (Perspective A) told naturally aloud
       (d) Smooth bridge ("இப்போது இதே கருத்தை வேறொரு பார்வையில் பார்க்கலாமா?") + Story 2 (Perspective B) told naturally aloud
       (e) Synthesis linking the 6 Acts of Virtuous Living & Veeduperu (திருவருட்பயன் / வீடுபேறு) + conscience reflection question + calm closing.
"""

SCHEMA = {
    "type": "object",
    "properties": {
        "batch": {"type": "string"},
        "chapters_written": {"type": "array", "items": {"type": "integer"}},
        "verified_count": {"type": "integer"},
    },
    "required": ["batch", "chapters_written", "verified_count"],
}

def make_batch_agent(b):
    start_ch, end_ch, todo = b
    prompt = f"""{SYSTEM_RULES}

YOUR ASSIGNMENT:
Author Adhikarams {todo} (from batch Ch {start_ch:03d}–{end_ch:03d}) for Guru Kula Desam Thirukkural Online Classes.

STEP 1: Read `/home/shishyan/GitHub/GuruKulaDesam-University/data/thirukkural_133_index.json` using a short Python command to inspect ONLY the exact 10 Kurals, Paal, Iyal, and Adhikaram name for chapters {todo}.
STEP 2: For EACH chapter `ch` in {todo}, write `/home/shishyan/GitHub/GuruKulaDesam-University/data/thirukkural_133_chapters/ch_{{ch:03d}}.json` with this EXACT JSON structure:
{{
  "ch": <int>,
  "code": "TK-CH<03d>",
  "paal_ta": "<exact paal>",
  "iyal_ta": "<exact iyal>",
  "adhikaram_ta": "<exact adhikaram>",
  "adhikaram_en": "<clear conceptual English title>",
  "kural_range": "<start>–<end>",
  "featured_kural_num": <int one of the 10>,
  "featured_kural_ta": "<exact 2-line Tamil Kural from index>",
  "featured_kural_translit": "<clean phonetic transliteration>",
  "chapter_essence_ta": "<2-3 warm conversational Tamil sentences capturing all 10 Kurals through conscience & Illara Dharma>",
  "chapter_essence_en": "<clear 2-sentence English summary>",
  "conscience_duty_lens_ta": "<1-2 crisp sentences explaining why this Adhikaram is a conscience-born duty, not blind faith>",
  "four_d": {{
    "duty": "<1. கடமை (Duty — conscience-defined)>",
    "dignity": "<2. கண்ணியம் (Dignity)>",
    "discipline": "<3. கட்டுப்பாடு (Discipline)>",
    "divinity": "<4. தெய்வீகம் (Divinity & வீடுபேறு / திருவருட்பயன் link)>"
  }},
  "six_acts_tags": ["<pick 2-3 matching acts from the 6 Acts of Virtuous Living in Tamil>"],
  "story_1": {{
    "perspective_ta": "<short label e.g. இல்லறப் பார்வை • குடும்பத் தலைவி / இளைஞர்>",
    "perspective_en": "<short English perspective label>",
    "title_ta": "<evocative Tamil story title>",
    "title_en": "<English title>",
    "paragraphs_ta": ["<para 1>", "<para 2>", "<para 3>"],
    "summary_en": "<2-3 sentence English summary>",
    "takeaway_ta": "<1 crisp Tamil sentence>"
  }},
  "story_2": {{
    "perspective_ta": "<distinct contrasting perspective e.g. முதியவர் / தொழிலாளி / தலைவர் / சங்க கால பார்வை>",
    "perspective_en": "<distinct English perspective label>",
    "title_ta": "<evocative Tamil story title>",
    "title_en": "<English title>",
    "paragraphs_ta": ["<para 1>", "<para 2>", "<para 3>"],
    "summary_en": "<2-3 sentence English summary>",
    "takeaway_ta": "<1 crisp Tamil sentence>"
  }},
  "reflect_question_ta": "<1 thoughtful conscience question for the family>",
  "daily_action_ta": "<1 concrete daily practice>",
  "voiceover_script_ta": "<FULL continuous spoken Tamil script (~420-580 words) with [PAUSE:0.55], [PAUSE:0.90], [PAUSE:1.35] markers, ZERO '...'/'—'/'–', covering greeting + Adhikaram & key Kurals + Duty/Dignity/Discipline/Divinity + Story 1 + Story 2 + 6 Acts/Veeduperu closing>"
}}

STEP 3: Verify via Python that every single JSON file in {todo} parses cleanly, has all required keys, has NO `...`/`—`/`–` in `voiceover_script_ta`, has 3 non-empty paragraphs in both `story_1` and `story_2`, and has distinct titles/perspectives for `story_1` and `story_2`.
STEP 4: Call `finish` with `{{"batch": "Ch {start_ch:03d}-{end_ch:03d}", "chapters_written": {todo}, "verified_count": {len(todo)}}}`.
"""
    return agent(prompt, SCHEMA, role=f"Thirukkural Ch {start_ch:03d}-{end_ch:03d}", type_name="self", model="inherit")

results = await parallel(batches, make_batch_agent)
total_done = sum(r["verified_count"] for r in results)
log(f"ALL BATCHES COMPLETE! Verified chapters: {total_done}")
print(json.dumps({"batches": len(results), "total_verified": total_done}, indent=2))
