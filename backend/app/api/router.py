from fastapi import APIRouter
from app.api.routes import user_rt, idea_rt, ai_user_rt, category_rt, project_helper_rt

api_router = APIRouter()
api_router.include_router(user_rt.router)
api_router.include_router(idea_rt.router)
api_router.include_router(ai_user_rt.router)
api_router.include_router(category_rt.router)
api_router.include_router(project_helper_rt.router)