import type { Course } from "@/lib/schemas";

export function OverviewTab({ course }: { course: Course }) {
  return (
    <div className="space-y-6">
      <div className="bg-white border border-gray-200 rounded-xl p-6">
        <h2 className="text-lg font-semibold mb-1">{course.title}</h2>
        {course.description && (
          <p className="text-sm text-gray-500 mb-4">{course.description}</p>
        )}
        <div className="flex gap-6 text-sm text-gray-600">
          {course.chunk_count !== undefined && (
            <span>📄 {course.chunk_count} text chunks</span>
          )}
          <span>📅 Uploaded {new Date(course.created_at).toLocaleDateString()}</span>
        </div>
      </div>

      {course.summary && (
        <div className="bg-white border border-gray-200 rounded-xl p-6">
          <h3 className="font-semibold text-gray-900 mb-3">AI Summary</h3>
          <p className="text-sm text-gray-700 leading-relaxed">{course.summary}</p>
        </div>
      )}

      <div className="bg-indigo-50 border border-indigo-100 rounded-xl p-5">
        <p className="text-sm text-indigo-800 font-medium mb-1">Get started</p>
        <p className="text-sm text-indigo-700">
          Use the tabs above to take a quiz, explore the knowledge graph, generate your study plan,
          or ask questions about this course.
        </p>
      </div>
    </div>
  );
}
