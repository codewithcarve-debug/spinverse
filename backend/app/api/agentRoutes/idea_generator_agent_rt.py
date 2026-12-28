from fastapi import APIRouter, Depends, HTTPException, status
from app.agent.pipeline import run_agent_pipeline
from app.schemas.agent_sc import AgentPipelineRequest


router = APIRouter(prefix="/idea-generator", tags=["Idea-Generator"])

@router.post("/")
def create_idea_agent(data: AgentPipelineRequest):
    result = run_agent_pipeline(data.category,data.kind)
    return {
        "status": 200,
        "message": "Ideas generated successfuly",
        "ideas": result,
    }

@router.post("/how-many")
def create_idea_agent(data: AgentPipelineRequest):
    ideas = []

    for count in range(1,data.how_many + 1):
        print(f"\nGenerating Idea: {count}")
        print("-" * 50)
    
        result = run_agent_pipeline(data.category,data.kind)
        ideas.append(result)

        print("*" * 50)
    return {
        "status": 200,
        "message": "Ideas generated successfuly",
        "ideas": ideas,
    }

@router.get("/random")
def create_idea_agent():
    result = run_agent_pipeline()
    return {
        "status": 200,
        "message": "Ideas generated successfuly",
        "ideas": result,
    }


@router.post("/random/how-many")
def how_many_create_idea_agent(idea_num: int):
    ideas = []

    for count in range(1, idea_num + 1):
        print(f"\nGenerating Idea: {count}")
        print("-" * 50)

        result = run_agent_pipeline()
        ideas.append(result)

        print("*" * 50)

    return {
        "status": 200,
        "message": "Ideas generated successfuly",
        "ideas": ideas,
    }