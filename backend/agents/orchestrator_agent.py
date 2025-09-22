from .executor_agent import execute_test_case

def orchestrate_tests(top_cases):
    results = []
    for case in top_cases:
        results.append(execute_test_case(case))
    return results
