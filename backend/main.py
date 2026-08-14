from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
import sys
import os

# Allow imports from project root
sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")
    )
)

from api import auth, predict, history
from .core.logging import setup_logging
from database.session import engine, Base


# ---------------------------------------------------------
# Setup logging
# ---------------------------------------------------------
setup_logging()


# ---------------------------------------------------------
# Create database tables
# ---------------------------------------------------------
Base.metadata.create_all(bind=engine)


# ---------------------------------------------------------
# Create FastAPI application
# ---------------------------------------------------------
app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)


# ---------------------------------------------------------
# CORS Configuration
# Frontend is currently running on localhost:3001
# ---------------------------------------------------------
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:3001",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:3001",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------
# Include API Routers
# ---------------------------------------------------------
app.include_router(
    auth.router,
    prefix=f"{settings.API_V1_STR}/auth",
    tags=["Authentication"]
)

app.include_router(
    predict.router,
    prefix=f"{settings.API_V1_STR}/predict",
    tags=["AI Prediction"]
)

app.include_router(
    history.router,
    prefix=f"{settings.API_V1_STR}/history",
    tags=["History & Analytics"]
)


# ---------------------------------------------------------
# Root endpoint
# ---------------------------------------------------------
@app.get("/")
def root():
    return {
        "message": f"Welcome to {settings.PROJECT_NAME} API"
    }


# ---------------------------------------------------------
# Health check
# ---------------------------------------------------------
@app.get("/health", tags=["Health"])
def health_check():
    from api.predict import engines

    return {
        "status": "healthy",
        "models_loaded": list(engines.keys()),
        "model_count": len(engines)
    }


# ---------------------------------------------------------
# Run server directly
# ---------------------------------------------------------
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000
    )