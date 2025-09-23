"""Executor Agent for running game test cases using Playwright."""
from playwright.async_api import async_playwright
"""Executor Agent for running game test cases using Playwright."""
from playwright.async_api import async_playwright
import os
import json
import asyncio
from datetime import datetime


def now_iso():
    """Get current timestamp in ISO format."""
    return datetime.utcnow().isoformat()


async def save_dom_snapshot(page, selector, output_dir, filename_prefix):
    """Save DOM snapshot to file."""
    path = os.path.join(output_dir, f"{filename_prefix}.html")
    content = await page.content()
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path


class ExecutorAgent:
    """Agent responsible for executing test cases using Playwright."""

    def __init__(self):
        self.screenshots_dir = os.path.join(os.getcwd(), "screenshots")
        self.reports_dir = os.path.join(os.getcwd(), "reports")
        os.makedirs(self.screenshots_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)

    async def execute_test(self, test_case, url: str = "https://play.ezygamers.com"):
        """Execute a test case using Playwright.

        Returns a dict with success, error, screenshot path, and artifacts.
        """
        ts = now_iso()
        screenshot_pre = os.path.join(self.screenshots_dir, f"test_{getattr(test_case, 'id', 'unknown')}_pre_{ts}.png")
        screenshot_post = os.path.join(self.screenshots_dir, f"test_{getattr(test_case, 'id', 'unknown')}_post_{ts}.png")
        evidence = {
            "id": getattr(test_case, 'id', None),
            "started_at": ts,
            "actions": [],
        }

        har_path = os.path.join(self.reports_dir, f"network_{getattr(test_case, 'id', 'unknown')}_{ts}.har")
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(record_har_path=har_path)
            page = await context.new_page()
            result = {"success": False, "error": None}

            try:
                await page.goto(url, timeout=30000)
                try:
                    await page.wait_for_selector("text=Score", timeout=10000)
                except Exception:
                    await page.wait_for_load_state("domcontentloaded", timeout=10000)

                await page.wait_for_timeout(1000)
                await page.screenshot(path=screenshot_pre)
                evidence["screenshot_pre"] = screenshot_pre

                # Execute test steps if provided (best-effort)
                steps = getattr(test_case, 'steps', []) or []
                for step in steps:
                    if isinstance(step, str) and "click" in step.lower():
                        # naive selector extraction after the word 'click'
                        selector = step.lower().split("click")[-1].strip()
                        if selector:
                            try:
                                await page.click(selector)
                                evidence["actions"].append({"type": "click", "selector": selector, "time": now_iso()})
                            except Exception as e:
                                evidence["actions"].append({"type": "click_failed", "selector": selector, "error": str(e), "time": now_iso()})
                    await page.wait_for_timeout(300)

                await page.screenshot(path=screenshot_post)
                evidence["screenshot_post"] = screenshot_post

                dom_path = await save_dom_snapshot(page, "body", self.reports_dir, f"dom_{getattr(test_case, 'id', 'unknown')}_{ts}")
                evidence["dom_snapshot"] = dom_path

                # success heuristic
                result["success"] = True

            except Exception as e:
                result["success"] = False
                result["error"] = str(e)
                evidence["error"] = str(e)

            finally:
                try:
                    await context.close()
                    await browser.close()
                except Exception:
                    pass

            report_path = os.path.join(self.reports_dir, f"report_{getattr(test_case, 'id', 'unknown')}_{ts}.json")
            try:
                with open(report_path, "w", encoding="utf-8") as f:
                    json.dump({
                        "case": getattr(test_case, 'dict', lambda: {} )(),
                        "result": result,
                        "evidence": evidence
                    }, f, indent=2)
            except Exception:
                pass

            return {
                "success": result["success"],
                "error": result["error"],
                "screenshot": screenshot_post if result["success"] else screenshot_pre,
                "artifacts": {
                    "dom": dom_path if 'dom_path' in locals() else None,
                    "report": report_path,
                    "evidence": evidence,
                    "network": har_path if os.path.exists(har_path) else None
                }
            }
import os

import json
