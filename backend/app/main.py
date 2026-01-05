"""
FastAPI Application Entry Point
AI-analys av Remissyttranden - Länsstyrelsen Västra Götaland
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from .core.config import settings

# Konfigurera logging
logging.basicConfig(
    level=settings.LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Skapa FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-baserad analys av remissyttranden från Länsstyrelsen Västra Götaland",
    debug=settings.DEBUG
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION
    }


# API routes
from .api.routes import remissvar_generator

app.include_router(remissvar_generator.router)

# TODO: Lägg till ytterligare API routes
# from .api.routes import yttranden, perspektiv, analyser
# app.include_router(yttranden.router, prefix=f"{settings.API_V1_PREFIX}/yttranden", tags=["yttranden"])
# app.include_router(perspektiv.router, prefix=f"{settings.API_V1_PREFIX}/perspektiv", tags=["perspektiv"])
# app.include_router(analyser.router, prefix=f"{settings.API_V1_PREFIX}/analyser", tags=["analyser"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
