from pydantic import BaseModel, Field


class QuizQuestion(BaseModel):
    question_id: str
    question: str
    options: list[str]          # 4 options (A/B/C/D)
    correct_answer: str         # index "0"–"3"
    topic: str = ""
    source_chunk: str = ""


class QuizResponse(BaseModel):
    quiz_id: str
    course_id: str
    learner_id: str
    questions: list[QuizQuestion]
    total_questions: int


class QuizAnswer(BaseModel):
    question_id: str
    answer: str                 # index "0"–"3"


class QuizSubmission(BaseModel):
    answers: list[QuizAnswer] = Field(min_length=1)


class TopicScore(BaseModel):
    topic: str
    correct: int
    total: int
    score_pct: float


class QuizResult(BaseModel):
    quiz_id: str
    course_id: str
    score_pct: float
    correct_count: int
    total_count: int
    topic_scores: list[TopicScore]
    gaps: list[str]             # topics where score < 60%
    submitted_at: str
