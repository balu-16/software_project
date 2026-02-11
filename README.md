# CodeLens AI — AI-Powered Code Review Platform

CodeLens AI is a full-stack web application that performs automated code reviews using a combination of **static analysis** (Pylint, Bandit, ESLint) and **AI-powered semantic analysis** (Meta Llama 3.3 70B via OpenRouter). Upload a ZIP of your project, and get instant, actionable feedback with a health score.

---

## Features

- **Hybrid Analysis** — Static analyzers + LLM-based semantic review for deeper insights
- **Security Scanning** — Bandit integration detects common security vulnerabilities
- **Health Score** — 0–100 project health metric with severity breakdown (High / Medium / Low)
- **File Explorer** — Browse issues per file in an interactive sidebar
- **Authentication** — JWT-based signup/login with MongoDB user storage
- **Light & Dark Mode** — Toggle between themes with persistent preference
- **Real-time Progress** — Terminal-style processing UI with live status updates

---

## Tech Stack

### Backend
| Technology | Purpose |
|---|---|
| FastAPI | REST API framework |
| Uvicorn | ASGI server |
| Motor | Async MongoDB driver |
| OpenRouter API | AI model inference (Llama 3.3 70B) |
| Pylint / Bandit | Python static analysis |
| python-jose | JWT authentication |
| Passlib + bcrypt | Password hashing |

### Frontend
| Technology | Purpose |
|---|---|
| React 18 | UI framework |
| TypeScript | Type safety |
| Vite | Build tool & dev server |
| Tailwind CSS | Styling |
| shadcn/ui | Component library |
| Zustand | State management |
| Framer Motion | Animations |

### Database
| Technology | Purpose |
|---|---|
| MongoDB Atlas | Cloud database (users, jobs) |

---

## Project Structure

```
software_project/
├── backend/
│   ├── core/               # Config, logger, database connection
│   ├── routers/            # API endpoints (auth, upload, status, health)
│   ├── services/           # AI reviewer, static analyzers, report generator
│   ├── schemas/            # Pydantic request/response models
│   ├── utils/              # Retry handler, token limiter, JSON validator
│   ├── main.py             # FastAPI app entry point
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/     # UI components (UploadZone, IssueCard, HealthGauge, etc.)
│   │   ├── pages/          # Page components (Index, Auth, Dashboard)
│   │   ├── stores/         # Zustand stores (auth, analysis)
│   │   └── index.css       # Global styles & theme variables
│   ├── index.html          # HTML entry point
│   ├── vite.config.ts      # Vite configuration
│   └── package.json        # Node dependencies
├── .gitignore
└── README.md
```

---

## Getting Started

### Prerequisites

- **Python 3.12+**
- **Node.js 18+** & npm
- **MongoDB Atlas** account (or local MongoDB)
- **OpenRouter API key** — [Get one here](https://openrouter.ai/)

### 1. Clone the repository

```bash
git clone https://github.com/balu-16/software_project.git
cd software_project
```

### 2. Backend setup

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `backend/.env` file:

```env
MONGODB_URI=mongodb+srv://<user>:<password>@<cluster>.mongodb.net/?appName=software
JWT_SECRET_KEY=your-secret-key
OPENROUTER_API_KEY=sk-or-v1-your-api-key
```

> **Note:** URL-encode special characters in the password (e.g. `@` → `%40`).

Start the backend:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 3. Frontend setup

```bash
cd frontend
npm install
npm run dev
```

The frontend runs at `http://localhost:8080` and proxies API requests to the backend at `http://localhost:8000`.

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/auth/signup` | Register a new user |
| `POST` | `/api/auth/login` | Login and receive JWT |
| `POST` | `/api/analyze` | Upload ZIP for analysis |
| `GET` | `/api/status/{job_id}` | Poll analysis job status |
| `GET` | `/api/health` | Health check |

---

## How It Works

1. **Upload** — User uploads a `.zip` project archive (max 20MB)
2. **Extract** — Backend extracts and filters supported files (.py, .js, .ts, .java, .cpp, .c, .go)
3. **Static Analysis** — Pylint/Bandit (Python) and ESLint (JS/TS) scan the code
4. **AI Review** — Each file is sent sequentially to Llama 3.3 70B for semantic analysis
5. **Report** — Issues are ranked by severity, a health score is computed, and results are returned
6. **Display** — Frontend renders the report with an interactive file explorer and issue cards

---

## License

This project is for educational purposes.

---

Built with intelligence by **CodeLens AI** © 2026
