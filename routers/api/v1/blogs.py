from typing import Annotated
from fastapi import APIRouter
from fastapi import HTTPException, status, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

import models
from schemas import BlogCreate, BlogUpdate, BlogResponse
from core.database import get_db

router = APIRouter(
    prefix="/api/v1/blogs",
    tags=["Blogs"]
)

# get all blogs for specific user
@router.get("/user/{user_id}", response_model=list[BlogResponse])
async def get_user_blogs(user_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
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
    )
    blogs = result.scalars().all()
    return blogs

# get all blogs
@router.get("/", response_model=list[BlogResponse])
async def get_blogs(db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(models.Blog).options(selectinload(models.Blog.author)).order_by(models.Blog.date_posted.desc()))
    blogs = result.scalars().all()
    return blogs

# create a new blog
@router.post("/", response_model=BlogResponse, status_code=status.HTTP_201_CREATED,)
async def create_post(blog: BlogCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(models.User).where(models.User.id == blog.user_id))
    user = result.scalars().first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    new_blog = models.Blog(
        title=blog.title,
        content=blog.content,
        user_id=blog.user_id,
    )
    db.add(new_blog)
    await db.commit()
    await db.refresh(new_blog, attribute_names=["author"])
    return new_blog

# get a specific blog
@router.get("/{blog_id}", response_model=BlogResponse)
async def get_blog(blog_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(models.Blog).options(selectinload(models.Blog.author)).where(models.Blog.id == blog_id))
    blog = result.scalars().first()
    if blog:
        return blog
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Blog not found")

# update blog
@router.put("/{blog_id}", response_model=BlogResponse)
async def update_blog(blog_id: int, updated_blog: BlogCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(models.Blog).where(models.Blog.id == blog_id))
    blog = result.scalars().first()

    if not blog:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Blog not found")

    if blog.user_id != updated_blog.user_id:
        user_exists = await db.scalar(
            select(models.User).where(models.User.id == updated_blog.user_id)
        )

        if not user_exists:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not authorized to update this blog")

    blog.title = updated_blog.title
    blog.content = updated_blog.content

    await db.commit()
    await db.refresh(blog, attribute_names=["author"])
    return blog

# partially update blog
@router.patch("/{blog_id}", response_model=BlogResponse)
async def partial_update_blog(blog_id: int, updated_blog: BlogUpdate, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(models.Blog).where(models.Blog.id == blog_id))
    blog = result.scalars().first()

    if not blog:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Blog not found")

    updated_data = updated_blog.model_dump(exclude_unset=True)

    for key, value in updated_data.items():
        setattr(blog, key, value)

    await db.commit()
    await db.refresh(blog, attribute_names=["author"])

    return blog

# delete blog
@router.delete("/{blog_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_blog(blog_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(models.Blog).where(models.Blog.id == blog_id))
    blog = result.scalars().first()
    if not blog:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Blog not found")
    await db.delete(blog)
    await db.commit()
