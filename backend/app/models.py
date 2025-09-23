from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from enum import Enum
import uuid
from datetime import datetime


class Step(BaseModel):
    action: str          # e.g., "click", "wait", "assert"
    selector: Optional[str] = None
    value: Optional[Any] = None
    metadata: Dict[str, Any] = {}


class TestCase(BaseModel):
    id: str
    title: str
    description: str = ""
    steps: List[Step]


class TestResult(BaseModel):
    testcase_id: str
    status: str             # "pass"/"fail"/"error"
    evidence: Dict[str, str] = {}
    logs: List[str] = []
    runtime_ms: int = 0


class RunReport(BaseModel):
    run_id: str
    created_at: datetime
    tests: List[TestResult]
    summary: Dict[str, Any]
    metadata: Dict[str, Any] = {}
