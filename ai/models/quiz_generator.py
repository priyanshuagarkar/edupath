"""
T5-based question-answer generation using the valhalla/t5-small-qa-qg-hl model.

The model expects a "highlight" format:
  generate questions: <hl> answer phrase <hl> context sentence.

We parse its output into MCQ-style questions by treating the answer as the
correct option and generating three plausible distractors from the same chunk.
"""

import re
import uuid
from typing import Any

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

_qg_pipeline: Any = None
_qa_pipeline: Any = None


def _get_qg_pipeline() -> Any:
    global _qg_pipeline
    if _qg_pipeline is None:
        from transformers import pipeline

        logger.info("loading_qg_model", model=settings.hf_quiz_model)
        _qg_pipeline = pipeline(
            "text2text-generation",
            model=settings.hf_quiz_model,
            tokenizer=settings.hf_quiz_model,
            device=-1,  # CPU
        )
        logger.info("qg_model_loaded")
    return _qg_pipeline


def _extract_answer_spans(text: str, max_spans: int = 3) -> list[str]:
    """Pull out short noun phrases as answer candidates using simple heuristics."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 20]
    spans: list[str] = []
    for sentence in sentences[:max_spans]:
        words = sentence.split()
        if len(words) >= 4:
            # Take a 3-5 word slice near the middle as an answer span
            mid = len(words) // 2
            span = " ".join(words[max(0, mid - 2) : mid + 3])
            if len(span) > 5:
                spans.append((span, sentence))
    return spans


def _generate_distractors(answer: str, context: str, pipeline: Any) -> list[str]:
    """Generate 3 distractor options by prompting the model for alternatives."""
    prompt = f"generate distractors: {answer} context: {context[:300]}"
    try:
        result = pipeline(prompt, max_new_tokens=80, num_return_sequences=3, do_sample=True, temperature=0.8)
        distractors: list[str] = []
        for r in result:
            text = r["generated_text"].strip()
            if text and text.lower() != answer.lower() and text not in distractors:
                distractors.append(text[:120])
        return distractors[:3]
    except Exception:
        return ["None of the above", "All of the above", "Cannot be determined"]


def generate_questions(chunks: list[dict], num_questions: int = 5) -> list[dict]:
    """
    Generate MCQ questions from document chunks.

    Each chunk dict must have keys: chunk_idx, page, text.
    Returns list of question dicts compatible with QuizQuestion schema.
    """
    pipeline = _get_qg_pipeline()
    questions: list[dict] = []

    # Spread questions across chunks
    step = max(1, len(chunks) // num_questions)
    target_chunks = chunks[::step][:num_questions]

    for chunk in target_chunks:
        text = chunk["text"].strip()
        if len(text) < 80:
            continue

        spans = _extract_answer_spans(text)
        if not spans:
            continue

        answer_span, sentence = spans[0]

        # Highlight the answer span in context
        highlighted = text.replace(answer_span, f"<hl> {answer_span} <hl>", 1)
        prompt = f"generate questions: {highlighted[:512]}"

        try:
            result = pipeline(prompt, max_new_tokens=64)
            raw_question = result[0]["generated_text"].strip()
        except Exception as exc:
            logger.warning("question_generation_failed", error=str(exc))
            continue

        if not raw_question or len(raw_question) < 10:
            continue

        # Ensure question ends with ?
        if not raw_question.endswith("?"):
            raw_question = raw_question.rstrip(".") + "?"

        distractors = _generate_distractors(answer_span, text, pipeline)
        # Pad distractors if we got fewer than 3
        while len(distractors) < 3:
            distractors.append(f"Option {len(distractors) + 1}")

        # Shuffle: place correct answer at index 0 always (shuffled by service)
        options = [answer_span[:120]] + distractors[:3]

        questions.append(
            {
                "question_id": str(uuid.uuid4()),
                "question": raw_question,
                "options": options,
                "correct_answer": "0",  # index of correct option before shuffle
                "topic": f"Page {chunk.get('page', 1)}",
                "source_chunk": text[:200],
            }
        )

        if len(questions) >= num_questions:
            break

    logger.info("questions_generated", count=len(questions), requested=num_questions)
    return questions
