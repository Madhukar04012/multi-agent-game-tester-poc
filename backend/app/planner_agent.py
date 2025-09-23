import uuid
from .models import TestCase, Step


def generate_candidates(game_url: str, n: int = 20):
    candidates = []
    for i in range(n):
        tid = str(uuid.uuid4())[:8]
        # Simple test-case templates for a number puzzle:
        steps = [
            Step(action="goto", value=game_url),
            Step(action="wait", selector=".game-grid", value=2000),
            # example: click two numbers (selectors are placeholders)
            Step(action="click", selector=f"div.cell:nth-child({(i%9)+1})"),
            Step(action="click", selector=f"div.cell:nth-child({((i+1)%9)+1})"),
            Step(action="assert_score_delta", value=1),
        ]
        tc = TestCase(id=tid, title=f"candidate-{i+1}", description="auto-generated candidate", steps=steps)
        candidates.append(tc)
    return candidates
