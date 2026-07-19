import axios from "axios";

const BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const client = axios.create({ baseURL: BASE });

// ── Courses ───────────────────────────────────────────────────────────────────

export async function fetchCourses() {
  const { data } = await client.get("/api/v1/courses");
  return data.data ?? [];
}

export async function fetchCourse(courseId: string) {
  const { data } = await client.get(`/api/v1/courses/${courseId}`);
  return data.data;
}

export async function uploadCourse(formData: FormData) {
  const { data } = await client.post("/api/v1/courses/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data.data;
}

export async function deleteCourse(courseId: string) {
  await client.delete(`/api/v1/courses/${courseId}`);
}

// ── Quiz ──────────────────────────────────────────────────────────────────────

export async function generateQuiz(courseId: string, numQuestions = 5) {
  const { data } = await client.get(
    `/api/v1/courses/${courseId}/quiz?num_questions=${numQuestions}`
  );
  return data.data;
}

export async function submitQuiz(
  courseId: string,
  quizId: string,
  answers: { question_id: string; answer: string }[]
) {
  const { data } = await client.post(
    `/api/v1/courses/${courseId}/quiz/${quizId}/submit`,
    { answers }
  );
  return data.data;
}

// ── Knowledge Graph ───────────────────────────────────────────────────────────

export async function fetchGraph(courseId: string) {
  const { data } = await client.get(`/api/v1/graph/${courseId}`);
  return data.data;
}

export async function fetchTopics(courseId: string) {
  const { data } = await client.get(`/api/v1/graph/${courseId}/topics`);
  return data.data ?? [];
}

// ── Study Plan ────────────────────────────────────────────────────────────────

export async function fetchPlan(courseId: string) {
  const { data } = await client.get(`/api/v1/plans/${courseId}`);
  return data.data;
}

export async function generatePlan(courseId: string) {
  const { data } = await client.post(`/api/v1/plans/${courseId}`);
  return data.data;
}

// ── Ask ───────────────────────────────────────────────────────────────────────

export async function askQuestion(courseId: string, question: string) {
  const { data } = await client.post("/api/v1/ask", { course_id: courseId, question });
  return data.data;
}
