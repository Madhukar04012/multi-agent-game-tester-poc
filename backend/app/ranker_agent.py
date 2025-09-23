from typing import List
from .models import TestCase


def rank_candidates(candidates: List[TestCase], top_k: int = 10):
    # Placeholder: rank by deterministic heuristic (length, id)
    scored = [(len(c.steps), c) for c in candidates]
    scored.sort(key=lambda x: x[0])  # shorter first
    top = [c for _, c in scored[:top_k]]
    return top
