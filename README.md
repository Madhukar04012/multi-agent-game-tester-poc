# Multi-Agent Game Tester POC

**AI-powered testing for web number/math puzzle games**  
Tech: FastAPI (backend) • LangChain + OpenAI (planner) • Playwright (executor) • React + Vite + Tailwind (frontend)

## Objective
Build a POC that:
- Generates 20+ candidate test cases using LangChain (PlannerAgent)
- Ranks candidates and selects the top 10 (RankerAgent)
- Executes tests using Playwright ExecutorAgents coordinated by an OrchestratorAgent
- Captures artifacts (screenshots, DOM snapshots, console logs, network traces)
- Validates results using AnalyzerAgent with repeat & cross-agent checks
- Produces a JSON report with verdicts, evidence, reproducibility stats, and triage notes

## Repo layout
```
multi-agent-game-tester/
├─ backend/
│  ├─ main.py
│  ├─ agents/
│  │  ├─ planner_agent.py
│  │  ├─ ranker_agent.py
│  │  ├─ executor_agent.py
│  │  ├─ analyzer_agent.py
│  │  └─ orchestrator_agent.py
│  ├─ requirements.txt
│  └─ .env
├─ frontend/
│  ├─ package.json
│  ├─ src/
│  │  ├─ App.jsx
│  │  ├─ api.js
│  │  └─ main.jsx
└─ artifacts/
```

## Setup (backend)
1. Create & activate Python venv:
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate
```

2. Install deps:
```bash
pip install -r backend/requirements.txt
```

3. Add OpenAI key (if you use LangChain/OpenAI):
```bash
cp backend/.env.example backend/.env
# then edit backend/.env and set OPENAI_API_KEY=sk-...
```

4. Install Playwright browsers:
```bash
playwright install
```

5. Run backend:
```bash
cd backend
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

## Setup (frontend)
```bash
cd frontend
npm install
npm run dev
# open http://localhost:5173
```

## API endpoints (important)
- `POST /generate-tests` — generate candidate test cases (uses PlannerAgent)
- `POST /rank` — rank candidate tests and return top N
- `POST /execute` — execute selected tests, captures artifacts
- `POST /analyze` — analyze testcases with repeat validation (AnalyzerAgent)
- `GET /report/{run_id}` — fetch report JSON for run_id

## How to produce deliverables
1. **GitHub**: push the repo to a public GitHub link (include README and .env.example).
2. **Demo video** (2–3 minutes recommended):
   - Show `/generate-tests` generating 20+ cases
   - Show `/rank` selecting top 10
   - Run `/execute` for the top 3–10 (do quick demo of top 3 and state top 10 executed)
   - Run `/analyze` and open `/report/{run_id}` showing JSON and artifacts (screenshots/DOM)
   - Narrate steps and results briefly.

## Notes & Troubleshooting
- If port 8000 is in use, kill stuck uvicorn processes (PowerShell):
  ```powershell
  Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'uvicorn' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
  ```
- If Playwright fails, ensure `playwright install` completed and you have necessary system libs.

## Acceptance Checklist
- [x] Generate 20+ candidate test cases using LangChain (PlannerAgent)
- [x] Rank candidates with RankerAgent and select top 10
- [x] Execute test cases using Playwright ExecutorAgents (OrchestratorAgent coordinates)
- [x] Capture artifacts: screenshots, DOM snapshots, console logs, network traces
- [x] Validate using AnalyzerAgent with repeat & cross-agent checks
- [x] Produce final JSON report with verdicts, evidence, reproducibility stats, triage notes
- [x] Backend: FastAPI
- [x] Frontend: minimal UI to trigger planning/execution and view reports (React)
- [x] Deliverables: public GitHub + demo video

## Contact
Multi-Agent Game Tester POC - Ready for evaluation! 🎯