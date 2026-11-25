# Handoff 001: Competitor check

**For:** Gemini (Antigravity)
**Branch:** none (read-only, research)
**Type:** read-only

Read `AGENTS.md` in the project root first and follow it. You are a worker. Do not create or edit files.

## Goal
Find out whether a tool already does what we plan, so we can decide go or no-go. We want evidence
against the idea as much as for it.

## Context
Planned product, for Finnish household electricity customers: the user loads their own measured usage
(15-minute or hourly), and the tool replays that history to show
1. what it would have cost under other contracts (spot, fixed, and fixed with a usage-based adjustment),
2. what it would have cost if flexible usage had moved to other hours, and
3. how close the result came to the best possible cost with perfect knowledge of prices.

Already known, so do not spend time on them: ELEX, Wattcast, nordpool-predict-fi, and apps that only
show or forecast spot prices.

## Task
1. Search in Finnish and English, for example: "sahkosopimus vertailu oma kulutus", "porssisahko vai
   kiintea laskuri kulutustiedot", "Datahub CSV sahkon hinta laskuri", "kulutusvaikutus laskuri",
   "spot vs fixed electricity calculator own consumption Finland".
2. Check electricity companies' own tools (include Helen), comparison sites, open-source projects,
   Home Assistant add-ons and university theses.
3. Select at most 8 of the closest matches. For each, open the page itself, not only the search result.

## Boundaries
- **May change or create:** nothing
- **Out of scope:** suggesting features, designing our product, judging whether it is worth building
- Do not log in, register, upload data, or submit forms.

## Acceptance criteria
- [ ] Every claim has a link to the page it came from
- [ ] Each tool is marked yes, no or unknown for: own usage data, contract replay, shifting replay,
      perfect-knowledge comparison
- [ ] "Unknown" is used when the page does not say; nothing is filled in from memory
- [ ] The search terms that found nothing useful are listed

## Stop and ask if
- Web access is unavailable, or anything above is unclear

## Report back in this format
1. **Table:** tool, link, own usage data, contract replay, shifting replay, perfect-knowledge
   comparison, free or paid, date the page was last updated if shown
2. **Closest match:** one, with two sentences on what it does and does not do
3. **Searches** that found nothing useful
4. **Unsure about, failed or skipped**

Keep the report under 500 words.

---

## Review (Claude fills in)
**Verdict:** accept, with corrections (2026-11-25)
**Why:** Main finding confirmed from the sites' own pages: several tools already replay a user's own
usage under different contracts (Sahkoa.io, Sähködiili, Wattiplus, Liukuri). Unknowns were marked
honestly. Project file list and times show no changes by the worker.

Not confirmed or different when checked:
- X-Sähkö: nothing confirmed. The page has no text and most of its code bundle could not be read.
- Liukuri and usage-based adjustment: code shows a related spot-difference figure, not labelled as
  that contract type. Part of the file was not read verbatim.
- Liukuri last update: report says 2026-11-25; the main branch's commit list shows 2026-01-10.
- Not checked: elec.kasperikoski.fi, KumpiSähkö.fi, Oma Helen, and the searches.

No tool checked was found to compare with the best possible cost, but calculators were not run.
