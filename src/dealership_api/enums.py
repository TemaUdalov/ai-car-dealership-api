from enum import StrEnum

class CarStatus(StrEnum):
    BOUGHT = 'bought'
    PREPARING = 'preparing'
    ON_SALE = 'on_sale'
    SOLD = 'sold'

class CarCondition(StrEnum):
    NORMAL = 'normal'
    GOOD = 'good'
    EXCELLENT = 'excellent'

class ExpenseCategory(StrEnum):
    REPAIR = 'repair'
    MAINTENANCE = 'maintenance'
    DIAGNOSTICS = 'diagnostics'
    CLEANING = 'cleaning'
    PARTS = 'parts'
    OTHER = 'other'

class UserRole(StrEnum):
    SELECTOR = 'selector'
    MANAGER = 'manager'
    ADMIN = 'admin'
