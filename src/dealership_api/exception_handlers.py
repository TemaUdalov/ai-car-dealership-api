from fastapi import Request
from fastapi.responses import JSONResponse

from dealership_api.exceptions import CarNotFoundError, CarPurchaseNotAllowedError, ActiveVinConflictError, \
    CarNotEditableError, CarNotDeletableError, InvalidCarUpdateError, InvalidCarStatusTransitionError, \
    ListingPriceNotAllowedError, ListingPriceOverflowError, ListingPriceNotSetError, SalePriceNotAllowedError, \
    ExpenseNotAllowedError, PreparationCostOverflowError, UserNotFoundError, UsernameAlreadyExistsError, \
    InvalidCredentialsError, InvalidAccessTokenError, PermissionDeniedError, SelfModificationError, AIResponseError

EXCEPTION_STATUS_CODES: dict[type[Exception], int] = {
    CarNotFoundError: 404,
    CarPurchaseNotAllowedError: 422,
    ActiveVinConflictError: 409,
    CarNotEditableError: 409,
    CarNotDeletableError: 409,
    InvalidCarUpdateError: 422,
    InvalidCarStatusTransitionError: 409,
    ListingPriceNotAllowedError: 409,
    ListingPriceOverflowError: 422,
    ListingPriceNotSetError: 409,
    SalePriceNotAllowedError: 409,
    ExpenseNotAllowedError: 409,
    PreparationCostOverflowError: 422,
    UserNotFoundError: 404,
    UsernameAlreadyExistsError: 409,
    InvalidCredentialsError: 401,
    InvalidAccessTokenError: 401,
    PermissionDeniedError: 403,
    SelfModificationError: 409,
    AIResponseError: 502
}


async def business_exception_handler(
        _request: Request,
        exc: Exception
) -> JSONResponse:
    exc_class = type(exc)
    status = EXCEPTION_STATUS_CODES[exc_class]

    return JSONResponse(
        status_code=status,
        content={"detail": str(exc)},
        headers={"WWW-Authenticate": "Bearer"} if status == 401 else None
    )