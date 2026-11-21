from fastapi import FastAPI

from core.database import lifespan
from core.handlers import register_exception_handlers
from core.static import register_static
from routers.api.v1 import blogs as blog_api, users as user_api, auth as auth_api
from routers.web.v1 import blogs as blog_web, auth as auth_web


def create_app() -> FastAPI:
    app = FastAPI(
        title="Fast Blog",
        version="0.1.0",
        lifespan=lifespan,
    )

    register_static(app)
    register_exception_handlers(app)

    app.include_router(blog_web.router)
    app.include_router(auth_web.router)

    app.include_router(user_api.router)
    app.include_router(blog_api.router)
    app.include_router(auth_api.router)

    return app


app = create_app()
