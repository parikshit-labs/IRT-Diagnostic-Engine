from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.routers import assessment, insights
from app.database import USE_MOCK
from seed import seed_db
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    if USE_MOCK:
        print("Using mock DB, seeding on startup...")
        await seed_db()
    yield

app = FastAPI(
    title="AI-Driven Adaptive Diagnostic Engine",
    description="A 1-Dimension Adaptive Testing Prototype for GRE questions.",
    version="1.0.0",
    lifespan=lifespan
)

# Allow CORS for local testing if needed
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(assessment.router)
app.include_router(insights.router)

import os
static_dir = os.path.join(os.path.dirname(__file__), "app", "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
async def root():
    return RedirectResponse(url="/static/index.html")
