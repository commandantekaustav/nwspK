# nwspK Agent Instructions

## Git Branching Rules
- **One branch per milestone**, named `<type>/<short-topic>`:
  - `feat/<topic>` — new code or functionality (e.g., `feat/verb-grounding`)
  - `eval/<topic>` — evaluation runs, benchmarks, and results (e.g., `eval/qwen3b-baseline`)
  - `docs/<topic>` — documentation, literature review, checkpoints, paper drafts
  - `fix/<topic>` — bug fixes
  - `test/<topic>` — test-only additions or refactors
- Never commit directly to `main`.

## Commit Rules
- **One commit = one logical change.** Split unrelated edits into separate commits (e.g., code/benchmarks, docs, and checkpoints separately).
- Use **Conventional Commits**: `<type>(<scope>): <short imperative summary>`
  - Scopes: `guard`, `codec`, `kg`, `eval`, `checkpoint`, `paper`, `ci` (omit scope if repo-wide).
- Keep local artifacts out of commits: `.tools/` (binaries/models) and `.licenses/` (skill notices) must not be staged in feature commits.
- Check `git status` before committing and stage explicit file paths rather than blind `git add -A`.

## GitHub Publication & PR Rules
- **Never push to `origin`** unless explicitly asked by the user.
- When publishing a branch: push with `git push -u origin <branch-name>`, open a Pull Request into `main`, and verify CI is green before merging.
- Record major empirical results and milestones in `checkpoints/` before tagging a release or updating `paper/outline.md`.
- Report both positive and negative results honestly (e.g., byte savings vs BPE token inflation, syntax vs semantic gaps).

## Verification Before Merging / Claiming Done
- Run `python -m pytest -q`
- Run `python -m unittest discover -s newspeak-codec/tests`
- Run `PYTHONPATH=src python -m newspeak_guard.export_gbnf --check`
