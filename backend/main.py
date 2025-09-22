from fastapi import FastAPI, Body
from agents.planner_agent import generate_test_cases
from agents.ranker_agent import rank_test_cases
from agents.orchestrator_agent import orchestrate_tests
from report_generator import generate_report

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Multi-agent Game Tester backend is running!"}

@app.post("/plan")
def plan_tests():
    # Step 1: Generate 20+ test cases
    test_cases = generate_test_cases()
    return {"test_cases": test_cases}

@app.post("/rank")
def rank_tests(test_cases: list = Body(...)):
    # Step 2: Rank and select top 10
    top_cases = rank_test_cases(test_cases)
    return {"top_cases": top_cases}

@app.post("/execute")
def execute_tests(top_cases: list = Body(...)):
    # Step 3: Run agents on selected cases
    results = orchestrate_tests(top_cases)
    return {"results": results}

@app.get("/report")
def get_final_report():
    # Step 4: Return the JSON-compliant competition test report
    return generate_report()
