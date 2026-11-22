from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from core.database import get_db
from core.templates import templates
from core.config import settings
import models

router = APIRouter()

# get all blogs for template
@router.get("/", include_in_schema=False, name="home")
@router.get("/blogs", include_in_schema=False, name="blogs")
async def home(
    request: Request, 
    db: Annotated[AsyncSession, Depends(get_db)],
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = settings.data_per_page,
    ):
    result = await db.execute(select(models.Blog).options(selectinload(models.Blog.author)).order_by(models.Blog.date_posted.desc()).offset(skip).limit(limit + 1))
    blogs = result.scalars().all()

    has_more = len(blogs) > limit

    return templates.TemplateResponse(
        request,
        "home.html",
        {
            "messages": "Blogs retrieved successfully",
            "skip": skip,
            "limit": limit,
            "has_more": has_more,
            "blogs": blogs, 
            "title": "Home",

        },
    )

# get a single blog for template
@router.get("/blogs/{blog_id}", include_in_schema=False)
async def blog_page(request: Request, blog_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(models.Blog).options(selectinload(models.Blog.author)).where(models.Blog.id == blog_id))
    blog = result.scalars().first()
    if blog:
        title = blog.title[:50]
        return templates.TemplateResponse(
            request,
            "post.html",
            {"blog": blog, "title": title},
        )
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Blog not found")

# get all blogs for specific user for template
@router.get("/users/{user_id}/blogs", include_in_schema=False, name="user_blogs")
async def user_blogs_page(
    request: Request,
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = settings.data_per_page,
):
    result = await db.execute(select(models.User).where(models.User.id == user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    result = await db.execute(
        select(models.Blog)
        .options(selectinload(models.Blog.author))
        .where(models.Blog.user_id == user_id)
        .order_by(models.Blog.date_posted.desc())
        .offset(skip).limit(limit + 1)
    )
    blogs = result.scalars().all()

    has_more = len(blogs) > limit

    return templates.TemplateResponse(
        request,
        "user_blogs.html",
        {
            "messages": "User Blogs retrieved successfully",
            "skip": skip,
            "limit": limit,
            "has_more": has_more,
            "blogs": blogs[:limit], 
            "user": user, 
            "title": f"{user.username}'s Blogs",

        },
    )