from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database.db import engine, Base
from .routes import analytics

app = FastAPI(
    title="GitHub Developer Analytics API",
    description="Analyze GitHub profiles, repositories, and developer insights",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analytics.router, prefix="/api")

@app.on_event("startup")
async def startup():
    Base.metadata.create_all(bind=engine)

@app.get("/")
async def root():
    return {"message": "GitHub Developer Analytics API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
