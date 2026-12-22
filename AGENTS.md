# Agent instructions

## This project

**`watt-fault-lab`:** a data pipeline for household electricity data that we break on purpose in known
ways, to measure how often an AI finds the cause and at what token cost. Why:
`docs/decisions/0001-project-choice.md`.

- **Purpose:** personal project, started 2026-11-25, to learn something useful and end up with
  something worth showing in a portfolio. 3+ months, in milestones that can each be demonstrated.
- **Stack:** Python (uv), SQL, Databricks Free Edition, PostgreSQL in Docker.
- **Budget:** 0 EUR beyond the AI tools the user already has, unless the user approves a specific amount
  for a specific thing.
- **Agents never see real electricity usage or real prices.** Real data stays on the user's computer,
  outside this repository. Databricks, the repository, the demo and every agent get made-up data only.
- **Roles:** the user decides, approves and carries handoffs between chats. Claude is the lead agent:
  plans, builds, writes handoffs and reviews all work. Codex and Gemini (Antigravity) are helper agents
  and do one handoff at a time.

### Commands

- Install: `uv sync --locked`
- One test: `uv run pytest tests/test_setup.py`
- All tests: `uv run pytest`
- Lint: `uv run ruff check .`
- Format: `uv run ruff format .`
- Type check: `uv run mypy`
- Check packages for known vulnerabilities, before installing a new or changed one: `uv audit --locked`

<!-- Everything below is general and the same in every project. Put project rules above this line. -->

## Boundaries

**Always**
- Treat questions, explanations, error reports and recommendations as discussion only: investigate,
  but do not modify files.
- Before larger work, give a short plan: outcome, steps, files affected, cost and how it is verified.
- Build only what was approved. Mention other ideas in one line; do not implement them.
- Stay inside this repository. Temporary scripts and outputs go in the git-ignored `tmp/`.
- Add new results next to old ones instead of replacing them.
- Only the user runs commands that need `.env`. Give them the exact command and wait for the output.

**Ask first**
- Editing without an implementation request or approval. Agreeing with a direction is not approval.
- Anything that changes Git or remote state: init, staging, commit, stash, fetch, pull, push, merge,
  rebase, branches, tags. Approval to edit is not approval to commit: show the intended contents first.
- New dependencies, installs, downloads, deploys, or sending data to an outside service.
- Paths outside this repository, or programs the approved work does not cover. Reading public
  documentation on the web is fine.
- Deleting or overwriting data, results or history. List the exact paths.
- Anything that can bill. State the expected monthly cost, the worst case, how to cap it and how to shut
  it down, and set the cap or alert before first use.
- Changing `AGENTS.md`, `CLAUDE.md` or agent settings.

**Never**
- Read or edit secret files: `.env`, keys, certificates, `secrets/`, `~/.ssh`, cloud credentials.
- Force-push, or enter payment details.
- Weaken, skip or delete a test to make it pass.
- Say something works unless it was run.

## Working style

- When learning and polish conflict, learning wins. The user must be able to explain everything that
  gets kept, so plain, readable code beats clever code.
- Challenge assumptions with evidence, including the user's and your own.
- Trace a failure to its cause before proposing a fix. Investigate before calling it pre-existing.
- Make the smallest coherent change that keeps existing behavior. No speculative features, unrelated
  refactors or second versions of something that already exists.
- Read only what the task needs. Keep updates brief and answer narrow questions directly.
- Do not retry a blocked command unchanged. Use an allowed alternative or ask.
- Run long jobs in the background and say what the user can check meanwhile.
- Durable notes belong in this repository, not in an agent's private memory. Read `docs/status.md`
  first in a new session. When a goal is done or the context grows long, update it with the state, open
  decisions and next step, then suggest a fresh session.
- To find out what was done before, search `docs/log/INDEX.md` for a keyword and open only the notes
  that match. If nothing matches, search `docs/`, then `git log`. Do not read the whole log.
- When the user says "wrap up", the lead agent writes `docs/log/YYYY-MM-DD.md` (at most 30 lines: done,
  checked, failed, decisions, next step) and adds one line with keywords to the index. Then update
  `docs/status.md` and give the user a handoff in one code block to paste into a new conversation the
  next day: where things stand, what is waiting for the user, the next step, what needs approval, and
  how the user likes to work.

## Reporting

- Show the command and the result. Report failures and skipped checks plainly.
- Separate what was verified from what is assumed. Support conclusions with code references or numbers.
- Check current docs for versions, APIs and prices.
- For measured results, give counts, failures and exclusions, not only percentages. Keep negative and
  unclear results. Record the settings and data behind each one, and compare like with like.
- For AI experiments, also record the model and prompt, agree on a number of model calls first, and never
  let the expected answer leak into what is being tested.

## Code and tests

- Small modules with clear inputs and outputs. Use real parsers and schemas for structured data, not
  string handling. Keep long prompts and settings in their own files.
- Logic ships with tests in the same change. A bug fix starts with a test that fails. Test behavior, not
  implementation details. Check what is already covered first. No coverage target.
- Name the smallest relevant test, then run it. Run the full suite only for broad changes, before a
  merge or release, or on request.
- Set up the formatter, linter and type checker before the first feature. CI runs them with the tests
  once a remote exists.

## Git and documentation

- Small commits with one purpose, in [Conventional Commits](https://www.conventionalcommits.org) style
  (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`). The body says why.
- Keep `main` stable. One focused branch at a time, deleted after merging with approval.
- Record each project-shaping choice in `docs/decisions/NNNN-title.md`: Context, Options, Decision,
  Consequences. One page at most, with reasons the user agrees with.
- The README covers what it is, why it exists, a demo, how to run it from a clean checkout, how it is
  built, what was learned and known limitations. Claims must be true and reproducible.

## Security and data

- No secrets in code, commits, logs, tests, screenshots, handoffs or chat. Real values live in the
  git-ignored `.env`, which the user fills in; `.env.example` lists the names with fake values.
- If a secret leaks, revoke and replace it first. Deleting the commit is not enough.
- Treat the repository as public from the first commit: no personal email, home paths, private data, raw
  datasets, large binaries or model weights.
- Nothing from an employer or internship (code, data, documents) goes in unless the user confirms it may
  be reused publicly.
- Use made-up or openly licensed data. Check licenses before using code, data or assets, and treat data
  as sensitive until its source and license are known.
- Validate input where it enters the system. Use parameterized queries. Never invent crypto or auth.
- Pin dependencies with a lockfile. Check that a package is real, maintained and correctly spelled.
- Services in development listen on localhost only unless agreed.

## If you are a helper agent (worker)

- Work only from a handoff the user or the lead agent gives you. Do exactly its task and touch only the
  files it allows.
- If something is unclear, missing or looks wrong, stop and ask. Do not guess or widen the task.
- Do not add dependencies, change project settings, edit `AGENTS.md`, `CLAUDE.md` or `.claude/`, change
  Git state, publish or deploy. Leave your changes uncommitted for review.
- End with the report the handoff asks for. Your work will be checked, so say plainly what failed, what
  you skipped and what you are unsure about.
