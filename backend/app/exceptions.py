

class DomainError(Exception):
    def __init__(self, message: str, code: str = "DOMAIN_ERROR") -> None:
        self.message = message
        self.code = code
        super().__init__(message)

class BusinessValidationError(DomainError):
    def __init__(self, message: str, code: str = "VALIDATION_ERROR") -> None:
        super().__init__(message=message, code=code)

class ResourceNotFoundError(DomainError):
    def __init__(self, resource: str, identifier: int | str) -> None:
        message = f"{resource} (ID: {identifier}) nie został znaleziony"
        super().__init__(message=message, code="NOT_FOUND")

class PermitRequiredError(BusinessValidationError):
    def __init__(self) -> None:
        super().__init__(
            message="Koszyk zawiera broń wymagającą pozwolenia — konieczne jest oświadczenie o promesie.",
            code="PERMIT_REQUIRED"
        )

class InsufficientStockError(BusinessValidationError):
    def __init__(self, product_name: str, requested: int, available: int) -> None:
        self.product_name = product_name
        self.requested = requested
        self.available = available
        message = f"Niewystarczający stan magazynowy dla '{product_name}' (żądano: {requested}, dostępne: {available})."
        super().__init__(message=message, code="INSUFFICIENT_STOCK")