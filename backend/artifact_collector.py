def save_har(run_id: str, testcase_id: str, run_index: int, har_path: str):
    """Save a HAR file to the artifacts directory."""
    run_dir = create_run_directory(run_id)
    dest = run_dir / f"{testcase_id}_run_{run_index}.har"
    shutil.copy2(har_path, dest)
    return dest
"""Utility functions for managing test artifacts and results."""
import os
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

ARTIFACTS_DIR = Path(__file__).parent.parent / "artifacts"

def ensure_artifacts_dir():
    """Ensure the artifacts directory exists."""
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

def create_run_directory(run_id: str) -> Path:
    """Create a new directory for a test run."""
    run_dir = ARTIFACTS_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    return run_dir

def save_run_result(run_id: str, testcase_id: str, run_index: int, result: Dict[str, Any]):
    """Save a single test run result."""
    run_dir = create_run_directory(run_id)
    result_file = run_dir / f"{testcase_id}_run_{run_index}.json"
    
    # Add metadata
    result["metadata"] = {
        "timestamp": datetime.utcnow().isoformat(),
        "run_id": run_id,
        "testcase_id": testcase_id,
        "run_index": run_index
    }
    
    with open(result_file, "w") as f:
        json.dump(result, f, indent=2)

def save_screenshot(run_id: str, testcase_id: str, run_index: int, screenshot_path: str):
    """Save a screenshot to the artifacts directory."""
    run_dir = create_run_directory(run_id)
    dest = run_dir / f"{testcase_id}_run_{run_index}.png"
    shutil.copy2(screenshot_path, dest)
    return dest

def get_run_results(run_id: str, testcase_id: Optional[str] = None) -> Dict[str, Any]:
    """Get all results for a specific run, optionally filtered by testcase."""
    run_dir = ARTIFACTS_DIR / run_id
    if not run_dir.exists():
        return {}

    results = {}
    pattern = f"{testcase_id}_run_*.json" if testcase_id else "*.json"
    
    for result_file in run_dir.glob(pattern):
        with open(result_file) as f:
            results[result_file.stem] = json.load(f)
    
    return results

def cleanup_old_runs(max_age_days: int = 7):
    """Remove artifact directories older than max_age_days."""
    if not ARTIFACTS_DIR.exists():
        return
    
    now = datetime.now()
    for run_dir in ARTIFACTS_DIR.iterdir():
        if not run_dir.is_dir():
            continue
        
        dir_age = datetime.fromtimestamp(run_dir.stat().st_mtime)
        age_days = (now - dir_age).days
        
        if age_days > max_age_days:
            shutil.rmtree(run_dir)
