from litestar import Router

from presentation.api.http.v1.routers import v1_router

api_router = Router("/api", route_handlers=[v1_router])
