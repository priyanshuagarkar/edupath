"use client";

import { usePlan, useGeneratePlan } from "@/lib/hooks";
import type { StudyPlan, StudyPlanItem } from "@/lib/schemas";

const PRIORITY_STYLES: Record<string, string> = {
  high: "bg-red-100 text-red-700 border-red-200",
  medium: "bg-yellow-100 text-yellow-700 border-yellow-200",
  low: "bg-green-100 text-green-700 border-green-200",
};

export function PlanTab({ courseId }: { courseId: string }) {
  const { data: plan, isLoading } = usePlan(courseId);
  const generate = useGeneratePlan(courseId);

  if (isLoading) {
    return <div className="text-center py-16 text-gray-400">Loading plan…</div>;
  }

  if (!plan) {
    return (
      <div className="text-center py-16">
        <p className="text-3xl mb-3">🗺️</p>
        <p className="text-sm text-gray-500 mb-2">
          Take a quiz first for a personalised plan, or generate a general overview plan now.
        </p>
        <button
          onClick={() => generate.mutate()}
          disabled={generate.isPending}
          className="mt-4 px-6 py-3 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50"
        >
          {generate.isPending ? "Generating plan…" : "Generate Study Plan"}
        </button>
        {generate.isError && (
          <p className="text-red-500 text-sm mt-3">Failed to generate plan. Please try again.</p>
        )}
      </div>
    );
  }

  const p = plan as StudyPlan;

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="font-semibold text-gray-900">Your Study Plan</h2>
          <p className="text-xs text-gray-400 mt-0.5">
            ~{p.total_estimated_minutes} min total · {p.items.length} topics ·
            Generated {new Date(p.created_at).toLocaleDateString()}
          </p>
        </div>
        <button
          onClick={() => generate.mutate()}
          disabled={generate.isPending}
          className="px-3 py-1.5 text-xs border border-gray-300 rounded-lg text-gray-600 hover:bg-gray-50"
        >
          {generate.isPending ? "Regenerating…" : "Regenerate"}
        </button>
      </div>

      {p.items.map((item: StudyPlanItem, idx: number) => (
        <div key={idx} className="bg-white border border-gray-200 rounded-xl p-5">
          <div className="flex items-start justify-between gap-3 mb-2">
            <h3 className="font-medium text-gray-900">{item.topic}</h3>
            <span className={`shrink-0 text-xs px-2 py-0.5 rounded-full border font-medium ${PRIORITY_STYLES[item.priority]}`}>
              {item.priority}
            </span>
          </div>
          <p className="text-sm text-gray-600 mb-3">{item.summary}</p>
          <div className="flex items-center gap-4 text-xs text-gray-400">
            <span>📖 {item.recommended_reading}</span>
            <span>⏱ {item.estimated_minutes} min</span>
          </div>
        </div>
      ))}
    </div>
  );
}
