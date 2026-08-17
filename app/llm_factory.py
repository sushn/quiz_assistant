"""
Builds a LangChain chat model based on the LLM_PROVIDER configured in .env.

Supports:
  - openai  -> paid, needs OPENAI_API_KEY
  - groq    -> free tier, needs GROQ_API_KEY (sign up is free at console.groq.com)
  - ollama  -> fully local + free, needs Ollama installed and running, no API key

This is the only place that knows which provider is active, so the rest of
the app (summarizer, quiz generator) just works against a generic
LangChain chat model.
"""
from langchain_core.language_models.chat_models import BaseChatModel

from . import config


def get_llm(temperature: float = 0.3) -> BaseChatModel:
    provider = config.LLM_PROVIDER

    if provider == "openai":
        if not config.OPENAI_API_KEY:
            raise RuntimeError(
                "LLM_PROVIDER is 'openai' but OPENAI_API_KEY is not set in your .env file."
            )
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=config.OPENAI_MODEL,
            api_key=config.OPENAI_API_KEY,
            temperature=temperature,
        )

    if provider == "groq":
        if not config.GROQ_API_KEY:
            raise RuntimeError(
                "LLM_PROVIDER is 'groq' but GROQ_API_KEY is not set in your .env file. "
                "Groq offers a free tier at https://console.groq.com"
            )
        from langchain_groq import ChatGroq

        extra_kwargs = {}
        if config.GROQ_MODEL.startswith("openai/gpt-oss"):
            # gpt-oss models on Groq spend part of the token budget on hidden
            # reasoning; without this, long structured outputs can exhaust
            # max_tokens on reasoning and come back with empty content.
            extra_kwargs["reasoning_effort"] = "low"
            extra_kwargs["max_tokens"] = 2000

        return ChatGroq(
            model=config.GROQ_MODEL,
            api_key=config.GROQ_API_KEY,
            temperature=temperature,
            **extra_kwargs,
        )

    if provider == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=config.OLLAMA_MODEL,
            base_url=config.OLLAMA_BASE_URL,
            temperature=temperature,
        )

    raise ValueError(
        f"Unsupported LLM_PROVIDER '{provider}'. Use one of: openai, groq, ollama."
    )
