/**
 * Type definitions matching the backend Pydantic models
 */

export interface TestCase {
  input: string;
  expected_output: string;
}

export interface Challenge {
  id: string;
  title: string;
  description: string;
  test_cases: TestCase[];
}

export interface ChallengeListItem {
  id: string;
  title: string;
}

export interface SubmitRequest {
  prompt: string;
}

export interface TestResult {
  input: string;
  expected: string;
  actual: string;
  passed: boolean;
}

export interface SubmitResponse {
  generated_code: string;
  test_results: TestResult[];
}
