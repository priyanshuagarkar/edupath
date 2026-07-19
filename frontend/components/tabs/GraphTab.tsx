"use client";

import { useGraph } from "@/lib/hooks";
import type { KnowledgeGraph, TopicCluster } from "@/lib/schemas";

const CLUSTER_COLORS = [
  "bg-indigo-100 text-indigo-800",
  "bg-purple-100 text-purple-800",
  "bg-teal-100 text-teal-800",
  "bg-orange-100 text-orange-800",
  "bg-pink-100 text-pink-800",
  "bg-green-100 text-green-800",
  "bg-yellow-100 text-yellow-800",
  "bg-blue-100 text-blue-800",
];

export function GraphTab({ courseId }: { courseId: string }) {
  const { data: graph, isLoading, isError } = useGraph(courseId);

  if (isLoading) {
    return (
      <div className="text-center py-16 text-gray-400">
        <p className="text-2xl mb-3">🕸️</p>
        <p className="text-sm">Building knowledge graph… this may take a moment.</p>
      </div>
    );
  }

  if (isError) {
    return <p className="text-center py-16 text-red-500 text-sm">Failed to load knowledge graph.</p>;
  }

  if (!graph) return null;

  const kg = graph as KnowledgeGraph;

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-3 gap-4">
        <Stat label="Concepts" value={kg.total_concepts} />
        <Stat label="Connections" value={kg.total_edges} />
        <Stat label="Topic Clusters" value={kg.topics.length} />
      </div>

      <div className="bg-white border border-gray-200 rounded-xl p-5">
        <h3 className="font-semibold mb-4">Topic Clusters</h3>
        <div className="space-y-4">
          {kg.topics.map((topic: TopicCluster) => {
            const colorClass = CLUSTER_COLORS[topic.cluster_id % CLUSTER_COLORS.length];
            return (
              <div key={topic.cluster_id}>
                <div className="flex items-center gap-2 mb-2">
                  <span className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${colorClass}`}>
                    {topic.label}
                  </span>
                  <span className="text-xs text-gray-400">{topic.concepts.length} concepts</span>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {topic.concepts.slice(0, 12).map((concept) => (
                    <span
                      key={concept}
                      className="px-2 py-0.5 bg-gray-100 text-gray-600 text-xs rounded-full"
                    >
                      {concept}
                    </span>
                  ))}
                  {topic.concepts.length > 12 && (
                    <span className="px-2 py-0.5 text-gray-400 text-xs">
                      +{topic.concepts.length - 12} more
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      <div className="bg-white border border-gray-200 rounded-xl p-5">
        <h3 className="font-semibold mb-4">Top Concepts by Frequency</h3>
        <div className="space-y-2">
          {[...kg.nodes]
            .sort((a, b) => b.frequency - a.frequency)
            .slice(0, 15)
            .map((node) => {
              const colorClass = CLUSTER_COLORS[node.cluster_id % CLUSTER_COLORS.length];
              const maxFreq = kg.nodes[0]?.frequency || 1;
              const pct = Math.max(10, (node.frequency / maxFreq) * 100);
              return (
                <div key={node.id} className="flex items-center gap-3">
                  <span className="text-sm text-gray-700 w-40 truncate">{node.label}</span>
                  <div className="flex-1 h-2 bg-gray-100 rounded-full overflow-hidden">
                    <div className="h-full bg-indigo-400 rounded-full" style={{ width: `${pct}%` }} />
                  </div>
                  <span className="text-xs text-gray-400 w-6 text-right">{node.frequency}</span>
                  <span className={`text-xs px-1.5 py-0.5 rounded ${colorClass}`}>{node.cluster_id}</span>
                </div>
              );
            })}
        </div>
      </div>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: number }) {
  return (
    <div className="bg-white border border-gray-200 rounded-xl p-4 text-center">
      <p className="text-2xl font-bold text-indigo-600">{value}</p>
      <p className="text-xs text-gray-500 mt-0.5">{label}</p>
    </div>
  );
}
