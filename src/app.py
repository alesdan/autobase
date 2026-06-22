from litestar import Litestar


def create_litestar_app() -> Litestar:
    return Litestar()


app = create_litestar_app()
