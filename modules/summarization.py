import streamlit as st
from transformers import pipeline

MODEL_NAME = "google/flan-t5-base"

@st.cache_resource(show_spinner="Loading the lecture-writing AI model...")
def load_text_model():
    """Load FLAN-T5 once; CPU is used automatically when CUDA is unavailable."""
    return pipeline(
        task="text2text-generation",
        model=MODEL_NAME,
        device=-1,
    )

def split_text(text, max_chars=2200):
    """Split long transcripts into manageable, paragraph-aware chunks."""
    paragraphs = [p.strip() for p in text.splitlines() if p.strip()]
    if not paragraphs:
        paragraphs = [text.strip()]

    chunks, current = [], ""
    for paragraph in paragraphs:
        while len(paragraph) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            chunks.append(paragraph[:max_chars])
            paragraph = paragraph[max_chars:]
        candidate = f"{current}\n{paragraph}".strip() if current else paragraph
        if len(candidate) > max_chars and current:
            chunks.append(current)
            current = paragraph
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks or [text[:max_chars]]

def generate_text(generator, prompt, max_new_tokens=220):
    result = generator(
        prompt,
        max_new_tokens=max_new_tokens,
        do_sample=False,
        truncation=True,
    )
    return result[0]["generated_text"].strip()

def generate_lecture_content(transcript):
    generator = load_text_model()
    chunks = split_text(transcript)

    note_parts = []
    summary_parts = []
    for number, chunk in enumerate(chunks, start=1):
        note_parts.append(
            f"### Part {number}\n" + generate_text(
                generator,
                "Create accurate, well-organized study notes from this lecture. "
                "Use headings, subheadings and bullet points. Do not invent facts.\n\n" + chunk,
                max_new_tokens=260,
            )
        )
        summary_parts.append(
            generate_text(
                generator,
                "Summarize the key ideas in this lecture segment in clear, concise language. "
                "Keep important names, facts and examples.\n\n" + chunk,
                max_new_tokens=130,
            )
        )

    combined_summary = "\n\n".join(summary_parts)
    source_for_extra = combined_summary[:5000]

    summary = generate_text(
        generator,
        "Combine these segment summaries into one coherent lecture summary. "
        "Remove repetition and preserve the main ideas.\n\n" + source_for_extra,
        max_new_tokens=220,
    )
    recommendations = generate_text(
        generator,
        "Based only on the lecture content below, provide: "
        "1. topics the learner should study next, "
        "2. concepts to revise, "
        "3. practical follow-up actions. "
        "If the lecture does not provide enough information for a specific recommendation, say so. "
        "Use numbered lists.\n\n" + source_for_extra,
        max_new_tokens=240,
    )
    quiz = generate_text(
        generator,
        "Create 5 useful revision questions based only on this lecture. "
        "Include a short answer after each question. Number the questions clearly.\n\n" + source_for_extra,
        max_new_tokens=300,
    )

    return {
        "notes": "\n\n".join(note_parts),
        "summary": summary,
        "recommendations": recommendations,
        "quiz": quiz,
    }
