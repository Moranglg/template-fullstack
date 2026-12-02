class DomainError(Exception):
    """Base de toutes les erreurs métier."""


class DomainValidationError(DomainError):
    """Une règle métier n'est pas respectée par les données fournies."""


class NotFoundError(DomainError):
    """L'objet métier demandé n'existe pas."""
