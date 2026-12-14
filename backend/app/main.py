from fastapi import FastAPI

app = FastAPI(
  title="SpendSense API",
  description="AI-powered personal finance analytics tool",
  version="0.1.0"
)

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

