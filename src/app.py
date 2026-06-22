from litestar import Litestar

from config.app import app_settings
from presentation.api.routers import api_router


def create_litestar_app() -> Litestar:
    return Litestar(route_handlers=[api_router], debug=app_settings.debug)


app = create_litestar_app()
