"""
Extract key concepts from text chunks using spaCy NER and noun chunk analysis.

Uses en_core_web_sm (small, fast). Run once to download:
    python -m spacy download en_core_web_sm
"""

from typing import Any

from app.core.logging import get_logger

logger = get_logger(__name__)

_nlp: Any = None

# Entity types we want to treat as concepts
_KEEP_ENTITY_TYPES = {
    "ORG", "PRODUCT", "GPE", "PERSON", "EVENT", "WORK_OF_ART",
    "LAW", "LANGUAGE", "FAC", "LOC",
}

_STOP_WORDS = {
    "the", "a", "an", "this", "that", "these", "those", "it", "its",
    "we", "they", "he", "she", "you", "i", "me", "us", "them",
    "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would",
    "can", "could", "shall", "should", "may", "might", "must",
    "to", "of", "in", "for", "on", "with", "at", "by", "from",
    "up", "about", "into", "through", "during", "including",
    "example", "following", "use", "used", "using",
}


def _get_nlp() -> Any:
    global _nlp
    if _nlp is None:
        import spacy

        logger.info("loading_spacy_model", model="en_core_web_sm")
        try:
            _nlp = spacy.load("en_core_web_sm")
        except OSError:
            raise RuntimeError(
                "spaCy model 'en_core_web_sm' not found. "
                "Run: python -m spacy download en_core_web_sm"
            )
        logger.info("spacy_model_loaded")
    return _nlp


def _normalise(text: str) -> str:
    return " ".join(text.lower().split())


def _is_valid_concept(text: str) -> bool:
    words = text.split()
    if not words:
        return False
    if len(text) < 3 or len(text) > 60:
        return False
    if all(w in _STOP_WORDS for w in words):
        return False
    if text[0].isdigit():
        return False
    return True


def extract_concepts(chunks: list[dict]) -> dict[str, int]:
    """
    Return a frequency map of concept strings found across all chunks.

    Extracts:
    - Named entities (filtered to informative types)
    - Noun chunks (2-4 words, cleaned)
    """
    nlp = _get_nlp()
    freq: dict[str, int] = {}

    for chunk in chunks:
        text = chunk.get("text", "")
        if not text.strip():
            continue

        doc = nlp(text[:1000])  # spaCy has a token limit; cap per chunk

        # Named entities
        for ent in doc.ents:
            if ent.label_ in _KEEP_ENTITY_TYPES:
                concept = _normalise(ent.text)
                if _is_valid_concept(concept):
                    freq[concept] = freq.get(concept, 0) + 1

        # Noun chunks (content-rich phrases)
        for nc in doc.noun_chunks:
            words = [t for t in nc if not t.is_stop and not t.is_punct and t.is_alpha]
            if 1 <= len(words) <= 4:
                concept = _normalise(" ".join(t.text for t in words))
                if _is_valid_concept(concept):
                    freq[concept] = freq.get(concept, 0) + 1

    # Keep only concepts appearing at least twice (noise reduction)
    return {c: f for c, f in freq.items() if f >= 2}


def extract_concepts_per_chunk(chunks: list[dict]) -> list[set[str]]:
    """
    Return the set of concepts found in each chunk (for co-occurrence edges).
    """
    nlp = _get_nlp()
    result: list[set[str]] = []

    for chunk in chunks:
        text = chunk.get("text", "")
        concepts: set[str] = set()

        if not text.strip():
            result.append(concepts)
            continue

        doc = nlp(text[:1000])

        for ent in doc.ents:
            if ent.label_ in _KEEP_ENTITY_TYPES:
                concept = _normalise(ent.text)
                if _is_valid_concept(concept):
                    concepts.add(concept)

        for nc in doc.noun_chunks:
            words = [t for t in nc if not t.is_stop and not t.is_punct and t.is_alpha]
            if 1 <= len(words) <= 4:
                concept = _normalise(" ".join(t.text for t in words))
                if _is_valid_concept(concept):
                    concepts.add(concept)

        result.append(concepts)

    return result
