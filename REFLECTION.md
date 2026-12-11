# Reflection — AI Resume Optimizer

## 1. What We Delegated to the Agent
Throughout the project, we used an agentic coding workflow alongside manual testing and review to build and refine *AI Resume Optimizer*:
- Scaffolding and structuring core Python modules (parser.py for .pdf/.txt extraction and validation, ai_engine.py for Gemini structured matching, and app.py for the two-screen Streamlit UI and .md export).
- Writing and updating automated unit tests in tests/test_app.py (using mocked model responses so tests run reliably via pytest).
- Implementing UI refinements, including scoping the background image to the Home view, fixing Dark Mode text contrast on the Analyzer screen, and adding the Key Requirements Coverage indicator.
- Helping organize session records in agent-logs/ while keeping secrets in environment variables rather than the repository.

## 2. Where the Agent Fell Short and How We Caught It
Relying on an AI coding agent and LLM outputs taught us that speed does not replace verification:
- *Low-value Tailored Resume Rewrite output:* Across our 15 evaluation runs (P1–P5, A1–A5, B1–B5) and follow-up checks, the Tailored Resume Rewrite section repeatedly returned text very close to the original resume instead of meaningfully adapting phrasing to the target vacancy. Inspecting actual outputs across roles made it clear the block added clutter rather than value, so we removed it from the UI and Markdown report.
- *Over-optimism on mixed/overqualified profiles and subtle mismatches:* While most test cases (11/15) landed within our expected score bands, several cases (P4, P5, A3, A4) scored 2–5 points higher than expected. We also saw minor factual/contextual slips—such as an invented gender pronoun (her in P3), references to details from full resumes/PDFs not visible in short snippets, or tool mismatches (such as flagging Trello as missing in B2 when Jira and Confluence were present).
- *Workflow and branch attention:* Working across branches, test runs, and documentation required checking git status / branches and verifying test results (pytest) so unrelated edits or environment secrets never slipped into commits.

## 3. What We Would Do Differently
- *Evaluate core features earlier and more systematically:* If starting over, we would run structured test cases earlier on each prompt/feature change so weak outputs like Tailored Resume Rewrite are spotted before spending time polishing their UI presentation.
- *Tighter grounding and broader test coverage:* We would refine prompt instructions to stick even more strictly to explicit evidence in the resume and job description, and include a wider mix of realistic (and anonymized) resumes alongside AI-generated test profiles.
- *Earlier branch and contribution discipline:* We would coordinate branches, commits, and individual ownership earlier in the timeline so every team member's contributions are cleanly tracked well ahead of code freeze.

## 4. Assessment of the Tools
Agentic coding tools are genuinely helpful for turning ideas into working prototypes quickly, drafting boilerplate and unit tests, and iterating on UI styling. At the same time, they work best as an *assistant under human supervision*, not an autopilot: every generated function, UI state, and evaluation claim still needs human review, testing, and clear understanding so each team member can explain the system independently during defense.
