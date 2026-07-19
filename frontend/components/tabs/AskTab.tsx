"use client";

import { useState } from "react";
import { useAsk } from "@/lib/hooks";
import type { AskResponse } from "@/lib/schemas";

interface Message {
  role: "user" | "assistant";
  content: string;
  sources?: string[];
}

export function AskTab({ courseId }: { courseId: string }) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [showSources, setShowSources] = useState<number | null>(null);
  const ask = useAsk(courseId);

  function handleSend() {
    const q = input.trim();
    if (!q) return;
    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: q }]);

    ask.mutate(q, {
      onSuccess: (data: AskResponse) => {
        setMessages((prev) => [
          ...prev,
          { role: "assistant", content: data.answer, sources: data.sources },
        ]);
      },
      onError: () => {
        setMessages((prev) => [
          ...prev,
          { role: "assistant", content: "Sorry, I couldn't answer that right now. Please try again." },
        ]);
      },
    });
  }

  return (
    <div className="flex flex-col h-[560px]">
      <div className="flex-1 overflow-y-auto space-y-4 pb-4">
        {messages.length === 0 && (
          <div className="text-center py-12 text-gray-400">
            <p className="text-3xl mb-3">💬</p>
            <p className="text-sm">Ask anything about this course.</p>
            <div className="mt-4 flex flex-wrap gap-2 justify-center">
              {["What are the main topics?", "Summarise chapter 1", "Explain the key concepts"].map((q) => (
                <button
                  key={q}
                  onClick={() => { setInput(q); }}
                  className="px-3 py-1.5 text-xs border border-gray-300 rounded-full text-gray-600 hover:bg-gray-50"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg, idx) => (
          <div key={idx} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
            <div className={`max-w-[85%] ${msg.role === "user" ? "order-2" : "order-1"}`}>
              <div
                className={`px-4 py-3 rounded-2xl text-sm leading-relaxed ${
                  msg.role === "user"
                    ? "bg-indigo-600 text-white rounded-tr-sm"
                    : "bg-white border border-gray-200 text-gray-800 rounded-tl-sm"
                }`}
              >
                {msg.content}
              </div>
              {msg.sources && msg.sources.length > 0 && (
                <div className="mt-1">
                  <button
                    onClick={() => setShowSources(showSources === idx ? null : idx)}
                    className="text-xs text-indigo-500 hover:underline ml-2"
                  >
                    {showSources === idx ? "Hide sources" : `${msg.sources.length} sources`}
                  </button>
                  {showSources === idx && (
                    <div className="mt-2 space-y-2">
                      {msg.sources.map((src, si) => (
                        <div key={si} className="text-xs bg-gray-50 border border-gray-200 rounded-lg px-3 py-2 text-gray-600 line-clamp-3">
                          {src}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}

        {ask.isPending && (
          <div className="flex justify-start">
            <div className="bg-white border border-gray-200 rounded-2xl rounded-tl-sm px-4 py-3">
              <span className="inline-flex gap-1">
                <span className="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
                <span className="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
                <span className="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
              </span>
            </div>
          </div>
        )}
      </div>

      <div className="flex gap-2 pt-3 border-t border-gray-200">
        <input
          className="flex-1 border border-gray-300 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          placeholder="Ask a question about this course…"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); handleSend(); } }}
          disabled={ask.isPending}
        />
        <button
          onClick={handleSend}
          disabled={ask.isPending || !input.trim()}
          className="px-4 py-2.5 bg-indigo-600 text-white text-sm font-medium rounded-xl hover:bg-indigo-700 disabled:opacity-50"
        >
          Send
        </button>
      </div>
    </div>
  );
}
