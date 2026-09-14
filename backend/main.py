from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import auth, search, history, products, reports

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="MarketRadar API",
    description="Backend API untuk MarketRadar - Platform Intelijen Pasar",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(search.router)
app.include_router(history.router)
app.include_router(products.router)
app.include_router(reports.router)


@app.get("/")
def root():
    return {
        "name": "MarketRadar API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/api/health")
def health():
    return {"status": "ok"}
