import { useState, useEffect } from "react";
import { generateTests, analyzeTests, getReport, executeTests, healthCheck, addManualTest, getAllTests } from "./api";

export default function App() {
  const [tests, setTests] = useState([]);
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [runId, setRunId] = useState(null);
  const [status, setStatus] = useState("Checking backend...");
  const [error, setError] = useState(null);
  const [showManualForm, setShowManualForm] = useState(false);
  const [manualTest, setManualTest] = useState({
    title: "",
    description: "",
    steps: [{ action: "", target: "", value: "" }],
    expected_outcome: ""
  });

  useEffect(() => {
    checkBackendHealth();
  }, []);

  const checkBackendHealth = async () => {
    try {
      const health = await healthCheck();
      setStatus(health.ok ? "Backend connected ✅" : "Backend error ❌");
    } catch (err) {
      setStatus("Backend offline ❌");
      setError("Cannot connect to backend. Make sure FastAPI is running on port 8000.");
    }
  };

  const handleGenerate = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await generateTests(20);
      if (res.tests && Array.isArray(res.tests)) {
        setTests(res.tests);
        setStatus(`Generated ${res.tests.length} test cases`);
      } else {
        setError("Failed to generate tests");
      }
    } catch (err) {
      setError(`Error generating tests: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleExecute = async () => {
    if (tests.length === 0) {
      setError("Generate tests first");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await executeTests(tests);
      if (res.ok) {
        setRunId(res.run_id);
        setStatus(`Executed tests. Run ID: ${res.run_id}`);
      } else {
        setError("Failed to execute tests");
      }
    } catch (err) {
      setError(`Error executing tests: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleAnalyze = async () => {
    if (tests.length === 0) {
      setError("Generate tests first");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await analyzeTests(tests);
      if (res.ok) {
        setReport(res);
        setRunId(res.run_id || runId);
        setStatus("Analysis complete");
      } else {
        setError("Failed to analyze tests");
      }
    } catch (err) {
      setError(`Error analyzing tests: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleGetReport = async () => {
    if (!runId) {
      setError("No run ID available. Execute or analyze tests first.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await getReport(runId);
      if (res.ok !== false) {
        setReport(res);
        setStatus("Report loaded");
      } else {
        setError("Report not found");
      }
    } catch (err) {
      setError(`Error getting report: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleAddManualTest = async () => {
    if (!manualTest.title || !manualTest.description) {
      setError("Please fill in title and description");
      return;
    }
    
    setLoading(true);
    setError(null);
    try {
      const testcase = {
        id: `manual_${Date.now()}`,
        title: manualTest.title,
        description: manualTest.description,
        steps: manualTest.steps.filter(step => step.action), // Only include steps with actions
        expected_outcome: manualTest.expected_outcome
      };
      
      const res = await addManualTest(testcase);
      if (res.ok) {
        setStatus(`Manual test "${testcase.title}" added successfully`);
        setShowManualForm(false);
        // Reset form
        setManualTest({
          title: "",
          description: "",
          steps: [{ action: "", target: "", value: "" }],
          expected_outcome: ""
        });
        // Refresh tests to include manual ones
        await refreshAllTests();
      } else {
        setError("Failed to add manual test");
      }
    } catch (err) {
      setError(`Error adding manual test: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const refreshAllTests = async () => {
    try {
      const res = await getAllTests();
      if (res.ok) {
        const allTests = [...res.ai_tests, ...res.manual_tests];
        setTests(allTests);
        setStatus(`Loaded ${allTests.length} tests (${res.breakdown.ai_count} AI + ${res.breakdown.manual_count} manual)`);
      }
    } catch (err) {
      console.error("Error refreshing tests:", err);
    }
  };

  const addStep = () => {
    setManualTest(prev => ({
      ...prev,
      steps: [...prev.steps, { action: "", target: "", value: "" }]
    }));
  };

  const updateStep = (index, field, value) => {
    setManualTest(prev => ({
      ...prev,
      steps: prev.steps.map((step, i) => 
        i === index ? { ...step, [field]: value } : step
      )
    }));
  };

  const removeStep = (index) => {
    if (manualTest.steps.length > 1) {
      setManualTest(prev => ({
        ...prev,
        steps: prev.steps.filter((_, i) => i !== index)
      }));
    }
  };

  const renderTestSummary = (tests) => {
    if (!tests || tests.length === 0) return null;
    
    return (
      <div className="bg-blue-50 p-4 rounded-lg">
        <h3 className="font-semibold text-blue-800 mb-2">Test Cases Generated</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
          {tests.slice(0, 4).map((test, idx) => (
            <div key={idx} className="bg-white p-2 rounded border">
              <div className="text-sm font-medium">{test.title || `Test ${idx + 1}`}</div>
              <div className="text-xs text-gray-600">{test.steps?.length || 0} steps</div>
            </div>
          ))}
        </div>
        {tests.length > 4 && (
          <div className="text-sm text-blue-600 mt-2">
            +{tests.length - 4} more tests...
          </div>
        )}
      </div>
    );
  };

  const renderReport = (report) => {
    if (!report) return null;

    return (
      <div className="bg-green-50 p-4 rounded-lg">
        <h3 className="font-semibold text-green-800 mb-3">Test Report</h3>
        
        {report.summary && (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
            <div className="bg-white p-3 rounded text-center">
              <div className="text-2xl font-bold text-blue-600">{report.summary.total || 0}</div>
              <div className="text-sm text-gray-600">Total Tests</div>
            </div>
            <div className="bg-white p-3 rounded text-center">
              <div className="text-2xl font-bold text-green-600">{report.summary.passed || 0}</div>
              <div className="text-sm text-gray-600">Passed</div>
            </div>
            <div className="bg-white p-3 rounded text-center">
              <div className="text-2xl font-bold text-red-600">{report.summary.failed || 0}</div>
              <div className="text-sm text-gray-600">Failed</div>
            </div>
            <div className="bg-white p-3 rounded text-center">
              <div className="text-2xl font-bold text-purple-600">
                {report.summary.avg_reproducibility ? `${report.summary.avg_reproducibility.toFixed(1)}%` : 'N/A'}
              </div>
              <div className="text-sm text-gray-600">Reproducibility</div>
            </div>
          </div>
        )}

        {/* Pretty Table View for Test Details */}
        {report.details && (
          <div className="mt-6">
            <h4 className="text-lg font-semibold mb-2">Test Results</h4>
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse bg-white rounded-lg overflow-hidden">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="p-3 border-b font-medium">Test ID</th>
                    <th className="p-3 border-b font-medium">Pass Rate</th>
                    <th className="p-3 border-b font-medium">Runs</th>
                    <th className="p-3 border-b font-medium">Triage Notes</th>
                  </tr>
                </thead>
                <tbody>
                  {report.details.map((d, idx) => (
                    <tr key={d.testcase_id || idx} className="hover:bg-gray-50">
                      <td className="p-3 border-b text-sm font-mono">{d.testcase_id || 'unknown'}</td>
                      <td className="p-3 border-b">
                        <span className={`px-2 py-1 rounded-full text-white text-sm ${
                          d.summary?.reproducibility_pct >= 80 ? 'bg-green-600' : 
                          d.summary?.reproducibility_pct >= 50 ? 'bg-yellow-500' : 'bg-red-600'
                        }`}>
                          {d.summary?.reproducibility_pct || 0}%
                        </span>
                      </td>
                      <td className="p-3 border-b text-sm">{d.summary?.runs || 0}</td>
                      <td className="p-3 border-b text-sm text-gray-600">
                        {(d.triage_notes || []).join("; ") || "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        <details className="bg-white p-3 rounded mt-4">
          <summary className="cursor-pointer font-medium">View Full Report JSON</summary>
          <pre className="bg-gray-900 text-green-400 p-3 rounded mt-2 text-xs overflow-auto max-h-64">
            {JSON.stringify(report, null, 2)}
          </pre>
        </details>
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-gray-100 p-6">
      <div className="max-w-4xl mx-auto">
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h1 className="text-3xl font-bold text-gray-800 mb-2">
            🚀 Multi-Agent Game Tester
          </h1>
          <p className="text-gray-600 mb-6">
            AI-powered testing for web games using LangChain and Playwright
          </p>

          {/* Status Bar */}
          <div className="bg-gray-50 p-3 rounded-lg mb-6">
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium">Status: {status}</span>
              <button
                onClick={checkBackendHealth}
                className="text-xs bg-gray-200 px-2 py-1 rounded hover:bg-gray-300"
              >
                Refresh
              </button>
            </div>
          </div>

          {/* Error Display */}
          {error && (
            <div className="bg-red-50 border border-red-200 p-4 rounded-lg mb-6">
              <div className="text-red-800 font-medium">Error</div>
              <div className="text-red-600 text-sm">{error}</div>
            </div>
          )}

          {/* Action Buttons */}
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-6">
            <button
              className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-3 rounded-lg font-medium disabled:opacity-50 disabled:cursor-not-allowed"
              onClick={handleGenerate}
              disabled={loading}
            >
              {loading ? "..." : "Generate Tests"}
            </button>
            <button
              className="bg-teal-600 hover:bg-teal-700 text-white px-4 py-3 rounded-lg font-medium disabled:opacity-50 disabled:cursor-not-allowed"
              onClick={() => setShowManualForm(!showManualForm)}
              disabled={loading}
            >
              Manual Test
            </button>
            <button
              className="bg-orange-600 hover:bg-orange-700 text-white px-4 py-3 rounded-lg font-medium disabled:opacity-50 disabled:cursor-not-allowed"
              onClick={handleExecute}
              disabled={loading || tests.length === 0}
            >
              {loading ? "..." : "Execute Tests"}
            </button>
            <button
              className="bg-green-600 hover:bg-green-700 text-white px-4 py-3 rounded-lg font-medium disabled:opacity-50 disabled:cursor-not-allowed"
              onClick={handleAnalyze}
              disabled={loading || tests.length === 0}
            >
              {loading ? "..." : "Analyze Tests"}
            </button>
            <button
              className="bg-purple-600 hover:bg-purple-700 text-white px-4 py-3 rounded-lg font-medium disabled:opacity-50 disabled:cursor-not-allowed"
              onClick={handleGetReport}
              disabled={loading || !runId}
            >
              {loading ? "..." : "View Report"}
            </button>
          </div>

          {/* Manual Test Form */}
          {showManualForm && (
            <div className="bg-teal-50 p-6 rounded-lg mb-6">
              <h3 className="text-lg font-semibold text-teal-800 mb-4">Add Manual Test Case</h3>
              
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Title</label>
                  <input
                    type="text"
                    className="w-full p-2 border border-gray-300 rounded-md"
                    placeholder="Test case title"
                    value={manualTest.title}
                    onChange={(e) => setManualTest(prev => ({ ...prev, title: e.target.value }))}
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
                  <textarea
                    className="w-full p-2 border border-gray-300 rounded-md"
                    rows="3"
                    placeholder="What does this test verify?"
                    value={manualTest.description}
                    onChange={(e) => setManualTest(prev => ({ ...prev, description: e.target.value }))}
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Test Steps</label>
                  {manualTest.steps.map((step, index) => (
                    <div key={index} className="flex gap-2 mb-2">
                      <input
                        type="text"
                        className="flex-1 p-2 border border-gray-300 rounded-md"
                        placeholder="Action (e.g., click, wait, type)"
                        value={step.action}
                        onChange={(e) => updateStep(index, 'action', e.target.value)}
                      />
                      <input
                        type="text"
                        className="flex-1 p-2 border border-gray-300 rounded-md"
                        placeholder="Target (e.g., .button, #input)"
                        value={step.target}
                        onChange={(e) => updateStep(index, 'target', e.target.value)}
                      />
                      <input
                        type="text"
                        className="flex-1 p-2 border border-gray-300 rounded-md"
                        placeholder="Value (optional)"
                        value={step.value}
                        onChange={(e) => updateStep(index, 'value', e.target.value)}
                      />
                      <button
                        type="button"
                        className="px-3 py-2 bg-red-500 text-white rounded-md hover:bg-red-600"
                        onClick={() => removeStep(index)}
                        disabled={manualTest.steps.length === 1}
                      >
                        ×
                      </button>
                    </div>
                  ))}
                  <button
                    type="button"
                    className="text-sm bg-gray-200 px-3 py-1 rounded hover:bg-gray-300"
                    onClick={addStep}
                  >
                    + Add Step
                  </button>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Expected Outcome</label>
                  <input
                    type="text"
                    className="w-full p-2 border border-gray-300 rounded-md"
                    placeholder="What should happen when this test passes?"
                    value={manualTest.expected_outcome}
                    onChange={(e) => setManualTest(prev => ({ ...prev, expected_outcome: e.target.value }))}
                  />
                </div>
                
                <div className="flex gap-2">
                  <button
                    type="button"
                    className="bg-teal-600 hover:bg-teal-700 text-white px-4 py-2 rounded-md"
                    onClick={handleAddManualTest}
                    disabled={loading}
                  >
                    {loading ? "Adding..." : "Add Test Case"}
                  </button>
                  <button
                    type="button"
                    className="bg-gray-500 hover:bg-gray-600 text-white px-4 py-2 rounded-md"
                    onClick={() => setShowManualForm(false)}
                  >
                    Cancel
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Loading Indicator */}
          {loading && (
            <div className="text-center py-8">
              <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
              <p className="text-gray-500 mt-2">Processing...</p>
            </div>
          )}

          {/* Results Display */}
          <div className="space-y-6">
            {renderTestSummary(tests)}
            {renderReport(report)}
          </div>

          {/* Footer */}
          <div className="mt-8 pt-6 border-t border-gray-200 text-center text-sm text-gray-500">
            Multi-Agent Game Tester POC • FastAPI + LangChain + Playwright + React
          </div>
        </div>
      </div>
    </div>
  );
}