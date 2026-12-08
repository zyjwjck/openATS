# openATS

An **AI-native enterprise recruitment system** open-source project. It embeds intelligence into the entire workflow of job seeking, resume screening and candidate-job matching — spanning the recruitment portal, candidate center, HR workspace and admin console, so candidates and recruiters can collaborate efficiently within one platform.

[![Language Switch](https://img.shields.io/badge/README-English%20%F0%9F%87%AC%F0%9F%87%A7-blueviolet.svg)](#language-switch) [中文版本](Readme.md)

![AI Recruitment](https://img.shields.io/badge/AI-recruitment-blueviolet.svg)
![Stack](https://img.shields.io/badge/stack-Django%20%2B%20Vue%203-blue.svg)
![Database](https://img.shields.io/badge/database-SQLite-green.svg)
![Workflow](https://img.shields.io/badge/AI-LangGraph%20%2B%20Embedding%20%2B%20Rerank-blue.svg)

---

## Overview

openATS is an integrated recruitment solution for enterprises, covering the **recruitment portal**, the **HR workspace** and the **admin console**. Candidates can browse jobs, apply with resumes and use AI-powered job recommendations; recruiters can review received resumes together with AI candidate-job matching analysis; administrators manage business data plus AI models and prompts in one place.

Rather than attaching a generic chatbot alongside a recruitment system, openATS puts AI directly into real recruitment workflows: **AI job search**, **candidate-job matching (resume screening)** and **STAR resume quality evaluation**. All three scenarios support visual configuration of prompts and models in the admin console — practical, controllable, enterprise-grade AI.

**Applicable scenarios:** corporate recruitment portals, group/multi-company job sites, bulk resume screening for HR teams, and intelligent job discovery plus resume optimization for candidates.

## Interface & Entry Points

| Module | Route | Description |
| :---: | :---: | :--- |
| Recruitment portal | `/zhaopin` | Home, job list/details, search, company profiles, login/register |
| Candidate center | `/zhaopin/usercenter` | Resume center, applications, saved/blocked jobs, **AI job search**, messages |
| HR workspace | `/zhaopin/hrcenter` | Received resumes (with AI matching), my jobs/company, communication |
| Admin console | `/admin` | Dashboard, job/company/user management, logs, **prompt & model config** |

> Screenshots to be added (no screenshot assets in the repository yet).

## AI Integration (Core Feature)

The AI engine lives in a standalone `agent/` package. It can be imported directly by Django or run as a command-line tool. All three AI scenarios are wired into both backend and frontend.

### 1. AI Job Search & Recommendation

- Candidate-facing: an "AI Job Search" entry in the portal header triggers an asynchronous pipeline; the frontend polls progress and displays results.
- Pipeline: **coarse recall → filtering → multi-signal ranking** — combines keyword/intention/BM25/vector recall, filters out blocked, unpublished or interview-finished jobs, then ranks by **LLM, Embedding, Rerank and rule** signals.
- Default weights: LLM `0.35`, Rerank `0.20`, rules `0.22`, vector `0.08`, adjustable via prompt configuration.
- Only the latest task per candidate is kept (`b_ai_job_latest`) to avoid stale data buildup.

### 2. Candidate-Job Matching (AI Resume Screening)

- Once a candidate applies, a background thread automatically triggers analysis; results are stored in `b_match_result`, and already-analyzed applications are not processed twice.
- Built on **LangGraph StateGraph + ChatOpenAI**, scoring and summarizing across five dimensions: **match, strengths, weaknesses, risks and summary**.
- Recruiters view the analysis directly in the "Received Resumes" list and can trigger re-analysis (`rematch`).

### 3. STAR Resume Quality Evaluation

- Scores five STAR dimensions (Situation / Task / Action / Result / Summary) from 1 to 5, producing a level (High / Medium / Low) and concrete improvement suggestions.
- Runs in a **separate subprocess** so resume saving is never blocked; results are stored in `b_resume_quality_result`.

### 4. Visual AI Configuration

- **Model config**: supports LLM, OCR, text-to-image, Embedding and Rerank models, with provider, `base_url`, model name, masked API key, timeout and temperature, plus a default flag per model type.
- **Prompt config**: prompts maintained per scenario (candidate-job matching / resume quality evaluation / AI job search) and dimension, with enable/disable switches.
- When the database has no configuration, the engine falls back to environment variables in `.env` at the project root — ready to use out of the box.

**Architecture:**

```
┌───────────────────────────────────────────────────────────────┐
│  openATS Web (Vue 3 + Vite :5178)                            │
│  ┌───────────────┬───────────────┬────────────────────────┐   │
│  │ Portal        │ HR Workspace  │ Admin Console          │   │
│  │ /zhaopin      │ /zhaopin/     │ /admin                 │   │
│  │               │ hrcenter      │ prompt / model config  │   │
│  │ Candidate Ctr │ Received Resumes  │ jobs / companies / users│  │
│  │ AI job search │ AI matching   │ logs / system info     │   │
│  └───────────────┴───────────────┴────────────────────────┘   │
└────────────────────────────┬──────────────────────────────────┘
                             │ REST API (BASE_URL → :9003)
┌────────────────────────────▼──────────────────────────────────┐
│  Django Backend (:9003) + SQLite                              │
│  • /ats/index/*  portal APIs  • /ats/admin/* admin APIs    │
│  • operation-log middleware  • AI task triggers (async/subproc)│
└────────────────────────────┬──────────────────────────────────┘
                             │ import / subprocess
┌────────────────────────────▼──────────────────────────────────┐
│  agent/  AI Engine                                             │
│  ai_search_jd_engine.py           AI jobs: recall → filter → rank    │
│  resume_jd_matcher.py      candidate-job matching (LangGraph) │
│  resume_quality_evaluator.py STAR resume evaluation            │
│  ai_model_config.py         LLM / Embedding / Rerank / OCR     │
└──────────────────────────────────────────────────────────────┘
```

## Features

### Recruitment Portal & Candidate Center

- Portal home, job list and details, job search, company profiles, login/register
- Resume center (resume editing, STAR quality evaluation), application management
- Saved and blocked jobs, messaging, profile settings
- **AI job search**: trigger intelligent job recommendations and track progress in real time

### HR Workspace

- Received resumes list with **AI candidate-job matching** across five dimensions, with re-analysis support
- My jobs, my company, recruitment communication management
- Candidate/recruiter role switching ("I want to hire" in the header menu)

### Admin Console

- Dashboard, job management, company management, category and tag management
- Resume management, user management, poster and announcement management
- Operation logs, system information
- **AI configuration**: model config and prompt config

## Tech Stack

### Backend

- **Python 3.12**, **Django**, Django REST Framework, django-cors-headers
- **SQLite** database (zero-config startup)
- Pillow (image processing), psutil (system information)
- **LangGraph / LangChain** (OpenAI, Anthropic), langgraph-checkpoint-sqlite
- python-dotenv (environment variables)

### Frontend

- **Vue 3**, Vue Router 4, Pinia (with persistence)
- **Vite 4**, TypeScript 4.9, Less
- **Ant Design Vue 3**, @vueuse/core
- Axios (unified request wrapper), ESLint / Prettier / Stylelint

### AI Engine

- Standalone `agent/` Python package, importable by Django and runnable via CLI
- OpenAI-compatible APIs supporting LLM / Embedding / Rerank / OCR model types
- Prompts and model configs stored in the database and maintained visually in admin

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 20+ with npm

### 1. Install Python dependencies

From the project root:

```bash
pip install -r requirements.txt
```

### 2. Initialize the database

The project uses SQLite and ships an initial migration:

```bash
cd backend
python manage.py migrate
```

### 3. Start the backend

```bash
# Still in the server directory, listening on port 9003
python manage.py runserver 0.0.0.0:9003 --noreload
```

### 4. Start the frontend

In a new terminal:

```bash
cd frontend
npm install
npm run dev -- --port 5178 --host 0.0.0.0
```

> `BASE_URL` in `frontend/src/store/constants.ts` defaults to `http://127.0.0.1:9003`; keep the backend port consistent.

### 5. Access the Application

- **Recruitment portal**: http://127.0.0.1:5178/zhaopin
- **Portal login**: http://127.0.0.1:5178/zhaopin/login
- **HR workspace**: http://127.0.0.1:5178/zhaopin/hrcenter
- **Admin login**: http://127.0.0.1:5178/adminLogin

### Demo Accounts

| Role | Username | Password |
| :---: | :---: | :---: |
| Candidate / Recruiter | `hr123` | `hr123` |
| Platform administrator | `admin123` | `admin123` |

> `hr123` is configured as a recruiter; after login, "I want to hire" appears in the header to enter the HR workspace.

## AI Configuration

In the admin console `/admin`:

- **Model config** (`/admin/modelConfig`): add LLM / Embedding / Rerank models with `base_url`, model name and API key, and mark one as default per type.
- **Prompt config** (`/admin/promptConfig`): maintain prompts per scenario and dimension for AI job matching, candidate-job matching and STAR resume evaluation.

Alternatively, create a `.env` file at the project root with `LLM_API_KEY` and related variables; the engine falls back to these when no database configuration exists.

## Project Structure

```
openATS/
├── agent/                          # AI engine (importable by Django + CLI)
│   ├── ai_search_jd_engine.py              # AI jobs: recall / filter / multi-signal ranking
│   ├── resume_jd_matcher.py         # candidate-job matching (LangGraph)
│   ├── resume_quality_evaluator.py   # STAR resume evaluation
│   └── ai_model_config.py            # model config loader (database / .env)
├── backend/                         # Django backend
│   ├── manage.py
│   ├── config/settings.py            # SQLite, CORS, middleware
│   ├── ats/
│   │   ├── models.py                 # business and AI data models
│   │   ├── urls.py                   # /ats/index/* and /ats/admin/*
│   │   ├── views/                    # portal and admin views
│   │   ├── middlewares/              # operation-log middleware
│   │   ├── *_service.py              # AI task trigger services
│   │   └── migrations/
│   └── upload/                       # uploaded assets
├── frontend/                            # Vue 3 frontend
│   ├── src/
│   │   ├── api/                      # API wrappers (shared.ts factories)
│   │   ├── router/                   # routes for the three modules
│   │   ├── store/                    # Pinia state
│   │   ├── utils/http/axios/         # request/response handling
│   │   └── views/                    # index / index/user / admin pages
│   └── build/                        # Vite plugin configuration
├── openspec/                       # OpenSpec proposals, designs and tasks
├── requirements.txt                # Python dependencies
└── Readme.md / README_en.md        # Chinese and English documentation
```

## Development

```bash
# Backend
cd backend
python manage.py makemigrations
python manage.py migrate
python manage.py runserver 0.0.0.0:9003 --noreload

# Frontend
cd frontend
npm install
npm run dev
npm run build
```

## Roadmap

- [ ] Explainability and feedback loop for AI job recommendations
- [ ] Bulk resume screening and ranking dashboard
- [ ] More model providers and local model support
- [ ] AI-assisted job description generation and optimization
- [ ] Automated interview scheduling and reminders
- [ ] Multi-language support for the recruitment portal

## Language Switch

- [English README](README_en.md)
- [中文 README](Readme.md)

---

<p align="center">
  <em>openATS: AI-driven enterprise recruitment — Portal · HR Workspace · Admin Console</em>
</p>
