import sys
import traceback

print("--- Package Versions ---")
packages = ["langchain-openai", "langchain-groq", "openai", "groq", "fastapi", "uvicorn", "python-dotenv"]
for pkg in packages:
    try:
        import importlib.metadata
        print(f"{pkg}: {importlib.metadata.version(pkg)}")
    except Exception:
        try:
            # Fallback
            mod = __import__(pkg.replace('-', '_'))
            print(f"{pkg}: {getattr(mod, '__version__', 'unknown')}")
        except Exception as e:
            print(f"{pkg}: NOT INSTALLED ({type(e).__name__}: {e})")

print("\n--- Importing app modules ---")
try:
    from app import config
    from app.llm_factory import get_llm
    print("Modules imported successfully.")
except Exception as e:
    print(f"Import Error: {type(e).__name__}: {e}")
    traceback.print_exc()
    sys.exit(1)

print(f"Configured LLM_PROVIDER: {config.LLM_PROVIDER}")
print(f"Configured OPENAI_MODEL: {config.OPENAI_MODEL}")
print(f"Configured GROQ_MODEL: {config.GROQ_MODEL}")
print(f"OPENAI_API_KEY present: {bool(config.OPENAI_API_KEY)}")
print(f"GROQ_API_KEY present: {bool(config.GROQ_API_KEY)}")

# Test OpenAI path
print("\n--- Testing OpenAI Path ---")
try:
    config.LLM_PROVIDER = "openai"
    llm = get_llm()
    print("OpenAI Model instantiated successfully. Invoking...")
    res = llm.invoke("Hi")
    print(f"OpenAI Call SUCCESS. Response: {repr(res.content)}")
except Exception as e:
    print(f"OpenAI failed. Type: {type(e).__name__}")
    print(f"Message: {e}")
    tb = traceback.extract_tb(sys.exc_info()[2])
    if tb:
        last_frame = tb[-1]
        print(f"Failing Frame: File \"{last_frame.filename}\", line {last_frame.lineno}, in {last_frame.name}")
        print(f"  Code: {last_frame.line}")

# Test Groq path
print("\n--- Testing Groq Path ---")
try:
    config.LLM_PROVIDER = "groq"
    llm = get_llm()
    print("Groq Model instantiated successfully. Invoking...")
    res = llm.invoke("Hi")
    print(f"Groq Call SUCCESS. Response: {repr(res.content)}")
except Exception as e:
    print(f"Groq failed. Type: {type(e).__name__}")
    print(f"Message: {e}")
    tb = traceback.extract_tb(sys.exc_info()[2])
    if tb:
        last_frame = tb[-1]
        print(f"Failing Frame: File \"{last_frame.filename}\", line {last_frame.lineno}, in {last_frame.name}")
        print(f"  Code: {last_frame.line}")
