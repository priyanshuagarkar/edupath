from typing import Any


class EduPathError(Exception):
    """Base exception for all EduPath domain errors."""

    def __init__(self, message: str, details: Any = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details


class CourseNotFoundError(EduPathError):
    pass


class CourseIngestionError(EduPathError):
    pass


class LearnerNotFoundError(EduPathError):
    pass


class QuizNotFoundError(EduPathError):
    pass


class PlanNotFoundError(EduPathError):
    pass


class InvalidFileTypeError(EduPathError):
    pass


class FileTooLargeError(EduPathError):
    pass


class QuizGenerationError(EduPathError):
    pass


class KnowledgeGraphError(EduPathError):
    pass


class FAISSIndexError(EduPathError):
    pass


class LLMError(EduPathError):
    pass


class AuthenticationError(EduPathError):
    pass


class AuthorizationError(EduPathError):
    pass


class RateLimitError(EduPathError):
    pass


class ValidationError(EduPathError):
    pass
