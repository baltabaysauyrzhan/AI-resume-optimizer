# AGENTS.md — AI Resume Optimizer

## Purpose and Scope

This document describes how Gemini and coding agents were used during the development of **AI Resume Optimizer** (`parser.py`, `ai_engine.py`, `app.py`, and `tests/test_app.py`), along with the rules and constraints applied when generating or modifying code.

## Real Workflow Across AI Tools

Our team used a two-part AI workflow rather than relying solely on autonomous agent runs:

- **Design, debugging, and prompt preparation with Gemini:** Much of the architectural discussion, error diagnosis, test review, and prompt formulation took place with Gemini first. Errors and unexpected behavior were analyzed there, clarified into concrete requirements, and turned into structured prompts.
- **Coding agent implementation and verification:** Prompts prepared with Gemini were passed to the coding agent inside the workspace/worktree to implement changes cleanly, run checks/tests, and report file diffs without altering unrelated parts of the repository.

Because error analysis and planning often happened with Gemini before invoking the coding agent, prompts given to the coding agent were typically specific and self-contained rather than open-ended trial-and-error loops.

## Repository Architecture and Module Boundaries

Keep responsibilities separated across modules:

- `parser.py`: Resume text extraction (`.pdf` via `pypdf` and `.txt` with UTF-8 and fallback decoding) and input/text validation raising clear `ValueError` messages. Must not contain Streamlit UI code or external API calls.
- `ai_engine.py`: Resume-to-vacancy analysis via `analyze_resume_match(...)` using `google-genai` (`from google import genai` and `from google.genai import types`), structured JSON output (`match_score`, `summary`, `missing_skills`, `strengths`, `resume_improvements`), input/response validation, and environment variable loading (`GEMINI_API_KEY`, with optional `.env` via `python-dotenv`). Must not contain Streamlit UI code or hardcoded secrets.
- `app.py`: Streamlit user interface (Home and Analyzer views), visual indicators (`Match Score`, `Key Requirements Coverage`, `Strengths`, `Missing or weak skills`, `Resume improvements`, extracted text preview) and Markdown report export.
- `tests/test_app.py`: Automated unit and UI/report regression tests runnable via `py -m pytest -v` without making live external Gemini API calls.

## Rules for Agent Prompts and Code Changes

1. **Stay scoped to the task:** Modify only the files needed for the requested feature, fix, or test update; leave unrelated changes untouched unless explicitly requested.
2. **Ground outputs in resume facts:** Do not invent candidate skills, experience, or metrics not supported by the resume text; handle missing or weak requirements explicitly.
3. **Preserve backward compatibility:** Keep core function signatures and existing response fields working when adding UI indicators or refining output formatting.
4. **Ensure theme and layout readability:** Keep the Analyzer workspace clean and readable across light and dark Streamlit themes without breaking existing layout structure.
5. **No secrets in code or git:** Never hardcode API keys or commit `.env` or secret tokens; read `GEMINI_API_KEY` from environment variables.
6. **Verify before finishing:** Run `py -m pytest -v` and syntax/compile checks after code or test edits, and clearly report which files changed.

## Notable Corrections and Guardrails

- **UI scope control:** When an experimental `Tailored Resume Rewrite` section added clutter to the results view, it was removed from the UI and Markdown export while keeping backend compatibility intact.
- **Requirements coverage logic:** Added a shared coverage helper grouping requirements into covered vs. missing/weak items, deduplicating entries, and treating any requirement present in missing/weak items as uncovered across both UI and Markdown export.
