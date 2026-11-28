'''
the 'are you up?' probe
'''
from __future__ import annotations
from fastapi import APIRouter
from app.config import get_settings

router = APIRouter(tags=["health"])

@router.get("/health")
async def health()->dict:
    s = get_settings()
    return{
        "status":"ok",
        "env":s.env,
        "llm":"anthropic" if s.llm_enabled else "stub",
        "embeddings": s.embedding_provider
    }