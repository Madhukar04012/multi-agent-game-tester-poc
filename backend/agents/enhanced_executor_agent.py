"""Enhanced Executor Agent with Network HAR Capture for Multi-Agent Game Tester."""
import os
import uuid
import json
import asyncio
from datetime import datetime
from playwright.async_api import async_playwright
from pathlib import Path

class EnhancedExecutorAgent:
    """Enhanced executor agent that captures comprehensive artifacts including network HAR files."""
    
    def __init__(self):
        self.artifacts_dir = Path("artifacts")
        self.artifacts_dir.mkdir(exist_ok=True)
    
    async def execute_testcase(self, run_id: str, testcase: dict) -> dict:
        """
        Execute a test case with comprehensive artifact capture.
        
        Args:
            run_id: Unique identifier for the test run
            testcase: Test case dictionary with id, title, steps, etc.
            
        Returns:
            Dictionary with execution results and artifact paths
        """
        testcase_id = testcase.get("id", f"test_{uuid.uuid4().hex[:8]}")
        
        # Create run directory
        run_dir = self.artifacts_dir / run_id / testcase_id
        run_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize artifact paths
        artifacts = {
            "screenshot": str(run_dir / "screenshot.png"),
            "dom": str(run_dir / "dom_snapshot.html"),
            "network": str(run_dir / "network.har"),
            "console_logs": str(run_dir / "console.log"),
            "execution_log": str(run_dir / "execution.json")
        }
        
        execution_log = {
            "testcase_id": testcase_id,
            "run_id": run_id,
            "started_at": datetime.utcnow().isoformat(),
            "steps_executed": [],
            "console_messages": [],
            "network_requests": 0,
            "status": "running"
        }
        
        try:
            async with async_playwright() as p:
                # Launch browser with HAR recording
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    record_har_path=artifacts["network"],
                    record_har_mode="minimal"  # Capture essential network data
                )
                page = await context.new_page()
                
                # Set up console logging
                console_logs = []
                page.on("console", lambda msg: console_logs.append(f"[{msg.type}] {msg.text}"))
                page.on("pageerror", lambda error: console_logs.append(f"[ERROR] {error}"))
                
                # Execute test steps
                steps = testcase.get("steps", [])
                target_url = "https://play.ezygamers.com/"  # Default game URL
                
                try:
                    # Navigate to game
                    await page.goto(target_url, timeout=30000)
                    execution_log["steps_executed"].append({
                        "step": "navigate",
                        "target": target_url,
                        "timestamp": datetime.utcnow().isoformat(),
                        "status": "success"
                    })
                    
                    # Wait for game to load
                    try:
                        await page.wait_for_selector(".game-grid, .score, [class*='game']", timeout=10000)
                        execution_log["steps_executed"].append({
                            "step": "wait_for_game",
                            "timestamp": datetime.utcnow().isoformat(),
                            "status": "success"
                        })
                    except:
                        await page.wait_for_load_state("domcontentloaded", timeout=10000)
                        execution_log["steps_executed"].append({
                            "step": "wait_for_load",
                            "timestamp": datetime.utcnow().isoformat(),
                            "status": "fallback"
                        })
                    
                    # Execute custom steps if provided
                    for i, step in enumerate(steps):
                        step_log = {
                            "step_index": i,
                            "step_description": step,
                            "timestamp": datetime.utcnow().isoformat(),
                            "status": "attempted"
                        }
                        
                        try:
                            if isinstance(step, str):
                                if "click" in step.lower():
                                    # Try to find clickable elements
                                    selectors = [".cell", ".game-cell", "button", "[onclick]", "[role='button']"]
                                    clicked = False
                                    for selector in selectors:
                                        try:
                                            elements = await page.query_selector_all(selector)
                                            if elements and len(elements) > i % len(elements):
                                                await elements[i % len(elements)].click()
                                                step_log["status"] = "success"
                                                step_log["action"] = f"clicked {selector}"
                                                clicked = True
                                                break
                                        except:
                                            continue
                                    
                                    if not clicked:
                                        step_log["status"] = "skipped"
                                        step_log["reason"] = "no clickable elements found"
                                
                                elif "wait" in step.lower():
                                    await page.wait_for_timeout(1000)
                                    step_log["status"] = "success"
                                    step_log["action"] = "waited 1s"
                            
                            await page.wait_for_timeout(500)  # Small delay between steps
                            
                        except Exception as e:
                            step_log["status"] = "error"
                            step_log["error"] = str(e)
                        
                        execution_log["steps_executed"].append(step_log)
                    
                    # Capture final screenshot
                    await page.screenshot(path=artifacts["screenshot"], full_page=True)
                    
                    # Capture DOM snapshot
                    dom_content = await page.content()
                    with open(artifacts["dom"], "w", encoding="utf-8") as f:
                        f.write(dom_content)
                    
                    # Save console logs
                    execution_log["console_messages"] = console_logs
                    with open(artifacts["console_logs"], "w", encoding="utf-8") as f:
                        for log in console_logs:
                            f.write(f"{log}\n")
                    
                    execution_log["status"] = "completed"
                    execution_log["completed_at"] = datetime.utcnow().isoformat()
                    
                except Exception as e:
                    execution_log["status"] = "error"
                    execution_log["error"] = str(e)
                    execution_log["completed_at"] = datetime.utcnow().isoformat()
                    
                    # Still try to capture screenshot on error
                    try:
                        await page.screenshot(path=artifacts["screenshot"])
                    except:
                        pass
                
                finally:
                    # Close context to finalize HAR file
                    await context.close()
                    await browser.close()
        
        except Exception as e:
            execution_log["status"] = "failed"
            execution_log["error"] = str(e)
            execution_log["completed_at"] = datetime.utcnow().isoformat()
        
        # Save execution log
        with open(artifacts["execution_log"], "w", encoding="utf-8") as f:
            json.dump(execution_log, f, indent=2)
        
        # Calculate duration
        start_time = datetime.fromisoformat(execution_log["started_at"].replace('Z', '+00:00'))
        end_time = datetime.fromisoformat(execution_log["completed_at"].replace('Z', '+00:00'))
        duration_ms = int((end_time - start_time).total_seconds() * 1000)
        
        # Determine final status
        final_status = "pass" if execution_log["status"] == "completed" else "fail"
        
        return {
            "testcase_id": testcase_id,
            "status": final_status,
            "duration_ms": duration_ms,
            "artifacts": artifacts,
            "execution_log": execution_log,
            "steps_executed": len(execution_log["steps_executed"]),
            "console_messages": len(execution_log["console_messages"])
        }

    async def execute_test_suite(self, run_id: str, testcases: list) -> list:
        """Execute multiple test cases in sequence."""
        results = []
        for testcase in testcases:
            result = await self.execute_testcase(run_id, testcase)
            results.append(result)
        return results

# Utility functions for artifact management
def save_har(run_id: str, testcase_id: str, har_path: str) -> str:
    """Move HAR file to the proper artifacts location."""
    dest_dir = Path("artifacts") / run_id / testcase_id
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_file = dest_dir / "network.har"
    
    if os.path.exists(har_path):
        os.rename(har_path, dest_file)
        return str(dest_file)
    return ""

def get_artifact_summary(run_id: str) -> dict:
    """Get a summary of all artifacts for a run."""
    artifacts_dir = Path("artifacts") / run_id
    if not artifacts_dir.exists():
        return {"error": "Run not found"}
    
    summary = {
        "run_id": run_id,
        "testcases": [],
        "total_artifacts": 0
    }
    
    for testcase_dir in artifacts_dir.iterdir():
        if testcase_dir.is_dir():
            artifacts = list(testcase_dir.glob("*"))
            summary["testcases"].append({
                "testcase_id": testcase_dir.name,
                "artifacts": [a.name for a in artifacts],
                "artifact_count": len(artifacts)
            })
            summary["total_artifacts"] += len(artifacts)
    
    return summary