import os
from pathlib import Path
import json

ARTIFACT_ROOT = Path(__file__).resolve().parents[1] / "artifacts"
ARTIFACT_ROOT.mkdir(exist_ok=True)


def save_artifact(run_id: str, filename: str, bytes_data: bytes) -> str:
    run_dir = ARTIFACT_ROOT / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    filepath = run_dir / filename
    with open(filepath, "wb") as f:
        f.write(bytes_data)
    return str(filepath)


def save_json(run_id: str, filename: str, obj) -> str:
    run_dir = ARTIFACT_ROOT / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    path = run_dir / filename
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, default=str)
    return str(path)
