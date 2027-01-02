
from fastapi import APIRouter, HTTPException, status

from app.agent.pipeline import run_agent_pipeline
from app.schemas.agent_sc import (AgentSinglePipelineRequest, AgentHowManyPipelineRequest)


router = APIRouter(
    prefix="/idea-generator",
    tags=["Idea-Generator"]
)


# ==========================================================
# GENERATE SINGLE IDEA
# ==========================================================

@router.post("/")
async def create_idea_agent(data: AgentSinglePipelineRequest):

    try:

        result = await run_agent_pipeline(
            data.category,
            data.kind
        )

        return {
            "status": 200,
            "message": "Ideas generated successfully",
            "ideas": result
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error)
        )


# ==========================================================
# GENERATE MULTIPLE IDEAS
# ==========================================================

@router.post("/how-many")
async def create_multiple_ideas_agent(data: AgentHowManyPipelineRequest):

    ideas = []

    try:

        for count in range(1, data.how_many + 1):

            print(f"\nGenerating Idea: {count}")
            print("-" * 50)

            result = await run_agent_pipeline(
                data.category,
                data.kind
            )

            ideas.append(result)

            print("*" * 50)

        return {
            "status": 200,
            "message": "Ideas generated successfully",
            "ideas": ideas
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error)
        )


# ==========================================================
# GENERATE RANDOM IDEA
# ==========================================================

@router.get("/random")
async def create_random_idea_agent():

    try:

        result = await run_agent_pipeline()

        return {
            "status": 200,
            "message": "Ideas generated successfully",
            "ideas": result
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error)
        )


# ==========================================================
# GENERATE MULTIPLE RANDOM IDEAS
# ==========================================================

@router.post("/random/how-many")
async def how_many_create_idea_agent(idea_num: int):

    ideas = []

    try:

        for count in range(1, idea_num + 1):

            print(f"\nGenerating Idea: {count}")
            print("-" * 50)

            result = await run_agent_pipeline()

            ideas.append(result)

            print("*" * 50)

        return {
            "status": 200,
            "message": "Ideas generated successfully",
            "ideas": ideas
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(error)
        )
