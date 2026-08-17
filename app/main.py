"""
FastAPI app: serves the HTML page and the /api/process endpoint that
turns an uploaded (or default) document into a bullet-point summary
and a multiple-choice quiz.
"""
import shutil
import tempfile
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from . import config
from .document_loader import load_text
from .llm_factory import get_llm
from .quiz import generate_quiz
from .summarizer import summarize_document

BASE_DIR = Path(__file__).resolve().parent.parent

app = FastAPI(title="Study Quiz Assistant")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@app.get("/")
async def index(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "provider": config.LLM_PROVIDER,
            "default_doc_name": config.DEFAULT_DOC_PATH.name,
            "default_doc_topic": config.DEFAULT_DOC_TOPIC,
            "default_num_questions": config.DEFAULT_NUM_QUESTIONS,
            "min_questions": config.MIN_QUESTIONS,
            "max_questions": config.MAX_QUESTIONS,
        },
    )


@app.get("/api/health")
async def health():
    return {"status": "ok", "provider": config.LLM_PROVIDER}


@app.post("/api/process")
async def process(
    use_default: str = Form("false"),
    num_questions: int = Form(config.DEFAULT_NUM_QUESTIONS),
    file: Optional[UploadFile] = File(None),
):
    use_default_doc = use_default.strip().lower() == "true"
    num_questions = max(config.MIN_QUESTIONS, min(num_questions, config.MAX_QUESTIONS))

    tmp_dir: Optional[str] = None
    try:
        if use_default_doc:
            if not config.DEFAULT_DOC_PATH.exists():
                raise HTTPException(500, "Default document not found on the server.")
            source_path = config.DEFAULT_DOC_PATH
            doc_label = config.DEFAULT_DOC_TOPIC
        else:
            if file is None or not file.filename:
                raise HTTPException(
                    400, "Please upload a document or choose the default one."
                )
            suffix = Path(file.filename).suffix.lower()
            if suffix not in config.ALLOWED_EXTENSIONS:
                raise HTTPException(
                    400,
                    f"Unsupported file type '{suffix}'. Use PDF, DOCX, TXT, or MD.",
                )
            tmp_dir = tempfile.mkdtemp()
            source_path = Path(tmp_dir) / file.filename
            with source_path.open("wb") as f:
                shutil.copyfileobj(file.file, f)
            doc_label = Path(file.filename).stem

        text = load_text(str(source_path))
        llm = get_llm()
        summary_bullets = summarize_document(llm, text, topic=doc_label)
        quiz_set = generate_quiz(llm, summary_bullets, num_questions=num_questions)

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(400, str(e))
    except RuntimeError as e:
        raise HTTPException(500, str(e))
    except Exception as e:  # noqa: BLE001 - surface unexpected LLM/parsing errors clearly
        raise HTTPException(500, f"Failed to process document: {e}")
    finally:
        if tmp_dir:
            shutil.rmtree(tmp_dir, ignore_errors=True)

    return JSONResponse(
        {
            "document": doc_label,
            "provider": config.LLM_PROVIDER,
            "summary": summary_bullets,
            "questions": [q.model_dump() for q in quiz_set.questions],
        }
    )
