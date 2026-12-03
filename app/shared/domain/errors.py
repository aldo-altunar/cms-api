class DomainError(Exception):
    """Base class for business rule violations raised by the domain or application layers."""


class NotFoundError(DomainError):
    """The requested aggregate does not exist."""


class DomainValidationError(DomainError):
    """The input breaks a business rule (mapped to HTTP 422)."""
