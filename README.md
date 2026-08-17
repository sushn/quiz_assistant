# Study Quiz Assistant

A small, standalone LangChain + FastAPI app that turns a study document into:

1. A concise bullet-point summary covering the key concepts.
2. An interactive multiple-choice quiz (4 options each, one correct answer,
   with an explanation) that tests understanding of those concepts.

No vector database or external retrieval mechanism is used -- documents are
read directly, chunked if needed, and summarized/quizzed with straightforward
LangChain LCEL chains. This keeps the app lightweight and easy to run
entirely on your own machine (aside from the LLM API call itself, unless you
choose the local Ollama option).

## Project layout

```
quiz_assistant/
  app/
    main.py            FastAPI app and routes
    config.py           Reads .env / settings
    llm_factory.py       Builds the LangChain chat model for the chosen provider
    document_loader.py    Extracts text from PDF / DOCX / TXT / MD
    summarizer.py          Bullet-point summary chain
    quiz.py                  Multiple-choice quiz generation chain
  data/sample_docs/
    PromptEngineering.pdf   Default document used if you don't upload your own
  templates/index.html    The single HTML page (served by FastAPI/Jinja2)
  static/style.css, script.js
  requirements.txt
  .env.example
  run.py                 `python run.py` starts the dev server
```

## Setup (Windows)

1. Open a terminal in this folder:
   ```
   cd F:\Learnings\AgenticAICourse\MyWork\PythonProjects\LangChainIntro\quiz_assistant
   ```

2. Create and activate a virtual environment:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to `.env` and fill in your chosen provider's key:
   ```
   copy .env.example .env
   ```
   Then edit `.env`:
   - **Groq (free tier, recommended default)** -- set `LLM_PROVIDER=groq` and
     `GROQ_API_KEY=...` (free key from https://console.groq.com).
   - **OpenAI (paid)** -- set `LLM_PROVIDER=openai` and `OPENAI_API_KEY=...`.
   - **Ollama (fully local, free, no key)** -- install Ollama, run
     `ollama pull llama3.1`, and set `LLM_PROVIDER=ollama`.

5. Run the app:
   ```
   python run.py
   ```
   or
   ```
   uvicorn app.main:app --reload
   ```

6. Open http://127.0.0.1:8000 in your browser.

## Using the app

- Choose **"Use the default document"** to try it instantly against the
  included `PromptEngineering.pdf` sample, or **"Upload my own document"**
  to use a PDF, DOCX, TXT, or MD file of your own.
- Pick how many quiz questions you want (3-10).
- Click **Generate Summary & Quiz**. The app extracts the text, summarizes
  it into bullet points, then generates the quiz.
- Answer the questions and click **Check Answers** to see which were
  correct, the right answer, and a short explanation for each.

## Notes

- The summary length is not fixed to a small number of bullets -- it's
  concise but expands to cover however many distinct concepts the source
  material actually contains.
- Long documents are automatically split into chunks and merged back into
  one deduplicated summary before quiz questions are generated, so this
  works on material longer than a single LLM context window without needing
  a vector store.
- If you see an error about a missing API key, double check `.env` matches
  the `LLM_PROVIDER` you selected.
