from dataclasses import dataclass
import re


@dataclass(frozen=True)
class TextChunk:
    """A meaningful section of extracted text for retrieval."""

    index: int
    character_count: int
    text: str


def _split_into_units(text: str) -> list[str]:
    """
    Split text into meaningful units.

    Priority:
    1. Paragraphs
    2. Sentences
    3. Words (fallback for very long sentences)
    """

    paragraphs = re.split(r"\n\s*\n", text.strip())

    units: list[str] = []

    for paragraph in paragraphs:
        paragraph = paragraph.strip()

        if not paragraph:
            continue

        # Split paragraph into sentences while keeping punctuation.
        sentences = re.split(r"(?<=[.!?])\s+", paragraph)

        for sentence in sentences:
            sentence = sentence.strip()

            if sentence:
                units.append(sentence)

    return units


def _split_long_text(text: str, chunk_size: int) -> list[str]:
    """
    Split a very long sentence into word-based pieces.
    """

    words = text.split()

    pieces: list[str] = []
    current_words: list[str] = []
    current_length = 0

    for word in words:
        additional_length = len(word) + (1 if current_words else 0)

        if current_words and current_length + additional_length > chunk_size:
            pieces.append(" ".join(current_words))
            current_words = [word]
            current_length = len(word)
        else:
            current_words.append(word)
            current_length += additional_length

    if current_words:
        pieces.append(" ".join(current_words))

    return pieces


def chunk_text(
    text: str,
    chunk_size: int,
    chunk_overlap: int,
) -> list[TextChunk]:
    """
    Create semantically cleaner chunks while respecting
    the requested chunk size and overlap.

    The splitter prefers sentence boundaries instead of
    cutting text at arbitrary character positions.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be at least zero and smaller than chunk size."
        )

    text = text.strip()

    if not text:
        return []

    units = _split_into_units(text)

    # Break sentences that are themselves larger than chunk_size.
    normalized_units: list[str] = []

    for unit in units:
        if len(unit) <= chunk_size:
            normalized_units.append(unit)
        else:
            normalized_units.extend(
                _split_long_text(unit, chunk_size)
            )

    chunks: list[TextChunk] = []

    current_units: list[str] = []
    current_length = 0

    for unit in normalized_units:

        unit_length = len(unit)

        # Add unit to current chunk if it fits.
        proposed_length = (
            current_length
            + unit_length
            + (1 if current_units else 0)
        )

        if current_units and proposed_length > chunk_size:

            chunk_text_value = " ".join(current_units).strip()

            chunks.append(
                TextChunk(
                    index=len(chunks),
                    character_count=len(chunk_text_value),
                    text=chunk_text_value,
                )
            )

            # Create overlap using the last part of the previous chunk.
            overlap_units: list[str] = []
            overlap_length = 0

            for previous_unit in reversed(current_units):

                additional_length = (
                    len(previous_unit)
                    + (1 if overlap_units else 0)
                )

                if overlap_length + additional_length > chunk_overlap:
                    break

                overlap_units.insert(0, previous_unit)
                overlap_length += additional_length

            current_units = overlap_units
            current_length = overlap_length

        current_units.append(unit)

        current_length = (
            current_length
            + unit_length
            + (1 if len(current_units) > 1 else 0)
        )

    # Add final chunk.
    if current_units:
        final_text = " ".join(current_units).strip()

        chunks.append(
            TextChunk(
                index=len(chunks),
                character_count=len(final_text),
                text=final_text,
            )
        )

    return chunks
