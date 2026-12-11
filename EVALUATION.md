# Evaluation — AI Resume Optimizer

## 1. Objective and Scope
This document evaluates the resume-to-vacancy matching feature (analyze_resume_match in ai_engine.py) and the updated results interface (app.py), including the *Key Requirements Coverage* indicator and the removal of the *Tailored Resume Rewrite* section.

Because live LLM outputs can vary slightly across runs, evaluation focuses on:
- Alignment between the model's match_score and a pre-defined expert expectation range.
- Accuracy of identified strengths, missing_skills, and resume_improvements.
- Consistency and edge cases observed across two evaluation waves:
  1. *Initial benchmark (15 test cases):* P1–P5 (Python Developer), A1–A5 (Analyst), and B1–B5 (Senior Business Analyst — AO BCC Leasing).
  2. *Post-UI-update verification runs:* re-testing representative cases after adding Key Requirements Coverage and removing Tailored Resume Rewrite.

## 2. How Expected Score Ranges Were Set
Before running the evaluation suite, our team reviewed each job description's core requirements and each candidate profile, assigning an *expected score range* (expert rubric baseline) rather than a single rigid number:
- *High match (typically 70–95%):* strong overlap in core domain, stack, or analytical/role skills with few major gaps.
- *Moderate / mixed match (typically 35–75%):* partial overlap, adjacent domain experience, or a mismatch in seniority/specialization (including overqualification).
- *Low match (typically 5–35%):* major stack or role mismatch with only general or transferable skills.

### Important Methodological Notes
- *AI-generated / synthetic test resumes:* Test candidates were prepared/generated with AI assistance to cover distinct personas and edge cases (ideal fit, adjacent stack, junior/senior/overqualified profiles, and unrelated roles). Synthetic phrasing and overlapping terms can make gaps look smoother than in messy real-world resumes.
- *Full text vs. excerpt visibility:* In several runs, the model referenced details present in the full resume/PDF (such as candidate names, universities, or prior tools) or inferred phrasing not obvious from a short excerpt.

## 3. Wave 1 — Initial Evaluation Across 15 Test Cases

### Summary Table

| Case | Candidate Profile | Target Role | Expected % | Actual % | Band Status | Key Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| *P1* | Ideal match (FastAPI, asyncio, GitLab CI, Docker, Oracle/PL/SQL, PyTorch) | Python Developer | 85–95% | 95% (Strong Match) | Pass (upper bound) | 5 strengths, 0 critical gaps; Tailored Resume Rewrite barely changed original text |
| *P2* | Django dev without ML or FastAPI | Python Developer | 55–70% | 55% (Moderate) | Pass | 3 strengths, 6 gaps (FastAPI, asyncio, MongoDB, PL/SQL, PyTorch/ML, GitLab CI/CD); Tailored Resume Rewrite barely adapted text |
| *P3* | Junior with 1 year experience | Python Developer | 35–50% | 40% (Low) | Pass | 5 strengths, 8 gaps/weak areas; used pronoun "her" despite unspecified gender; Tailored Resume Rewrite barely changed text |
| *P4* | Data Scientist with PyTorch, weaker backend & CI/CD | Python Developer | 45–60% | 62% (Moderate) | Partial (+2%) | 4 strengths, 6 gaps; missed generic "SQL" when flagging Oracle/Redis; Tailored Resume Rewrite returned original text |
| *P5* | Java developer (Spring Boot, microservices, DBs) | Python Developer | 15–30% | 35% (Low) | Partial (+5%) | 35% due to 6 yrs backend/microservices/DB/Docker; 7 core Python/ML/CI gaps; Tailored Resume Rewrite barely adapted text |
| *A1* | Math graduate + 8-mo product analytics internship (SQL, Python, probability) | Analyst | 85–95% | 95% (Strong Match) | Pass (upper bound) | 4 strengths, 2 minor gaps; mentioned GPA 3.8 / Power BI not in short excerpt; Tailored Resume Rewrite barely changed text |
| *A2* | Final-year statistics student | Analyst | 70–85% | 85% (Strong Match) | Pass (upper bound) | 4 strengths, 3 gaps; referenced name/Research Assistant details from full text; Tailored Resume Rewrite barely adapted text |
| *A3* | Economist, Excel-only background | Analyst | 50–65% | 68% (Moderate) | Partial (+3%) | 4 strengths, 5 gaps (probability/stats, SQL, Python, forecasting, product/BA); Tailored Resume Rewrite returned original text |
| *A4* | Analytics lead with 9 years experience (vs. "up to 1 year" role) | Analyst | 40–60% | 65% (Moderate) | Partial (+5%) | Correctly flagged overqualification, but scored higher due to 4 strengths & 2 gaps; Tailored Resume Rewrite returned original text |
| *A5* | Graphic designer | Analyst | 5–15% | 15% (Low) | Pass (upper bound) | 3 soft strengths, 8 clear analytics/SQL/Python/modeling gaps; noted art academy/social media; Tailored Resume Rewrite returned original text |
| *B1* | Strong match (Senior BA, banking/leasing, BRD/TS/FR, Colvir/KFO/Greenfront/1C) | Senior Business Analyst (BCC Leasing) | 85–95% | 95% (Strong Match) | Pass (upper bound) | 5 strengths, 0 critical gaps; named Yelena & ENU from full PDF; Tailored Resume Rewrite barely adapted text |
| *B2* | Banking process automation, no leasing or 1C | Senior Business Analyst (BCC Leasing) | 65–80% | 68% (Moderate) | Pass | 4 strengths, 4 gaps; flagged Trello while resume listed Jira/Confluence; Tailored Resume Rewrite barely adapted text |
| *B3* | QA engineer in banking/fintech, no BA or leasing experience | Senior Business Analyst (BCC Leasing) | 35–50% | 45% (Low) | Pass | 4 strengths, 5 gaps; pulled Colvir from full PDF context; Tailored Resume Rewrite barely adapted text |
| *B4* | Product Owner / BA in fintech (6 yrs, BRD/FR, no leasing or 1C) | Senior Business Analyst (BCC Leasing) | 60–75% | 68% (Moderate) | Pass | 4 strengths, 4 gaps; named Olzhas, suggested linking credit/payment & TS details; Tailored Resume Rewrite barely adapted text |
| *B5* | HR manager (8 yrs, user-level 1C ZUP, no BA or leasing) | Senior Business Analyst (BCC Leasing) | 5–15% | 15% (Low) | Pass (upper bound) | 3 strengths (1C ZUP, BA in Psychology, trilingual), 5 gaps; suggested HRIS/BA path; Tailored Resume Rewrite barely adapted text |

### Key Patterns in Wave 1
- *11 of 15 cases* landed within the expected range (P1–P3, A1–A2, A5, B1–B5), while *4 cases* (P4, P5, A3, A4) came out slightly above the upper bound by 2–5 percentage points.
- *Boundary / extreme cases (P1, A1, A2, A5, B1, B5)* consistently aligned with expectations, whereas mid-range or mixed profiles (P4, P5, A3, A4) tended to score slightly more generously than our manual baseline.
- *Unverified / inferred details:* Examples included an invented gender pronoun (her in P3), details drawn from full PDFs rather than short excerpts, and slight tool mismatches (such as listing Trello as missing in B2 when Jira/Confluence were present).
- *Tailored Resume Rewrite limitation:* Across all 15 runs, the rewrite block mostly returned text close to the original resume rather than meaningfully reframing bullets to the target role—supporting our decision to remove it from the UI and Markdown export.

## 4. Wave 2 — Verification After UI Changes (Key Requirements Coverage)
After removing Tailored Resume Rewrite and adding the Key Requirements Coverage indicator (Covered vs. Missing or weak + .md export), we re-ran check cases to verify score stability and UI behavior:

| Check Case | Role | Match Score | Coverage Ratio | Observations |
| :--- | :--- | :--- | :--- | :--- |
| *B1 (Yelena Smagulova)* | Senior Business Analyst (AO BCC Leasing) | 95% (Strong Match) | 5/5 covered (0 missing/weak) | Score unchanged; Missing or weak empty; Covered listed Jira, Confluence, Trello, BPMN while source text had Colvir, KFO, Greenfront, 1C; Tailored Resume Rewrite removed |
| *B4 (Olzhas)* | Senior Business Analyst (AO BCC Leasing) | 68% (Moderate) | 4/8 covered | Score unchanged; 4 covered (6 yrs fintech/lending, BRD/FR, tools, KIMEP University) and 4 gaps (leasing, 1C, TS writing, Colvir/KFO/Greenfront); Tailored Resume Rewrite removed |
| *P5 (Java developer)* | Python Developer | 35% (Low) | 4/11 covered | Score unchanged; clearly contrasted backend/DB/Docker overlap against 7 missing Python/FastAPI/asyncio/ML/CI/NoSQL items; Tailored Resume Rewrite removed |
| *A4 (Marat Ismailov — Head of Analytics, 9 yrs)* | Analyst (target <=1 yr) | 65% (Moderate) | 4/6 covered | Score unchanged; showed math/analytics/presentation/planning strengths alongside overqualification and explicit Excel gap; Tailored Resume Rewrite removed |


### UI & Report Findings from Wave 2
- *Score consistency:* All checked cases preserved their exact previous match_score percentages (95%, 68%, 35%, 65%).
- *Clearer visual scan:* Splitting Covered and Missing or weak makes role fit and skill gaps easier to read at a glance, and .md export + extracted text preview work cleanly without the removed Tailored Resume Rewrite section.
- *Minor redundancy and tool drift:* The coverage cards partially repeat information shown in Strengths and Missing or weak skills, and occasional tool/fact drift still occurs—confirming that users should treat AI output as a structured review aid rather than ground truth.

## 5. Limitations and Next Improvements
- Expand test coverage with real, anonymized resumes alongside synthetic ones.
- Add stricter prompt grounding so claims and tools stay anchored strictly to the provided resume and job description text.
- Reduce visual repetition between Key Requirements Coverage and the detailed Strengths / Missing or weak skills sections.
