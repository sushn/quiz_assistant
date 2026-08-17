"""
Generates multiple-choice quiz questions from a bullet-point summary.

Uses a Pydantic schema + PydanticOutputParser rather than provider-specific
function calling, so it works the same way regardless of which LLM
provider (OpenAI, Groq, Ollama, ...) is configured.
"""
from typing import List

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field, field_validator


class MCQ(BaseModel):
    question: str = Field(description="The quiz question text")
    options: List[str] = Field(description="Exactly four answer options")
    correct_option: str = Field(
        description="The exact text of the correct option; must match one entry in 'options'"
    )
    explanation: str = Field(
        description="One concise sentence explaining why that answer is correct"
    )

    @field_validator("options")
    @classmethod
    def _must_have_four_options(cls, value: List[str]) -> List[str]:
        if len(value) != 4:
            raise ValueError("Each question must have exactly 4 options")
        return value

    @field_validator("correct_option")
    @classmethod
    def _correct_option_must_be_present(cls, value: str, info):
        options = info.data.get("options") or []
        if options and value not in options:
            raise ValueError("correct_option must exactly match one of the options")
        return value


class QuizSet(BaseModel):
    questions: List[MCQ]


_parser = PydanticOutputParser(pydantic_object=QuizSet)

_QUIZ_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a study assistant that writes rigorous multiple-choice quiz "
            "questions to help students test their understanding.",
        ),
        (
            "human",
            "Using ONLY the key points below, write exactly {num_questions} multiple-choice "
            "questions that test whether a student understands these concepts.\n\n"
            "Rules:\n"
            "- Each question must have exactly 4 options with exactly one correct answer.\n"
            "- Spread the questions across different key points so the quiz covers the "
            "material broadly instead of repeating the same idea.\n"
            "- Avoid trivial, ambiguous, or trick questions.\n"
            "- The correct_option field must be copied exactly (verbatim) from one of that "
            "question's options.\n\n"
            "KEY POINTS:\n{summary}\n\n{format_instructions}",
        ),
    ]
).partial(format_instructions=_parser.get_format_instructions())


def generate_quiz(llm, summary_bullets: list[str], num_questions: int = 5) -> QuizSet:
    """Generate a QuizSet of MCQs that test understanding of the given summary bullets."""
    summary_text = "\n".join(f"- {bullet}" for bullet in summary_bullets)
    chain = _QUIZ_PROMPT | llm | _parser
    return chain.invoke({"summary": summary_text, "num_questions": num_questions})
