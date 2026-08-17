"""
Summarizes study material into a concise, bullet-point list of key concepts.

Deliberately avoids vector stores / retrieval: for long documents this
just splits the text into chunks, extracts key points from each chunk,
then asks the LLM to merge those notes into one deduplicated summary
("map-reduce" style, but implemented directly with LCEL so there is no
extra framework machinery or external index involved).
"""
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter

_CHUNK_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a study assistant that extracts key concepts from course material "
            "so a student can review them later.",
        ),
        (
            "human",
            "Read the text below and pull out the key concepts as short, concise bullet "
            "points. Only include points with real study value -- skip filler, examples "
            "that don't add a new concept, and boilerplate.\n\n"
            "TEXT:\n{text}\n\nKEY POINTS (one per line, starting with '- '):",
        ),
    ]
)

_COMBINE_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a study assistant that writes clear, concise topic summaries for "
            "students preparing for a quiz.",
        ),
        (
            "human",
            "Below are bullet-point notes pulled from different sections of the same "
            'document on the topic "{topic}". Combine and deduplicate them into a single, '
            "well-organized bullet-point summary.\n\n"
            "Rules:\n"
            "- Be concise, but cover every distinct concept needed to understand and be "
            "quizzed on this material -- do not pad it to a fixed number of bullets and do "
            "not drop distinct ideas just to be short.\n"
            "- Merge near-duplicate points instead of repeating them.\n"
            "- Each bullet should stand on its own as a reviewable fact or idea.\n\n"
            "NOTES:\n{notes}\n\nFINAL SUMMARY (one bullet per line, starting with '- '):",
        ),
    ]
)


def summarize_document(
    llm,
    text: str,
    topic: str = "the provided material",
    chunk_size: int = 4000,
    chunk_overlap: int = 400,
) -> list[str]:
    """Return a deduplicated list of bullet-point key concepts for the document."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size, chunk_overlap=chunk_overlap
    )
    chunks = splitter.split_text(text)

    parser = StrOutputParser()
    chunk_chain = _CHUNK_PROMPT | llm | parser

    if len(chunks) == 1:
        notes = chunk_chain.invoke({"text": chunks[0]})
    else:
        partial_notes = [chunk_chain.invoke({"text": chunk}) for chunk in chunks]
        notes = "\n".join(partial_notes)

    combine_chain = _COMBINE_PROMPT | llm | parser
    final_summary = combine_chain.invoke({"topic": topic, "notes": notes})

    bullets = [
        line.strip().lstrip("-•*").strip()
        for line in final_summary.splitlines()
        if line.strip()
    ]
    return bullets
