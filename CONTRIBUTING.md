# Contributing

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

Read [Visual standard / 图表视觉规范](docs/VISUAL_STYLE.md). Each migrated textbook must contain at least three distinct localized pedagogical figures with numbered adjacent captions. Reproduce experimental data, preserve SVG sources, review rendered previews and run `node scripts/build_textbook_figures.mjs --check` and `python scripts/check_visuals.py`. Legacy chapters remain in the migration backlog until they meet these requirements.


## Editorial material and worked answers

Maintain topic-specific explanations, worked questions, answers and extension designs in `editorial/`. Run `python scripts/publish_editorial.py` to insert them into the actual bilingual lesson and paper pages. Existing prose outside the marked editorial blocks is preserved. Run `python scripts/publish_editorial.py --check` to verify synchronization. The initial editorial pass does not certify long-form textbook depth, full-paper reproduction, or visual localization; open research questions have reference designs, not fabricated executable extensions.


For redesigned legacy diagrams, edit the explicit bilingual node/edge definitions in `docs/diagrams/localized-spec.json`; regenerate via `python scripts/build_localized_diagrams.py`, review both rendered languages, then run `--check`. Retain original Mermaid sources as historical references and prefer the new SVG/DOT pair for redesigned figures. Do not equate CSS normalization or automatic graph layout with manual visual acceptance.


## Long-form tutorial migration

Follow [TUTORIAL_STYLE.md](docs/TUTORIAL_STYLE.md). Rewrite the actual bilingual main pages rather than append an additional generic section. Add only completed rewrites to `editorial/longform-lessons.json` and run `python scripts/check_tutorial_layout.py`. Keep deep-dive companions, working labs and previous editorial sources intact. Review the rendered Markdown manually; automated layout checks are structural, not an aesthetic certification.
