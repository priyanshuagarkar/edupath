"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import * as api from "./api";

// ── Courses ───────────────────────────────────────────────────────────────────

export function useCourses() {
  return useQuery({ queryKey: ["courses"], queryFn: api.fetchCourses });
}

export function useCourse(courseId: string, refetchInterval?: number) {
  return useQuery({
    queryKey: ["course", courseId],
    queryFn: () => api.fetchCourse(courseId),
    enabled: !!courseId,
    refetchInterval,
  });
}

export function useUploadCourse() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (formData: FormData) => api.uploadCourse(formData),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["courses"] }),
  });
}

export function useDeleteCourse() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (courseId: string) => api.deleteCourse(courseId),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["courses"] }),
  });
}

// ── Quiz ──────────────────────────────────────────────────────────────────────

export function useGenerateQuiz(courseId: string) {
  return useMutation({
    mutationFn: (numQuestions?: number) => api.generateQuiz(courseId, numQuestions),
  });
}

export function useSubmitQuiz(courseId: string) {
  return useMutation({
    mutationFn: ({ quizId, answers }: { quizId: string; answers: { question_id: string; answer: string }[] }) =>
      api.submitQuiz(courseId, quizId, answers),
  });
}

// ── Knowledge Graph ───────────────────────────────────────────────────────────

export function useGraph(courseId: string) {
  return useQuery({
    queryKey: ["graph", courseId],
    queryFn: () => api.fetchGraph(courseId),
    enabled: !!courseId,
  });
}

export function useTopics(courseId: string) {
  return useQuery({
    queryKey: ["topics", courseId],
    queryFn: () => api.fetchTopics(courseId),
    enabled: !!courseId,
  });
}

// ── Study Plan ────────────────────────────────────────────────────────────────

export function usePlan(courseId: string) {
  return useQuery({
    queryKey: ["plan", courseId],
    queryFn: () => api.fetchPlan(courseId),
    enabled: !!courseId,
  });
}

export function useGeneratePlan(courseId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.generatePlan(courseId),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["plan", courseId] }),
  });
}

// ── Ask ───────────────────────────────────────────────────────────────────────

export function useAsk(courseId: string) {
  return useMutation({
    mutationFn: (question: string) => api.askQuestion(courseId, question),
  });
}
