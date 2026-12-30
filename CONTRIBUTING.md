# Contributing

Thanks for helping make **Agent Engineering from Scratch** clearer, more correct, and
more useful. This is a bilingual (English / 简体中文), exercise-driven course, and the
most valuable contributions are often small: a confusing paragraph fixed, a broken link
repaired, a translation that finally reads naturally.

## Ways to help (easiest first)

1. **Star and share** — if the course helped you, a ⭐ helps other engineers find it.
2. **Fix a typo, broken link, or awkward translation** — one-file PRs are perfect first
   contributions. If you edit a chapter in one language, note in the PR whether the other
   language needs the same fix.
3. **Report a confusing chapter** — open an issue naming the chapter, what you expected,
   where you got stuck, and (if code is involved) the exact command and output. "I got
   lost at step 3" is genuinely useful signal for a course.
4. **Improve an exercise or test** — a sharper failure case, a missing edge case, or a
   clearer hint. Keep tests deterministic and offline.
5. **Propose a new lesson or paper guide** — open an issue first with the concept, target
   learner, and a concrete failure case it teaches. See the maintainer standards below
   for what a complete lesson includes.

## Making a pull request

1. Fork the repo and create a branch (`fix/lesson-02-typo`, `feat/paper-guide-51`, …).
   The repo is large; `git clone --depth 1 --filter=blob:none <your-fork>` downloads
   files on demand.
2. Make the smallest change that fixes the problem. Keep core code on the Python
   standard library, offline, and free of API keys or credentials.
3. Run the checks before submitting:
   - `python scripts/check.py` — general repository checks.
   - `python scripts/check_homepage.py` — required if you touched either root README
     (both homepages are complete, synchronized indexes of all 100 chapters).
4. Open the PR with: what changed, why, and how you verified it (command + result).
   For content changes, quote the before/after sentence so review is fast.

## Ground rules

- **No fabricated results.** Never claim benchmark numbers you did not measure; label
  simulations as simulations.
- **No secrets or private data.** No credentials, company-confidential content, or
  private datasets — in code, issues, or screenshots.
- **Live APIs are opt-in.** Any exercise calling a paid API must say so, explain possible
  charges, and never print secrets.
- **Bilingual parity.** English and Chinese chapters teach the same concepts; they do not
  need to match sentence by sentence, but neither may silently drop content.
- **Be kind and specific.** Critique the text and the code, assume good faith, and
  remember many readers are learning in their second language.

---

## Maintainer standards

The sections below are the detailed authoring standards for lessons, textbook chapters,
homepage navigation, and visuals. Small fixes do not need to re-read all of them — but
new lessons are reviewed against them.

Open an issue with the concept, target learner and concrete failure case. A lesson PR should include a concise conceptual explanation, primary sources, a runnable example, a starter exercise, reference implementation and deterministic acceptance tests. Do not include company-confidential content, credentials or private datasets. Keep core dependencies in the standard library where possible. Run `python scripts/check.py` before submitting. Live API exercises must be opt-in, explain possible charges and never print secrets. Avoid claiming unmeasured benchmark results.


## Textbook authoring standard (v0.8)

Audience: a reader may have **zero programming or agent experience**. Never assume a framework, math symbol or systems term is already understood. Preserve technical depth through a second pass rather than diluting it.

Every expanded chapter should have:

1. A concrete problem and plain-language definitions before notation; state prerequisites and link the zero-experience guide.
2. A small worked example the reader can predict on paper, including at least one failure or counterexample.
3. Runnable standard-library code with a line-by-line or block-by-block explanation; no credentials or GPU required for the core.
4. A second-pass mathematical derivation or engineering invariant with assumptions and complexity; distinguish simplified components from full algorithms.
5. Beginner, intermediate and expert exercises; the expert level requires baseline, controlled variables, metrics, reproducible results and production trade-offs.
6. Bilingual textbook pages, a self-contained research notebook, testable reference experiment, and clear links to the original lab and primary reading.

Do not claim research assignments are implemented before code and checks exist. Do not invent benchmark results or equate simulated ticks with real latency. Keep English and Chinese concepts equivalent rather than mechanically matching character counts. Preserve existing assets and user contributions. Run the original labs, depth checks and textbook runner in CI; optional plotting must not break offline execution.

## Homepage navigation standard (v0.9)

Both root READMEs must be complete learning indexes. Every lesson, exercise, solution, test, deep dive, available textbook, research code and notebook must be directly reachable in its topic table. List each paper, project and foundation reading. Each part explains its learning objectives, prerequisites, skip conditions and mastery check. Keep lesson IDs stable and both language orders synchronized. Update both homepages when adding learning materials; secondary catalogs are optional alternative views. Run `python scripts/check_homepage.py` after navigation changes.

## Visual standard (mandatory for new and migrated textbook chapters)

Read [Visual standard / 图表视觉规范](docs/VISUAL_STYLE.md). Each migrated textbook must contain at least three distinct localized pedagogical figures with numbered adjacent captions. Reproduce experimental data, preserve SVG sources, review rendered previews and run `python scripts/check_visuals.py`. Legacy chapters remain in the migration backlog until they meet these requirements.


## Editorial material and worked answers

Maintain topic-specific explanations, worked questions, answers and extension designs in `editorial/`. Run `python scripts/publish_editorial.py` to insert them into the actual bilingual lesson and paper pages. Existing prose outside the marked editorial blocks is preserved. Run `python scripts/publish_editorial.py --check` to verify synchronization. The initial editorial pass does not certify long-form textbook depth, full-paper reproduction, or visual localization; open research questions have reference designs, not fabricated executable extensions.


For redesigned legacy diagrams, edit the explicit bilingual node/edge definitions in `docs/diagrams/localized-spec.json`; regenerate via `python scripts/build_localized_diagrams.py`, review both rendered languages, then run `--check`. Retain original Mermaid sources as historical references and prefer the new SVG/DOT pair for redesigned figures. Do not equate CSS normalization or automatic graph layout with manual visual acceptance.


## Long-form tutorial migration

Follow [TUTORIAL_STYLE.md](docs/TUTORIAL_STYLE.md). Rewrite the actual bilingual main pages rather than append an additional generic section. Add only completed rewrites to `editorial/longform-lessons.json` and run `python scripts/check_tutorial_layout.py`. Keep deep-dive companions, working labs and previous editorial sources intact. Review the rendered Markdown manually; automated layout checks are structural, not an aesthetic certification.
