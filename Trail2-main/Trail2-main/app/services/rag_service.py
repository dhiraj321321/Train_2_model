import os
import requests
from pathlib import Path
import logging

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

from app.core.config import settings
from app.models.schemas import QueryResponse, SourceDoc

logger = logging.getLogger(__name__)


PROMPT = """You are DocTalk AI.
Answer ONLY from context.
If not found say: I could not find relevant information.

Context:
{context}

Question:
{question}

Answer:
"""


class RAGService:
    def __init__(self):
        self._embeddings = None
        self._vectorstore = None

    # ✅ LOCAL EMBEDDINGS (NO API → NO 504)
    def _get_embeddings(self):
        if not self._embeddings:
            self._embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )
        return self._embeddings

    def _get_vectorstore(self):
        if not self._vectorstore:
            Path(settings.VECTOR_STORE_PATH).mkdir(exist_ok=True)
            self._vectorstore = Chroma(
                collection_name="docs",
                embedding_function=self._get_embeddings(),
                persist_directory=settings.VECTOR_STORE_PATH
            )
        return self._vectorstore

    # 📄 INGEST
    def ingest_document(self, file_path: str, filename: str):
        loader = PyPDFLoader(file_path)
        pages = loader.load()

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )

        docs = splitter.split_documents(pages)

        for doc in docs:
            doc.metadata["source_filename"] = filename

        self._get_vectorstore().add_documents(docs)
        return len(docs)

    # 🤖 OPENROUTER CALL
    def _call_openrouter(self, prompt: str):
        try:
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {os.environ.get('OPENROUTER_API_KEY')}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "mistralai/mistral-7b-instruct",
                    "messages": [
                        {"role": "user", "content": prompt}
                    ]
                },
                timeout=60
            )

            return response.json()["choices"][0]["message"]["content"]

        except Exception as e:
            logger.error(f"OpenRouter Error: {e}")
            return f"Fallback: {str(e)}"

    # 🤖 QUERY
    def query(self, question: str):
        try:
            vs = self._get_vectorstore()
            results = vs.similarity_search(question, k=4)

            if not results:
                return self._fallback(question, "No relevant documents found")

            context = "\n\n".join([doc.page_content for doc in results])

            prompt = PROMPT.format(context=context, question=question)

            answer = self._call_openrouter(prompt)

            sources = [
                SourceDoc(
                    filename=doc.metadata.get("source_filename"),
                    excerpt=doc.page_content[:200]
                )
                for doc in results
            ]

            return QueryResponse(
                answer=answer,
                sources=sources,
                is_fallback=False,
                contact_email=settings.HR_CONTACT_EMAIL,
                question=question
            )

        except Exception as e:
            logger.error(f"RAG Error: {e}")
            return self._fallback(question, str(e))

    def _fallback(self, question, msg):
        return QueryResponse(
            answer=f"Fallback: {msg}",
            sources=[],
            is_fallback=True,
            contact_email=settings.HR_CONTACT_EMAIL,
            question=question
        )


rag_service = RAGService()