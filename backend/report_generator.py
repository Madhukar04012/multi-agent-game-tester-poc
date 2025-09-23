"""Generate comprehensive test reports from artifact data."""
from typing import Dict, Any, List, Optional
from pathlib import Path
import json
from datetime import datetime, timedelta
from .artifact_collector import ARTIFACTS_DIR, get_run_results

class ReportGenerator:
    def __init__(self):
        self.artifacts_dir = ARTIFACTS_DIR

    def get_recent_runs(self, days: int = 7) -> List[str]:
        """Get list of run IDs from the last N days."""
        if not self.artifacts_dir.exists():
            return []
            
        cutoff = datetime.now() - timedelta(days=days)
        recent_runs = []
        
        for run_dir in self.artifacts_dir.iterdir():
            if not run_dir.is_dir():
                continue
                
            dir_time = datetime.fromtimestamp(run_dir.stat().st_mtime)
            if dir_time >= cutoff:
                recent_runs.append(run_dir.name)
                
        return sorted(recent_runs, reverse=True)

    def generate_run_report(self, run_id: str) -> Dict[str, Any]:
        """Generate a detailed report for a specific test run."""
        run_dir = self.artifacts_dir / run_id
        if not run_dir.exists():
            return {
                "ok": False,
                "error": f"Run {run_id} not found"
            }
            
        # Get all result files
        results = get_run_results(run_id)
        if not results:
            return {
                "ok": False,
                "error": f"No results found for run {run_id}"
            }
            
        # Parse metadata from first result
        first_result = next(iter(results.values()))
        metadata = first_result.get("metadata", {})
        
        # Aggregate test results
        total_runs = len(results)
        passed_runs = sum(1 for r in results.values() 
                         if r.get("status") == "pass")
        failed_runs = total_runs - passed_runs
        
        # Collect unique error messages
        error_types = {}
        for result in results.values():
            if error := result.get("error"):
                error_types[error] = error_types.get(error, 0) + 1
                
        # Calculate timing statistics
        durations = [r.get("duration_ms", 0) for r in results.values()]
        timing = {
            "total_duration_ms": sum(durations),
            "avg_duration_ms": sum(durations) / len(durations) if durations else 0,
            "min_duration_ms": min(durations) if durations else 0,
            "max_duration_ms": max(durations) if durations else 0
        }
        
        # List available artifacts
        artifacts = {}
        for result_file in run_dir.glob("*"):
            if result_file.suffix == ".json":
                continue
            artifacts[result_file.stem] = str(result_file)
            
        return {
            "ok": True,
            "run_id": run_id,
            "timestamp": metadata.get("timestamp"),
            "summary": {
                "total_runs": total_runs,
                "passed": passed_runs,
                "failed": failed_runs,
                "pass_rate": (passed_runs / total_runs * 100) if total_runs else 0
            },
            "timing": timing,
            "error_analysis": {
                "unique_errors": len(error_types),
                "error_frequency": error_types
            },
            "artifacts": artifacts,
            "results": results
        }

    def generate_trend_report(self, days: int = 7) -> Dict[str, Any]:
        """Generate a trend report over the last N days."""
        recent_runs = self.get_recent_runs(days)
        trend_data = []
        
        for run_id in recent_runs:
            report = self.generate_run_report(run_id)
            if report["ok"]:
                trend_data.append({
                    "run_id": run_id,
                    "timestamp": report["timestamp"],
                    "pass_rate": report["summary"]["pass_rate"],
                    "total_runs": report["summary"]["total_runs"]
                })
                
        return {
            "ok": True,
            "period_days": days,
            "total_runs": len(recent_runs),
            "trend": trend_data
        }

def generate_report(run_id: Optional[str] = None, trend_days: int = 7) -> Dict[str, Any]:
    """Generate a report - either for a specific run or a trend report."""
    generator = ReportGenerator()
    
    if run_id:
        return generator.generate_run_report(run_id)
    else:
        return generator.generate_trend_report(trend_days)
