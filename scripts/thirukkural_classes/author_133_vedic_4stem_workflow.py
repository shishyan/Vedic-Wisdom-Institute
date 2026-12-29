"""Parallel authoring workflow to upgrade ALL 132 remaining Thirukkural Adhikarams (CH 002–133)
to the user-approved CH 001 Gold Standard:
  - ONE rich, detailed 5-paragraph authentic Vedic / Upanishad / Itihasa (Ramayana, Mahabharata,
    Bhagavata) / Purana / Classical Tamil Saint (Nayanar, Azhwar, Sangam, Avvaiyar, Dharma Kings)
    historical story per Adhikaram (ZERO made-up modern/local stories; NO story_2)
  - 4 Key Pillar Kurals (`featured_kurals_nums`) narrated deeply in conversational Tamil
  - 6 Remaining `outro_kurals` (verbatim couplets from thirukkural_all.json + crisp Tamil meanings)
    displayed visually during the Outro Song (`கடவுளைக் கடலுள்...` / Outro.wav)
  - Exact Thala Varalaru 4-stem script markers: `[INTERLUDE]` before Vedic story, `[INTERLUDE]`
    before 4D + 6 Acts reflection, `[OUTRO_SONG]` at the end
  - Zero blind faith; grounded in Illara Dharma (இல்லற அறம்), conscience-defined Duty, exact 4D
    order (Duty -> Dignity -> Discipline -> Divinity), 6 Acts of Virtuous Living, and
    4th Purushartha (வீடுபேறு / திருவருட்பயன் & Avvaiyar wisdom)
  - Clean `#4` Lotus OmniVoice narration punctuation (ZERO `...`, `—`, `–`)
"""
import json
from pathlib import Path

ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
INDEX_PATH = ROOT / "data/thirukkural_133_index.json"
ALL_KURALS_PATH = Path("/home/shishyan/GitHub/Shishyan/GuruKulaDesam/production/thirukkural_all.json")
OUT_DIR = ROOT / "data/thirukkural_133_chapters"
CH1_EXAMPLE_PATH = OUT_DIR / "ch_001.json"

# Chapters 2..133: check which ones have NOT yet been upgraded to the v3 Vedic single-story 4-stem format
def is_v3_upgraded(ch: int) -> bool:
    p = OUT_DIR / f"ch_{ch:03d}.json"
    if not p.exists():
        return False
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        vo = d.get("voiceover_script_ta", "")
        return (
            d.get("format_version") == "v3_vedic_4stem"
            and len(d.get("featured_kurals_nums") or []) == 4
            and len(d.get("outro_kurals") or []) == 6
            and "story_2" not in d
            and len((d.get("story_1") or {}).get("paragraphs_ta") or []) >= 4
            and vo.count("[INTERLUDE]") == 2
            and "[OUTRO_SONG]" in vo
        )
    except Exception:
        return False

all_target = list(range(2, 134))
todo_all = [ch for ch in all_target if not is_v3_upgraded(ch)]

# Assign distinct primary historical source pools per batch so all 132 stories stay 100% unique & elevated
BATCH_SOURCE_GUIDES = [
    (2, 11,   "Rig/Yajur Veda Rishis, Mahabharata Vana/Adi Parva (Rishyasringa, Agastya, Yayati, Shibi, Rantideva, Ushinara, Mudgala, Prahlada, Savitri, Harishchandra — NOT Dharmavyadha/Kaushika used in Ch 1)"),
    (12, 21,  "Upanishads (Chandogya, Brihadaranyaka, Katha, Taittiriya) & Valmiki Ramayana Ayodhya/Bala Kanda (Satyakama Jabala, Nachiketa, Janaka-Yajnavalkya, Bharata, Lakshmana, Guha, Jatayu, Shabari, Vasishtha, Vishwamitra)"),
    (22, 31,  "Srimad Bhagavatam & Vishnu/Shiva Puranas (Dhruva, Ambarisha, Gajendra, Markandeya, Sudama/Kuchela, Bali-Vamana, Parikshit, Puranjana, Bharata/Jadabharata, Prithu)"),
    (32, 41,  "63 Nayanars (Periyapuranam — grounded in dharma & conscience, questioning blind ritual) & 12 Azhwars (Appar, Sundarar, Sambandar, Manikkavacakar, Kannappar, Karaikkal Ammaiyar, Thirumangai, Andal, Kulasekara, Nammazhwar)"),
    (42, 51,  "Mahabharata Sabha/Udyoga/Shanti Parva Royal Wisdom (Vidura, Bhishma, Yudhishthira's Yaksha Prasna, Sanatsujata, Krishna's peace embassy, Draupadi, Vikarna, Kunti, Gandhari, Dhritarashtra)"),
    (52, 61,  "Classical Tamil Sangam & Chola/Pandya/Chera Dharma Kings (Manu Needhi Cholan, Pari, Ori, Kari, Adhiyaman-Avvaiyar, Kopperuncholan-Pisirandaiyar, Karikalan, Nedunchezhiyan, Pegan, Nalli)"),
    (62, 71,  "Valmiki Ramayana Aranya/Kishkindha/Sundara/Yuddha Kanda Leadership & Valor (Hanuman, Sugriva, Vibhishana, Angada, Jambavan, Nala-Nila, Trijata, Mandodari, Sampati, Maricha's counsel)"),
    (72, 81,  "Upanishadic & Vedic Sages + Arthashastra/Niti Legends (Chanakya-Chandragupta, Gargi, Maitreyi, Uddalaka-Shvetaketu, Raikva, Narada-Sanatkumara, Pippalada, Ashtavakra, Dattatreya's 24 gurus, Shaunaka)"),
    (82, 91,  "Mahabharata Drona/Karna/Shalya/Ashvamedhika Parva & Panchatantra/Hitopadesha Vedic Wisdom (Ekalavya, Karna's charity, Abhimanyu, Nakula-Sahadeva, Satyaki, Arjuna-Urvashi, Ashwatthama's caution, Utanka, Nahusha, Yayati's warning)"),
    (92, 101, "Devotional Saints, Siddhars & Temple Heritage (Tirumular, Avvaiyar, Pattinathar, Arunagirinathar, Thiruvalluvar-Vasuki, Kapilar, Nakkeerar, Adi Shankaracharya, Ramanujacharya, Vallalar)"),
    (102, 111,"Puranic Heroines, Devotees & Dharma Exemplars (Arundhati, Anasuya, Lopamudra, Damayanti, Madalasa, Devahuti, Renuka, Meera, Akka Mahadevi, Gargi-Janaka court; Ch 109-111 elevated noble love: Shiva-Parvati, Rama-Sita, Rukmini-Krishna)"),
    (112, 122,"Classical Itihasa & Sangam Noble Domestic Love & Devotion — 100% dignified family-safe (Nala-Damayanti, Savitri-Satyavan, Shakuntala-Dushyanta, Vasishtha-Arundhati, Agastya-Lopamudra, Atri-Anasuya, Kannagi-Kovalan, Sangam Kuruntokai/Narrinai noble householder loyalty, Usha-Aniruddha, Sita in Ashoka Vana, Andal's devotion)"),
    (123, 133,"Classical Itihasa, Purana & Sangam Reconciliation, Patience & Deep Devotional Union — 100% dignified family-safe (Rama-Sita reunion, Parvati's penance for Shiva, Damayanti's Swayamvara test of Nala, Rukmini's letter to Krishna, Subhadra-Arjuna, Draupadi-Yudhishthira counsel, Mandodari's dharma counsel, Sangam Ainkurunuru/Akananuru noble family harmony, Vasuki-Thiruvalluvar domestic serenity, Kopperundevi, Meenakshi-Sundareswarar Madurai heritage)"),
]

batches = []
for s_ch, e_ch, guide in BATCH_SOURCE_GUIDES:
    todo = [ch for ch in range(s_ch, e_ch + 1) if ch in todo_all]
    if todo:
        batches.append((s_ch, e_ch, todo, guide))

phase("Author 132 Vedic-Story 4-Stem Thirukkural Episodes (CH 002–133)")
log(f"Launching {len(batches)} parallel authoring batches covering {sum(len(b[2]) for b in batches)} Adhikarams...")

SYSTEM_RULES = """You are a master Tamil philosopher, Vedic-Itihasa historian, storyteller, and curriculum author for Guru Kula Desam (gurukuladesam.org).

CRITICAL FORMAT & QUALITY INVARIANTS (ZERO EXCEPTIONS — MATCH ch_001.json EXACTLY):
1. ONE RICH, DETAILED AUTHENTIC HISTORICAL STORY PER ADHIKARAM (`story_1` ONLY — REMOVE/OMIT `story_2`!):
   - Every chapter MUST feature ONE deeply narrated, 5-paragraph authentic story from our Vedas, Upanishads, Itihasas (Valmiki Ramayana, Mahabharata, Srimad Bhagavatam), Puranas, or Classical Tamil Saints & Dharma Kings (Nayanars, Azhwars, Sangam kings/poets, Avvaiyar, Siddhars, Acharyas).
   - STRICTLY ZERO made-up modern/local stories (NO modern offices, NO apartments, NO smartphones, NO invented modern characters like Nithya/Praveen/Karthik!). Hearing and repeating the lives of the great ancients elevates our soul.
   - ZERO duplicate historical stories within your batch or duplicating CH 001 (Dharmavyadha & Sage Kaushika).
   - `story_1.paragraphs_ta` MUST have 5 rich, vivid Tamil paragraphs (~55–85 words each).
2. NO BLIND FAITH — GROUNDED IN ILLARA DHARMA (இல்லற அறம்):
   - Thoughtfully honor conscience and lived virtue over blind dogma or mechanical ritual.
   - Exact 4D sequence in EVERY chapter: 1. கடமை (Duty) -> 2. கண்ணியம் (Dignity) -> 3. கட்டுப்பாடு (Discipline) -> 4. தெய்வீகம் (Divinity).
   - True definition of Duty: "எதைச் செய்யாமல் விட்டால் நம் மனசாட்சி நம்மைக் குற்ற உணர்வோடு தட்டி எழுப்புமோ, அதுவே நம் உண்மையான கடமை."
   - Weave in the 6 Acts of Virtuous Living & the 4th Purushartha (வீடுபேறு / திருவருட்பயன் & Avvaiyar wisdom).
3. NARRATE ONLY 4 KEY PILLAR KURALS — SHOW REMAINING 6 KURALS DURING OUTRO SONG:
   - Pick the 4 strongest/most iconic Kurals out of the chapter's 10 -> `featured_kurals_nums: [n1, n2, n3, n4]` (sorted ascending, `featured_kural_num` MUST be one of them).
   - Put the EXACT 6 remaining Kurals (sorted ascending) into `outro_kurals`:
     `[{"num": <int>, "ta": "<EXACT Line1\\nLine2 from thirukkural_all.json>", "meaning_ta": "<crisp 1-sentence Tamil meaning adapted cleanly from mv/sp>"}]`.
   - NEVER alter or invent a single letter of any Thirukkural couplet — copy `Line1 + "\\n" + Line2` verbatim from `/home/shishyan/GitHub/Shishyan/GuruKulaDesam/production/thirukkural_all.json`!
4. EXACT 4-STEM BROADCAST SCRIPT STRUCTURE (`voiceover_script_ta`, ~520–660 Tamil words):
   - Act 1 (Greeting + Adhikaram intro + announce 4 key Kurals + mention that the remaining 6 Kurals will appear on screen during the Outro Song `கடவுளைக் கடலுள்` + deeply explain the 4 key Kurals through Illara Dharma).
   - Exact marker: `[INTERLUDE]`
   - Act 2 (Bridge celebrating how recalling our ancestors' Vedic/Itihasa history elevates the heart + tell the ONE detailed authentic historical story aloud vividly, clearly, and unhurriedly across ~260–340 Tamil words).
   - Exact marker: `[INTERLUDE]`
   - Act 3 (Synthesize the story into the exact 4D order Duty -> Dignity -> Discipline -> Divinity + 6 Acts of Virtuous Living + வீடுபேறு / திருவருட்பயன் + ask the family reflection question starting with `இன்று குடும்பத்தோடு` + calm closing inviting listeners to reflect on the remaining 6 Kurals during the `கடவுளைக் கடலுள்` outro song + `நன்றி, வணக்கம்.`)
   - Exact closing marker at the very end: `[OUTRO_SONG]`
5. STRICT VOICEOVER PUNCTUATION HYGIENE (FOR #4 LOTUS OMNIVOICE):
   - Warm, graceful, natural conversational Tamil (பண்பட்ட எளிய பேச்சுத் தமிழ்).
   - STRICTLY ZERO `...`, ZERO `—`, ZERO `–`, ZERO parentheses `()` inside `voiceover_script_ta`.
   - Use clean `[PAUSE:0.55]`, `[PAUSE:0.65]`, `[PAUSE:0.75]`, `[PAUSE:0.90]` breath markers between thoughts.
   - Include `"format_version": "v3_vedic_4stem"` in every JSON file!
   - NEVER use the banned phrases "Divine Music" or "தெய்வீக இசை".
"""

SCHEMA = {
    "type": "object",
    "properties": {
        "batch": {"type": "string"},
        "chapters_written": {"type": "array", "items": {"type": "integer"}},
        "stories_used": {"type": "array", "items": {"type": "string"}},
        "verified_count": {"type": "integer"},
    },
    "required": ["batch", "chapters_written", "stories_used", "verified_count"],
}

def make_batch_agent(b):
    s_ch, e_ch, todo, guide = b
    prompt = f"""{SYSTEM_RULES}

YOUR BATCH ASSIGNMENT:
Upgrade Adhikarams {todo} (batch Ch {s_ch:03d}–{e_ch:03d}) to the approved `v3_vedic_4stem` format matching `/home/shishyan/GitHub/GuruKulaDesam-University/data/thirukkural_133_chapters/ch_001.json`.

DEDICATED HISTORICAL SOURCE POOL FOR YOUR BATCH (use 10 distinct authentic stories from here so there is zero overlap with other batches):
{guide}

STEP 1: Read `/home/shishyan/GitHub/GuruKulaDesam-University/data/thirukkural_133_chapters/ch_001.json` as your exact schema gold reference, AND run a short Python script to inspect the exact Paal, Iyal, Adhikaram name, and all 10 verbatim Kurals + `mv`/`sp` meanings for chapters {todo} from:
  - `/home/shishyan/GitHub/GuruKulaDesam-University/data/thirukkural_133_index.json`
  - `/home/shishyan/GitHub/Shishyan/GuruKulaDesam/production/thirukkural_all.json`

STEP 2: For EACH chapter `ch` in {todo}, write `/home/shishyan/GitHub/GuruKulaDesam-University/data/thirukkural_133_chapters/ch_{{ch:03d}}.json` with these exact keys (NO `story_2` key!):
  - `ch`, `code`, `format_version` ("v3_vedic_4stem"), `paal_ta`, `iyal_ta`, `adhikaram_ta`, `adhikaram_en`, `kural_range`
  - `featured_kural_num`, `featured_kural_ta`, `featured_kural_translit`
  - `chapter_essence_ta`, `chapter_essence_en`, `conscience_duty_lens_ta`
  - `four_d` (`duty`, `dignity`, `discipline`, `divinity`)
  - `six_acts_tags` (3 Tamil tags)
  - `featured_kurals_nums` (4 sorted ints from the chapter's 10 Kurals)
  - `outro_kurals` (6 sorted objects `{{"num", "ta", "meaning_ta"}}` for the remaining 6 Kurals, with `ta` copied verbatim from `thirukkural_all.json`)
  - `story_1` (`perspective_ta`, `perspective_en`, `title_ta`, `title_en`, `paragraphs_ta` [5 rich paragraphs], `summary_en`, `takeaway_ta`)
  - `reflect_question_ta`, `daily_action_ta`, `voiceover_script_ta`

STEP 3: Run a Python verification script over ALL chapters in {todo} asserting:
  1. Valid JSON, `"format_version": "v3_vedic_4stem"`, NO `"story_2"` key.
  2. `len(featured_kurals_nums) == 4`, `len(outro_kurals) == 6`, union == exact 10 Kurals of that chapter.
  3. Every `outro_kurals[i]["ta"]` matches `thirukkural_all.json` verbatim.
  4. `len(story_1["paragraphs_ta"]) == 5` and all 5 paragraphs non-empty.
  5. `voiceover_script_ta` has `vo.count("[INTERLUDE]") == 2`, ends with `"[OUTRO_SONG]"`, contains `"குடும்பத்தோடு"` and `"கடவுளைக் கடலுள்"`, contains ZERO `...`, `—`, `–`, `(`, `)`, and ZERO `"தெய்வீக இசை"` / `"Divine Music"`.
  6. All `story_1.title_ta` in your batch are unique.

STEP 4: Call `finish` with `{{"batch": "Ch {s_ch:03d}-{e_ch:03d}", "chapters_written": {todo}, "stories_used": [<list of story_1.title_en>], "verified_count": {len(todo)}}}`.
"""
    return agent(prompt, SCHEMA, role=f"Vedic 4-Stem Ch {s_ch:03d}-{e_ch:03d}", type_name="self", model="inherit")

if batches:
    results = await parallel(batches, make_batch_agent)
    total_done = sum(r["verified_count"] for r in results)
    log(f"ALL {len(results)} BATCHES COMPLETE! Verified chapters: {total_done}")
    print(json.dumps({"batches": len(results), "total_verified": total_done, "details": results}, ensure_ascii=False, indent=2))
else:
    log("All 132 chapters (CH 002–133) already upgraded to v3_vedic_4stem!")
    print(json.dumps({"batches": 0, "total_verified": 132}))
