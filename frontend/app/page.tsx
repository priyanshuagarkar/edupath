"use client";

import { useState } from "react";
import Link from "next/link";
import { useCourses, useDeleteCourse } from "@/lib/hooks";
import { UploadModal } from "@/components/UploadModal";
import type { Course } from "@/lib/schemas";

const STATUS_COLORS: Record<string, string> = {
  READY: "bg-green-100 text-green-700",
  INGESTING: "bg-yellow-100 text-yellow-700",
  FAILED: "bg-red-100 text-red-700",
};

export default function DashboardPage() {
  const { data: courses = [], isLoading, isError, refetch } = useCourses();
  const { mutate: deleteCourse } = useDeleteCourse();
  const [showUpload, setShowUpload] = useState(false);

  return (
    <div className="p-8 max-w-4xl mx-auto">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">My Courses</h1>
          <p className="text-sm text-gray-500 mt-1">Upload a PDF to get started with AI-powered learning</p>
        </div>
        <button
          onClick={() => setShowUpload(true)}
          className="flex items-center gap-2 px-4 py-2 bg-indigo-600 text-white text-sm font-medium rounded-lg hover:bg-indigo-700 transition-colors"
        >
          <span>+</span> Upload Course
        </button>
      </div>

      {isLoading && (
        <div className="text-center py-20 text-gray-400">Loading courses…</div>
      )}

      {isError && (
        <div className="text-center py-20 text-red-500">
          Failed to load courses.{" "}
          <button onClick={() => refetch()} className="underline">Retry</button>
        </div>
      )}

      {!isLoading && !isError && (courses as Course[]).length === 0 && (
        <div className="text-center py-20 border-2 border-dashed border-gray-200 rounded-2xl">
          <p className="text-4xl mb-3">📖</p>
          <p className="text-gray-500 text-sm">No courses yet. Upload a PDF to begin.</p>
          <button
            onClick={() => setShowUpload(true)}
            className="mt-4 px-4 py-2 bg-indigo-600 text-white text-sm rounded-lg hover:bg-indigo-700"
          >
            Upload your first course
          </button>
        </div>
      )}

      <div className="grid gap-4">
        {(courses as Course[]).map((course) => (
          <div
            key={course.course_id}
            className="bg-white border border-gray-200 rounded-xl p-5 flex items-start justify-between hover:shadow-sm transition-shadow"
          >
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-3 mb-1">
                <span
                  className={`inline-block px-2 py-0.5 text-xs font-medium rounded-full ${STATUS_COLORS[course.status] ?? "bg-gray-100 text-gray-600"}`}
                >
                  {course.status === "INGESTING" ? "⏳ Processing" : course.status === "READY" ? "✓ Ready" : "✗ Failed"}
                </span>
                <span className="text-xs text-gray-400">
                  {new Date(course.created_at).toLocaleDateString()}
                </span>
              </div>
              <h2 className="font-semibold text-gray-900 truncate">{course.title}</h2>
              {course.description && (
                <p className="text-sm text-gray-500 mt-0.5 truncate">{course.description}</p>
              )}
              {course.summary && (
                <p className="text-xs text-gray-400 mt-2 line-clamp-2">{course.summary}</p>
              )}
            </div>
            <div className="flex items-center gap-2 ml-4 shrink-0">
              {course.status === "READY" && (
                <Link
                  href={`/courses/${course.course_id}`}
                  className="px-3 py-1.5 text-xs font-medium bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
                >
                  Open
                </Link>
              )}
              <button
                onClick={() => {
                  if (confirm(`Delete "${course.title}"?`)) deleteCourse(course.course_id);
                }}
                className="px-3 py-1.5 text-xs font-medium text-red-500 border border-red-200 rounded-lg hover:bg-red-50"
              >
                Delete
              </button>
            </div>
          </div>
        ))}
      </div>

      {showUpload && <UploadModal onClose={() => { setShowUpload(false); refetch(); }} />}
    </div>
  );
}
