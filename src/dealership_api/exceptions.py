class CarNotFoundError(Exception):
    pass


class CarPurchaseNotAllowedError(Exception):
    pass


class ActiveVinConflictError(Exception):
    pass


class CarNotEditableError(Exception):
    pass


class CarNotDeletableError(Exception):
    pass


class InvalidCarUpdateError(Exception):
    pass


class InvalidCarStatusTransitionError(Exception):
    pass


class ListingPriceNotAllowedError(Exception):
    pass


class ListingPriceOverflowError(Exception):
    pass


class ListingPriceNotSetError(Exception):
    pass


class SalePriceNotAllowedError(Exception):
    pass


class ExpenseNotAllowedError(Exception):
    pass


class PreparationCostOverflowError(Exception):
    pass


class UserNotFoundError(Exception):
    pass


class UsernameAlreadyExistsError(Exception):
    pass


class InvalidAccessTokenError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class PermissionDeniedError(Exception):
    pass


class SelfModificationError(Exception):
    pass


class AIResponseError(Exception):
    pass