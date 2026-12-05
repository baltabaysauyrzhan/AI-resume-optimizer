"""Streamlit interface for comparing a resume with a job description."""

import base64
from pathlib import Path

import streamlit as st

from ai_engine import analyze_resume_match
from parser import extract_resume_text


def _show_items(title: str, items: list[str], empty_message: str) -> None:
    """Display an analysis list or a friendly message when it is empty."""
    st.subheader(title)
    if items:
        for item in items:
            st.markdown(f"- {item}")
    else:
        st.caption(empty_message)


def _get_requirement_coverage(result: dict) -> dict[str, list[str]]:
    """Split unique job requirements into covered and missing groups."""
    missing = []
    seen_missing = set()
    for requirement in result.get("missing_skills", []):
        if isinstance(requirement, str) and requirement.strip():
            label = requirement.strip()
            key = label.casefold()
            if key not in seen_missing:
                missing.append(label)
                seen_missing.add(key)

    covered = []
    seen_covered = set()
    for requirement in result.get("strengths", []):
        if isinstance(requirement, str) and requirement.strip():
            label = requirement.strip()
            key = label.casefold()
            if key not in seen_covered and key not in seen_missing:
                covered.append(label)
                seen_covered.add(key)

    return {"covered": covered, "missing": missing}


def _make_report(result: dict) -> str:
    """Format the complete analysis as a downloadable Markdown report."""
    coverage = _get_requirement_coverage(result)
    covered = coverage["covered"]
    missing = coverage["missing"]
    total = len(covered) + len(missing)
    sections = [
        "# AI Resume Match Report",
        f"## Match Score: {result['match_score']}%",
        "## Summary",
        result["summary"],
        "## Key Requirements Coverage",
        f"Covered: {len(covered)}/{total} key requirements",
        "### Covered",
    ]
    sections.extend(f"- {item}" for item in covered)
    if not covered:
        sections.append("- None identified.")
    sections.append("### Missing or weak")
    sections.extend(f"- {item}" for item in missing)
    if not missing:
        sections.append("- None identified.")

    for title, field in (
        ("Strengths", "strengths"),
        ("Missing or Weak Skills", "missing_skills"),
        ("Resume Improvements", "resume_improvements"),
    ):
        sections.append(f"## {title}")
        items = result[field]
        sections.extend(f"- {item}" for item in items)
        if not items:
            sections.append("- None identified.")
    return "\n\n".join(sections) + "\n"


def _show_home() -> None:
    """Render the landing page and its entry point to the analyzer."""
    assets_dir = Path(__file__).parent / "assets"
    image_names = (
        "sanal-office-background1-2048x1148.jpg",
        "office_bg.jpg",
    )
    background_image = next(
        (assets_dir / name for name in image_names if (assets_dir / name).is_file()),
        None,
    )
    background_style = "background-image: none;"
    if background_image is not None:
        encoded_image = base64.b64encode(background_image.read_bytes()).decode("ascii")
        background_style = (
            "background-image: linear-gradient(rgba(248,250,253,.48), "
            "rgba(248,250,253,.58)), "
            f"url('data:image/jpeg;base64,{encoded_image}');"
        )

    st.markdown(
        f"""
        <style>
        [data-testid="stAppViewContainer"] {{
            {background_style}
            background-color: #edf2f7;
            background-position: center;
            background-repeat: no-repeat;
            background-size: cover;
            background-attachment: fixed;
        }}
        .home-hero {{
            background: rgba(255,255,255,.88);
            border: 1px solid rgba(227,234,242,.96);
            border-radius: 20px;
            padding: 3rem 3.5rem;
            margin: .5rem 0 1.5rem;
            box-shadow: 0 8px 28px rgba(27,45,68,.10);
        }}
        .home-hero h1 {{ color: #14263d; font-size: 2.7rem; margin-bottom: .7rem; }}
        .home-hero p {{ color: #40536b; font-size: 1.15rem; max-width: 760px; }}
        .step-card {{
            background: rgba(255,255,255,.95);
            border: 1px solid rgba(229,234,240,.98);
            border-radius: 14px;
            min-height: 132px;
            padding: 1.2rem;
            box-shadow: 0 6px 20px rgba(27,45,68,.10);
        }}
        .step-number {{ color: #496b99; font-size: .85rem; font-weight: 700; }}
        .step-card h3 {{ color: #1d3047; font-size: 1.1rem; margin: .45rem 0; }}
        .step-card p {{ color: #53647a; font-size: .95rem; margin: 0; }}
        div[data-testid="stButton"] button[kind="primary"] {{
            background: #174f78;
            border-color: #174f78;
            color: #fff;
        }}
        div[data-testid="stButton"] button[kind="primary"]:hover {{
            background: #103b5b;
            border-color: #103b5b;
            color: #fff;
        }}
        </style>
        <section class="home-hero">
            <h1>AI Resume Match</h1>
            <p>Check how your resume matches a job before you apply. Get a match
            score, see your strengths and missing skills, and receive tailored
            ideas to improve your resume.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )

    cards = st.columns(3)
    card_content = (
        ("01", "Upload Resume", "Add your resume as a PDF or TXT file."),
        ("02", "Compare With Job Role", "Paste the job description you are targeting."),
        ("03", "Improve & Export", "Review tailored feedback and download your report."),
    )
    for column, (number, title, description) in zip(cards, card_content):
        with column:
            st.markdown(
                f"""
                <article class="step-card">
                    <span class="step-number">STEP {number}</span>
                    <h3>{title}</h3>
                    <p>{description}</p>
                </article>
                """,
                unsafe_allow_html=True,
            )

    st.write("")
    if st.button("Start Resume Check →", type="primary"):
        st.session_state["screen"] = "Analyzer"
        st.rerun()


def _show_gauge(score: int) -> None:
    """Render a color-coded circular match score gauge."""
    if score < 50:
        color, label = "#d95d5d", "Low"
    elif score < 75:
        color, label = "#d89a32", "Moderate"
    else:
        color, label = "#31936b", "Strong Match"

    st.markdown(
        f"""
        <style>
        .match-gauge {{
            align-items: center;
            background: conic-gradient({color} {score}%, #e8edf2 0);
            border-radius: 50%;
            display: flex;
            height: 190px;
            justify-content: center;
            margin: 1rem auto;
            width: 190px;
        }}
        .match-gauge-inner {{
            align-items: center;
            background: white;
            border-radius: 50%;
            display: flex;
            flex-direction: column;
            height: 148px;
            justify-content: center;
            width: 148px;
        }}
        .match-gauge-score {{ color: #172b43; font-size: 2.2rem; font-weight: 700; }}
        .match-gauge-label {{ color: {color}; font-size: .95rem; font-weight: 600; }}
        </style>
        <div class="match-gauge" role="img" aria-label="Match score {score} percent, {label}">
            <div class="match-gauge-inner">
                <span class="match-gauge-score">{score}%</span>
                <span class="match-gauge-label">{label}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _show_results(result: dict, resume_text: str) -> None:
    """Render the score dashboard, detailed feedback, and report download."""
    st.divider()
    st.header("Your Analysis")

    score = result["match_score"]
    gauge_column, overview_column = st.columns([1, 2.4], vertical_alignment="center")
    with gauge_column:
        _show_gauge(score)
    with overview_column:
        metrics = st.columns(3)
        metrics[0].metric("Match Score", f"{score}%")
        metrics[1].metric("Strengths", len(result["strengths"]))
        metrics[2].metric("Missing Skills", len(result["missing_skills"]))
        st.subheader("Summary")
        st.write(result["summary"])

    coverage = _get_requirement_coverage(result)
    covered = coverage["covered"]
    missing = coverage["missing"]
    total = len(covered) + len(missing)
    st.subheader("Key Requirements Coverage")
    st.metric("Requirements Covered", f"{len(covered)}/{total}")
    covered_column, missing_column = st.columns(2)
    with covered_column:
        st.success("Covered")
        if covered:
            for requirement in covered:
                st.markdown(f"- {requirement}")
        else:
            st.caption("No covered requirements were identified.")
    with missing_column:
        st.warning("Missing or weak")
        if missing:
            for requirement in missing:
                st.markdown(f"- {requirement}")
        else:
            st.caption("No missing or weak requirements were identified.")

    left_column, right_column = st.columns(2)
    with left_column:
        _show_items(
            "Strengths",
            result["strengths"],
            "No strong matches were identified.",
        )
    with right_column:
        _show_items(
            "Missing or weak skills",
            result["missing_skills"],
            "No key gaps were identified.",
        )

    _show_items(
        "Resume improvements",
        result["resume_improvements"],
        "No improvement suggestions were returned.",
    )
    st.download_button(
        "Download Report (.md)",
        data=_make_report(result),
        file_name="resume_match_report.md",
        mime="text/markdown",
    )

    with st.expander("View extracted resume text"):
        st.caption(f"Extracted resume length: {len(resume_text):,} characters")
        preview_limit = 4000
        st.code(resume_text[:preview_limit], language=None)
        if len(resume_text) > preview_limit:
            st.caption(
                f"Preview limited to the first {preview_limit:,} characters."
            )


def _show_analyzer() -> None:
    """Render the two-column input workspace and any saved analysis."""
    # Keep the analysis dashboard plain so the results stay easy to scan.
    st.markdown(
        """
        <style>
        [data-testid="stAppViewContainer"] {
            background-color: #f7f9fc;
            background-image: none !important;
            color: #172b43;
        }
        [data-testid="stAppViewContainer"] h1,
        [data-testid="stAppViewContainer"] h2,
        [data-testid="stAppViewContainer"] h3,
        [data-testid="stAppViewContainer"] h4,
        [data-testid="stAppViewContainer"] p,
        [data-testid="stAppViewContainer"] li,
        [data-testid="stAppViewContainer"] strong,
        [data-testid="stAppViewContainer"] label,
        [data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"],
        [data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] *,
        [data-testid="stAppViewContainer"] [data-testid="stWidgetLabel"] *,
        [data-testid="stAppViewContainer"] [data-testid="stFileUploaderDropzoneInstructions"] *,
        [data-testid="stAppViewContainer"] [data-testid="stMetricLabel"] *,
        [data-testid="stAppViewContainer"] [data-testid="stMetricValue"] *,
        [data-testid="stAppViewContainer"] [data-testid="stMetricDelta"] * {
            color: #172b43 !important;
        }
        [data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"],
        [data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"] * {
            color: #52647a !important;
        }
        [data-testid="stAppViewContainer"] [data-testid="stMetric"] {
            background: #fff;
            border: 1px solid #dfe6ee;
            border-radius: 12px;
            padding: .8rem 1rem;
        }
        [data-testid="stAppViewContainer"] textarea,
        [data-testid="stAppViewContainer"] input {
            background: #fff !important;
            color: #172b43 !important;
        }
        [data-testid="stAppViewContainer"] textarea::placeholder,
        [data-testid="stAppViewContainer"] input::placeholder {
            color: #64748b !important;
            opacity: 1;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if st.button("← Back to Home"):
        st.session_state["screen"] = "Home"
        st.rerun()

    st.title("Resume Analyzer")
    st.write("Add your resume and the job description to get tailored feedback.")

    resume_column, job_column = st.columns(2)
    with resume_column:
        uploaded_file = st.file_uploader(
            "Upload your resume",
            type=["pdf", "txt"],
            help="Choose a PDF or plain-text resume.",
        )
    with job_column:
        job_description = st.text_area(
            "Job description",
            placeholder="Paste the job description here...",
            height=240,
        )

    if st.button("Analyze Match", type="primary"):
        if uploaded_file is None:
            st.warning("Upload a PDF or TXT resume before analyzing.")
            st.session_state.pop("analysis_result", None)
            st.session_state.pop("resume_text", None)
        elif not job_description.strip():
            st.warning("Enter a job description before analyzing.")
            st.session_state.pop("analysis_result", None)
            st.session_state.pop("resume_text", None)
        else:
            st.session_state.pop("analysis_result", None)
            st.session_state.pop("resume_text", None)
            try:
                with st.spinner("Reading your resume and analyzing the match..."):
                    uploaded_file.seek(0)
                    resume_text = extract_resume_text(uploaded_file)
                    result = analyze_resume_match(resume_text, job_description)
                st.session_state["resume_text"] = resume_text
                st.session_state["analysis_result"] = result
            except (ValueError, RuntimeError, ImportError) as exc:
                st.error(str(exc))

    result = st.session_state.get("analysis_result")
    resume_text = st.session_state.get("resume_text")
    if result and resume_text is not None:
        _show_results(result, resume_text)


st.set_page_config(page_title="AI Resume Match", layout="wide")
st.session_state.setdefault("screen", "Home")

if st.session_state["screen"] == "Analyzer":
    _show_analyzer()
else:
    _show_home()
