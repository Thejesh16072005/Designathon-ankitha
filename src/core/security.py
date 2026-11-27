from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from src.core.config import get_settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
bearer = HTTPBearer(auto_error=False)
DEMO_USERS = {
    "controller": {"password": "controller", "role": "CONTROLLER", "name": "R. Iyer"},
    "maintenance": {"password": "maintenance", "role": "MAINTENANCE", "name": "M. Raman"},
    "passenger": {"password": "passenger", "role": "PASSENGER", "name": "A. Kumar"},
    "admin": {"password": "admin", "role": "ADMIN", "name": "System Admin"},
}


def authenticate(username: str, password: str):
    user = DEMO_USERS.get(username)
    if not user or password != user["password"]:
        return None
    return {"sub": username, "role": user["role"], "name": user["name"]}


def create_access_token(user: dict) -> str:
    settings = get_settings()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
    payload = {**user, "exp": expire}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if not credentials:
        return {"sub": "demo-controller", "role": "CONTROLLER", "name": "Demo Controller"}
    try:
        payload = jwt.decode(credentials.credentials, get_settings().jwt_secret, algorithms=[get_settings().jwt_algorithm])
        return payload
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")


def require_roles(*roles: str):
    def dependency(user: dict = Depends(get_current_user)):
        if user.get("role") not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient role")
        return user
    return dependency
