from fastapi import FastAPI
from routers.api.v1 import users as user_api, blogs as blog_api
from routers.web.v1 import blogs as blog_web
from core.handlers import register_exception_handlers
from core.database import lifespan
from core.static import register_static

# Initialize fastapi and create tables in the database if they don't exist
app = FastAPI(lifespan=lifespan)

# register static and media
register_static(app)

# web
app.include_router(blog_web.router)

# apis
app.include_router(user_api.router)
app.include_router(blog_api.router)

# Exception Handler
register_exception_handlers(app)
