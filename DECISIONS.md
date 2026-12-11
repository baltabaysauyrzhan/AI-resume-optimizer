# Decisions — AI Resume Optimizer

## 1. Purpose
This document records key technical, product, and workflow decisions made while building *AI Resume Optimizer*, including cases where an approach or agent output fell short of expectations, how we caught the issue, and how we adjusted.

## 2. Decision Log

### ADR-001: Separate Core Parsing (parser.py) and AI Matching (ai_engine.py) from Streamlit UI (app.py)
- *Context:* We needed a clean, maintainable structure where file extraction, LLM analysis, and UI rendering could be developed and tested independently.
- *Decision:* Keep PDF/TXT text extraction and validation in parser.py, keep Gemini API calls and structured output validation in ai_engine.py, and keep presentation/navigation/Markdown export in app.py.
- *Why / Trade-off:* Makes unit testing with pytest straightforward without spinning up the UI, while keeping responsibilities clear across modules.

### ADR-002: Remove Tailored Resume Rewrite After Evaluation Runs
- *Context:* We initially added a Tailored Resume Rewrite section to the results view and Markdown export to help candidates adapt phrasing toward a target vacancy.
- *What went wrong / How we noticed:* Across our evaluation runs (P1–P5, A1–A5, B1–B5 and follow-up checks), the rewrite block consistently returned text very close to the original resume rather than meaningfully reframing experience for the role. It also added visual clutter to the results screen.
- *Decision:* Remove Tailored Resume Rewrite from the UI and .md export while preserving backward compatibility on the backend if extra fields appear.
- *Why / Trade-off:* A concise, accurate gap and coverage report is more useful to the user than a verbose rewrite block that barely changes the source text.

### ADR-003: Add Key Requirements Coverage Indicator Instead of Clutter
- *Context:* After removing Tailored Resume Rewrite, users still needed a fast visual way to see how well a resume aligns with key job requirements alongside match score, strengths, and gaps.
- *Decision:* Add a Key Requirements Coverage indicator (Covered vs. Missing or weak, with deduplication and coverage summary) to both the Streamlit UI and the downloadable .md report, supported by unit tests.
- *Why / Trade-off:* Improves scannability at a glance, though it can partially overlap with Strengths and Missing or weak skills on certain runs—noted as a future refinement.

### ADR-004: Fix Dark Mode Contrast on the Analyzer Screen
- *Context:* While building the two-screen Streamlit UI (Home with a full-bleed background image from assets/ and Analyzer), text contrast in Dark Mode on the results cards was low and hard to read.
- *What went wrong / How we noticed:* Visual inspection of the Analyzer screen in Dark Mode showed washed-out text against dark card surfaces.
- *Decision:* Scope the background image strictly to the Home view and refine theme-aware CSS rules so text and badges stay legible in both Light and Dark modes.
- *Why / Trade-off:* Custom CSS requires checking both themes after UI edits so a fix in one mode does not regress the other.

### ADR-005: Enforce Environment Variables for API Keys and Secrets
- *Context:* The application calls the Gemini API (GEMINI_API_KEY) and is version-controlled in Git.
- *Decision:* Load API keys strictly from environment variables (such as os.getenv("GEMINI_API_KEY"), with local .env ignored via .gitignore) and never hardcode keys or commit secret files.
- *Why / Trade-off:* Requires configuring GEMINI_API_KEY in each local or test environment, but prevents accidental secret exposure in Git history.

### ADR-006: Treat LLM Output as Decision Support, Not Ground Truth
- *Context:* During evaluation across 15 test cases and post-UI-update verification runs, we observed occasional over-generous scoring on mixed/overqualified profiles, minor tool/fact mismatches (such as inferred pronouns, full-PDF details not visible in short excerpts, or tool name drift), and slight phrasing shifts across runs.
- *Decision:* Present scores, strengths, gaps, improvements, and requirement coverage as structured analytical guidance rather than an automated hiring verdict, and document observed edge cases transparently in EVALUATION.md and REFLECTION.md.
- *Why / Trade-off:* Probabilistic models can misread nuance or infer details; transparent evaluation builds trust and helps users verify claims manually.

## 3. Agent Workflow & Tooling Decisions
- *Agentic coding + manual verification:* We used an agentic coding workflow to scaffold modules, CSS fixes, and pytest tests, while verifying behavior via pytest, Streamlit AppTest, manual UI checks, and structured evaluation runs.
- *Scoped commits & branch hygiene:* We kept changes scoped to relevant files, verified no .env or secrets were staged, and merged completed branches into main before tagging v1.0 for code freeze.
