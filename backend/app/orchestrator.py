from .executor_agent import run_testcase
from concurrent.futures import ThreadPoolExecutor, as_completed


def orchestrate(run_id: str, testcases, concurrency: int = 3):
    results = []
    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        futures = {ex.submit(run_testcase, tc, run_id, idx): tc for idx, tc in enumerate(testcases)}
        for fut in as_completed(futures):
            res = fut.result()
            results.append(res)
    return results
