
import os
import re
import html
import tempfile
from pathlib import Path
from datetime import datetime

import streamlit as st

from modules.transcription import transcribe_audio
from modules.summarization import generate_lecture_content
from modules.pdf_generator import create_lecture_pdf

from utils.helpers import (
    load_history,
    save_history_entry,
    delete_history_entry,
)


st.set_page_config(
    page_title="Lecture Voice Notes AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        --navy: #202C3B;
        --ivory: #F6F4EF;
        --white: #FFFFFF;
        --teal: #477C78;
        --teal-dark: #345F5C;
        --soft-teal: #E4EFEC;
        --text: #253142;
        --muted: #596779;
        --border: #E6E9EC;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif !important;
        font-size: 16px;
    }

    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stHeader"] {
        background: var(--ivory) !important;
        color: var(--text) !important;
    }

    section[data-testid="stSidebar"] {
        background: var(--navy) !important;
        min-width: 260px !important;
        width: 260px !important;
        border-right: 1px solid #344456;
    }

    section[data-testid="stSidebar"] > div {
        width: 260px !important;
    }

    [data-testid="stSidebar"] * {
        color: #F5F6F8 !important;
    }

    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: #C1CCD6 !important;
    }

    [data-testid="stSidebar"] h1 {
        font-size: 25px !important;
        font-weight: 700 !important;
    }

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label {
        font-size: 14px !important;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 1450px !important;
        padding: 2rem 2.2rem 3rem !important;
    }

    [data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] li,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] strong,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] em {
        color: var(--text) !important;
        -webkit-text-fill-color: var(--text) !important;
        font-size: 15px;
        line-height: 1.75;
    }

    [data-testid="stMain"] [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] h2,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] h3,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] h4,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] h5,
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] h6 {
        color: var(--navy) !important;
        -webkit-text-fill-color: var(--navy) !important;
        opacity: 1 !important;
    }

    [data-testid="stMarkdownContainer"] h1 a,
    [data-testid="stMarkdownContainer"] h2 a,
    [data-testid="stMarkdownContainer"] h3 a,
    [data-testid="stMarkdownContainer"] h4 a,
    [data-testid="stMarkdownContainer"] h5 a,
    [data-testid="stMarkdownContainer"] h6 a {
        display: none !important;
        visibility: hidden !important;
    }

    [data-testid="stHeaderActionElements"] {
        display: none !important;
    }

    .hero {
        background: linear-gradient(135deg, #EAF2EF, #DCE9E7) !important;
        border: 1px solid #D0E0DC !important;
        border-radius: 18px !important;
        padding: 34px !important;
        margin-bottom: 28px !important;
        box-shadow: 0 4px 14px rgba(32, 44, 59, 0.04);
    }

    .hero h1 {
        color: var(--navy) !important;
        font-size: 32px !important;
        font-weight: 700 !important;
        margin-bottom: 12px;
    }

    .hero p {
        color: #405C5A !important;
        font-size: 16px !important;
        line-height: 1.7;
    }

    .section-title {
        color: var(--navy) !important;
        font-size: 24px;
        font-weight: 700;
        margin: 24px 0 16px;
    }

    .metric-card {
        background: var(--white);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 25px;
        min-height: 125px;
        box-shadow: 0 3px 12px rgba(32, 44, 59, 0.04);
        transition: box-shadow 0.2s ease, transform 0.2s ease;
    }

    .metric-card:hover {
        box-shadow: 0 7px 18px rgba(32, 44, 59, 0.08);
        transform: translateY(-2px);
    }

    .metric-label {
        color: var(--muted) !important;
        font-size: 14px;
    }

    .metric-value {
        color: var(--navy) !important;
        font-size: 30px;
        font-weight: 700;
        margin-top: 8px;
    }

    [data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF !important;
        border: 1px solid #E6E9EC !important;
        border-radius: 16px !important;
        padding: 18px !important;
        box-shadow: 0 2px 8px rgba(32, 44, 59, 0.035) !important;
        transition: box-shadow 0.2s ease, border-color 0.2s ease;
    }

    [data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: #B8CFCA !important;
        box-shadow: 0 6px 18px rgba(32, 44, 59, 0.07) !important;
    }

    [data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"] {
        background: transparent !important;
        border-color: transparent !important;
        box-shadow: none !important;
    }

    .stButton > button {
        background: var(--teal) !important;
        color: var(--white) !important;
        border: 1px solid var(--teal) !important;
        border-radius: 9px !important;
        font-size: 15px !important;
        font-weight: 600 !important;
        min-height: 46px !important;
        padding: 8px 18px !important;
    }

    .stButton > button p,
    .stButton > button span {
        color: var(--white) !important;
    }

    .stButton > button:hover {
        background: var(--teal-dark) !important;
        border-color: var(--teal-dark) !important;
    }

    .stDownloadButton > button {
        background: var(--navy) !important;
        color: var(--white) !important;
        border: 1px solid var(--navy) !important;
        border-radius: 9px !important;
        min-height: 46px !important;
        font-size: 15px !important;
        font-weight: 600 !important;
    }

    .stDownloadButton > button * {
        color: var(--white) !important;
    }

    [data-testid="stFileUploader"] {
        background: var(--white) !important;
        border: 1px dashed #829A9A !important;
        border-radius: 14px !important;
        padding: 18px !important;
    }

    [data-testid="stFileUploader"] section {
        background: var(--ivory) !important;
        border-radius: 10px !important;
    }

    [data-testid="stFileUploader"] section * {
        color: var(--text) !important;
    }

    [data-testid="stFileUploader"] button {
        background: var(--navy) !important;
        color: var(--white) !important;
    }

    .stTabs [data-baseweb="tab"] {
        color: var(--muted) !important;
        font-size: 15px !important;
        font-weight: 600 !important;
        padding: 12px 18px !important;
    }

    .stTabs [aria-selected="true"] {
        color: var(--navy) !important;
    }

    .stTabs [data-baseweb="tab-panel"] {
        padding: 22px 4px !important;
    }

    .stTextArea textarea,
    .stTextInput input {
        background: var(--white) !important;
        color: var(--text) !important;
        -webkit-text-fill-color: var(--text) !important;
        border: 1px solid #B9C3CC !important;
        border-radius: 9px !important;
        opacity: 1 !important;
        font-size: 15px !important;
    }

    .transcript-box {
        background: var(--white) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
        border-radius: 14px !important;
        padding: 28px !important;
        font-size: 16px !important;
        line-height: 1.9 !important;
        max-height: 550px !important;
        overflow-y: auto !important;
        overflow-wrap: anywhere !important;
        white-space: pre-wrap !important;
        box-shadow: 0 3px 12px rgba(32, 44, 59, 0.035);
    }

    [data-testid="stAlert"] {
        border-radius: 12px !important;
    }

    [data-testid="stAlert"] * {
        color: var(--text) !important;
    }

    [data-testid="stExpander"] {
        background: var(--white) !important;
        border: 1px solid var(--border) !important;
        border-radius: 12px !important;
    }

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary * {
        color: var(--text) !important;
    }

    [data-testid="stCaptionContainer"] {
        color: var(--muted) !important;
        font-size: 13px !important;
    }

    [data-testid="stMain"] hr {
        border-color: #E8EBED !important;
        margin-top: 24px !important;
        margin-bottom: 24px !important;
    }

    @media (max-width: 768px) {
        [data-testid="stMainBlockContainer"] {
            padding: 1rem !important;
        }

        .hero {
            padding: 22px !important;
        }

        .hero h1 {
            font-size: 25px !important;
        }
    }

    </style>
    """,
    unsafe_allow_html=True,
)


def get_history():
    history = load_history()
    return history if isinstance(history, list) else []


def render_metric(label, value):
    st.html(
        f"""
        <div class="metric-card">
            <div class="metric-label">
                {html.escape(str(label))}
            </div>
            <div class="metric-value">
                {html.escape(str(value))}
            </div>
        </div>
        """
    )


def render_title(title, size=28):
    st.html(
        f"""
        <div style="
            color: #202C3B;
            font-size: {size}px;
            font-weight: 700;
            line-height: 1.5;
            margin-bottom: 12px;
            overflow-wrap: anywhere;
        ">
            {html.escape(str(title))}
        </div>
        """
    )


def render_content(content):

    if content is None or not str(content).strip():
        st.info("Content is not available.")
        return

    lines = str(content).splitlines()
    markdown_buffer = []

    def flush_markdown():
        if markdown_buffer:
            st.markdown(
                "\n".join(markdown_buffer),
                unsafe_allow_html=False,
            )
            markdown_buffer.clear()

    for line in lines:

        stripped = line.strip()

        if not stripped:
            markdown_buffer.append("")
            continue

        heading = re.match(
            r"^(#{1,6})\s+(.+?)\s*#*$",
            stripped,
        )

        part_heading = re.match(
            r"^Part\s+\d+\b.*$",
            stripped,
            re.IGNORECASE,
        )

        if heading or part_heading:

            flush_markdown()

            if heading:
                heading_text = heading.group(2)
                level = len(heading.group(1))
            else:
                heading_text = stripped
                level = 3

            sizes = {
                1: 28,
                2: 25,
                3: 22,
                4: 20,
                5: 18,
                6: 16,
            }

            st.html(
                f"""
                <div style="
                    color: #202C3B;
                    font-size: {sizes[level]}px;
                    font-weight: 700;
                    margin-top: 18px;
                    margin-bottom: 12px;
                    line-height: 1.5;
                ">
                    {html.escape(heading_text)}
                </div>
                """
            )

        else:
            markdown_buffer.append(line)

    flush_markdown()


def render_transcript(transcript):

    if not transcript or not str(transcript).strip():
        st.warning("Transcript is missing from this saved lecture.")
        return

    transcript = str(transcript)

    st.html(
        f"""
        <div class="transcript-box">
            {html.escape(transcript)}
        </div>
        """
    )

    st.caption(
        f"Total characters: {len(transcript):,}"
    )


def render_lecture(lecture):

    lecture_id = lecture.get("id", "lecture")

    render_title(
        lecture.get("title", "Untitled Lecture"),
        27,
    )

    st.caption(
        f"Created: {lecture.get('date', 'Unknown date')}"
    )

    (
        tab_summary,
        tab_notes,
        tab_quiz,
        tab_recommendations,
        tab_transcript,
    ) = st.tabs(
        [
            "Summary",
            "Notes",
            "Quiz",
            "Recommendations",
            "Transcript",
        ]
    )

    with tab_summary:
        render_content(lecture.get("summary", ""))

    with tab_notes:
        render_content(lecture.get("notes", ""))

    with tab_quiz:

        quiz = lecture.get("quiz", [])

        if isinstance(quiz, list) and quiz:

            for index, question in enumerate(quiz, start=1):

                if isinstance(question, dict):

                    render_title(
                        f"Question {index}. {question.get('question', '')}",
                        18,
                    )

                    options = question.get("options", [])

                    if options:
                        for option in options:
                            st.markdown(f"- {option}")

                    if question.get("answer"):
                        with st.expander("Show answer"):
                            render_content(question["answer"])

                else:
                    render_content(question)

        elif quiz:
            render_content(quiz)

        else:
            st.info("Quiz questions are not available.")

    with tab_recommendations:

        recommendations = lecture.get("recommendations", [])

        if isinstance(recommendations, list) and recommendations:

            for recommendation in recommendations:
                st.markdown(f"- {recommendation}")

        elif recommendations:
            render_content(recommendations)

        else:
            st.info("Recommendations are not available.")

    with tab_transcript:
        render_transcript(lecture.get("transcript", ""))

    st.divider()

    try:

        pdf_file = create_lecture_pdf(lecture)

        if isinstance(pdf_file, bytes):
            pdf_bytes = pdf_file

        elif isinstance(pdf_file, str) and os.path.exists(pdf_file):
            with open(pdf_file, "rb") as file:
                pdf_bytes = file.read()

        else:
            pdf_bytes = None

        if pdf_bytes:

            filename = (
                lecture.get("title", "lecture")
                .replace(" ", "_")
                .replace("/", "_")
                + ".pdf"
            )

            st.download_button(
                label="Download Lecture PDF",
                data=pdf_bytes,
                file_name=filename,
                mime="application/pdf",
                use_container_width=True,
                key=f"download_{lecture_id}",
            )

        else:
            st.warning("PDF generator did not return valid PDF data.")

    except Exception as exc:
        st.error(f"Could not generate PDF: {exc}")


if "uploader_version" not in st.session_state:
    st.session_state["uploader_version"] = 0


with st.sidebar:

    st.markdown("# Lecture AI")

    st.caption("Your personal AI learning assistant")

    st.divider()

    page = st.radio(
        "Navigation",
        ["Dashboard", "My Lectures"],
        label_visibility="collapsed",
    )

    st.divider()

    history = get_history()

    st.markdown("### Your Activity")

    st.metric(
        "Saved Lectures",
        len(history),
    )

    st.divider()

    st.caption("Lecture Voice Notes AI")


if page == "Dashboard":

    st.markdown(
        """
        <div class="hero">
            <h1>Your Learning Workspace</h1>
            <p>
                Turn lecture recordings into clear notes,
                summaries, revision material and quizzes.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    history = get_history()

    col1, col2, col3 = st.columns(3)

    with col1:
        render_metric("Total Lectures", len(history))

    with col2:
        render_metric("Learning Assistant", "Active")

    with col3:
        render_metric("Input Format", "Audio")

    st.markdown(
        '<div class="section-title">Create Lecture Notes</div>',
        unsafe_allow_html=True,
    )

    uploader_key = (
        f"lecture_audio_uploader_"
        f"{st.session_state['uploader_version']}"
    )

    uploaded_file = st.file_uploader(
        "Upload your lecture audio",
        type=[
            "mp3",
            "wav",
            "m4a",
            "mpeg",
            "mpga",
            "webm",
        ],
        help="Supported formats: MP3, WAV, M4A, MPEG and WEBM.",
        key=uploader_key,
    )

    if uploaded_file is not None:
        st.success(f"Audio ready: {uploaded_file.name}")
        st.audio(uploaded_file)

    if st.button(
        "Generate Lecture Materials",
        type="primary",
        use_container_width=True,
    ):

        if uploaded_file is None:

            st.warning("Please upload an audio file first.")

        else:

            filename = uploaded_file.name

            progress = st.progress(
                0,
                text="Preparing audio...",
            )

            status = st.empty()

            audio_path = None
            processing_success = False

            try:

                suffix = Path(filename).suffix or ".mp3"

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=suffix,
                ) as temporary_file:

                    temporary_file.write(uploaded_file.getbuffer())
                    audio_path = temporary_file.name

                status.info("Transcribing your lecture audio...")

                transcript = transcribe_audio(
                    audio_path,
                    progress_callback=lambda value, message: (
                        progress.progress(
                            min(max(float(value), 0.0), 1.0),
                            text=message,
                        )
                    ),
                )

                if not transcript or not transcript.strip():
                    raise ValueError(
                        "No speech was detected in the uploaded audio."
                    )

                progress.progress(
                    0.70,
                    text="Generating lecture materials...",
                )

                status.info(
                    "Creating summary, notes, quiz and recommendations..."
                )

                content = generate_lecture_content(transcript)

                if not isinstance(content, dict):
                    raise ValueError(
                        "Lecture generator must return a dictionary."
                    )

                lecture = {
                    "title": Path(filename).stem,
                    "date": datetime.now().strftime("%d-%m-%Y %H:%M"),
                    "transcript": transcript.strip(),
                    **content,
                }

                saved_lecture = save_history_entry(lecture)

                st.session_state["latest_lecture"] = saved_lecture
                st.session_state["uploader_version"] += 1

                processing_success = True

                progress.progress(
                    1.0,
                    text="Completed!",
                )

                status.success(
                    "Lecture materials generated successfully!"
                )

            except Exception as exc:

                status.error(f"Could not process lecture: {exc}")
                st.exception(exc)

            finally:

                if audio_path and os.path.exists(audio_path):
                    os.remove(audio_path)

            if processing_success:
                st.rerun()

    if "latest_lecture" in st.session_state:

        st.divider()

        render_title("Generated Lecture Materials", 25)

        render_lecture(st.session_state["latest_lecture"])

    else:

        history = get_history()

        if history:

            st.divider()

            render_title("Recently Saved Lecture", 25)

            latest = history[0]

            if st.button(
                f"Open: {latest.get('title', 'Untitled Lecture')}",
                use_container_width=True,
            ):
                st.session_state["latest_lecture"] = latest
                st.rerun()


elif page == "My Lectures":

    st.markdown(
        """
        <div class="hero">
            <h1>My Lectures</h1>
            <p>
                Access your previously processed lectures
                and learning materials.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    history = get_history()

    if not history:

        st.info(
            "No saved lectures yet. "
            "Go to Dashboard and upload your first lecture."
        )

    else:

        render_title(
            f"You have {len(history)} saved lectures",
            24,
        )

        for lecture in history:

            lecture_id = lecture.get("id")
            title = lecture.get("title", "Untitled Lecture")
            date = lecture.get("date", "Unknown date")

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:

                    render_title(title, 21)
                    st.caption(f"Created: {date}")

                with col2:

                    if st.button(
                        "Open",
                        key=f"open_{lecture_id}",
                        use_container_width=True,
                    ):

                        st.session_state["selected_lecture_id"] = lecture_id

                        st.session_state.pop(
                            "confirm_delete_id",
                            None,
                        )

                        st.rerun()

                if st.button(
                    "Delete",
                    key=f"delete_{lecture_id}",
                ):

                    st.session_state["confirm_delete_id"] = lecture_id
                    st.rerun()

                if (
                    st.session_state.get("confirm_delete_id")
                    == lecture_id
                ):

                    st.warning(
                        f"Are you sure you want to delete "
                        f"'{title}'? This action cannot be undone."
                    )

                    confirm_col, cancel_col = st.columns(2)

                    with confirm_col:

                        if st.button(
                            "Yes, Delete",
                            key=f"confirm_delete_{lecture_id}",
                            type="primary",
                            use_container_width=True,
                        ):

                            deleted = delete_history_entry(lecture_id)

                            if deleted:

                                st.session_state.pop(
                                    "confirm_delete_id",
                                    None,
                                )

                                if str(
                                    st.session_state.get(
                                        "selected_lecture_id",
                                        "",
                                    )
                                ) == str(lecture_id):

                                    st.session_state.pop(
                                        "selected_lecture_id",
                                        None,
                                    )

                                latest = st.session_state.get(
                                    "latest_lecture",
                                    {},
                                )

                                if str(
                                    latest.get("id", "")
                                ) == str(lecture_id):

                                    st.session_state.pop(
                                        "latest_lecture",
                                        None,
                                    )

                                st.success(
                                    "Lecture deleted successfully."
                                )

                            else:

                                st.error(
                                    "Lecture could not be found."
                                )

                                st.session_state.pop(
                                    "confirm_delete_id",
                                    None,
                                )

                            st.rerun()

                    with cancel_col:

                        if st.button(
                            "Cancel",
                            key=f"cancel_delete_{lecture_id}",
                            use_container_width=True,
                        ):

                            st.session_state.pop(
                                "confirm_delete_id",
                                None,
                            )

                            st.rerun()

        selected_id = st.session_state.get("selected_lecture_id")

        if selected_id:

            selected_lecture = next(
                (
                    item
                    for item in get_history()
                    if str(item.get("id")) == str(selected_id)
                ),
                None,
            )

            if selected_lecture:

                st.divider()
                render_lecture(selected_lecture)

            else:

                st.session_state.pop(
                    "selected_lecture_id",
                    None,
                )

        if st.button(
            "Close Lecture",
            use_container_width=True,
        ):

            st.session_state.pop(
                "selected_lecture_id",
                None,
            )

            st.rerun()
