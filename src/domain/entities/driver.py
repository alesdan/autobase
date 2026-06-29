import re
from dataclasses import dataclass
from typing import final

from domain.entities.__base__ import BaseEntity
from domain.exceptions import (
    EntityEmptyFieldError,
    EntityFieldHaveInvalidCharactersError,
    EntityFieldTooLongError,
    EntityFieldTooShortError,
)

_CYRILLIC_APOSTROPHE_HYPHEN = r"^[А-Яа-яЁё\-\']+$"  # noqa: RUF001


@final
@dataclass(frozen=True, slots=True, kw_only=True)
class DriverEntity(BaseEntity):
    lastname: str
    firstname: str
    patronymic: str | None = None

    def __post_init__(self) -> None:
        self._validate()

    def _validate(self) -> None:
        min_length = 2
        max_length = 100

        for field_name in ("lastname", "firstname"):
            self._validate_field(field_name, getattr(self, field_name), min_length, max_length)

        if self.patronymic is not None:
            self._validate_field("patronymic", self.patronymic, min_length, max_length)

    def _validate_field(self, name: str, value: str, min_length: int, max_length: int) -> None:
        stripped = value.strip()
        if not stripped:
            raise EntityEmptyFieldError
        if len(stripped) < min_length:
            raise EntityFieldTooShortError
        if len(stripped) > max_length:
            raise EntityFieldTooLongError
        if not re.fullmatch(_CYRILLIC_APOSTROPHE_HYPHEN, stripped):
            raise EntityFieldHaveInvalidCharactersError
        object.__setattr__(self, name, stripped)

    @property
    def fullname(self) -> str:
        return f"{self.lastname} {self.firstname} {self.patronymic or ''}".strip()

    @property
    def fullname_short(self) -> str:
        return f"{self.lastname} {self.firstname[0]}. {self.patronymic[0] + '.' if self.patronymic else ''}".strip()

    def __str__(self) -> str:
        return self.fullname
