# AI Resume Optimizer

AI Resume Optimizer is a Streamlit web application that compares a candidate's resume in PDF or TXT format against a target job description using Google Gemini structured output. After analyzing a profile, the application shows a match score, key strengths, missing or weak skills, requirement coverage, practical suggestions for improving the resume, and an option to download the report as a Markdown file.

## How It Works

The project is organized into focused modules so parsing, AI analysis, and user interface logic stay separate and easy to maintain:

* *Resume Parsing (parser.py):* Reads text from uploaded PDF and TXT files, checks that the file format is supported, and verifies that the extracted text is not empty.
* *AI Matching Engine (ai_engine.py):* Reads the GEMINI_API_KEY environment variable, sends the resume text and job description to Gemini to obtain structured results (match score, summary, strengths, missing skills, and resume improvement recommendations), and validates the response structure.
* *Web Interface and Export (app.py):* Provides a two-screen Streamlit interface with a Home screen (including a background visual from assets/) and an Analyzer screen where users upload a resume, enter a vacancy description, inspect results and requirement coverage (Covered vs. Missing or weak), optionally view extracted text, and download a Markdown report. Styling supports both Light and Dark modes.

## Project Structure

* app.py — Two-screen Streamlit interface, requirement coverage view, and Markdown report export.
* ai_engine.py — Gemini integration, structured output schema, and validation logic.
* parser.py — PDF and TXT text extraction and input checks.
* requirements.txt — Python dependencies required to run the app and automated tests (pypdf, google-genai, python-dotenv, streamlit, pytest).
* assets/ — Visual assets used on the Home screen.
* tests/ — Automated unit tests written with pytest.
* agent-logs/ — Recorded session transcripts from agent-assisted work.
* AGENTS.md — Guidelines for agent-assisted development in the repository.
* PLAN.md — Development plan and task milestones.
* PROPOSAL.md — Initial project proposal and scope.
* DECISIONS.md — Key technical and product decisions made during the project.
* EVALUATION.md — Test results across candidate profiles, roles, and interface updates.
* REFLECTION.md — Team reflection on workflows, limitations, and lessons learned.

## Setup and Running Locally

To run the application on your computer, follow these steps in order:

1. *Clone the repository:* Download a local copy of the project from GitHub and open the project folder in your terminal or code editor.
2. *Create and activate a virtual environment:* Create a dedicated Python virtual environment (such as .venv) so project dependencies stay isolated from other environments, then activate it for your operating system (PowerShell on Windows, or your shell on macOS/Linux).
3. *Install dependencies:* Install all packages listed in requirements.txt using pip.
4. *Configure GEMINI_API_KEY:* Set the GEMINI_API_KEY environment variable with your own Gemini API key in your terminal session or in a local .env file ignored by Git. Never commit secret keys to the repository.
5. *Run the Streamlit app:* Start the web application using Streamlit on app.py and open the local URL shown in the terminal in your browser.

## Running Tests

Automated unit tests in tests/ use mocked model responses so they can be executed with pytest without making live API calls or spending quota.

## Notes on AI Evaluation

Model scores and recommendations are meant to serve as structured decision support rather than a final hiring decision. Details on test runs, edge cases, UI refinements, and trade-offs are documented in EVALUATION.md, DECISIONS.md, and REFLECTION.md.
