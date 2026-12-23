from fastapi import FastAPI
from fastapi import Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from app.api.upload import router as upload_router
from app.db.session import get_db
from app.api.transactions import router as transactions_router

app = FastAPI(
  title="SpendSense API",
  description="AI-powered personal finance analytics tool",
  version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload_router, prefix="/api/v1")
app.include_router(transactions_router,prefix="/api/v1")

@app.get("/")
async def root():
  return {
    "message": "Welcome to SpendSense",
    "status": "running",
  }

@app.get("/health")
async def health_check():
  return {
    "status": "healthy",
    "application": "SpendSense API"
  }

@app.get("/health/db")
def database_health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))

    return {
        "database": "connected",
        "status": "healthy",
    }
    