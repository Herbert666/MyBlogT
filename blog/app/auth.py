from datetime import datetime, timedelta, timezone
from itsdangerous import URLSafeTimedSerializer
from fastapi import Request, HTTPException, status
from fastapi.responses import RedirectResponse

SECRET_KEY = "change-this-to-a-random-secret-key-in-production"
serializer = URLSafeTimedSerializer(SECRET_KEY, salt="blog-auth")

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"


def create_token(username: str) -> str:
    return serializer.dumps({"username": username})


def verify_token(token: str) -> str | None:
    try:
        data = serializer.loads(token, max_age=86400)
        return data.get("username")
    except Exception:
        return None


async def get_current_admin(request: Request):
    token = request.cookies.get("session")
    if not token:
        raise HTTPException(status_code=303, detail="Not authenticated")
    username = verify_token(token)
    if not username:
        raise HTTPException(status_code=303, detail="Session expired")
    return username
