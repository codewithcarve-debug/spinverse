from fastapi import APIRouter
from app.api.agentRoutes import idea_generator_agent_rt

agent_api_router = APIRouter()
agent_api_router.include_router(idea_generator_agent_rt.router)