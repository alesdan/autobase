from datetime import UTC, datetime
from typing import TypedDict, Unpack
from uuid import UUID, uuid7

import pytest

from domain.entities.driver import DriverEntity
from domain.exceptions import (
    EntityEmptyFieldError,
    EntityFieldHaveInvalidCharactersError,
    EntityFieldTooLongError,
    EntityFieldTooShortError,
)


class _BaseEntityFields(TypedDict, total=False):
    id: UUID
    created_at: datetime
    updated_at: datetime
    is_active: bool


def make_driver(
    lastname: str = "Иванов",
    firstname: str = "Иван",
    patronymic: str | None = "Иванович",
    **kwargs: Unpack[_BaseEntityFields],
) -> DriverEntity:
    return DriverEntity(
        id=kwargs.pop("id", uuid7()),
        created_at=kwargs.pop("created_at", datetime.now(tz=UTC)),
        updated_at=kwargs.pop("updated_at", datetime.now(tz=UTC)),
        is_active=kwargs.pop("is_active", True),
        lastname=lastname,
        firstname=firstname,
        patronymic=patronymic,
    )


class TestDriverEntityCreate:
    def test_create_valid(self) -> None:
        driver = make_driver()
        assert driver.lastname == "Иванов"
        assert driver.firstname == "Иван"
        assert driver.patronymic == "Иванович"

    def test_create_without_patronymic(self) -> None:
        driver = make_driver(patronymic=None)
        assert driver.patronymic is None

    def test_create_with_empty_patronymic_raises(self) -> None:
        with pytest.raises(EntityEmptyFieldError):
            make_driver(patronymic="")

    def test_inherits_base_fields(self) -> None:
        uid = uuid7()
        created_at = datetime.now(tz=UTC)
        updated_at = datetime.now(tz=UTC)
        driver = DriverEntity(
            id=uid,
            created_at=created_at,
            updated_at=updated_at,
            is_active=False,
            lastname="Петров",
            firstname="Пётр",
            patronymic=None,
        )
        assert isinstance(driver.id, UUID)
        assert isinstance(driver.created_at, datetime)
        assert isinstance(driver.updated_at, datetime)
        assert isinstance(driver.is_active, bool)
        assert driver.id == uid
        assert driver.created_at == created_at
        assert driver.updated_at == updated_at
        assert driver.is_active is False

    def test_default_is_active(self) -> None:
        driver = make_driver()
        assert driver.is_active is True


class TestDriverEntityBoundary:
    def test_empty_lastname_raises(self) -> None:
        with pytest.raises(EntityEmptyFieldError):
            make_driver(lastname="")

    def test_empty_firstname_raises(self) -> None:
        with pytest.raises(EntityEmptyFieldError):
            make_driver(firstname="")

    def test_whitespace_lastname_raises(self) -> None:
        with pytest.raises(EntityEmptyFieldError):
            make_driver(lastname="   ")

    def test_whitespace_firstname_raises(self) -> None:
        with pytest.raises(EntityEmptyFieldError):
            make_driver(firstname="   ")

    def test_single_char_name(self) -> None:
        with pytest.raises(EntityFieldTooShortError):
            make_driver(lastname="Ё", firstname="Я")

    def test_long_name_ok(self) -> None:
        long_name = "И" * 1000
        with pytest.raises(EntityFieldTooLongError):
            make_driver(lastname=long_name, firstname=long_name)

    def test_name_with_hyphen(self) -> None:
        driver = make_driver(lastname="Салтыкова-Щедрина")
        assert driver.lastname == "Салтыкова-Щедрина"

    def test_name_with_apostrophe(self) -> None:
        driver = make_driver(lastname="Д'Артаньян", patronymic=None)
        assert driver.lastname == "Д'Артаньян"

    def test_name_with_digits_raises(self) -> None:
        with pytest.raises(EntityFieldHaveInvalidCharactersError):
            make_driver(lastname="Иванов1")  # noqa: RUF001

    def test_name_with_latin_raises(self) -> None:
        with pytest.raises(EntityFieldHaveInvalidCharactersError):
            make_driver(lastname="Ivanov")

    def test_name_with_special_chars_raises(self) -> None:
        with pytest.raises(EntityFieldHaveInvalidCharactersError):
            make_driver(lastname="Иванов!@#")

    def test_patronymic_trimmed(self) -> None:
        driver = make_driver(patronymic="  Иванович  ")
        assert driver.patronymic == "Иванович"

    def test_patronymic_too_long_raises(self) -> None:
        with pytest.raises(EntityFieldTooLongError):
            make_driver(patronymic="И" * 101)

    def test_patronymic_with_hyphen_ok(self) -> None:
        driver = make_driver(patronymic="Ан-Нур")  # noqa: RUF001
        assert driver.patronymic == "Ан-Нур"  # noqa: RUF001

    def test_patronymic_with_apostrophe_ok(self) -> None:
        driver = make_driver(patronymic="Р'Аль")  # noqa: RUF001
        assert driver.patronymic == "Р'Аль"  # noqa: RUF001

    def test_patronymic_with_digits_raises(self) -> None:
        with pytest.raises(EntityFieldHaveInvalidCharactersError):
            make_driver(patronymic="Иванович1")  # noqa: RUF001

    def test_patronymic_with_special_raises(self) -> None:
        with pytest.raises(EntityFieldHaveInvalidCharactersError):
            make_driver(patronymic="Иванович!@#")

    def test_name_multiple_hyphens_ok(self) -> None:
        driver = make_driver(lastname="Салтыкова-Щедрина-Иванова")
        assert driver.lastname == "Салтыкова-Щедрина-Иванова"


class TestDriverEntityMethods:
    def test_full_name_full(self) -> None:
        driver = make_driver()
        assert driver.fullname == "Иванов Иван Иванович"

    def test_full_name_without_patronymic(self) -> None:
        driver = make_driver(patronymic=None)
        assert driver.fullname == "Иванов Иван"

    def test_full_name_short_full(self) -> None:
        driver = make_driver()
        assert driver.fullname_short == "Иванов И. И."

    def test_full_name_short_without_patronymic(self) -> None:
        driver = make_driver(patronymic=None)
        assert driver.fullname_short == "Иванов И."

    def test_str_returns_full_name(self) -> None:
        driver = make_driver()
        assert str(driver) == driver.fullname


class TestDriverEntityEquality:
    def test_different_ids_are_not_equal(self) -> None:
        driver1 = make_driver(lastname="Иванов", firstname="Иван")
        driver2 = make_driver(lastname="Иванов", firstname="Иван")
        assert driver1 is not driver2
        assert driver1 != driver2
