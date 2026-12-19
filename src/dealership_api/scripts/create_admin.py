from getpass import getpass
import asyncio
from pydantic import ValidationError

from dealership_api.database import async_session_factory
from dealership_api.enums import UserRole
from dealership_api.repositories.users import UserRepository
from dealership_api.schemas import UserCreate
from dealership_api.services.users import UserService
from dealership_api.exceptions import UsernameAlreadyExistsError


async def main() -> None:
    print("Функция main запущена")
    username = input("Введите логин: ")
    full_name = input("Введите ФИО: ")
    password = getpass("Введите пароль: ")
    password_confirm = getpass("Подтверждение пароля: ")

    if password != password_confirm:
        print("Пароли не совпадают")
        return

    try:
        user = UserCreate(
            username=username,
            full_name=full_name,
            password=password,
            role=UserRole.ADMIN
        )
    except ValidationError:
        print("Ошибка валидации")
        return

    async with async_session_factory() as session:
        repository = UserRepository(session)
        service = UserService(repository, session)

        try:
            created_user = await service.create(user)

            print(f"ID: {created_user.id}, LOGIN: {created_user.username}")
        except UsernameAlreadyExistsError:
            print("Имя пользователя уже существует")

if __name__ == "__main__":
    asyncio.run(main())