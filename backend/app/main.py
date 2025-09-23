from fastapi import FastAPI, Body
from fastapi.middleware.cors import CORSMiddleware
from .planner_agent import generate_candidates
from .ranker_agent import rank_candidates
from .orchestrator import orchestrate
from .analyzer_agent import analyze_results
from .utils import save_json
from .models import RunReport
from datetime import datetime
import uuid

app = FastAPI()

# Simple CORS for POC
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"ok": True, "msg": "Multi-Agent Game Tester API"}


@app.post("/plan")
def plan(game_url: str = Body(..., embed=True)):
    candidates = generate_candidates(game_url, n=20)
    # return simplified list
    return {"count": len(candidates), "candidates": [ {"id": c.id, "title": c.title, "steps_count": len(c.steps)} for c in candidates ]}


@app.post("/rank")
def rank(game_url: str, top_k: int = 10):
    candidates = generate_candidates(game_url, n=20)
    top = rank_candidates(candidates, top_k=top_k)
    return {"top_k": len(top), "tests": [ {"id": t.id, "title": t.title, "steps": len(t.steps)} for t in top]}


@app.post("/execute")
def execute(testcases: list = Body(..., embed=True)):
    run_id = str(uuid.uuid4())[:8]
    # Use provided testcases directly
    results = orchestrate(run_id, testcases, concurrency=3)
    for r in results:
        r["source"] = r.get("source", "AI")
    summary = analyze_results(results)
    report = {
        "run_id": run_id,
        "created_at": datetime.utcnow().isoformat(),
        "tests": results,
        "summary": summary,
    }
    save_json(run_id, "report.json", report)
    return {"run_id": run_id, "summary": summary}
    run_id = str(uuid.uuid4())[:8]
    candidates = generate_candidates(game_url, n=30)
    top = rank_candidates(candidates, top_k=top_k)
    # orchestrate and run top tests (synchronous for simplicity)
    # Tag source for each test case (AI)
    results = orchestrate(run_id, top, concurrency=3)
    for r in results:
        r["source"] = "AI"
    summary = analyze_results(results)
    report = {
        "run_id": run_id,
        "created_at": datetime.utcnow().isoformat(),
        "tests": results,
        "summary": summary,
    }
    save_json(run_id, "report.json", report)
    return {"run_id": run_id, "summary": summary}


@app.get("/report/{run_id}")
def get_report(run_id: str):
    from pathlib import Path
    import json
    path = Path(__file__).resolve().parents[1] / "artifacts" / run_id / "report.json"
    if not path.exists():
        return {"error": "report not found", "run_id": run_id}
    with open(path, "r", encoding="utf-8") as f:
        report = json.load(f)
        # Tag manual/AI in report details if not already present
        for t in report.get("tests", []):
            if "source" not in t:
                t["source"] = "AI"
        return report
