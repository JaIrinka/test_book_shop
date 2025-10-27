from typing import Optional, Tuple
from starlette.authentication import AuthenticationBackend, AuthCredentials, SimpleUser
from starlette.requests import HTTPConnection
from app.core.security import decode_access_token
from app.db.session import SessionLocal
from app.db.models import User


class JWTAuthBackend(AuthenticationBackend):
    async def authenticate(self, conn: HTTPConnection) -> Optional[Tuple[AuthCredentials, SimpleUser]]:
        auth = conn.headers.get("Authorization")
        if not auth or not auth.lower().startswith("bearer "):
            return None
        token = auth.split(" ", 1)[1].strip()
        email = decode_access_token(token)
        if not email:
            return None

        db = SessionLocal()
        try:
            user = db.query(User).filter_by(email=email).first()
            if not user:
                return None
            conn.state.user = user
            scopes = ["authenticated", user.role]
            return AuthCredentials(scopes), SimpleUser(user.email)
        finally:
            db.close()