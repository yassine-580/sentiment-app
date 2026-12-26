"""Point d'entrée du TP7 sans modèle de sentiment."""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.rag_router import router
from rag.generate import RagPipeline


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.rag = RagPipeline()
    try:
        yield
    finally:
        app.state.rag = None


app = FastAPI(title="Assistant de cours RAG", lifespan=lifespan)
app.include_router(router)
