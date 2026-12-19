import asyncio

from dealership_api.exceptions import InvalidCredentialsError
from dealership_api.repositories.users import UserRepository
from dealership_api.schemas import UserLogin, TokenResponse
from dealership_api.security import verify_password, hash_password, create_access_token



DUMMY_PASSWORD_HASH = hash_password("dummy_password")

class AuthService:
    def __init__(self, repository: UserRepository) -> None:
        self.repository = repository

    async def login(self, credentials: UserLogin) -> TokenResponse:
        user = await self.repository.get_by_username(credentials.username)

        password = credentials.password.get_secret_value()
        password_hash = user.password_hash if user is not None else DUMMY_PASSWORD_HASH

        is_correct_password = await asyncio.to_thread(
            verify_password,
            password=password,
            password_hash=password_hash
        )

        if user is None or not is_correct_password or not user.is_active:
            raise InvalidCredentialsError("Invalid credentials")

        access_token = create_access_token(user.id)

        return TokenResponse(access_token=access_token)
