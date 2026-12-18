from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db
from app.routers import ai_context, ai_vault, auth, help_desks, notifications, tickets
from app.utils import utcnow

init_db()

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Backend REST API para CaseFlow — Plataforma Inteligente Multi-Tenant de Mesas de Ayuda con Arquitectura BYOK.",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

allowed_origins = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(ai_vault.router, prefix=settings.API_V1_STR)
app.include_router(help_desks.router, prefix=settings.API_V1_STR)
app.include_router(tickets.router, prefix=settings.API_V1_STR)
app.include_router(ai_context.router, prefix=settings.API_V1_STR)
app.include_router(notifications.router, prefix=settings.API_V1_STR)


@app.get("/")
def root():
    return {
        "app": "CaseFlow API",
        "version": settings.VERSION,
        "status": "operational",
        "docs": "/api/docs",
        "byok_supported": ["gemini", "openai", "claude"],
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "timestamp": utcnow().isoformat() + "Z",
        "service": "CaseFlow REST Engine",
        "version": settings.VERSION,
    }
