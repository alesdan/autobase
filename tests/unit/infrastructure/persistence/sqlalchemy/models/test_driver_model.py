from uuid import UUID

import pytest
from sqlalchemy import select
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.persistence.sqlalchemy.models.driver import DriverModel


class TestDriverModelCreate:
    async def test_create_minimal(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname="Иванов", firstname="Иван")
        session.add(driver)
        await session.commit()
        await session.refresh(driver)

        assert driver.lastname == "Иванов"
        assert driver.firstname == "Иван"
        assert driver.patronymic is None

    async def test_create_full(self, session: AsyncSession) -> None:
        driver = DriverModel(
            lastname="Петров",
            firstname="Пётр",
            patronymic="Петрович",
        )
        session.add(driver)
        await session.commit()
        await session.refresh(driver)

        assert driver.lastname == "Петров"
        assert driver.firstname == "Пётр"
        assert driver.patronymic == "Петрович"

    async def test_create_without_patronymic(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname="Сидоров", firstname="Сидор", patronymic=None)
        session.add(driver)
        await session.commit()
        await session.refresh(driver)

        assert driver.patronymic is None


class TestDriverModelDefaults:
    async def test_auto_generates_id(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname="Тестов", firstname="Тест")
        session.add(driver)
        await session.commit()
        await session.refresh(driver)

        assert isinstance(driver.id, UUID)

    async def test_id_is_uuidv7(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname="Тестов", firstname="Тест")
        session.add(driver)
        await session.commit()
        await session.refresh(driver)

        assert_version = 7

        assert driver.id.version == assert_version

    async def test_auto_generates_created_at(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname="Тестов", firstname="Тест")
        session.add(driver)
        await session.commit()
        await session.refresh(driver)

        assert driver.created_at is not None
        assert driver.created_at.tzinfo is not None

    async def test_auto_generates_updated_at(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname="Тестов", firstname="Тест")
        session.add(driver)
        await session.commit()
        await session.refresh(driver)

        assert driver.updated_at is not None
        assert driver.updated_at.tzinfo is not None

    async def test_default_is_active(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname="Тестов", firstname="Тест")
        session.add(driver)
        await session.commit()
        await session.refresh(driver)

        assert driver.is_active is True


class TestDriverModelConstraints:
    async def test_not_null_lastname_raises(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname=None, firstname="Тест")
        session.add(driver)
        with pytest.raises(IntegrityError):
            await session.commit()

    async def test_not_null_firstname_raises(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname="Тестов", firstname=None)
        session.add(driver)
        with pytest.raises(IntegrityError):
            await session.commit()

    async def test_string_length_limit_lastname(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname="И" * 101, firstname="Тест")
        session.add(driver)
        with pytest.raises(DBAPIError):
            await session.commit()

    async def test_string_length_limit_firstname(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname="Тестов", firstname="И" * 101)
        session.add(driver)
        with pytest.raises(DBAPIError):
            await session.commit()

    async def test_string_length_limit_patronymic(self, session: AsyncSession) -> None:
        driver = DriverModel(
            lastname="Тестов",
            firstname="Тест",
            patronymic="И" * 101,
        )
        session.add(driver)
        with pytest.raises(DBAPIError):
            await session.commit()


class TestDriverModelUpdate:
    async def test_update_fields(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname="Старое", firstname="Старое")
        session.add(driver)
        await session.commit()

        driver.lastname = "Новое"
        driver.firstname = "Новое"
        await session.commit()
        await session.refresh(driver)

        assert driver.lastname == "Новое"
        assert driver.firstname == "Новое"

    async def test_soft_delete(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname="Тестов", firstname="Тест")
        session.add(driver)
        await session.commit()

        driver.is_active = False
        await session.commit()
        await session.refresh(driver)

        assert driver.is_active is False

    async def test_updated_at_changes_on_update(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname="Тестов", firstname="Тест")
        session.add(driver)
        await session.commit()
        await session.refresh(driver)

        original_updated_at = driver.updated_at

        driver.lastname = "Изменён"
        await session.commit()
        await session.refresh(driver)

        assert driver.updated_at > original_updated_at

    async def test_created_at_unchanged_on_update(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname="Тестов", firstname="Тест")
        session.add(driver)
        await session.commit()
        await session.refresh(driver)

        original_created_at = driver.created_at

        driver.lastname = "Изменён"
        await session.commit()
        await session.refresh(driver)

        assert driver.created_at == original_created_at


class TestDriverModelQuery:
    async def test_select_by_id(self, session: AsyncSession) -> None:
        driver = DriverModel(lastname="Тестов", firstname="Тест")
        session.add(driver)
        await session.commit()

        result = await session.get(DriverModel, driver.id)
        assert result is not None
        assert result.lastname == "Тестов"
        assert result.firstname == "Тест"

    async def test_insert_multiple_drivers(self, session: AsyncSession) -> None:
        drivers = [
            DriverModel(lastname="Иванов", firstname="Иван"),
            DriverModel(lastname="Петров", firstname="Пётр"),
            DriverModel(lastname="Сидоров", firstname="Сидор"),
        ]
        session.add_all(drivers)
        await session.commit()

        assert_rows_count = 3

        result = await session.execute(select(DriverModel))
        rows = result.scalars().all()
        assert len(rows) == assert_rows_count
