
# Import the executor agent and any required helpers
from .executor_agent import run_testcase
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

def orchestrate(run_id: str, testcases, concurrency: int = 3):
    """
    Orchestrate the execution of test cases in parallel threads.
    Returns a list of results, with error handling and logging.
    """
    results = []
    with ThreadPoolExecutor(max_workers=concurrency) as ex:
        futures = {ex.submit(run_testcase, tc, run_id, idx): tc for idx, tc in enumerate(testcases)}
        for fut in as_completed(futures):
            try:
                res = fut.result()
                results.append(res)
            except Exception as e:
                logging.error(f"Testcase failed: {e}")
                results.append({
                    "error": str(e),
                    "testcase": futures[fut]
                })
    return results
