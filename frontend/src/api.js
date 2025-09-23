import axios from "axios";

const API = axios.create({
  baseURL: "/api", // proxied to FastAPI
});

// Generate test cases
export const generateTests = async (count = 5) => {
  try {
    // Hardcoded game_url for demo; can be parameterized
  const response = await API.post("/generate-tests", { count });
    return response.data;
  } catch (error) {
    console.error("Error generating tests:", error);
    throw error;
  }
};

// Analyze test cases
export const analyzeTests = async (testcases) => {
  try {
    const response = await API.post("/analyze", { testcases });
    return response.data;
  } catch (error) {
    console.error("Error analyzing tests:", error);
    throw error;
  }
};

// Get report
export const getReport = async (runId) => {
  try {
    const response = await API.get(`/report/${runId}`);
    return response.data;
  } catch (error) {
    console.error("Error getting report:", error);
    throw error;
  }
};

// Execute tests
export const executeTests = async (testcases) => {
  try {
    const response = await API.post("/execute", { testcases });
    return response.data;
  } catch (error) {
    console.error("Error executing tests:", error);
    throw error;
  }
};

// Get health check
export const healthCheck = async () => {
  try {
    const response = await API.get("/");
    return response.data;
  } catch (error) {
    console.error("Error checking health:", error);
    throw error;
  }
};

// Add manual test case
export const addManualTest = async (testcase) => {
  try {
    const response = await API.post("/manual-test", testcase);
    return response.data;
  } catch (error) {
    console.error("Error adding manual test:", error);
    throw error;
  }
};

// Get all test cases (AI + manual)
export const getAllTests = async () => {
  try {
    const response = await API.get("/all-tests");
    return response.data;
  } catch (error) {
    console.error("Error getting all tests:", error);
    throw error;
  }
};