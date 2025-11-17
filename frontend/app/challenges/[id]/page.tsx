"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { Prism as SyntaxHighlighter } from "react-syntax-highlighter";
import { vscDarkPlus } from "react-syntax-highlighter/dist/esm/styles/prism";
import { getChallenge, submitPrompt } from "@/lib/api";
import type { Challenge, SubmitResponse } from "@/types";
import TestResults from "@/components/TestResults";

export default function ChallengePage() {
  const params = useParams();
  const challengeId = params.id as string;

  const [challenge, setChallenge] = useState<Challenge | null>(null);
  const [prompt, setPrompt] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<SubmitResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadChallenge() {
      try {
        const data = await getChallenge(challengeId);
        setChallenge(data);
        setLoading(false);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to load challenge");
        setLoading(false);
      }
    }

    loadChallenge();
  }, [challengeId]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!prompt.trim()) {
      setError("Please enter a prompt");
      return;
    }

    setSubmitting(true);
    setError(null);
    setResult(null);

    try {
      const response = await submitPrompt(challengeId, prompt);
      setResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to submit prompt");
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="text-gray-600">Loading challenge...</div>
      </div>
    );
  }

  if (error && !challenge) {
    return (
      <div className="max-w-2xl mx-auto">
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
          <p className="text-red-800">{error}</p>
        </div>
        <Link
          href="/"
          className="text-blue-600 hover:text-blue-700 font-medium"
        >
          ← Back to challenges
        </Link>
      </div>
    );
  }

  if (!challenge) {
    return null;
  }

  return (
    <div className="max-w-4xl mx-auto">
      <Link
        href="/"
        className="inline-block mb-6 text-blue-600 hover:text-blue-700 font-medium"
      >
        ← Back to challenges
      </Link>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mb-6">
        <h1 className="text-3xl font-bold text-gray-900 mb-3">
          {challenge.title}
        </h1>
        <p className="text-gray-700 mb-6">{challenge.description}</p>

        <div className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-3">
            Test Cases
          </h2>
          <div className="space-y-3">
            {challenge.test_cases.map((testCase, index) => (
              <div
                key={index}
                className="bg-gray-50 rounded-lg p-4 border border-gray-200"
              >
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <span className="font-medium text-gray-700">Input:</span>
                    <code className="block mt-1 px-2 py-1 bg-white rounded text-gray-800 border border-gray-200">
                      {testCase.input}
                    </code>
                  </div>
                  <div>
                    <span className="font-medium text-gray-700">Expected Output:</span>
                    <code className="block mt-1 px-2 py-1 bg-white rounded text-gray-800 border border-gray-200">
                      {testCase.expected_output}
                    </code>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="mb-4">
            <label
              htmlFor="prompt"
              className="block text-lg font-semibold text-gray-900 mb-2"
            >
              Your Prompt
            </label>
            <textarea
              id="prompt"
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="Write your prompt here to instruct the LLM to generate code that passes the test cases..."
              className="w-full h-40 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-none"
              disabled={submitting}
            />
          </div>

          {error && (
            <div className="mb-4 bg-red-50 border border-red-200 rounded-lg p-4">
              <p className="text-red-800">{error}</p>
            </div>
          )}

          <button
            type="submit"
            disabled={submitting || !prompt.trim()}
            className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed text-white font-semibold py-3 px-6 rounded-lg transition-colors duration-200"
          >
            {submitting ? "Submitting..." : "Submit Prompt"}
          </button>
        </form>
      </div>

      {result && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="mb-6">
            <h3 className="text-xl font-semibold text-gray-900 mb-2">
              Generated Code
            </h3>
            <SyntaxHighlighter
              language="python"
              style={vscDarkPlus}
              showLineNumbers={true}
              customStyle={{
                borderRadius: "0.5rem",
                fontSize: "0.875rem",
              }}
            >
              {result.generated_code}
            </SyntaxHighlighter>
          </div>

          <TestResults results={result.test_results} />
        </div>
      )}
    </div>
  );
}
