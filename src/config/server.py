from environs import env


class ServerSettings:
    host: str = env.str("SERVER_HOST")
    port: int = env.int("SERVER_PORT")
    reload: bool = env.bool("SERVER_RELOAD")


server_settings = ServerSettings()
