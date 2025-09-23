# Demo Recording Script

**Target Length**: 2-3 minutes  
**Tools**: Any screen capture (OBS, Loom, QuickTime, Windows Game Bar)

## Pre-Recording Setup
1. Start backend: `cd backend && uvicorn main:app --reload --host 127.0.0.1 --port 8000`
2. Start frontend: `cd frontend && npm run dev`
3. Open browser to http://localhost:5173
4. Clear any previous test data
5. Test all buttons work before recording

## Recording Script

### 1. Intro (5-8 seconds)
**Say**: "Hi — this is the Multi-Agent Game Tester POC: FastAPI + LangChain + Playwright + React. I'll show plan generation, execution, and reporting."

**Action**: Show the main UI briefly

### 2. Generate Test Cases (15-25 seconds)
**Say**: "First, the PlannerAgent creates 20+ candidate tests using LangChain."

**Action**: 
- Click **Generate Tests** button
- Wait for response
- Show the generated test cases list
- Point out the count (should show 5+ test cases)

### 3. Execute Tests (30-45 seconds)
**Say**: "Now ExecutorAgents run the tests using Playwright, capturing artifacts like screenshots and DOM snapshots."

**Action**:
- Click **Execute Tests** button
- Wait for execution to complete
- Show the run ID that appears
- Mention: "In production, this would run the top 10 tests, but for demo speed I'm showing 5"

### 4. Analyze Results (20-30 seconds)
**Say**: "The AnalyzerAgent performs repeat runs and cross-agent validation to check reproducibility."

**Action**:
- Click **Analyze Tests** button
- Wait for analysis to complete
- Show the summary statistics (total/passed/failed/reproducibility)

### 5. View Detailed Report (20-30 seconds)
**Say**: "Here's the detailed JSON report with per-test results and triage notes for debugging flaky tests."

**Action**:
- Click **View Report** button
- Show the pretty table with pass rates and triage notes
- Expand the JSON details briefly
- Point out the color-coded pass rate badges

### 6. Closing (5-8 seconds)
**Say**: "The system captures all artifacts and provides comprehensive reporting. GitHub repo link is in the description."

**Action**: Show the final report one more time

## Recording Tips
- **Full screen browser** - hide bookmarks bar, use clean browser window
- **Speak slowly and clearly** - viewers need to follow technical content
- **Keep mouse movements deliberate** - don't rush between clicks
- **If execution is slow** - mention "In production this runs faster" and continue
- **Show file explorer** - briefly show artifacts folder if time permits
- **Test everything first** - do a full run-through before recording

## Backup Plan
If live demo fails:
- Have screenshots ready of each step
- Pre-record the working demo and narrate over it
- Focus on the UI and explain what each component does

## Post-Recording
1. Upload to YouTube/Loom/Drive with public access
2. Add to README.md as demo link
3. Include in final submission

## Key Points to Emphasize
- ✅ 20+ test case generation (PlannerAgent + LangChain)
- ✅ Multi-agent coordination (Planner → Ranker → Executor → Analyzer)
- ✅ Artifact capture (screenshots, DOM, logs)
- ✅ Reproducibility validation (repeat runs)
- ✅ Comprehensive reporting (JSON + triage notes)
- ✅ FastAPI backend + React frontend