# Session 02 — Two-Screen Streamlit UI, Home Background, and Dark Mode Contrast Fix

## Goal

Build the two-screen Streamlit interface (`Home` and `Analyzer`) in `app.py`, add a full-bleed background image on the Home screen, and fix low-contrast text in Dark Mode on the Analyzer screen.

## Prompts Given to Agent

1. Implement a clean two-screen Streamlit flow (`Home` → `Analyzer`) with a hero landing page, resume upload (`.pdf`/`.txt`), job description input, structured analysis cards (`Match Score`, `Strengths`, `Missing or weak skills`, `Resume improvements`), extracted text preview, and Markdown report download.
2. Add the local background image from `assets/` to the `Home` screen via reliable base64 CSS injection without affecting the `Analyzer` workspace.
3. Fix text contrast in Dark Mode on the `Analyzer` screen where card text appeared washed out on dark surfaces while keeping Light Mode intact.

## Agent Actions & Outcome

- Built the `Home` and `Analyzer` views in `app.py` with session-state navigation and `.md` export.
- Injected the `assets/` background image only when `current_page == "Home"`.
- Updated CSS theme variables and container styling so headings, body text, and badges remain readable in both Light and Dark themes.
- Verified rendering via Streamlit `AppTest` and compile checks.
