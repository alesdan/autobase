from environs import env


class AppSettings:
    debug: bool = env.bool("APP_DEBUG")


app_settings = AppSettings()
