"use client";

import { useState } from "react";
import Link from "next/link";
import { use } from "react";
import { useCourse } from "@/lib/hooks";
import { OverviewTab } from "@/components/tabs/OverviewTab";
import { QuizTab } from "@/components/tabs/QuizTab";
import { GraphTab } from "@/components/tabs/GraphTab";
import { PlanTab } from "@/components/tabs/PlanTab";
import { AskTab } from "@/components/tabs/AskTab";
import type { Course } from "@/lib/schemas";

const TABS = [
  { id: "overview", label: "Overview", icon: "📋" },
  { id: "quiz", label: "Quiz", icon: "✏️" },
  { id: "graph", label: "Knowledge Graph", icon: "🕸️" },
  { id: "plan", label: "Study Plan", icon: "🗺️" },
  { id: "ask", label: "Ask AI", icon: "💬" },
] as const;

type TabId = (typeof TABS)[number]["id"];

export default function CourseDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const [activeTab, setActiveTab] = useState<TabId>("overview");
  const { data: course, isLoading, isError } = useCourse(id, activeTab === "overview" ? 3000 : undefined);

  if (isLoading) {
    return <div className="p-8 text-center text-gray-400">Loading course…</div>;
  }

  if (isError || !course) {
    return (
      <div className="p-8 text-center">
        <p className="text-red-500 text-sm mb-3">Course not found.</p>
        <Link href="/" className="text-indigo-600 text-sm underline">← Back to courses</Link>
      </div>
    );
  }

  const c = course as Course;

  return (
    <div className="p-8 max-w-3xl mx-auto">
      <div className="mb-6">
        <Link href="/" className="text-xs text-gray-400 hover:text-gray-600 mb-3 inline-block">
          ← My Courses
        </Link>
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-xl font-bold text-gray-900">{c.title}</h1>
            {c.description && <p className="text-sm text-gray-500 mt-0.5">{c.description}</p>}
          </div>
          <span className={`shrink-0 ml-4 px-2.5 py-0.5 rounded-full text-xs font-medium ${
            c.status === "READY" ? "bg-green-100 text-green-700"
            : c.status === "INGESTING" ? "bg-yellow-100 text-yellow-700"
            : "bg-red-100 text-red-700"
          }`}>
            {c.status}
          </span>
        </div>
      </div>

      <div className="flex gap-1 border-b border-gray-200 mb-6 overflow-x-auto">
        {TABS.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex items-center gap-1.5 px-4 py-2.5 text-sm font-medium whitespace-nowrap border-b-2 transition-colors ${
              activeTab === tab.id
                ? "border-indigo-600 text-indigo-700"
                : "border-transparent text-gray-500 hover:text-gray-800 hover:border-gray-300"
            }`}
          >
            <span>{tab.icon}</span>
            {tab.label}
          </button>
        ))}
      </div>

      <div>
        {activeTab === "overview" && <OverviewTab course={c} />}
        {activeTab === "quiz" && <QuizTab courseId={id} />}
        {activeTab === "graph" && <GraphTab courseId={id} />}
        {activeTab === "plan" && <PlanTab courseId={id} />}
        {activeTab === "ask" && <AskTab courseId={id} />}
      </div>
    </div>
  );
}
