from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .db.session import create_tables
from .api.routes import auth, stigs, findings, evidence, rag, export, admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    yield


app = FastAPI(
    title="AutoSTIGs API",
    description="AI-Powered STIG Documentation Assistant — ApexShield LLC & Lockridge",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(stigs.router, prefix="/api/stigs", tags=["stigs"])
app.include_router(findings.router, prefix="/api/findings", tags=["findings"])
app.include_router(evidence.router, prefix="/api/evidence", tags=["evidence"])
app.include_router(rag.router, prefix="/api/rag", tags=["rag"])
app.include_router(export.router, prefix="/api/export", tags=["export"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])


@app.get("/health")
async def health():
    return {"status": "ok", "service": "autostigs-api"}
