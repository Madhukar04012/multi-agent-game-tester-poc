import argparse
import json
import os
from agents.executor_agent import execute_test_case


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case-id", type=int, default=1)
    args = parser.parse_args()

    test_case = {"id": args.case_id, "description": f"auto-case-{args.case_id}"}
    result = execute_test_case(test_case)

    out_dir = os.path.join(os.getcwd(), "reports")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"report_{test_case['id']}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print(f"Wrote report to {out_path}")


if __name__ == "__main__":
    main()
