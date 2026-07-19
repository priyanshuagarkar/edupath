import random
from collections import defaultdict

from app.core.exceptions import CourseNotFoundError, QuizNotFoundError
from app.core.logging import get_logger
from app.repositories.course_repository import CourseRepository
from app.repositories.document_repository import DocumentRepository
from app.repositories.quiz_repository import QuizRepository
from app.schemas.course import CourseStatus
from app.schemas.quiz import QuizResponse, QuizQuestion, QuizResult, TopicScore
from ai.rag.chunker import build_chunks
from ai.models.quiz_generator import generate_questions

logger = get_logger(__name__)


class QuizService:
    def __init__(self) -> None:
        self._course_repo = CourseRepository()
        self._doc_repo = DocumentRepository()
        self._quiz_repo = QuizRepository()

    def generate(self, course_id: str, learner_id: str, num_questions: int = 5) -> QuizResponse:
        course = self._course_repo.get_by_id(course_id)
        if not course:
            raise CourseNotFoundError(f"Course {course_id} not found")

        if course.get("status") != CourseStatus.READY.value:
            raise CourseNotFoundError(f"Course {course_id} is not ready for quiz generation")

        # Download original PDF and rebuild chunks
        pdf_s3_key = course["pdf_s3_key"]
        pdf_bytes = self._doc_repo.download_pdf(pdf_s3_key)
        chunks = build_chunks(pdf_bytes)

        raw_questions = generate_questions(chunks, num_questions=num_questions)

        # Shuffle options so correct answer isn't always first
        shuffled: list[dict] = []
        for q in raw_questions:
            options = q["options"][:]
            correct_text = options[int(q["correct_answer"])]
            random.shuffle(options)
            new_correct_index = str(options.index(correct_text))
            shuffled.append({**q, "options": options, "correct_answer": new_correct_index})

        quiz_item = self._quiz_repo.create(course_id, learner_id, shuffled)

        questions = [QuizQuestion(**q) for q in shuffled]
        return QuizResponse(
            quiz_id=quiz_item["quiz_id"],
            course_id=course_id,
            learner_id=learner_id,
            questions=questions,
            total_questions=len(questions),
        )

    def submit(
        self, course_id: str, quiz_id: str, learner_id: str, answers: list[dict]
    ) -> QuizResult:
        quiz = self._quiz_repo.get(course_id, quiz_id)

        if quiz.get("submitted"):
            raise QuizNotFoundError(f"Quiz {quiz_id} already submitted")

        questions: list[dict] = quiz["questions"]
        answer_map = {a["question_id"]: a["answer"] for a in answers}

        correct_count = 0
        topic_buckets: dict[str, dict] = defaultdict(lambda: {"correct": 0, "total": 0})

        for q in questions:
            qid = q["question_id"]
            topic = q.get("topic", "General")
            topic_buckets[topic]["total"] += 1

            if answer_map.get(qid) == q["correct_answer"]:
                correct_count += 1
                topic_buckets[topic]["correct"] += 1

        total = len(questions)
        score_pct = (correct_count / total * 100) if total > 0 else 0.0

        topic_scores_raw = [
            {
                "topic": topic,
                "correct": data["correct"],
                "total": data["total"],
                "score_pct": round(data["correct"] / data["total"] * 100, 1) if data["total"] > 0 else 0.0,
            }
            for topic, data in topic_buckets.items()
        ]

        gaps = [ts["topic"] for ts in topic_scores_raw if ts["score_pct"] < 60.0]

        self._quiz_repo.save_result(
            course_id=course_id,
            quiz_id=quiz_id,
            score_pct=score_pct,
            correct_count=correct_count,
            topic_scores=topic_scores_raw,
            gaps=gaps,
        )

        updated = self._quiz_repo.get(course_id, quiz_id)

        logger.info(
            "quiz_submitted",
            quiz_id=quiz_id,
            course_id=course_id,
            score_pct=round(score_pct, 2),
            gaps=gaps,
        )

        return QuizResult(
            quiz_id=quiz_id,
            course_id=course_id,
            score_pct=round(score_pct, 2),
            correct_count=correct_count,
            total_count=total,
            topic_scores=[TopicScore(**ts) for ts in topic_scores_raw],
            gaps=gaps,
            submitted_at=updated["submitted_at"],
        )
