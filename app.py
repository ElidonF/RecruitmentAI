
import sys
from pathlib import Path

import streamlit as st

# ==================================================
# PROJECT CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_PATH = PROJECT_ROOT / "src"

if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

from agent.recruitment_agent import run_recruitment_agent


st.set_page_config(
    page_title="Recruitment AI | Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==================================================
# SESSION STATE
# ==================================================

DEFAULTS = {
    "agent_results": None,
    "completed_url": "",
    "step_statuses": {},
    "clear_requested": False
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value

if st.session_state.clear_requested:
    st.session_state.agent_results = None
    st.session_state.completed_url = ""
    st.session_state.step_statuses = {}
    st.session_state.clear_requested = False


# ==================================================
# DESIGN
# ==================================================

st.markdown("""
<style>

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.main-header {
    font-size: 34px;
    font-weight: 800;
    letter-spacing: -1px;
    margin-bottom: 3px;
}

.header-subtitle {
    color: #94a3b8;
    font-size: 14px;
    margin-bottom: 25px;
}

.section-heading {
    font-size: 21px;
    font-weight: 700;
    margin-top: 15px;
    margin-bottom: 12px;
}

.info-card {
    border: 1px solid rgba(130, 145, 170, 0.25);
    border-radius: 13px;
    padding: 18px;
    background: rgba(120, 135, 160, 0.06);
    min-height: 105px;
}

.info-label {
    color: #94a3b8;
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.7px;
}

.info-value {
    font-size: 18px;
    font-weight: 700;
    margin-top: 8px;
}

.step-card {
    border: 1px solid rgba(130, 145, 170, 0.25);
    border-radius: 12px;
    padding: 15px 18px;
    margin-bottom: 10px;
    background: rgba(120, 135, 160, 0.05);
}

.step-running {
    border-color: #3182ce;
    background: rgba(49, 130, 206, 0.12);
}

.step-completed {
    border-color: #27965b;
    background: rgba(39, 150, 91, 0.10);
}

.step-failed {
    border-color: #dc5555;
    background: rgba(220, 85, 85, 0.10);
}

.step-title {
    font-size: 15px;
    font-weight: 700;
}

.step-status {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.8px;
    margin-top: 5px;
    color: #a0aec0;
}

.output-card {
    border: 1px solid rgba(130, 145, 170, 0.25);
    border-radius: 13px;
    padding: 18px;
    background: rgba(120, 135, 160, 0.05);
    height: 100%;
}

.output-description {
    font-size: 13px;
    color: #94a3b8;
    margin-top: 5px;
    margin-bottom: 15px;
}

.skill-card {
    border: 1px solid rgba(130, 145, 170, 0.25);
    border-radius: 12px;
    padding: 16px;
    background: rgba(120, 135, 160, 0.05);
}

.workflow-node {
    border: 1px solid rgba(130, 145, 170, 0.3);
    border-radius: 12px;
    padding: 17px;
    text-align: center;
    background: rgba(100, 120, 160, 0.08);
    min-height: 90px;
}

.workflow-node strong {
    font-size: 14px;
}

.workflow-node span {
    font-size: 12px;
    color: #94a3b8;
}

.workflow-arrow {
    text-align: center;
    font-size: 23px;
    color: #6b9ee8;
    padding: 5px;
}

.stButton > button {
    border-radius: 9px;
    font-weight: 650;
    min-height: 43px;
}

.stDownloadButton > button {
    border-radius: 9px;
    font-weight: 650;
    min-height: 42px;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# HEADER
# ==================================================

st.markdown(
    '<div class="main-header">🤖 Recruitment AI Agent</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="header-subtitle">'
    'AI-powered recruitment research, candidate sourcing and talent intelligence'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ==================================================
# TABS
# ==================================================

tab_dashboard, tab_workflow = st.tabs([
    "📊 Dashboard",
    "⚙️ Workflow Architecture"
])


# ==================================================
# WORKFLOW STEP DEFINITIONS
# ==================================================

step_names = [
    "Job Advertisement Analysis",
    "Initial Candidate Search",
    "Expanded Candidate Search",
    "Company Talent Mapping",
    "Candidate CSV Export",
    "Skills Report Generation",
    "LinkedIn Content Generation"
]

step_icons = ["📄", "🔍", "🎯", "🏢", "📁", "🧠", "💼"]


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def render_step(step, title, status, result=None):

    if step not in range(1, 8):
        return

    st.session_state.step_statuses[step] = {
        "status": status,
        "result": None
    }

    icons = {
        "pending": ("⏳", "WAITING", ""),
        "running": ("🔄", "IN PROGRESS", "step-running"),
        "completed": ("✓", "COMPLETED", "step-completed"),
        "failed": ("✕", "FAILED", "step-failed")
    }

    icon, label, css_class = icons.get(
        status,
        ("⏳", "WAITING", "")
    )

    slot = st.session_state.step_slots[step - 1]

    with slot.container():

        st.markdown(
            f"""
            <div class="step-card {css_class}">
                <div class="step-title">
                    {step_icons[step - 1]}
                    &nbsp; STEP {step}/7 — {title}
                </div>
                <div class="step-status">
                    {icon} &nbsp; {label}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    completed = sum(
        1
        for value in st.session_state.step_statuses.values()
        if value["status"] == "completed"
    )

    st.session_state.progress_bar.progress(completed / 7)

    st.session_state.progress_text.caption(
        f"{completed} of 7 steps completed"
    )


def read_file_bytes(file_path):

    if not file_path:
        return None

    path = Path(file_path)

    if not path.exists() or not path.is_file():
        return None

    with open(path, "rb") as file:
        return file.read()


def render_download(label, file_path, file_name, mime, key):

    file_bytes = read_file_bytes(file_path)

    if file_bytes is not None:

        st.download_button(
            label=f"⬇️ Download {label}",
            data=file_bytes,
            file_name=file_name,
            mime=mime,
            use_container_width=True,
            key=key
        )

    else:
        st.warning(f"{label} could not be found.")


# ==================================================
# TAB 1: DASHBOARD
# ==================================================

with tab_dashboard:

    st.markdown(
        '<div class="section-heading">Job Advertisement</div>',
        unsafe_allow_html=True
    )

    job_url = st.text_input(
        "Job advertisement URL",
        placeholder="https://example.com/job-advertisement",
        key="job_url_input",
        disabled=bool(st.session_state.agent_results)
    )

    button_col, description_col = st.columns([1, 3])

    with button_col:

        start_button = st.button(
            "🚀 Start Recruitment",
            type="primary",
            use_container_width=True,
            disabled=bool(st.session_state.agent_results)
        )

    with description_col:

        st.caption(
            "Submit a public job advertisement to execute the "
            "complete seven-step recruitment workflow."
        )

    # --------------------------------------------------
    # START RECRUITMENT
    # --------------------------------------------------

    if start_button:

        if not job_url.strip():

            st.warning("Please enter a job advertisement URL.")

        elif not job_url.strip().startswith(("http://", "https://")):

            st.warning("Please enter a valid URL.")

        else:

            st.session_state.agent_results = None
            st.session_state.completed_url = ""
            st.session_state.step_statuses = {}

            st.markdown("---")

            st.markdown(
                '<div class="section-heading">⚙️ Workflow Progress</div>',
                unsafe_allow_html=True
            )

            progress_bar = st.progress(0)
            progress_text = st.empty()

            step_slots = []

            for _ in range(7):
                step_slots.append(st.empty())

            st.session_state.step_slots = step_slots
            st.session_state.progress_bar = progress_bar
            st.session_state.progress_text = progress_text

            for i, name in enumerate(step_names, start=1):
                render_step(i, name, "pending")

            try:

                results = run_recruitment_agent(
                    job_url.strip(),
                    progress_callback=render_step
                )

                st.session_state.agent_results = results
                st.session_state.completed_url = job_url.strip()

                st.success(
                    "All recruitment steps have been completed successfully."
                )

                st.balloons()

            except Exception as error:

                st.error(
                    f"The recruitment workflow could not be completed: {error}"
                )

    # --------------------------------------------------
    # FINAL OUTPUTS
    # --------------------------------------------------

    if st.session_state.agent_results:

        results = st.session_state.agent_results
        profile = results["job_profile"]
        content = results["linkedin_content"]

        st.markdown("---")

        st.markdown(
            '<div class="section-heading">🎯 Final Recruitment Outputs</div>',
            unsafe_allow_html=True
        )

        st.caption(
            f"Job advertisement: {st.session_state.completed_url}"
        )

        # --------------------------------------------------
        # JOB SUMMARY
        # --------------------------------------------------

        st.markdown("#### Job Overview")

        overview_col1, overview_col2, overview_col3 = st.columns(3)

        with overview_col1:
            st.markdown(
                f"""
                <div class="info-card">
                    <div class="info-label">Job Title</div>
                    <div class="info-value">{profile.job_title}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with overview_col2:
            st.markdown(
                f"""
                <div class="info-card">
                    <div class="info-label">Company</div>
                    <div class="info-value">{profile.company or "Not specified"}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with overview_col3:
            st.markdown(
                f"""
                <div class="info-card">
                    <div class="info-label">Location</div>
                    <div class="info-value">{profile.location or "Not specified"}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        # --------------------------------------------------
        # CSV DOWNLOADS
        # --------------------------------------------------

        st.markdown("---")
        st.markdown("### 📁 Candidate Database")

        st.caption(
            "Download the candidate lists generated during this recruitment run."
        )

        csv_col1, csv_col2 = st.columns(2)

        with csv_col1:

            st.markdown(
                """
                <div class="output-card">
                    <h4>📧 Candidates with Work Email</h4>
                    <div class="output-description">
                        Candidate records containing an identified work email.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            render_download(
                "CSV File",
                results.get("csv_with_email"),
                "candidates_with_email.csv",
                "text/csv",
                "download_candidates_with_email"
            )

        with csv_col2:

            st.markdown(
                """
                <div class="output-card">
                    <h4>👤 Candidates without Work Email</h4>
                    <div class="output-description">
                        Candidate records without an identified work email.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            render_download(
                "CSV File",
                results.get("csv_without_email"),
                "candidates_without_email.csv",
                "text/csv",
                "download_candidates_without_email"
            )

        # --------------------------------------------------
        # SKILLS
        # --------------------------------------------------

        st.markdown("---")
        st.markdown("### 🧠 Skills Analysis")

        skills_col1, skills_col2 = st.columns(2)

        with skills_col1:

            st.markdown(
                '<div class="skill-card"><h4>Required Skills</h4>',
                unsafe_allow_html=True
            )

            if profile.must_have_skills:

                for skill in profile.must_have_skills:
                    st.markdown(f"- {skill}")

            else:
                st.info("No required skills were identified.")

            st.markdown("</div>", unsafe_allow_html=True)

        with skills_col2:

            st.markdown(
                '<div class="skill-card"><h4>Desirable Skills</h4>',
                unsafe_allow_html=True
            )

            if profile.desirable_skills:

                for skill in profile.desirable_skills:
                    st.markdown(f"- {skill}")

            else:
                st.info("No desirable skills were identified.")

            st.markdown("</div>", unsafe_allow_html=True)

        render_download(
            "Skills Report",
            results.get("skills_report"),
            "skills_report.txt",
            "text/plain",
            "download_skills_report"
        )

        # --------------------------------------------------
        # LINKEDIN POST
        # --------------------------------------------------

        st.markdown("---")
        st.markdown("### 💼 LinkedIn Recruitment Post")

        st.markdown(
            """
            <div class="output-card">
                <div class="output-description">
                    Generated recruitment post without revealing the client.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.text_area(
            "LinkedIn Post",
            value=content.linkedin_post,
            height=220,
            disabled=True
        )

        st.download_button(
            label="⬇️ Download LinkedIn Post",
            data=content.linkedin_post,
            file_name="linkedin_post.txt",
            mime="text/plain",
            use_container_width=True,
            key="download_linkedin_post"
        )

        # --------------------------------------------------
        # BANNER PROMPT
        # --------------------------------------------------

        st.markdown("---")
        st.markdown("### 🎨 LinkedIn Banner Image Prompt")

        st.text_area(
            "Banner Image Prompt",
            value=content.banner_image_prompt,
            height=170,
            disabled=True
        )

        st.download_button(
            label="⬇️ Download Banner Prompt",
            data=content.banner_image_prompt,
            file_name="banner_image_prompt.txt",
            mime="text/plain",
            use_container_width=True,
            key="download_banner_prompt"
        )

        # --------------------------------------------------
        # NEW RUN
        # --------------------------------------------------

        st.markdown("---")

        if st.button(
            "＋ Start a New Recruitment Run",
            use_container_width=True
        ):

            st.session_state.clear_requested = True
            st.rerun()


# ==================================================
# TAB 2: WORKFLOW ARCHITECTURE
# ==================================================

with tab_workflow:

    st.markdown(
        '<div class="section-heading">Recruitment Agent Architecture</div>',
        unsafe_allow_html=True
    )

    st.write(
        "The architecture below illustrates how the agent processes "
        "a job advertisement and generates the final recruitment outputs."
    )

    def workflow_node(title, description):

        st.markdown(
            f"""
            <div class="workflow-node">
                <strong>{title}</strong><br>
                <span>{description}</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    def workflow_arrow():

        st.markdown(
            '<div class="workflow-arrow">↓</div>',
            unsafe_allow_html=True
        )

    # INPUT

    workflow_node(
        "🔗 JOB ADVERTISEMENT URL",
        "Input: Public job posting"
    )

    workflow_arrow()

    # STEP 1

    workflow_node(
        "STEP 1 — JOB ADVERTISEMENT ANALYSIS",
        "Gemini extracts job title, company, location, seniority, "
        "required skills and desirable skills."
    )

    workflow_arrow()

    # STEP 2

    workflow_node(
        "STEP 2 — INITIAL CANDIDATE SEARCH",
        "Checks the office location and searches for candidates "
        "within an estimated 40-minute driving commute when an office "
        "address is available."
    )

    workflow_arrow()

    workflow_node(
        "GEOGRAPHICAL SEARCH",
        "If an office address is available: local search first, "
        "followed by Germany and Switzerland. "
        "If no address is available: Germany and Switzerland."
    )

    workflow_arrow()

    # STEP 3

    workflow_node(
        "STEP 3 — EXPANDED CANDIDATE SEARCH",
        "Gemini generates alternative job titles. "
        "The agent uses them to expand candidate searches."
    )

    workflow_arrow()

    workflow_node(
        "CANDIDATE CONSOLIDATION",
        "Combines initial and expanded results, removes duplicate "
        "profiles and merges available candidate information."
    )

    workflow_arrow()

    # STEP 4

    workflow_node(
        "STEP 4 — COMPANY TALENT MAPPING",
        "Researches public profiles of current employees "
        "and identifies their previous employers."
    )

    workflow_arrow()

    # STEP 5

    workflow_node(
        "STEP 5 — CANDIDATE CSV EXPORT",
        "Creates two separate candidate files: "
        "with work email and without work email."
    )

    workflow_arrow()

    # STEP 6

    workflow_node(
        "STEP 6 — SKILLS REPORT",
        "Organizes required and desirable skills extracted "
        "from the job advertisement."
    )

    workflow_arrow()

    # STEP 7

    workflow_node(
        "STEP 7 — LINKEDIN CONTENT GENERATION",
        "Creates a recruitment post without naming the client "
        "and a banner image generation prompt."
    )

    workflow_arrow()

    # FINAL OUTPUT

    workflow_node(
        "✅ FINAL RECRUITMENT OUTPUTS",
        "Two downloadable CSV files, skills report, "
        "LinkedIn post and banner image prompt."
    )

    st.markdown("---")

    st.markdown("### 🛠️ Technology Stack")

    tech1, tech2, tech3 = st.columns(3)

    with tech1:
        st.markdown("**🧠 Gemini AI**")
        st.caption(
            "Job analysis, candidate extraction, "
            "alternative titles and content generation."
        )

    with tech2:
        st.markdown("**🌐 Tavily Search**")
        st.caption(
            "Public web search and candidate research."
        )

    with tech3:
        st.markdown("**📊 Streamlit**")
        st.caption(
            "Interactive dashboard and downloadable outputs."
        )

    st.markdown("---")

    st.caption(
        "Recruitment AI Agent | Automated recruitment research workflow"
    )



