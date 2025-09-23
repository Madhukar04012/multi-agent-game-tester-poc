def analyze_results(results):
    # Basic analyzer: consider test reproducible if status is pass
    reproducible = sum(1 for r in results if r.get("status") == "pass")
    total = len(results)
    summary = {
        "total": total,
        "passed": reproducible,
        "failed": total - reproducible,
        "pass_rate": reproducible / total if total else 0.0,
    }
    return summary
