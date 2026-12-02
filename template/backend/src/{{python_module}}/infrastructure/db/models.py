from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from ...domain.items import DESCRIPTION_MAX_LENGTH, NAME_MAX_LENGTH
from .base import Base

# Importer `Base` depuis ce module garantit que toutes les tables sont enregistrées
# dans `Base.metadata` (Alembic, tests). Déclarez les nouveaux modèles ici.
__all__ = ["Base", "ItemModel"]


class ItemModel(Base):
    """Représentation SQL d'un item. Ne sort jamais de l'infrastructure (voir mappers.py)."""

    __tablename__ = "items"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    name: Mapped[str] = mapped_column(String(NAME_MAX_LENGTH))
    description: Mapped[str | None] = mapped_column(String(DESCRIPTION_MAX_LENGTH))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
