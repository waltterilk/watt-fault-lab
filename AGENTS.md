# Shared rules for every AI agent

Personal project, started 2026-11-25. Purpose: learn something useful and end up with something worth
showing in a portfolio.

**Project (`watt-fault-lab`):** a data pipeline for household electricity data that we break on purpose in known ways, to
measure how often an AI finds the cause and at what token cost. Why: `docs/decisions/0001-project-choice.md`.
**Stack:** Python (uv), SQL, Databricks Free Edition, PostgreSQL in Docker.
**Current state and next step:** `docs/status.md`.

- **When learning and polish conflict, learning wins.** The user must be able to explain everything
  that gets kept, so plain, readable code beats clever code.
- **Time frame: 3+ months**, split into milestones that can each be demonstrated on their own.

## Roles

| Who | Role |
|---|---|
| User | Decides, approves, and carries handoffs and results between chats |
| Claude | Main agent: plans, builds, writes handoffs, reviews all work |
| Codex, Gemini (Antigravity) | Workers: do one handoff at a time |

## Approval and scope

- Questions, explanations, error reports and recommendations are **discussion only**. Investigate
  without modifying files. Edit only after an explicit implementation request or approval; agreement
  with a general direction is not enough.
- Build only what was approved. Mention other ideas in one line; do not implement them.
- **Git:** read-only inspection is fine. Anything that changes repository or remote state needs the
  user's explicit OK, including init, staging, commits, stash, fetch, pull, push, merge, rebase,
  branches and tags. Approval to edit is not approval to commit: show the intended commit contents
  first. Force-push is blocked for Claude and off limits to workers.
- **Data:** never delete or overwrite runtime data, results or history without approval. Before an
  approved cleanup, list the exact paths.
- **Boundary:** stay inside this repository. Any outside path, or any program not covered by the
  approved work, needs the user's OK. Reading public documentation on the web is fine.
- Temporary scripts and outputs go in the git-ignored `tmp/`.

## If you are a worker (Codex or Gemini)

- Work only from a handoff the user gives you. Do exactly its task and touch only the files it allows.
- If something is unclear, missing or looks wrong, stop and ask. Do not guess and do not widen the task.
- Do not add dependencies, change project settings, or edit `AGENTS.md`, `CLAUDE.md` or `.claude/`.
- Do not change Git state, publish or deploy. Leave your changes uncommitted for review.
- End with the report the handoff asks for. Claude checks the code itself, so say plainly what failed,
  what you skipped and what you are unsure about.

## Working style

- Read only the files and excerpts the task needs. Do not re-read unchanged material.
- Keep routine updates brief. Answer narrow questions directly.
- Do not retry a blocked command unchanged. Use an allowed alternative or ask.
- Durable notes belong in this repository, not in an agent's private memory.

## Honesty

- Never say something works unless it was run. Show the command and the result.
- Report failures and skipped checks plainly. Separate what was verified from what is assumed.
- Check current docs for versions, APIs and prices.
- Never weaken, skip or delete a test to make it pass.

## Code quality

- **Tests:** logic ships with tests in the same stage. A bug fix starts with a test that fails.
  Test behavior, not implementation details. No coverage target.
- **Running tests:** name the smallest relevant test, then run it. Run the full suite only for broad
  changes, before a merge or release, or on request.
- **Automation:** formatter, linter and type checker (where the language has one) are set up before
  the first feature. CI runs them with the tests once a remote exists.
- **Commits:** small, one purpose each, [Conventional Commits](https://www.conventionalcommits.org)
  style (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`). The body says why.
- **Branches:** keep `main` stable. One focused branch at a time, deleted after merging with approval.
- **Decisions:** record each project-shaping choice in `docs/decisions/NNNN-title.md` under the
  headings Context, Options, Decision, Consequences. One page at most, with reasons the user agrees with.
- **README:** what it is, why it exists, a screenshot or demo, how to run it from a clean checkout,
  how it is built, what was learned, known limitations. Claims must be true and reproducible.

## Security

- No secrets in code, commits, logs, tests, screenshots, handoffs or chat. Real values live in `.env`
  (git-ignored); `.env.example` lists the names with fake values.
- Agents do not read or edit secret files (`.env`, keys, certificates, `secrets/`, `~/.ssh`, cloud
  credentials). The user fills them in.
- If a secret leaks, revoke and replace it first. Deleting the commit is not enough.
- Treat the repo as public from the first commit: no personal email, home paths or private data.
- Nothing from the user's employer or internship (code, data, documents) goes in here unless the user
  confirms it may be reused publicly.
- **Agents never see real electricity usage or real prices.** Real data stays on the user's computer,
  outside this repository. Databricks, the repository, the demo and every agent get made-up data only.
- Use made-up or openly licensed data. Check licenses before using code, data or assets.
- Validate input where it enters the system. Use parameterized queries. Never invent crypto or auth.
- Pin dependencies with a lockfile. Check that a package is real, maintained and correctly spelled.
- Services in development listen on localhost only unless agreed.

## Cost

- **Budget: 0 EUR** beyond the AI tools the user already has, unless the user approves a specific
  amount for a specific thing.
- Prefer local or free options. Never enter payment details.
- Before using anything that can bill: state the expected monthly cost, the worst case, how to cap
  spending, and how to shut it down. Set the cap or alert before first use.
