"""AnalyzerAgent for validating test case execution and generating reports."""
import asyncio
from typing import List, Dict, Any
from datetime import datetime
import statistics
from .executor_agent import ExecutorAgent
from ..artifact_collector import save_run_result, get_run_results
from pydantic import BaseModel, Field

class TestResult(BaseModel):
    """Model for a single test run result."""
    status: str = Field(..., description="Status of the test run (pass/fail)")
    error: str = Field(None, description="Error message if the test failed")
    duration_ms: int = Field(..., description="Duration of the test run in milliseconds")
    screenshot_path: str = Field(None, description="Path to the test run screenshot")
    artifacts: Dict[str, Any] = Field(default_factory=dict, description="Additional artifacts from the test run")

class AnalyzerAgent:
    def __init__(self, repeat_runs: int = 2, cross_agents: int = 2):
        """Initialize the AnalyzerAgent.
        
        Args:
            repeat_runs: Number of times to repeat each test
            cross_agents: Number of different agent instances to use
        """
        self.repeat_runs = repeat_runs
        self.cross_agents = cross_agents
        self.executors = [ExecutorAgent() for _ in range(cross_agents)]

    async def _run_single_test(self, agent: ExecutorAgent, testcase: Any, run_id: str, run_index: int) -> TestResult:
        """Execute a single test run with timing and artifacts."""
        start_time = datetime.now()
        
        try:
            result = await agent.execute_test(testcase)
            status = "pass" if result.get("success", False) else "fail"
            error = result.get("error")
            screenshot = result.get("screenshot")
            
            end_time = datetime.now()
            duration = int((end_time - start_time).total_seconds() * 1000)
            
            test_result = TestResult(
                status=status,
                error=error,
                duration_ms=duration,
                screenshot_path=screenshot,
                artifacts=result.get("artifacts", {})
            )
            
            # Save the result
            save_run_result(run_id, testcase.id, run_index, test_result.dict())
            
            return test_result
            
        except Exception as e:
            end_time = datetime.now()
            duration = int((end_time - start_time).total_seconds() * 1000)
            
            test_result = TestResult(
                status="fail",
                error=str(e),
                duration_ms=duration
            )
            
            save_run_result(run_id, testcase.id, run_index, test_result.dict())
            return test_result

    async def analyze(self, testcase: Any, run_id: str) -> Dict[str, Any]:
        """Re-run testcases multiple times and across agents for validation."""
        all_runs = []
        
        # Run tests in parallel across agents
        for agent_idx, agent in enumerate(self.executors):
            for run_idx in range(self.repeat_runs):
                all_runs.append(
                    self._run_single_test(
                        agent,
                        testcase,
                        run_id,
                        run_idx + (agent_idx * self.repeat_runs)
                    )
                )
        
        # Wait for all runs to complete
        results = await asyncio.gather(*all_runs)
        
        # Analyze results
        total_runs = len(results)
        pass_count = sum(1 for r in results if r.status == "pass")
        fail_count = total_runs - pass_count
        reproducibility = (pass_count / total_runs) * 100 if total_runs else 0
        
        # Calculate timing statistics
        durations = [r.duration_ms for r in results]
        timing_stats = {
            "min_ms": min(durations),
            "max_ms": max(durations),
            "avg_ms": statistics.mean(durations),
            "stddev_ms": statistics.stdev(durations) if len(durations) > 1 else 0
        }
        
        # Generate triage notes
        triage_notes = []
        if reproducibility < 50:
            triage_notes.append("Flaky test detected: low reproducibility")
        if fail_count > 0:
            if pass_count == 0:
                triage_notes.append("Consistently failing test")
            else:
                triage_notes.append("Intermittent failures detected")
                
        if timing_stats["stddev_ms"] > timing_stats["avg_ms"] * 0.5:
            triage_notes.append("High timing variance detected")
        
        return {
            "testcase_id": testcase.id,
            "summary": {
                "total_runs": total_runs,
                "pass_count": pass_count,
                "fail_count": fail_count,
                "reproducibility_pct": reproducibility,
                "timing": timing_stats
            },
            "triage_notes": triage_notes,
            "runs": [r.dict() for r in results]
        }

    async def analyze_suite(self, testcases: List[Any], run_id: str) -> Dict[str, Any]:
        """Analyze a full suite of test cases."""
        results = []
        for tc in testcases:
            result = await self.analyze(tc, run_id)
            results.append(result)
        
        # Aggregate suite-level metrics
        total_runs = sum(r["summary"]["total_runs"] for r in results)
        total_passed = sum(r["summary"]["pass_count"] for r in results)
        total_failed = sum(r["summary"]["fail_count"] for r in results)
        avg_reproducibility = statistics.mean(
            r["summary"]["reproducibility_pct"] for r in results
        )
        
        return {
            "run_id": run_id,
            "timestamp": datetime.utcnow().isoformat(),
            "summary": {
                "total_testcases": len(testcases),
                "total_runs": total_runs,
                "total_passed": total_passed,
                "total_failed": total_failed,
                "suite_reproducibility_pct": avg_reproducibility
            },
            "testcases": results
        }
