# 0001: Build watt-fault-lab, a fault experiment on an electricity data pipeline

**Status:** accepted, 2026-11-25.

## Context

The project should teach data engineering and AI, show skill with AI agents, and be useful. Limits:
0 EUR, about 16 hours a week for 3+ months, a home GPU with 8 GB of memory, and a public repository.

## Options

| Option | Why not chosen |
|---|---|
| Electricity contract comparison | Checked: several tools already replay a user's own usage (Sahkoa.io, Sähködiili, Wattiplus, Liukuri). See handoff 001 |
| Train connection risk | Good open data, but less personal use. Competitors not checked |
| Public tender assistant | Best customer story, but the author is not the user. License not confirmed officially |
| Job-ad skills tracker | The official API is tied to a business ID |
| **Pipeline doctor with energy data** | **Chosen** |

## Decision

Build a data pipeline for household electricity data, break it on purpose in known ways, and measure
how often an AI finds the cause and at what token cost. Contract costs stay a small feature, checked
against real bills. Because the planted fault is known, the AI can be scored exactly.

AI tools for diagnosing pipelines already exist, so we do not claim the idea is new: AI Data Pipeline
Doctor (github.com/Aamod007/Data), flow-doctor (PyPI) and Pipeline Doctor (Devpost). They were found in
one search and not tried. Our focus is the experiment: known faults, scored answers, cost per model.

### Evidence

| Check | Result | Source |
|---|---|---|
| Weather data | CC BY 4.0, no registration | FMI pages, via search summary |
| Day-ahead prices | Not on ENTSO-E's free re-use list of 18 Oct 2023. Terms in force since 1 Nov 2023 set conditions for use; private use and calculated totals are not mentioned | Both documents read in full |
| Usage export | Works: hourly, semicolon, decimal comma, no gaps in a 144-row sample. The FAQ says decimal point | Structure only, run by the user |
| Databricks file to table | 2,976 rows and the expected total kWh | Reported by the user |
| Databricks AI | `databricks-gpt-oss-20b` answered "OK". Eight model names seen, including Llama 3.1 8B and Gemma 3 12B | Reported by the user |

## Consequences

- **Real usage and real prices stay on the author's computer.** Databricks, the repository, the demo and
  AI agents get made-up data only. Databricks Free Edition's plan page reportedly reserves the right to
  train on data.
- Publish only monthly or longer totals and percentages based on prices. Credit ENTSO-E as source
  without implying endorsement. Recheck the list before each release. Not legal advice.
- Each user fetches prices through the official API with their own key.
- Free Edition forbids commercial use, stops compute at its quota and stops apps after 24 hours, so the
  demo is a video plus a local setup.
- Out of scope: a chatbot and a general price forecast app.

### Not verified yet
- ~~Loading data into Databricks from code~~ Works, tested on 2026-12-22 with 4 made-up rows
- PostgreSQL, locally or in Databricks
- How much AI use the free quota allows
- A full-year usage export
