from datetime import datetime, UTC, timedelta
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHashError

from dealership_api.config import settings
from dealership_api.exceptions import InvalidAccessTokenError

hasher = PasswordHasher()

def hash_password(password: str) -> str:
    password_hash = hasher.hash(password)

    return password_hash


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return hasher.verify(
            password_hash,
            password
        )
    except (VerifyMismatchError, InvalidHashError):
        return False


def create_access_token(user_id: int) -> str:
    now = datetime.now(UTC)

    expires_at = now + timedelta(minutes=settings.jwt_access_token_expire_minutes)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": expires_at,
        "type": "access"
    }

    secret_key = settings.jwt_secret_key.get_secret_value()

    token = jwt.encode(
        payload=payload,
        key=secret_key,
        algorithm=settings.jwt_algorithm
    )

    return token


def decode_access_token(token: str) -> int:
    secret_key = settings.jwt_secret_key.get_secret_value()

    try:
        payload = jwt.decode(
            jwt=token,
            key=secret_key,
            algorithms=[settings.jwt_algorithm],
            options={
                "require": ["sub", "iat", "exp", "type"]
            }
        )

        if payload["type"] != "access":
            raise InvalidAccessTokenError("Invalid token type")

        user_id = int(payload["sub"])

        if not 1 <= user_id <= 2_147_483_647:
            raise InvalidAccessTokenError("Invalid user ID")

    except (jwt.InvalidTokenError, ValueError) as e:
        raise InvalidAccessTokenError("Invalid access token") from e

    return user_id
