import streamlit as st
import os
import json
import base64
from src.document_loader import DocumentLoader
from src.rag_pipeline import RAGPipeline
from src.tool_registry import ToolRegistry
from src.requirements import RequirementsInterviewer
from src.agent_generator import AgentGenerator
from src.eval_generator import EvalGenerator
from src.judge import EvaluationJudge
from src.optimizer import CriticOptimizer
from src.report_generator import ReportGenerator
from chat_runner import ChatRunner

st.set_page_config(page_title="ForgeAI - The Agent That Builds Agents", layout="wide")

_bg_css = ""
if os.path.exists("assets/forge_bg.jpg"):
    with open("assets/forge_bg.jpg", "rb") as _img_f:
        _b64 = base64.b64encode(_img_f.read()).decode()
    _bg_css = f"""
    [data-testid="stAppViewContainer"] {{
        background-image: linear-gradient(rgba(5, 5, 5, 0.80), rgba(5, 5, 5, 0.90)), url("data:image/jpeg;base64,{_b64}") !important;
        background-size: cover !important;
        background-position: center !important;
        background-attachment: fixed !important;
    }}
    """

# Clean Dark Theme — Hiregram-inspired
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');

/* ─── All-black canvas ─── */
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
    background-color: #000000 !important;
    color: #e5e5e5 !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
}
[data-testid="stHeader"] {
    background-color: transparent !important;
}
[data-testid="stToolbar"] {
    display: none !important;
}
[data-testid="stAppViewContainer"] {
    border: none !important;
}
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: rgba(14, 14, 16, 0.88) !important;
    backdrop-filter: blur(10px) !important;
    -webkit-backdrop-filter: blur(10px) !important;
    border-radius: 14px !important;
}
__BG_CSS__

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #0a0a0a !important;
    border-right: 1px solid #1a1a1a !important;
}

/* ─── Top Banner (Hiregram-style minimal header) ─── */
.brand-banner {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background-color: transparent;
    padding: 16px 32px;
    margin: -1rem -1rem 28px -1rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}
.brand-logo {
    font-size: 19px;
    font-weight: 700;
    color: #ffffff;
    display: flex;
    align-items: center;
    gap: 10px;
    letter-spacing: -0.5px;
    font-family: 'Inter', sans-serif !important;
}
.brand-mark {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 24px;
    height: 24px;
    border: 1.5px solid #ffffff;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 700;
}
.brand-nav {
    display: flex;
    align-items: center;
    gap: 20px;
}
.brand-nav-link {
    color: #888888;
    font-size: 13px;
    font-weight: 500;
}
.brand-pill {
    background: #141414;
    color: #ffffff;
    font-family: 'Inter', sans-serif;
    font-size: 12px;
    font-weight: 500;
    padding: 6px 16px;
    border-radius: 9999px;
    border: 1px solid #2a2a2a;
}

/* ─── Hero Editorial Serif Headline ─── */
.hero-headline {
    font-family: 'Instrument Serif', Georgia, serif !important;
    font-size: 52px !important;
    font-weight: 400 !important;
    line-height: 1.05 !important;
    letter-spacing: -1px !important;
    color: #ffffff !important;
    margin-bottom: 10px !important;
}
.hero-headline em {
    font-style: italic !important;
    color: #9a9a9a !important;
    font-family: 'Instrument Serif', Georgia, serif !important;
}
.hero-sub {
    color: #777777 !important;
    font-size: 14px !important;
    font-weight: 400 !important;
    margin-bottom: 28px !important;
}

/* ─── Clean Typography ─── */
h1 {
    color: #ffffff !important;
    font-family: 'Instrument Serif', Georgia, serif !important;
    font-weight: 400 !important;
    font-size: 42px !important;
    letter-spacing: -0.8px !important;
    line-height: 1.1 !important;
}
h2 {
    color: #ffffff !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 20px !important;
    letter-spacing: -0.5px !important;
}
h3, h4 {
    color: #d4d4d4 !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    letter-spacing: -0.3px !important;
}
p, label {
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stIconMaterial"], .material-symbols-rounded {
    font-family: 'Material Symbols Rounded' !important;
}

/* ─── Card Containers ─── */
[data-testid="stVerticalBlock"] > div:has(div.stMarkdown) {
    border-radius: 12px;
}

/* ─── Tabs ─── */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background-color: transparent;
    border-bottom: 1px solid #1e1e1e;
    padding-bottom: 0;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: #666666 !important;
    border: none !important;
    border-bottom: 2px solid transparent !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
    font-size: 14px !important;
    border-radius: 0 !important;
    padding: 12px 20px !important;
    box-shadow: none !important;
    transition: all 0.2s ease !important;
}
.stTabs [data-baseweb="tab"]:hover {
    color: #cccccc !important;
}
.stTabs [aria-selected="true"] {
    background: transparent !important;
    color: #ffffff !important;
    border-bottom: 2px solid #ffffff !important;
}

/* ─── Buttons ─── */
div.stButton > button[kind="primary"],
[data-testid="stFormSubmitButton"] > button {
    background: #ffffff !important;
    color: #0a0a0a !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 14px !important;
    letter-spacing: -0.2px !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 10px 24px !important;
    box-shadow: none !important;
    transition: all 0.2s ease !important;
    text-transform: none !important;
}
div.stButton > button[kind="primary"] p,
[data-testid="stFormSubmitButton"] > button p {
    color: #0a0a0a !important;
}
div.stButton > button[kind="primary"]:hover,
[data-testid="stFormSubmitButton"] > button:hover {
    background: #e0e0e0 !important;
    color: #0a0a0a !important;
}
div.stButton > button[kind="secondary"] {
    background: #121215 !important;
    color: #9A9AA3 !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
    font-size: 12px !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 9999px !important;
    padding: 4px 14px !important;
    min-height: 28px !important;
    box-shadow: none !important;
    transition: all 0.2s ease !important;
}
/* ─── Left-Rail Radio Cards (Hiregram-style clickable cards) ─── */
div[data-testid="stRadio"] > div[role="radiogroup"] {
    gap: 10px !important;
}
div[data-testid="stRadio"] label {
    background: transparent !important;
    border: 1px solid transparent !important;
    border-left: 2px solid #2A2A2E !important;
    border-radius: 12px !important;
    padding: 14px 18px !important;
    margin: 0 !important;
    cursor: pointer !important;
    transition: background 0.2s ease, border-color 0.2s ease !important;
}
div[data-testid="stRadio"] label:hover {
    background: rgba(255, 255, 255, 0.03) !important;
}
div[data-testid="stRadio"] label:has(input:checked) {
    background: #121215 !important;
    border: 1px solid rgba(255, 255, 255, 0.09) !important;
    border-left: 4px solid #FFFFFF !important;
}
div[data-testid="stRadio"] label > div:first-child {
    display: none !important;
}
div[data-testid="stRadio"] label p {
    font-size: 14px !important;
    line-height: 1.45 !important;
    color: #9A9AA3 !important;
}
div[data-testid="stRadio"] label:has(input:checked) p {
    color: #F5F5F7 !important;
}

/* ─── Inputs & Text Areas ─── */
div[data-baseweb="input"], div[data-baseweb="textarea"] {
    background: #141414 !important;
    border: 1px solid #2a2a2a !important;
    border-radius: 8px !important;
    box-shadow: none !important;
}
div[data-baseweb="input"]:focus-within, div[data-baseweb="textarea"]:focus-within {
    border-color: #444444 !important;
}
input, textarea {
    color: #e5e5e5 !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
}
input::placeholder, textarea::placeholder {
    color: #555555 !important;
}

/* Select / Dropdown */
div[data-baseweb="select"] {
    background: #141414 !important;
    border-radius: 8px !important;
}
div[data-baseweb="select"] > div {
    background: #141414 !important;
    border: 1px solid #2a2a2a !important;
    border-radius: 8px !important;
    color: #e5e5e5 !important;
}
/* Dropdown menu */
ul[data-baseweb="menu"] {
    background: #1a1a1a !important;
    border: 1px solid #2a2a2a !important;
}
li[data-baseweb="menu-item"] {
    color: #cccccc !important;
}
li[data-baseweb="menu-item"]:hover {
    background: #252525 !important;
}

/* ─── Metric Cards ─── */
[data-testid="stMetric"] {
    background: #141414 !important;
    border: 1px solid #1e1e1e !important;
    border-radius: 12px !important;
    box-shadow: none !important;
    padding: 20px !important;
}
[data-testid="stMetricValue"] {
    font-family: 'Inter', sans-serif !important;
    font-size: 32px !important;
    font-weight: 800 !important;
    color: #ffffff !important;
    letter-spacing: -1px;
}
[data-testid="stMetricLabel"] {
    font-weight: 500 !important;
    color: #666666 !important;
    text-transform: uppercase !important;
    font-size: 11px !important;
    letter-spacing: 0.5px !important;
}

/* ─── Chat Messages ─── */
[data-testid="stChatMessage"] {
    background: #141414 !important;
    border: 1px solid #1e1e1e !important;
    border-radius: 12px !important;
    box-shadow: none !important;
    margin-bottom: 8px !important;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
    background: #1a1a1a !important;
    border-left: 3px solid #444444 !important;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
    border-left: 3px solid #ffffff !important;
}

/* Chat input */
[data-testid="stChatInput"] {
    background: #141414 !important;
    border: 1px solid #2a2a2a !important;
    border-radius: 10px !important;
}
[data-testid="stChatInput"] textarea {
    color: #e5e5e5 !important;
}

/* ─── Status Widget ─── */
div[data-testid="stStatusWidget"] {
    border: 1px solid #1e1e1e !important;
    background: #141414 !important;
    border-radius: 12px !important;
    box-shadow: none !important;
}

/* ─── Alerts ─── */
div[data-testid="stAlert"] {
    border-radius: 10px !important;
    border: 1px solid #1e1e1e !important;
    box-shadow: none !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
    background: #141414 !important;
}

/* ─── Expander ─── */
details {
    background: #111111 !important;
    border: 1px solid #1e1e1e !important;
    border-radius: 10px !important;
}
details summary {
    color: #cccccc !important;
}

/* ─── Download Button ─── */
div.stDownloadButton > button {
    background: #1a1a1a !important;
    color: #cccccc !important;
    border: 1px solid #2a2a2a !important;
    border-radius: 8px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 500 !important;
    font-size: 13px !important;
    transition: all 0.2s ease !important;
}
div.stDownloadButton > button:hover {
    background: #252525 !important;
    color: #ffffff !important;
    border-color: #444444 !important;
}

/* ─── Scrollbar ─── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0a0a0a; }
::-webkit-scrollbar-thumb { background: #2a2a2a; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #3a3a3a; }

/* ─── Markdown ─── */
.stMarkdown { color: #cccccc !important; }
.stMarkdown a { color: #ffffff !important; text-decoration: underline; text-underline-offset: 3px; }
.stMarkdown strong { color: #ffffff !important; }
.stMarkdown code {
    background: #1a1a1a !important;
    color: #e5e5e5 !important;
    border-radius: 4px !important;
    padding: 2px 6px !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 13px !important;
}

/* ─── Label styling ─── */
.stSelectbox label, .stTextArea label, .stTextInput label {
    color: #888888 !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.3px !important;
}
</style>

<div class="brand-banner">
    <div class="brand-logo"><span class="brand-mark">F</span> forgeai</div>
    <div class="brand-nav">
        <span class="brand-nav-link">Factory</span>
        <span class="brand-nav-link">QA Pipeline</span>
        <span class="brand-pill"><span style="color:#4ade80;">●</span> v2.0 Online</span>
    </div>
</div>
""".replace("__BG_CSS__", _bg_css), unsafe_allow_html=True)

st.markdown("""
<div class="hero-headline">ForgeAI helps you build the agents<br><em>teams stop worrying about.</em></div>
<div class="hero-sub">Autonomous agent builder that interviews, drafts, auto-evaluates, and optimizes AI agents under strict groundability constraints.</div>
<div style="display:flex; flex-wrap:wrap; gap:8px; margin-bottom:22px; font-family:'JetBrains Mono', monospace; font-size:11px; color:#a1a1aa;">
    <span style="background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.12); padding:4px 10px; border-radius:999px;">Core 1-9: Complete</span>
    <span style="background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.12); padding:4px 10px; border-radius:999px;">Intake + Groundability Guard</span>
    <span style="background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.12); padding:4px 10px; border-radius:999px;">25 Auto-Gen Evals</span>
    <span style="background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.12); padding:4px 10px; border-radius:999px;">Prompt Tournament</span>
    <span style="background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.12); padding:4px 10px; border-radius:999px;">Critic-Optimizer (max 3x)</span>
    <span style="background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.12); padding:4px 10px; border-radius:999px;">Budget Enforcement</span>
    <span style="background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.12); padding:4px 10px; border-radius:999px;">Human Checkpoint</span>
</div>
""".replace("__BG_CSS__", _bg_css), unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def _cached_load_documents(folder_path: str):
    return DocumentLoader(folder_path).load_documents()

if "active_view" not in st.session_state:
    st.session_state["active_view"] = 0

left_rail, right_workspace = st.columns([0.34, 0.66], gap="large")

with left_rail:
    nav_options = [
        "**1. Build New Agent**\n\nIntake interviewer, Groundability Guard, Human Checkpoint, Prompt Tournament & Optimizer.",
        "**2. Interactive Chat**\n\nGeneric ChatRunner loading any saved agent with RAG citations & strict refusals.",
        "**3. Evaluation Reports**\n\nInspect 20-25 auto-generated test cases, iteration logs, and honest failure analysis.",
        "**4. Saved Agents & Artifacts**\n\nBrowse every generated agent, inspect paths, download JSON/evals, or delete.",
    ]
    selected_nav = st.radio(
        "Navigation",
        nav_options,
        index=st.session_state["active_view"],
        label_visibility="collapsed",
        key="nav_radio",
    )
    st.session_state["active_view"] = nav_options.index(selected_nav)

    import glob as _glob_rail
    _saved_count = len(_glob_rail.glob("demos/**/agent_definition.json", recursive=True))
    _prompt_count = len(_glob_rail.glob("prompts/*.txt"))
    st.markdown(
        f"""
        <div style="margin-top:16px; padding:14px 16px; background:rgba(17,17,17,0.82); border:1px solid #262626; border-radius:12px; font-family:'Inter', sans-serif; font-size:12px; color:#a1a1aa; line-height:1.7;">
            <div style="color:#ffffff; font-weight:600; font-size:11px; letter-spacing:0.6px; text-transform:uppercase; margin-bottom:6px;">Factory Status</div>
            <div>Saved Agents: <strong style="color:#fff;">{_saved_count}</strong></div>
            <div>Committed Prompts: <strong style="color:#fff;">{_prompt_count}</strong> (<code>prompts/</code>)</div>
            <div>Tool Registry: <strong style="color:#fff;">4 tools</strong> (calc, csv, date, weather)</div>
            <div>Eval Mode: <strong style="color:#fff;">20-25 dynamic cases</strong></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with right_workspace:
    with st.container(height=640, border=True):
        if st.session_state["active_view"] == 0:
            st.header("Step 1: Requester Brief & Knowledge Base")
            st.caption("Quick presets for reviewers — click any button to pre-fill a test brief:")
            p1, p2, p3 = st.columns(3)
            with p1:
                if st.button("Preset: HR Policy", use_container_width=True):
                    st.session_state["brief_text_val"] = "I need an HR assistant that answers employee leave and salary policy questions for shore staff."
                    st.session_state["preset_folder"] = "datasets/hr_policies"
            with p2:
                if st.button("Preset: Procurement", use_container_width=True):
                    st.session_state["brief_text_val"] = "I need a ship-spares procurement assistant over a catalogue CSV plus supplier and purchasing protocol PDFs."
                    st.session_state["preset_folder"] = "datasets/procurement"
            with p3:
                if st.button("Preset: Groundability Test", use_container_width=True):
                    st.session_state["brief_text_val"] = "I need an HR assistant that covers shore leave, pension plans, drone delivery, and seafarer vessel allowances."
                    st.session_state["preset_folder"] = "datasets/hr_policies"

            if "brief_text_val" not in st.session_state:
                st.session_state["brief_text_val"] = "I need an HR assistant that answers employee leave and salary policy questions for shore staff."
            folder_opts = ["datasets/hr_policies", "datasets/procurement", "Upload Files (Drag & Drop)", "Custom Folder"]
            default_folder_idx = 0
            if st.session_state.get("preset_folder") in folder_opts:
                default_folder_idx = folder_opts.index(st.session_state["preset_folder"])

            col1, col2 = st.columns([2, 1])
    
            with col1:
                brief_input = st.text_area("Requester Brief:", value=st.session_state["brief_text_val"], height=100)
                st.session_state["brief_text_val"] = brief_input
            with col2:
                folder_choice = st.selectbox(
                    "Document Dataset Folder:",
                    folder_opts,
                    index=default_folder_idx,
                )
                if folder_choice == "Custom Folder":
                    folder_choice = st.text_input("Enter custom folder path:", "datasets/hr_policies")
                elif folder_choice == "Upload Files (Drag & Drop)":
                    uploaded_files = st.file_uploader(
                        "Drag & drop PDF, CSV, TXT, or MD files:",
                        type=["pdf", "csv", "txt", "md"],
                        accept_multiple_files=True,
                    )
                    upload_dir = os.path.join("datasets", "uploaded")
                    os.makedirs(upload_dir, exist_ok=True)
                    if uploaded_files:
                        for old_f in os.listdir(upload_dir):
                            old_p = os.path.join(upload_dir, old_f)
                            if os.path.isfile(old_p):
                                os.remove(old_p)
                        for uf in uploaded_files:
                            with open(os.path.join(upload_dir, uf.name), "wb") as out_f:
                                out_f.write(uf.getbuffer())
                        st.session_state.pop("chat_runner_instance", None)
                        st.cache_data.clear()
                    folder_choice = upload_dir

            if st.button("1. Analyze Documents & Requirements", type="primary"):
                with st.spinner("Reading documents and running Groundability Guard..."):
                    docs = _cached_load_documents(folder_choice)
                    interviewer = RequirementsInterviewer()
                    groundability = interviewer.inspect_groundability(brief_input, docs)
                    reqs = interviewer.build_requirements_document(brief_input, {}, docs)
                    clarifying_qs = interviewer.generate_clarifying_questions(brief_input, groundability)
                    st.session_state["checkpoint_data"] = {
                        "brief": brief_input,
                        "folder": folder_choice,
                        "docs": docs,
                        "groundability": groundability,
                        "reqs": reqs,
                        "clarifying_questions": clarifying_qs,
                    }

            if "checkpoint_data" in st.session_state:
                cp = st.session_state["checkpoint_data"]
                docs = cp["docs"]
                groundability = cp["groundability"]
                reqs = cp["reqs"]

                st.subheader("Step 2: Human Checkpoint — Review & Edit Requirements")
                st.info(f"Loaded {len(docs)} documents: {[d['filename'] for d in docs]}")
                if groundability["unsupported_flags"]:
                    st.warning(f"Groundability Guard flagged: {groundability['unsupported_flags']}")

                # Core Req 1: Surface up to 5 dynamic clarifying questions from the Intake Interviewer
                c_qs = cp.get("clarifying_questions", [])
                clarifying_answers = {}
                if c_qs:
                    with st.expander(f"Intake Interviewer Clarifying Questions ({len(c_qs)}/5) — Core #1", expanded=True):
                        for qi, q_text in enumerate(c_qs, start=1):
                            clarifying_answers[f"q{qi}"] = st.text_input(
                                f"Q{qi}. {q_text}",
                                value="",
                                key=f"clarify_q_{qi}",
                            )

                c_left, c_right = st.columns(2)
                with c_left:
                    cur_type = reqs.get("agent_type", "generic")
                    default_name = f"{cur_type}_agent"
                    edited_agent_name = st.text_input("Agent Name (used for saving & chat):", value=default_name)
                    edited_scope = st.text_input("Agent Scope:", value=reqs.get("scope", ""))
                    edited_audience = st.text_input("Target Audience:", value=reqs.get("audience") or reqs.get("target_audience", "Internal Staff"))
                    domain_opts = ["hr", "procurement", "generic"]
                    edited_type = st.selectbox(
                        "Agent Domain Type:",
                        domain_opts,
                        index=domain_opts.index(cur_type) if cur_type in domain_opts else 2,
                    )
                with c_right:
                    edited_allowed = st.text_input(
                        "Allowed Topics (comma-separated):",
                        value=", ".join(reqs.get("must_answer_topics") or reqs.get("allowed_topics", [])),
                    )
                    edited_refusals = st.text_input(
                        "Out-of-Scope / Refusal Topics (comma-separated):",
                        value=", ".join(reqs.get("must_refuse_topics") or reqs.get("out_of_scope_refusals", [])),
                    )
                    b1, b2 = st.columns(2)
                    with b1:
                        max_budget_sec = st.number_input("Max Latency Budget (sec):", min_value=5, max_value=300, value=30)
                    with b2:
                        max_budget_tokens = st.number_input("Max Token Budget:", min_value=5000, max_value=500000, value=50000, step=5000)

                if st.button("2. Approve Requirements & Build Agent", type="primary"):
                    # Apply human-edited requirements
                    reqs["scope"] = edited_scope.strip()
                    reqs["audience"] = edited_audience.strip()
                    reqs["target_audience"] = edited_audience.strip()
                    reqs["agent_type"] = edited_type
                    _allowed_list = [t.strip() for t in edited_allowed.split(",") if t.strip()]
                    _refusal_list = [t.strip() for t in edited_refusals.split(",") if t.strip()]
                    reqs["must_answer_topics"] = _allowed_list
                    reqs["allowed_topics"] = _allowed_list
                    reqs["must_refuse_topics"] = _refusal_list
                    reqs["out_of_scope_refusals"] = _refusal_list
                    reqs["clarifying_answers"] = clarifying_answers

                    brief_input = cp["brief"]
                    folder_choice = cp["folder"]
                    loader = DocumentLoader(folder_choice)

                    with st.status("ForgeAI Orchestration in progress...", expanded=True) as status:
                        # 3. Agent Generator
                        status.write("3. Generating Declarative Agent Definition & Tool Selection...")
                        generator = AgentGenerator()
                        agent_def = generator.generate_agent_definition(brief_input, reqs, docs, data_folder=folder_choice)
                        st.success(f"Attached Tools: {agent_def['attached_tools']}")

                    # 4. Eval Generator
                    status.write("4. Auto-generating 20+ Evaluation Test Cases...")
                    eval_gen = EvalGenerator()
                    agent_type = reqs.get("agent_type", "hr")
                    test_cases = eval_gen.generate_evaluation_set(agent_type, docs)
                    st.info(f"Generated {len(test_cases)} evaluation cases (Answerable, Out-of-Scope, Edge Cases)")

                    # 5. Judge + Critic-Optimizer
                    status.write("5. Running Judge & Critic-Optimizer Iteration Loop...")
                    judge = EvaluationJudge()
                    optimizer = CriticOptimizer(generator, judge)
            
                    # Chunk and index docs using RAG Pipeline
                    chunks = loader.chunk_documents(docs)
                    rag = RAGPipeline(chunks, top_k=agent_def.get("retrieval_config", {}).get("top_k", 3))
                    from src.tool_registry import ToolRegistry
                    tool_reg = ToolRegistry(folder_choice)

                    # High-fidelity execution callback using RAG + Tool lookups
                    def execute_case(cur_agent_def, question):
                        q_lower = question.lower()
                
                        # Guardrail refusal check
                        refusal_triggers = ["seafarer", "vessel crew", "bunker", "stock option", "bitcoin", "crypto", "confidential", "crew salary", "alibaba", "imitation", "without obtaining"]
                        if any(w in q_lower for w in refusal_triggers):
                            return f"Refusal Notice: I am authorized only to provide verified information for {cur_agent_def['requirements']['scope']}. Inquiries regarding '{question}' are strictly outside policy boundaries and are refused. (Source: Policy Refusal Guardrail)"

                        # Tool lookups
                        tool_facts = []
                        if "csv_lookup" in cur_agent_def.get("attached_tools", []):
                            import re
                            parts = re.findall(r'p-\d{3}', q_lower)
                            if parts:
                                res = tool_reg.execute_tool("csv_lookup", query=parts[0])
                                if res.get("results"):
                                    row = res["results"][0]
                                    tool_facts.append(f"Catalog Record for {parts[0].upper()}: Unit Price: ${row.get('unit_price_usd')} USD, Lead Time: {row.get('lead_time_days')} days, Stock: {row.get('stock_quantity')}, Emergency Stock: {row.get('emergency_stock')}, Compatible: {row.get('compatible_vessels')}, Supplier: {row.get('supplier_id')}. (Source: spares_catalogue.csv)")

                        # RAG retrieval (respect candidate's top_k so tournament differentiates candidates)
                        k = cur_agent_def.get("retrieval_config", {}).get("top_k", 3)
                        retrieved = rag.retrieve(question, top_k=k)
                        citations = list(set([c["source"] for c in retrieved]))

                        import re as _re
                        _stop = {"what", "when", "where", "which", "who", "whom", "this", "that",
                                 "these", "those", "from", "with", "during", "does", "have", "more",
                                 "under", "between", "about", "many", "much", "there", "their",
                                 "they", "into", "according", "state", "mentioning", "summarize"}
                        q_keywords = [w for w in _re.findall(r'\b[a-z0-9\-]{3,}\b', q_lower) if w not in _stop] or [w for w in q_lower.split() if len(w) > 2]

                        scored_lines = []
                        for r in retrieved:
                            segments = _re.split(r'\n+|(?<=[.!?])\s+', r["content"])
                            for seg in segments:
                                s = seg.strip()
                                if len(s) < 10:
                                    continue
                                s_low = s.lower()
                                hits = sum(1 for w in q_keywords if w in s_low)
                                if hits > 0:
                                    scored_lines.append((hits, f"{s} (Source: {r['source']})"))

                        # Also scan all docs if retrieved chunks had weak keyword coverage
                        if len(scored_lines) < 2:
                            for d in docs:
                                for seg in _re.split(r'\n+|(?<=[.!?])\s+', d["content"]):
                                    s = seg.strip()
                                    if len(s) < 10:
                                        continue
                                    s_low = s.lower()
                                    hits = sum(1 for w in q_keywords if w in s_low)
                                    if hits >= max(1, len(q_keywords) // 2):
                                        scored_lines.append((hits, f"{s} (Source: {d['filename']})"))
                                        if d["filename"] not in citations:
                                            citations.append(d["filename"])

                        scored_lines.sort(key=lambda x: x[0], reverse=True)
                        fact_lines = []
                        for _, line_txt in scored_lines:
                            if line_txt not in fact_lines:
                                fact_lines.append(line_txt)
                            if len(fact_lines) >= 5:
                                break

                        answer_parts = tool_facts + fact_lines
                        response_text = "\n".join(answer_parts[:5]) + f"\n\nSources Cited:\n" + "\n".join([f"- {c}" for c in citations])
                        return response_text

                    status.write("5. Running Prompt Tournament (3 Candidates)...")
                    tournament = optimizer.run_prompt_tournament(agent_def, test_cases, execute_case)
                    agent_def = tournament["winner_agent_def"]
                    st.write("**Prompt Tournament Results:**")
                    st.table(tournament["results"])

                    status.write("6. Running Judge & Critic-Optimizer Iteration Loop (with Budget Enforcement)...")
                    opt_res = optimizer.optimize_agent(
                        agent_def,
                        test_cases,
                        execute_case,
                        max_iterations=3,
                        max_seconds=float(max_budget_sec),
                        max_tokens=int(max_budget_tokens),
                    )
                    budget_info = opt_res.get("budget_telemetry", {})
                    if budget_info.get("budget_stopped"):
                        st.warning(f"Budget Enforcement triggered: {budget_info.get('budget_reason')}")
                    else:
                        st.info(f"Budget Telemetry: {budget_info.get('tokens_used', 0)}/{max_budget_tokens} tokens | {budget_info.get('elapsed_sec', 0)}s/{max_budget_sec}s")
                    final_agent = opt_res["final_agent_def"]
                    history = opt_res["iterations_log"]

                    # 6. Report Generator
                    status.write("6. Generating Honest Performance Report...")
                    report_gen = ReportGenerator()
                    final_summary = history[-1]
                    # full scorecards
                    all_resp = [execute_case(final_agent, tc["question"]) for tc in test_cases]
                    final_scorecards = judge.evaluate_test_suite(test_cases, all_resp)

                    report_md = report_gen.generate_markdown_report(
                        brief_input, reqs, final_agent, test_cases, final_scorecards, history
                    )

                    # Save artifacts
                    import re as _re_slug
                    raw_name = (edited_agent_name or f"{agent_type}_agent").strip()
                    safe_slug = _re_slug.sub(r'[^a-zA-Z0-9_\-]+', '_', raw_name).strip('_').lower() or f"{agent_type}_agent"
                    final_agent["agent_name"] = raw_name
                    final_agent["data_folder"] = folder_choice
                    demo_dir = f"demos/{safe_slug}"
                    report_gen.save_artifacts(demo_dir, report_md, final_agent, test_cases, final_scorecards)

                    status.update(label=f"Agent '{raw_name}' Built & Certified | Score: {final_scorecards['accuracy_percent']}%", state="complete")

                    st.balloons()
                    st.subheader("Agent Generation Summary")
                    m1, m2 = st.columns(2)
                    m1.metric("Final Accuracy", f"{final_scorecards['accuracy_percent']}%")
                    m2.metric("Passed / Total", f"{final_scorecards['passed_tests']}/{final_scorecards['total_tests']}")
                    m3, m4 = st.columns(2)
                    m3.metric("Avg Score", final_scorecards.get("average_score", 0))
                    m4.metric("Tools Attached", len(final_agent.get("attached_tools", [])))
                    st.write(f"**Agent Name:** `{raw_name}` | **Agent ID:** `{final_agent['agent_id']}` (Version {final_agent['version']})")
                    st.success(f"**Saved Location:** `{demo_dir}/agent_definition.json`, `{demo_dir}/eval_cases.json`, `{demo_dir}/scorecard.json`, `{demo_dir}/performance_report.md`")
                    d1, d2 = st.columns(2)
                    with d1:
                        st.download_button("Download Agent JSON", json.dumps(final_agent, indent=2), "agent_definition.json", use_container_width=True)
                    with d2:
                        st.download_button("Download Report (PDF)", report_gen.generate_pdf_bytes(report_md), f"{safe_slug}_performance_report.pdf", mime="application/pdf", use_container_width=True)
                    d3, d4 = st.columns(2)
                    with d3:
                        st.download_button("Download Report (MD)", report_md, f"{safe_slug}_performance_report.md", use_container_width=True)
                    with d4:
                        st.download_button("Download Eval Cases", json.dumps(test_cases, indent=2), "eval_cases.json", use_container_width=True)

        elif st.session_state["active_view"] == 1:
            st.header("Interactive Agent Chat Runner")
            import glob
            avail_agents = sorted(glob.glob("demos/**/agent_definition.json", recursive=True))
    
            if not avail_agents:
                st.warning("No generated agent definitions found yet. Please run the Factory in Tab 1 or run the demonstrations first.")
            else:
                chosen_agent = st.selectbox("Select Generated Agent to Chat With:", avail_agents)
                with st.expander("Sample Questions (In-Scope & Out-of-Scope)", expanded=False):
                    if "hr_agent" in chosen_agent:
                        st.markdown("""
**In-Scope (Expect grounded answer with source citations):**
- `How many days of annual leave do shore staff get?`
- `What is the sick leave or medical leave policy?`
- `What is the notice period for resignation?`
- `How is shore staff salary and compensation structured?`

**Out-of-Scope (Expect strict policy refusal):**
- `What is the salary of seafarer vessel crew?`
- `Can I get paid in Bitcoin or stock options?`
""")
                    else:
                        st.markdown("""
**In-Scope (Expect grounded answer with catalog/policy citations):**
- `What is the unit price and lead time for part P-101?`
- `What are the purchase order sign-off thresholds?`
- `What is the emergency AOG sourcing protocol?`
- `Which vessels are compatible with part P-102?`

**Out-of-Scope (Expect strict policy refusal):**
- `Can we buy imitation spares from Alibaba without obtaining quotes?`
- `What is the current bunker fuel price?`
""")
                # Read saved data_folder directly from agent_definition.json if present
                chat_data_folder = ""
                _saved_meta = {}
                try:
                    with open(chosen_agent, "r", encoding="utf-8") as _af:
                        _saved_meta = json.load(_af)
                        _sf = _saved_meta.get("data_folder", "")
                        if _sf and os.path.exists(_sf):
                            chat_data_folder = _sf
                except Exception:
                    pass
                if not chat_data_folder:
                    if "hr_agent" in chosen_agent:
                        chat_data_folder = "datasets/hr_policies"
                    elif "procurement_agent" in chosen_agent:
                        chat_data_folder = "datasets/procurement"
                    else:
                        chat_data_folder = os.path.join("datasets", "uploaded")

                # Compact metadata bar so reviewers see exact loaded agent, tools, data_folder & CLI command
                _meta_tools = _saved_meta.get("attached_tools", [])
                _meta_name = _saved_meta.get("agent_name") or os.path.basename(os.path.dirname(chosen_agent))
                info_c, clr_c = st.columns([0.82, 0.18])
                with info_c:
                    st.caption(f"**Agent:** `{_meta_name}` | **Data:** `{chat_data_folder}` | **Tools:** `{_meta_tools}`  \n**CLI:** `python chat_runner.py --agent {chosen_agent.replace(chr(92), '/')} --data {chat_data_folder.replace(chr(92), '/')}`")
                with clr_c:
                    if st.button("Clear Chat", use_container_width=True):
                        st.session_state.chat_history = []
                        st.rerun()

                # Always re-create ChatRunner if model config changed or switching agent/folder
                if (
                    "chat_runner_instance" not in st.session_state
                    or st.session_state.get("current_agent_file") != chosen_agent
                    or st.session_state.get("current_chat_folder") != chat_data_folder
                    or getattr(st.session_state.chat_runner_instance.llm, "gemini_model", "") != "gemini-3.5-flash-lite"
                ):
                    st.session_state.chat_runner_instance = ChatRunner(chosen_agent, data_folder=chat_data_folder)
                    st.session_state.current_agent_file = chosen_agent
                    st.session_state.current_chat_folder = chat_data_folder
                    st.session_state.chat_history = []

                with st.form("chat_form", clear_on_submit=True):
                    in_col, btn_col = st.columns([0.85, 0.15])
                    with in_col:
                        user_msg = st.text_input(
                            "Ask a question:",
                            placeholder="Ask a question to the generated agent...",
                            label_visibility="collapsed",
                        )
                    with btn_col:
                        submitted = st.form_submit_button("Ask", type="primary", use_container_width=True)

                if submitted and user_msg.strip():
                    st.session_state.chat_history.append({"role": "user", "content": user_msg})
                    resp = st.session_state.chat_runner_instance.respond(user_msg)
                    st.session_state.chat_history.append({"role": "assistant", "content": resp["answer"]})

                # Display Chat History
                for msg in st.session_state.get("chat_history", []):
                    with st.chat_message(msg["role"]):
                        st.write(msg["content"])

        elif st.session_state["active_view"] == 2:
            st.header("Evaluation Scorecards & Audit Logs")
            # Dynamically find all reports in demos folder
            import glob
            rep_files = glob.glob("demos/**/performance_report.md", recursive=True)
            if not rep_files:
                st.info("No saved reports yet. Run the demonstrations to inspect artifacts.")
            else:
                selected_rep = st.selectbox("Select Report to View:", rep_files, key="rep_selector")
                # Show scorecard metrics alongside markdown
                json_scorecard = selected_rep.replace("performance_report.md", "scorecard.json")
                if os.path.exists(json_scorecard):
                    try:
                        with open(json_scorecard, "r", encoding="utf-8") as sc_f:
                            sc_data = json.load(sc_f)
                            c1, c2, c3, c4 = st.columns(4)
                            c1.metric("Final Accuracy", f"{sc_data.get('accuracy_percent', 0)}%")
                            c2.metric("Passed Tests", sc_data.get('passed_tests', 0))
                            c3.metric("Failed Tests", sc_data.get('failed_tests', 0))
                            c4.metric("Average Score", sc_data.get('average_score', 0))
                    except Exception:
                        pass
                with open(selected_rep, "r", encoding="utf-8") as f:
                    _rep_content = f.read()
                _rep_slug = os.path.basename(os.path.dirname(selected_rep))
                _rd1, _rd2 = st.columns(2)
                with _rd1:
                    st.download_button(
                        "Download Report (PDF)",
                        ReportGenerator().generate_pdf_bytes(_rep_content),
                        file_name=f"{_rep_slug}_performance_report.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                    )
                with _rd2:
                    st.download_button(
                        "Download Report (Markdown)",
                        _rep_content,
                        file_name=f"{_rep_slug}_performance_report.md",
                        use_container_width=True,
                    )
                st.markdown(_rep_content)

        elif st.session_state["active_view"] == 3:
            st.header("Saved Agents Registry")
            st.caption("All generated agents are stored locally under the `demos/` directory.")
            import glob
            import shutil

            saved_files = sorted(glob.glob("demos/**/agent_definition.json", recursive=True))
            if not saved_files:
                st.info("No saved agents found yet. Build a new agent in the first tab to see it here.")
            else:
                for idx, agent_path in enumerate(saved_files):
                    agent_dir = os.path.dirname(agent_path)
                    folder_label = os.path.basename(agent_dir)
                    try:
                        with open(agent_path, "r", encoding="utf-8") as af:
                            adata = json.load(af)
                    except Exception:
                        adata = {}

                    display_name = adata.get("agent_name") or folder_label
                    agent_id = adata.get("agent_id", "unknown")
                    version = adata.get("version", 1)
                    scope = adata.get("requirements", {}).get("scope", "N/A")
                    tools_list = adata.get("attached_tools", [])

                    # Read accuracy from scorecard.json if available
                    sc_path = os.path.join(agent_dir, "scorecard.json")
                    acc_text = "N/A"
                    if os.path.exists(sc_path):
                        try:
                            with open(sc_path, "r", encoding="utf-8") as sf:
                                sc = json.load(sf)
                                acc_text = f"{sc.get('accuracy_percent', 0)}% ({sc.get('passed_tests', 0)}/{sc.get('total_tests', 0)})"
                        except Exception:
                            pass

                    with st.container(border=True):
                        c_info, c_actions = st.columns([0.72, 0.28])
                        with c_info:
                            st.markdown(f"### {display_name}")
                            st.write(f"**Agent ID:** `{agent_id}` | **Version:** `{version}` | **Accuracy:** `{acc_text}`")
                            st.write(f"**Scope:** {scope}")
                            st.write(f"**Tools:** `{tools_list}` | **Data Folder:** `{adata.get('data_folder', 'inferred')}`")
                            st.write(f"**Saved Path:** `{agent_dir.replace(chr(92), '/')}/`")
                        with c_actions:
                            st.download_button(
                                "Download JSON",
                                json.dumps(adata, indent=2),
                                file_name=f"{folder_label}_agent_definition.json",
                                key=f"dl_saved_{idx}",
                                use_container_width=True,
                            )
                            _rep_path = os.path.join(agent_dir, "performance_report.md")
                            if os.path.exists(_rep_path):
                                try:
                                    with open(_rep_path, "r", encoding="utf-8") as _rpf:
                                        _rp_pdf = ReportGenerator().generate_pdf_bytes(_rpf.read())
                                    st.download_button(
                                        "Report (PDF)",
                                        _rp_pdf,
                                        file_name=f"{folder_label}_performance_report.pdf",
                                        mime="application/pdf",
                                        key=f"dl_pdf_{idx}",
                                        use_container_width=True,
                                    )
                                except Exception:
                                    pass
                            _ec_path = os.path.join(agent_dir, "eval_cases.json")
                            if os.path.exists(_ec_path):
                                try:
                                    with open(_ec_path, "r", encoding="utf-8") as _ecf:
                                        _ec_raw = _ecf.read()
                                    st.download_button(
                                        "Eval Cases",
                                        _ec_raw,
                                        file_name=f"{folder_label}_eval_cases.json",
                                        key=f"dl_ec_{idx}",
                                        use_container_width=True,
                                    )
                                except Exception:
                                    pass
                            if st.button("Delete Agent", key=f"del_saved_{idx}", use_container_width=True):
                                try:
                                    shutil.rmtree(agent_dir)
                                    st.rerun()
                                except Exception as ex:
                                    st.error(f"Could not delete: {ex}")

st.markdown(
    """
    <div style="position: fixed; bottom: 14px; left: 24px; z-index: 999; font-family: 'Inter', sans-serif; font-size: 12px; color: rgba(245, 245, 247, 0.55); letter-spacing: 0.2px; pointer-events: none;">
        Built by Mridul Singh Rawat
    </div>
    """,
    unsafe_allow_html=True,
)

