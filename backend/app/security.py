import os
import json
import hmac
import base64
import hashlib
import secrets
from datetime import datetime, timedelta, timezone

SECRET_KEY = os.getenv("SECRET_KEY", "local-development-secret-change-before-deploy").encode("utf-8")
ACCESS_TOKEN_MINUTES = int(os.getenv("ACCESS_TOKEN_MINUTES", "720"))
PBKDF2_ITERATIONS = 310_000

def _b64encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")

def _b64decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${_b64encode(salt)}${_b64encode(digest)}"

def verify_password(password: str, encoded: str) -> bool:
    try:
        scheme, iterations, salt, expected = encoded.split("$", 3)
        if scheme != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), _b64decode(salt), int(iterations))
        return hmac.compare_digest(_b64encode(digest), expected)
    except (ValueError, TypeError):
        return False

def create_access_token(user_id: int) -> str:
    header = _b64encode(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
    expires = int((datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_MINUTES)).timestamp())
    payload = _b64encode(json.dumps({"sub": str(user_id), "exp": expires}, separators=(",", ":")).encode())
    signing_input = f"{header}.{payload}".encode("ascii")
    signature = hmac.new(SECRET_KEY, signing_input, hashlib.sha256).digest()
    return f"{header}.{payload}.{_b64encode(signature)}"

def decode_access_token(token: str) -> int | None:
    try:
        header, payload, signature = token.split(".")
        signing_input = f"{header}.{payload}".encode("ascii")
        expected = hmac.new(SECRET_KEY, signing_input, hashlib.sha256).digest()
        if not hmac.compare_digest(expected, _b64decode(signature)):
            return None
        token_header = json.loads(_b64decode(header))
        if token_header.get("alg") != "HS256" or token_header.get("typ") != "JWT":
            return None
        claims = json.loads(_b64decode(payload))
        if int(claims.get("exp", 0)) <= int(datetime.now(timezone.utc).timestamp()):
            return None
        return int(claims.get("sub"))
    except (ValueError, TypeError, KeyError, json.JSONDecodeError):
        return None
