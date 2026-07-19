from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)
bearer_scheme = HTTPBearer(auto_error=False)


class UserContext:
    def __init__(self, learner_id: str, email: str, roles: list[str]) -> None:
        self.learner_id = learner_id
        self.email = email
        self.roles = roles


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> UserContext:
    if settings.is_development:
        return UserContext(
            learner_id="dev-learner-001",
            email="dev@edupath.local",
            roles=["learner"],
        )

    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token",
        )

    # Full Cognito JWT validation wired in Milestone 5
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication not yet configured for this environment",
    )
