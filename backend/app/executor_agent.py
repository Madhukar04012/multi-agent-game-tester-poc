import time
import traceback
from playwright.sync_api import sync_playwright
from .utils import save_artifact


def find_pair_to_match(cells: dict):
    """
    Given a dict {selector: number}, return a pair of selectors whose values sum to 10.
    If none found, return None.
    """
    items = list(cells.items())
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i][1] + items[j][1] == 10:
                return items[i][0], items[j][0]
    return None


def run_testcase(testcase, run_id: str, index: int = 0, timeout_ms: int = 30000):
    result = {
        "testcase_id": testcase.id,
        "status": "error",
        "evidence": {},
        "logs": [],
        "runtime_ms": 0,
    }
    start = time.time()

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context()
            page = ctx.new_page()
            page.on("console", lambda msg: result["logs"].append(f"{msg.type}: {msg.text}"))

            # Navigate to game (testcase may include goto step, but ensure a default)
            # If testcase has a goto step, prefer it
            goto_url = None
            for s in getattr(testcase, "steps", []):
                if getattr(s, "action", None) == "goto":
                    goto_url = s.value
                    break
            if not goto_url:
                goto_url = "https://play.ezygamers.com/"

            page.goto(goto_url, timeout=timeout_ms)

            # Wait for game grid to appear
            try:
                page.wait_for_selector(".game-grid", timeout=timeout_ms)
                result["logs"].append("Game grid loaded")
            except Exception:
                # fallback: wait for DOM
                page.wait_for_load_state("domcontentloaded", timeout=timeout_ms)

            # Extract cells dynamically
            cells = {}
            elements = page.query_selector_all(".game-grid .cell")
            for idx, el in enumerate(elements):
                try:
                    num_text = el.inner_text().strip()
                    if num_text.isdigit():
                        sel = f".game-grid .cell:nth-child({idx+1})"
                        cells[sel] = int(num_text)
                except Exception:
                    continue

            result["logs"].append(f"Detected {len(cells)} numeric cells")

            # Find valid pair (sum to 10)
            pair = find_pair_to_match(cells)
            if not pair:
                result["logs"].append("No valid pair found")
                result["status"] = "fail"
            else:
                sel1, sel2 = pair
                page.click(sel1)
                page.click(sel2)
                result["logs"].append(f"Clicked cells: {sel1}, {sel2}")

                # Validate: attempt to read score
                try:
                    score_text = page.locator(".score").inner_text(timeout=2000)
                    result["logs"].append(f"Score after move: {score_text}")
                    result["status"] = "pass"
                except Exception:
                    result["logs"].append("Could not read score")
                    result["status"] = "fail"

            # Save artifacts
            screenshot_bytes = page.screenshot(full_page=True)
            ss_path = save_artifact(run_id, f"{testcase.id}_screenshot.png", screenshot_bytes)

            dom_html = page.content().encode("utf-8")
            dom_path = save_artifact(run_id, f"{testcase.id}_dom.html", dom_html)

            result["evidence"]["screenshot"] = ss_path
            result["evidence"]["dom"] = dom_path

            browser.close()

    except Exception as e:
        tb = traceback.format_exc()
        result["logs"].append(str(e))
        result["logs"].append(tb)
        result["status"] = "error"

    result["runtime_ms"] = int((time.time() - start) * 1000)
    return result
