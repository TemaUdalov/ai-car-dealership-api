import asyncio

from openai import AsyncOpenAI

from dealership_api.config import settings


async def main() -> None:
    async with AsyncOpenAI(
        api_key=settings.openrouter_api_key.get_secret_value(),
        base_url=settings.openrouter_base_url,
    ) as client:

        response = await client.chat.completions.create(
            model=settings.openrouter_model,
            max_completion_tokens=500,
            messages=[
                {
                    "role": "system",
                    "content": "Ты эксперт по автомобилям."
                },
                {
                    "role": "user",
                    "content": "Расскажи кратко о BMW 3 Series."
                }
            ]
        )

        print(response.model_dump_json(indent=4))


if __name__ == "__main__":
    asyncio.run(main())