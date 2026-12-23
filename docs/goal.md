# Project goal

The original goal from when the project started on 2026-11-25. The options that were compared are in
[decision 0001](decisions/0001-project-choice.md), and the current state is in [status.md](status.md).

## The idea

1. **Build** a small but real data pipeline for household electricity data. It takes a file in the format
   of Datahub, Finland's electricity data exchange, loads it into Databricks, checks it with SQL quality
   rules and stores the results in PostgreSQL.
2. **Break it on purpose** in about ten known ways, such as a lost decimal comma, missing hours, duplicate
   rows or a wrongly handled clock change.
3. **Ask AI models to find the cause** of each fault, and score them: was the cause right, which model was
   it, and how many tokens did it use?
4. **Publish the results:** which models and prompts find which kinds of faults, and at what cost.

The pipeline, the repository and every AI get made-up data only. Real usage and real prices stay on the
author's computer.

## Why this project

- **The answer is known.** Each fault is planted, so an AI's diagnosis can be scored exactly.
- **The experiment is the point.** Tools that replay electricity contracts already exist, and so do AI
  tools that diagnose pipelines. The diagnosis tools were found in one search and not tried, so this
  project does not claim that nobody has measured this before.
- **It teaches useful skills:** data engineering (Databricks, SQL, PostgreSQL, data quality), AI model
  evaluation, token cost, and finding faults in a broken pipeline.
- **It shows how AI agents were used,** with evidence of what they got right and wrong and what it cost.

## Two kinds of AI

| Kind | Who | Role |
|---|---|---|
| Being tested | Models hosted by Databricks Free Edition | Get a broken pipeline and say what is wrong |
| Building the project | Claude, Codex and Gemini | Write and review the code. They are not test subjects |

Models seen in Databricks at the start: GPT OSS 20B and 120B; Llama 3.1 8B, 3.3 70B and 4 Maverick;
Qwen3 Next Instruct and Qwen 3.5 122B A10B; Gemma 3 12B. Check the list again before the experiment.

Reasons for using them:
- They are free within the Free Edition quota.
- Their sizes differ, which allows the question: does a bigger model find more faults, or only cost more?
- They run where the data already is, so nothing is sent to another service.

## Milestones

1. Walking skeleton: one clean run from start to finish
2. About ten planted faults, and quality rules that catch them
3. AI diagnosis, scored by model and token cost
4. Electricity contract costs, on the author's computer only
5. README, demo video and a write-up of how the AI agents were used

## Open questions for milestone 3

- How much does a model see: only the error, or also the data and the code?
- Does it get tools, such as running its own SQL queries, or does it answer in one try?
- Is a paid model added for comparison? That costs money, so it needs separate approval.
- Is the free quota enough for many runs?
