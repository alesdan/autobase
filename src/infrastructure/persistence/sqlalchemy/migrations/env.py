import asyncio
import secrets
import string
from collections.abc import Iterable
from logging.config import fileConfig

from alembic import context
from alembic.operations import MigrationScript
from alembic.runtime.migration import MigrationContext
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from config.database import database_settings
from infrastructure.persistence.sqlalchemy import models  # noqa: F401
from infrastructure.persistence.sqlalchemy.database import Base

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def process_revision_directives(
    _context: MigrationContext,
    _: str | Iterable[str | None] | Iterable[str],
    directives: list[MigrationScript],
) -> None:
    script = directives[0]

    if config.cmd_opts and config.cmd_opts.autogenerate and script.upgrade_ops and script.upgrade_ops.is_empty():
        directives[:] = []
        print("No changes detected. Migration file not created.")  # noqa: T201

    current_head = _context.get_current_revision()
    sequence_rev_number = "0001" if current_head is None else f"{int(current_head) + 1:04d}"
    custom_string = "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(8))
    script.rev_id = f"{sequence_rev_number}_{custom_string}"


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        process_revision_directives=process_revision_directives,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    configuration = config.get_section(config.config_ini_section)
    if configuration is None:
        raise ValueError("Configuration section not found")  # noqa: TRY003

    configuration["sqlalchemy.url"] = database_settings.database_url

    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
