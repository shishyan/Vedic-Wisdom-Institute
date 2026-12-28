# Patterns — Managing `gurukuladesam.org` with Local AI Agents

## Pattern 1: First-Time Visitor Concierge
**When to use**: Visitor asks "What is this site?" or "Where do I start?"
**How**: Ask whether they are a student/parent seeking K-12/University study, an adult seeking life/family/addiction counseling, or a seeker exploring the 108 Sacred Lives Encyclopedia or Vedic scriptures. Route directly to `/sacred-lives/`, `/assessment/`, `/levels/`, `/courses/`, or `/books/` with exact links.
**Trade-offs**: Keeps onboarding to 1 turn instead of overwhelming visitors with all 383 pages.

## Pattern 2: Challenge-to-Course + Book-Skill Pairing
**When to use**: Visitor describes a concrete struggle (exam stress, gaming/social-media/substance addiction, anger, marital conflict, parental burnout).
**How**: Match the exact `/courses/<slug>/` mini-book from `ch05`/`ch06` AND load the corresponding grounded book skill (`gkd-counselor-l1`, `l2`, or `l3`) for immediate Vedic + practical guidance.
**Trade-offs**: Delivers immediate actionable help while enrolling the visitor in a structured 1–3 month recovery path.

## Pattern 3: Zero-Model Offline Fallback
**When to use**: Visitor is on a low-end phone without WebGPU and online API quota is unavailable.
**How**: Run client-side keyword/BM25 retrieval over the 15-skill index (`skills-index.json`) and render the exact matching chapter excerpts, cheatsheet rules, and clickable `/sacred-lives/`, `/courses/`, or `/books/` URLs directly.
**Trade-offs**: 100% deterministic, zero hallucination, zero server cost, works on every device.
