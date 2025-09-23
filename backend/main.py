from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
import uuid
import asyncio
import os
from datetime import datetime

app = FastAPI(title="Multi-Agent Game Tester API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for manual test cases
class ManualStep(BaseModel):
    action: str
    target: str = ""
    value: str = ""

class ManualTestCase(BaseModel):
    id: str
    title: str
    description: str
    steps: List[ManualStep]
    expected_outcome: str = ""
    complexity: int = 3

# In-memory storage for demo purposes
test_runs = {}
reports = {}
TEST_CASES = {}  # Store all test cases (AI + manual)

@app.get("/")
async def read_root():
    return {"ok": True, "msg": "Multi-Agent Game Tester API"}

@app.post("/generate-tests")
async def generate_tests(request: Dict[str, Any] = None):
    """Generate test cases for the game"""
    count = 20  # Default to 20+ as required by assignment
    if request and "count" in request:
        count = request["count"]
    
    # Generate mock test cases
    test_cases = []
    for i in range(count):
        test_case = {
            "id": f"ai_{uuid.uuid4().hex[:8]}",
            "title": f"AI Test Case {i+1}",
            "description": f"AI-generated test case {i+1} for game functionality",
            "steps": [
                "Navigate to game URL",
                "Wait for game to load",
                "Click on game elements",
                "Verify game state"
            ],
            "expected_outcome": "Game should respond correctly to user interactions",
            "complexity": min(5, max(1, (i % 5) + 1)),
            "source": "AI"
        }
        test_cases.append(test_case)
        # Store in global TEST_CASES
        TEST_CASES[test_case["id"]] = test_case
    
    return {
        "ok": True,
        "tests": test_cases,
        "count": len(test_cases)
    }

@app.post("/manual-test")
async def add_manual_test(testcase: ManualTestCase):
    """Add a manual test case to the system"""
    # Convert to dict format
    test_dict = {
        "id": testcase.id,
        "title": testcase.title,
        "description": testcase.description,
        "steps": [step.dict() for step in testcase.steps],
        "expected_outcome": testcase.expected_outcome,
        "complexity": testcase.complexity,
        "source": "manual"
    }
    
    # Store in global TEST_CASES
    TEST_CASES[testcase.id] = test_dict
    
    # Save to artifacts for record keeping
    artifacts_dir = os.path.join("artifacts", "manual_tests")
    os.makedirs(artifacts_dir, exist_ok=True)
    
    with open(os.path.join(artifacts_dir, f"{testcase.id}.json"), "w") as f:
        import json
        json.dump(test_dict, f, indent=2)
    
    return {
        "ok": True,
        "testcase": test_dict,
        "message": f"Manual test case '{testcase.title}' added successfully"
    }

@app.get("/all-tests")
async def get_all_tests():
    """Get all test cases (AI + manual)"""
    ai_tests = [tc for tc in TEST_CASES.values() if tc.get("source") == "AI"]
    manual_tests = [tc for tc in TEST_CASES.values() if tc.get("source") == "manual"]
    
    return {
        "ok": True,
        "ai_tests": ai_tests,
        "manual_tests": manual_tests,
        "total": len(TEST_CASES),
        "breakdown": {
            "ai_count": len(ai_tests),
            "manual_count": len(manual_tests)
        }
    }

@app.post("/execute")
async def execute_tests(request: Dict[str, Any]):
    """Execute test cases"""
    testcases = request.get("testcases", [])
    if not testcases:
        return {"ok": False, "error": "No test cases provided"}
    
    run_id = str(uuid.uuid4())[:8]
    
    # Mock execution results
    results = []
    for tc in testcases:
        result = {
            "testcase_id": tc.get("id", "unknown"),
            "status": "pass" if hash(tc.get("id", "")) % 3 != 0 else "fail",
            "duration_ms": 1000 + (hash(tc.get("id", "")) % 2000),
            "screenshot_path": f"artifacts/{run_id}/{tc.get('id', 'unknown')}_screenshot.png",
            "artifacts": {
                "screenshot": f"artifacts/{run_id}/{tc.get('id', 'unknown')}_screenshot.png",
                "dom": f"artifacts/{run_id}/{tc.get('id', 'unknown')}_dom.html",
                "network": f"artifacts/{run_id}/{tc.get('id', 'unknown')}_network.har",
                "console_logs": f"artifacts/{run_id}/{tc.get('id', 'unknown')}_console.log",
                "logs": ["Game loaded successfully", "Test executed", "Network HAR captured", "DOM snapshot saved"]
            }
        }
        results.append(result)
    
    # Store results
    test_runs[run_id] = {
        "run_id": run_id,
        "timestamp": datetime.utcnow().isoformat(),
        "testcases": testcases,
        "results": results
    }
    
    return {
        "ok": True,
        "run_id": run_id,
        "results": results
    }

@app.post("/analyze")
async def analyze_tests(request: Dict[str, Any]):
    """Analyze test results"""
    testcases = request.get("testcases", [])
    if not testcases:
        return {"ok": False, "error": "No test cases provided"}
    
    run_id = str(uuid.uuid4())[:8]
    
    # Mock analysis
    total_tests = len(testcases)
    passed = sum(1 for tc in testcases if hash(tc.get("id", "")) % 3 != 0)
    failed = total_tests - passed
    reproducibility = (passed / total_tests * 100) if total_tests > 0 else 0
    
    analysis_result = {
        "run_id": run_id,
        "timestamp": datetime.utcnow().isoformat(),
        "summary": {
            "total": total_tests,
            "passed": passed,
            "failed": failed,
            "avg_reproducibility": reproducibility
        },
        "details": [
            {
                "testcase_id": tc.get("id", "unknown"),
                "summary": {
                    "runs": 2,
                    "pass_count": 2 if hash(tc.get("id", "")) % 3 != 0 else 0,
                    "fail_count": 0 if hash(tc.get("id", "")) % 3 != 0 else 2,
                    "reproducibility_pct": 100 if hash(tc.get("id", "")) % 3 != 0 else 0
                },
                "triage_notes": [] if hash(tc.get("id", "")) % 3 != 0 else ["Test consistently failing"]
            }
            for tc in testcases
        ]
    }
    
    reports[run_id] = analysis_result
    
    return {
        "ok": True,
        "run_id": run_id,
        "summary": analysis_result["summary"]
    }

@app.get("/report/{run_id}")
async def get_report(run_id: str):
    """Get detailed report for a specific run"""
    if run_id in reports:
        return reports[run_id]
    elif run_id in test_runs:
        run_data = test_runs[run_id]
        # Convert execution results to report format
        total = len(run_data["results"])
        passed = sum(1 for r in run_data["results"] if r["status"] == "pass")
        failed = total - passed
        
        return {
            "run_id": run_id,
            "timestamp": run_data["timestamp"],
            "summary": {
                "total": total,
                "passed": passed,
                "failed": failed,
                "avg_reproducibility": (passed / total * 100) if total > 0 else 0
            },
            "results": run_data["results"]
        }
    else:
        raise HTTPException(status_code=404, detail=f"Report for run {run_id} not found")

@app.get("/report")
async def get_trend_report():
    """Get trend report across all runs"""
    all_runs = list(reports.values()) + list(test_runs.values())
    
    if not all_runs:
        return {
            "ok": True,
            "summary": {
                "total_runs": 0,
                "total_tests": 0,
                "overall_pass_rate": 0
            },
            "runs": []
        }
    
    total_runs = len(all_runs)
    total_tests = sum(len(run.get("results", run.get("testcases", []))) for run in all_runs)
    
    return {
        "ok": True,
        "summary": {
            "total_runs": total_runs,
            "total_tests": total_tests,
            "overall_pass_rate": 75.0  # Mock value
        },
        "runs": [{"run_id": run.get("run_id"), "timestamp": run.get("timestamp")} for run in all_runs]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)