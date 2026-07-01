from environs import env


class DatabaseSettings:
    db_host: str = env.str("POSTGRES_DB_HOST")
    db_port: int = env.int("POSTGRES_DB_PORT")
    db_user: str = env.str("POSTGRES_DB_USER")
    db_password: str = env.str("POSTGRES_DB_PASSWORD")
    db_name: str = env.str("POSTGRES_DB_NAME")
    db_echo: bool = env.bool("DATABASE_ECHO", default=False)

    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"


database_settings = DatabaseSettings()
