from dotenv import load_dotenv
import os

load_dotenv()

# Fix GOOGLE API KEY issue
key = os.environ.get("GOOGLE_API_KEY", "")
if hasattr(key, "get_secret_value"):
    key = key.get_secret_value()
os.environ["GOOGLE_API_KEY"] = str(key)

from fastapi import FastAPI
from app.api import auth, rag
from app.models.database import init_db

app = FastAPI(title="DocTalk AI")

app.include_router(auth.router)
app.include_router(rag.router)

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def health():
    return {"status": "DocTalk AI running"}