"use client";

import { useState } from "react";
import { useGenerateQuiz, useSubmitQuiz } from "@/lib/hooks";
import type { QuizQuestion, QuizResponse, QuizResult } from "@/lib/schemas";

export function QuizTab({ courseId }: { courseId: string }) {
  const [quiz, setQuiz] = useState<QuizResponse | null>(null);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [result, setResult] = useState<QuizResult | null>(null);

  const generate = useGenerateQuiz(courseId);
  const submit = useSubmitQuiz(courseId);

  function handleGenerate() {
    generate.mutate(5, {
      onSuccess: (data) => {
        setQuiz(data);
        setAnswers({});
        setResult(null);
      },
    });
  }

  function handleSubmit() {
    if (!quiz) return;
    const answerList = quiz.questions.map((q: QuizQuestion) => ({
      question_id: q.question_id,
      answer: answers[q.question_id] ?? "-1",
    }));
    submit.mutate(
      { quizId: quiz.quiz_id, answers: answerList },
      { onSuccess: (data) => setResult(data) }
    );
  }

  const allAnswered = quiz?.questions.every((q: QuizQuestion) => answers[q.question_id]);

  if (result) {
    return (
      <div className="space-y-4">
        <div className={`rounded-xl p-6 text-center ${result.score_pct >= 70 ? "bg-green-50 border border-green-200" : "bg-orange-50 border border-orange-200"}`}>
          <p className="text-4xl font-bold mb-1">{result.score_pct.toFixed(0)}%</p>
          <p className="text-sm text-gray-600">{result.correct_count} / {result.total_count} correct</p>
          {result.score_pct >= 70
            ? <p className="text-green-700 font-medium mt-2">Great work!</p>
            : <p className="text-orange-700 font-medium mt-2">Keep practising!</p>
          }
        </div>

        {result.gaps.length > 0 && (
          <div className="bg-white border border-gray-200 rounded-xl p-5">
            <h3 className="font-semibold mb-2">Knowledge Gaps</h3>
            <div className="flex flex-wrap gap-2">
              {result.gaps.map((gap: string) => (
                <span key={gap} className="px-3 py-1 bg-orange-100 text-orange-700 text-xs rounded-full">{gap}</span>
              ))}
            </div>
          </div>
        )}

        <div className="bg-white border border-gray-200 rounded-xl p-5">
          <h3 className="font-semibold mb-3">Topic Scores</h3>
          <div className="space-y-2">
            {result.topic_scores.map((ts) => (
              <div key={ts.topic} className="flex items-center gap-3">
                <span className="text-sm text-gray-600 w-32 truncate">{ts.topic}</span>
                <div className="flex-1 h-2 bg-gray-100 rounded-full overflow-hidden">
                  <div
                    className={`h-full rounded-full ${ts.score_pct >= 70 ? "bg-green-500" : ts.score_pct >= 40 ? "bg-yellow-400" : "bg-red-400"}`}
                    style={{ width: `${ts.score_pct}%` }}
                  />
                </div>
                <span className="text-xs text-gray-500 w-10 text-right">{ts.score_pct.toFixed(0)}%</span>
              </div>
            ))}
          </div>
        </div>

        <button
          onClick={handleGenerate}
          className="w-full py-2 border border-indigo-300 text-indigo-700 text-sm font-medium rounded-lg hover:bg-indigo-50"
        >
          Retake Quiz
        </button>
      </div>
    );
  }

  if (!quiz) {
    return (
      <div className="text-center py-16">
        <p className="text-gray-500 text-sm mb-6">Test your knowledge with an AI-generated quiz.</p>
        <button
          onClick={handleGenerate}
          disabled={generate.isPending}
          className="px-6 py-3 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50"
        >
          {generate.isPending ? "Generating quiz…" : "Generate Quiz (5 questions)"}
        </button>
        {generate.isError && (
          <p className="text-red-500 text-sm mt-3">Failed to generate quiz. Please try again.</p>
        )}
      </div>
    );
  }

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <h2 className="font-semibold text-gray-900">{quiz.total_questions} Questions</h2>
        <span className="text-xs text-gray-400">{Object.keys(answers).length} / {quiz.total_questions} answered</span>
      </div>

      {quiz.questions.map((q: QuizQuestion, idx: number) => (
        <div key={q.question_id} className="bg-white border border-gray-200 rounded-xl p-5">
          <p className="text-sm font-medium text-gray-900 mb-3">
            <span className="text-indigo-600 mr-2">{idx + 1}.</span>
            {q.question}
          </p>
          <div className="grid gap-2">
            {q.options.map((opt, i) => {
              const key = String(i);
              const selected = answers[q.question_id] === key;
              return (
                <button
                  key={i}
                  onClick={() => setAnswers((prev) => ({ ...prev, [q.question_id]: key }))}
                  className={`w-full text-left text-sm px-4 py-2.5 rounded-lg border transition-colors ${
                    selected
                      ? "border-indigo-500 bg-indigo-50 text-indigo-800"
                      : "border-gray-200 text-gray-700 hover:border-indigo-300 hover:bg-gray-50"
                  }`}
                >
                  <span className="font-medium mr-2 text-gray-400">{["A","B","C","D"][i]}.</span>
                  {opt}
                </button>
              );
            })}
          </div>
        </div>
      ))}

      <button
        onClick={handleSubmit}
        disabled={!allAnswered || submit.isPending}
        className="w-full py-3 bg-indigo-600 text-white text-sm font-medium rounded-xl hover:bg-indigo-700 disabled:opacity-50"
      >
        {submit.isPending ? "Submitting…" : "Submit Answers"}
      </button>
    </div>
  );
}
