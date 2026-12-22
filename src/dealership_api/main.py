from fastapi import FastAPI

from dealership_api.exception_handlers import EXCEPTION_STATUS_CODES, business_exception_handler
from dealership_api.routers.health import router as health_router
from dealership_api.routers.analytics import router as analytics_router
from dealership_api.routers.cars import router as cars_router
from dealership_api.routers.expenses import router as expenses_router
from dealership_api.routers.auth import router as auth_router
from dealership_api.routers.users import router as users_router
from dealership_api.routers.ai import router as ai_router


app = FastAPI(
    title="Dealership API",
    description="Car Dealership management system",
    version="0.1.0"
)
app.include_router(health_router)
app.include_router(analytics_router)
app.include_router(cars_router)
app.include_router(expenses_router)
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(ai_router)

for exc_class in EXCEPTION_STATUS_CODES:
    app.add_exception_handler(exc_class, business_exception_handler)
