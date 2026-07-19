import { z } from "zod";

// ── Shared ─────────────────────────────────────────────────────────────────────

export const ResponseEnvelope = <T extends z.ZodTypeAny>(dataSchema: T) =>
  z.object({
    success: z.boolean(),
    data: dataSchema.nullable().optional(),
    message: z.string().optional(),
    errors: z.array(z.string()).optional(),
  });

// ── Course ─────────────────────────────────────────────────────────────────────

export const CourseStatusSchema = z.enum(["INGESTING", "READY", "FAILED"]);

export const CourseSchema = z.object({
  course_id: z.string(),
  learner_id: z.string(),
  title: z.string(),
  description: z.string().optional(),
  status: CourseStatusSchema,
  pdf_s3_key: z.string().optional(),
  summary: z.string().optional(),
  chunk_count: z.number().optional(),
  created_at: z.string(),
  updated_at: z.string().optional(),
});

export const CourseUploadResponseSchema = z.object({
  course_id: z.string(),
  status: CourseStatusSchema,
});

export type Course = z.infer<typeof CourseSchema>;
export type CourseStatus = z.infer<typeof CourseStatusSchema>;

// ── Quiz ───────────────────────────────────────────────────────────────────────

export const QuizQuestionSchema = z.object({
  question_id: z.string(),
  question: z.string(),
  options: z.array(z.string()),
  correct_answer: z.string(),
  topic: z.string().optional(),
});

export const QuizResponseSchema = z.object({
  quiz_id: z.string(),
  course_id: z.string(),
  learner_id: z.string(),
  questions: z.array(QuizQuestionSchema),
  total_questions: z.number(),
});

export const TopicScoreSchema = z.object({
  topic: z.string(),
  correct: z.number(),
  total: z.number(),
  score_pct: z.number(),
});

export const QuizResultSchema = z.object({
  quiz_id: z.string(),
  course_id: z.string(),
  score_pct: z.number(),
  correct_count: z.number(),
  total_count: z.number(),
  topic_scores: z.array(TopicScoreSchema),
  gaps: z.array(z.string()),
  submitted_at: z.string(),
});

export type QuizQuestion = z.infer<typeof QuizQuestionSchema>;
export type QuizResponse = z.infer<typeof QuizResponseSchema>;
export type QuizResult = z.infer<typeof QuizResultSchema>;

// ── Knowledge Graph ────────────────────────────────────────────────────────────

export const GraphNodeSchema = z.object({
  id: z.string(),
  label: z.string(),
  frequency: z.number(),
  cluster_id: z.number(),
});

export const GraphEdgeSchema = z.object({
  source: z.string(),
  target: z.string(),
  weight: z.number(),
});

export const TopicClusterSchema = z.object({
  cluster_id: z.number(),
  label: z.string(),
  concepts: z.array(z.string()),
});

export const KnowledgeGraphSchema = z.object({
  course_id: z.string(),
  nodes: z.array(GraphNodeSchema),
  edges: z.array(GraphEdgeSchema),
  topics: z.array(TopicClusterSchema),
  total_concepts: z.number(),
  total_edges: z.number(),
});

export type KnowledgeGraph = z.infer<typeof KnowledgeGraphSchema>;
export type TopicCluster = z.infer<typeof TopicClusterSchema>;

// ── Study Plan ─────────────────────────────────────────────────────────────────

export const StudyPlanItemSchema = z.object({
  topic: z.string(),
  summary: z.string(),
  recommended_reading: z.string(),
  estimated_minutes: z.number(),
  priority: z.enum(["high", "medium", "low"]),
});

export const StudyPlanSchema = z.object({
  plan_id: z.string(),
  course_id: z.string(),
  learner_id: z.string(),
  items: z.array(StudyPlanItemSchema),
  total_estimated_minutes: z.number(),
  created_at: z.string(),
});

export type StudyPlanItem = z.infer<typeof StudyPlanItemSchema>;
export type StudyPlan = z.infer<typeof StudyPlanSchema>;

// ── Ask ────────────────────────────────────────────────────────────────────────

export const AskResponseSchema = z.object({
  answer: z.string(),
  sources: z.array(z.string()),
  course_id: z.string(),
});

export type AskResponse = z.infer<typeof AskResponseSchema>;
