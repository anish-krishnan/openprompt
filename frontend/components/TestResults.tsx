import type { TestResult } from "@/types";

interface TestResultsProps {
  results: TestResult[];
}

export default function TestResults({ results }: TestResultsProps) {
  const passedCount = results.filter((r) => r.passed).length;
  const totalCount = results.length;
  const allPassed = passedCount === totalCount;

  return (
    <div className="mt-8">
      <div className="mb-4">
        <h3 className="text-xl font-semibold text-gray-900 mb-2">
          Test Results
        </h3>
        <p className={`text-sm font-medium ${allPassed ? "text-green-600" : "text-orange-600"}`}>
          {passedCount} / {totalCount} tests passed
        </p>
      </div>

      <div className="space-y-4">
        {results.map((result, index) => (
          <div
            key={index}
            className={`p-4 rounded-lg border ${
              result.passed
                ? "bg-green-50 border-green-200"
                : "bg-red-50 border-red-200"
            }`}
          >
            <div className="flex items-start justify-between mb-2">
              <h4 className="font-semibold text-gray-900">
                Test Case {index + 1}
              </h4>
              <span
                className={`px-3 py-1 rounded-full text-xs font-semibold ${
                  result.passed
                    ? "bg-green-100 text-green-800"
                    : "bg-red-100 text-red-800"
                }`}
              >
                {result.passed ? "✓ Passed" : "✗ Failed"}
              </span>
            </div>

            <div className="space-y-2 text-sm">
              <div>
                <span className="font-medium text-gray-700">Input:</span>
                <code className="ml-2 px-2 py-1 bg-gray-100 rounded text-gray-800">
                  {result.input}
                </code>
              </div>

              <div>
                <span className="font-medium text-gray-700">Expected:</span>
                <code className="ml-2 px-2 py-1 bg-gray-100 rounded text-gray-800">
                  {result.expected}
                </code>
              </div>

              <div>
                <span className="font-medium text-gray-700">Actual:</span>
                <code
                  className={`ml-2 px-2 py-1 rounded ${
                    result.passed
                      ? "bg-green-100 text-green-800"
                      : "bg-red-100 text-red-800"
                  }`}
                >
                  {result.actual || "(no output)"}
                </code>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
