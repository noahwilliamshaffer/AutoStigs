# AutoSTIGs — AI-Powered STIG Documentation Assistant

**Owner:** Noah Shaffer (nshaffer@sandiego.edu) | **Built for** FylaxCyber LLC and ApexShield LLC & Lockridge

**Capstone Project** · University of San Diego MS Cybersecurity · May–August 2026
**Team:** Erwin Bruno, Bobby, Noah
**Company:** ApexShield LLC & Lockridge

## Overview

AutoSTIGs accelerates STIG (Security Technical Implementation Guide) compliance documentation by combining AI-generated finding narratives with a human review workflow. Analysts upload scan artifacts (CKL, XCCDF, Nessus, PDF, DOCX), the system parses findings, retrieves relevant STIG guidance via pgvector RAG, and drafts compliance narratives using LiteLLM (Claude / OpenAI / Groq / Ollama).

## Architecture

- **Backend:** Python 3.11 + FastAPI (async)
- **Database:** PostgreSQL 15 + pgvector extension
- **AI Layer:** LiteLLM — provider-agnostic (Claude, OpenAI, Groq, Ollama)
- **Frontend:** React 18 + TypeScript + Tailwind CSS (Week 8+)
- **Background Jobs:** Celery + Redis
- **Auth:** JWT + RBAC (Analyst / Reviewer / Admin)

## MVP STIG Scope

- Windows Server 2022
- RHEL 9
- Cisco IOS XE

## Quick Start

```bash
cp backend/.env.example backend/.env
# Edit backend/.env with your keys
docker-compose -f docker/docker-compose.yml up -d
cd backend && pip install -r requirements.txt
uvicorn app.main:app --reload
```

## API Docs

Once running: http://localhost:8000/docs

## 14-Week Plan

| Weeks | Phase | Focus |
|-------|-------|-------|
| 1–2   | Foundation   | CKL/XCCDF parser, DB schema, JWT auth |
| 3–4   | Foundation   | Evidence upload, PDF/SCAP/Nessus, pgvector |
| 5–6   | Core Build   | LiteLLM RAG pipeline, first AI drafts, confidence scoring |
| 7–8   | Core Build   | RHEL9 + Cisco STIGs, review workflow, React UI v1 |
| 9–10  | Integration  | Full review workspace UI, approve/reject, metrics |
| 11–12 | Integration  | CKL export, AI provider switching, E2E tests |
| 13–14 | Pilot & Demo | Pilot users, time-on-task data, USD final presentation |

## Testing

```bash
cd backend
pytest tests/ -v
```
