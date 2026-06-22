import uvicorn

from src.config.server import server_settings

if __name__ == "__main__":
    uvicorn.run(
        "src.app:app",
        host=server_settings.host,
        port=server_settings.port,
        reload=server_settings.reload,
    )
