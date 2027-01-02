
import json
import os
import logging
from uuid import UUID

import httpx
from fastapi import APIRouter, Depends, HTTPException
from ollama import Client, ResponseError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.db import get_db
from app.core.prromt import conversation_system_prompt

from app.models.idea_md import Idea
from app.models.conversation_md import Conversation

from app.schemas.idea_sc import ConverstationMessage


# ==========================================
# LOGGING
# ==========================================

logger = logging.getLogger(__name__)


# ==========================================
# OLLAMA CLIENT
# ==========================================

ollama_client = Client(
    host=Settings.OLLAMA_HOST,
    headers={
        "Authorization": f"Bearer {Settings.OLLAMA_PROXY_TOKEN}"
    } if Settings.OLLAMA_PROXY_TOKEN else {},
    timeout=300
)


# ==========================================
# ROUTER
# ==========================================

router = APIRouter(
    prefix="/ai-users",
    tags=["Conversation"]
)


# ==========================================
# GET CONVERSATION HISTORY
# ==========================================

@router.get("/conversations/{idea_id}")
def get_conversation(
    idea_id: UUID,
    db: Session = Depends(get_db)
):
    existing_idea = db.query(Idea).filter(
        Idea.id == idea_id
    ).first()

    if not existing_idea:
        raise HTTPException(
            status_code=404,
            detail="Idea not found"
        )

    existing_conversation = db.query(Conversation).filter(
        Conversation.idea_id == idea_id
    ).first()

    if not existing_conversation:
        return {
            "idea_id": idea_id,
            "history": []
        }

    file_path = os.path.join(
        "conversations",
        f"{idea_id}.json"
    )

    if not os.path.exists(file_path):
        return {
            "idea_id": idea_id,
            "history": []
        }

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            history = json.load(file)

        if not isinstance(history, list):
            history = []

        return {
            "idea_id": idea_id,
            "history": history
        }

    except (json.JSONDecodeError, OSError):
        logger.exception("Unable to load conversation history")

        raise HTTPException(
            status_code=500,
            detail="Unable to load conversation history"
        )


# ==========================================
# CREATE CONVERSATION / SEND MESSAGE
# ==========================================

@router.post("/conversations")
def conversation(
    convo: ConverstationMessage,
    db: Session = Depends(get_db)
):
    allow_ai_conversation = Settings.ALLOW_AI_CONVERSATION
    
    if not allow_ai_conversation:
                raise HTTPException(
                    status_code=403,
                    detail=(
                        "AI based conversation is currently unavailable on the live platform. "
                        "Please run the agent locally."
                    )
                )
    # --------------------------------------
    # VALIDATE IDEA
    # --------------------------------------

    existing_idea = db.query(Idea).filter(
        Idea.id == convo.idea_id
    ).first()

    if not existing_idea:
        raise HTTPException(
            status_code=404,
            detail="Idea not found"
        )

    # --------------------------------------
    # CONVERSATION FILE
    # --------------------------------------

    folder = "conversations"
    os.makedirs(folder, exist_ok=True)

    file_path = os.path.join(
        folder,
        f"{convo.idea_id}.json"
    )

    # --------------------------------------
    # LOAD HISTORY
    # --------------------------------------

    history = []

    if os.path.exists(file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                history = json.load(file)

            if not isinstance(history, list):
                history = []

        except (json.JSONDecodeError, OSError):
            logger.exception("Unable to read conversation file")

            raise HTTPException(
                status_code=500,
                detail="Unable to load conversation history"
            )

    # --------------------------------------
    # GENERATE AI RESPONSE
    # --------------------------------------

    try:
        response = ollama_client.chat(
            model=Settings.MODEL,
            messages=[
                {
                    "role": "system",
                    "content": conversation_system_prompt(
                        project_type=existing_idea.title,
                        project_request=existing_idea.description
                    )
                },
                *history,
                {
                    "role": "user",
                    "content": convo.message
                }
            ]
        )

        answer = response.message.content

        if not answer:
            raise ValueError("Empty response received from Ollama")

    except ResponseError as error:
        logger.exception(
            "Ollama API error | Status: %s | Error: %s",
            error.status_code,
            error.error
        )

        raise HTTPException(
            status_code=502,
            detail={
                "message": "Ollama returned an error",
                "status_code": error.status_code,
                "error": error.error
            }
        )

    except httpx.HTTPError:
        logger.exception("HTTP error while connecting to Ollama")

        raise HTTPException(
            status_code=503,
            detail="Unable to connect to Ollama"
        )

    except (ConnectionError, TimeoutError):
        logger.exception("Ollama connection timed out or failed")

        raise HTTPException(
            status_code=503,
            detail="Unable to connect to Ollama"
        )

    except ValueError as error:
        logger.exception("Invalid Ollama response")

        raise HTTPException(
            status_code=502,
            detail=str(error)
        )

    # --------------------------------------
    # UPDATE HISTORY
    # --------------------------------------

    updated_history = history + [
        {
            "role": "user",
            "content": convo.message
        },
        {
            "role": "assistant",
            "content": answer
        }
    ]

    # --------------------------------------
    # SAVE CONVERSATION
    # --------------------------------------

    try:
        existing_conversation = db.query(Conversation).filter(
            Conversation.idea_id == convo.idea_id
        ).first()

        if not existing_conversation:
            new_conversation = Conversation(
                idea_id=convo.idea_id,
                user_id=existing_idea.user.id
            )

            db.add(new_conversation)
            db.flush()

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(
                updated_history,
                file,
                indent=4,
                ensure_ascii=False
            )

        db.commit()

    except Exception:
        db.rollback()

        logger.exception("Failed to save conversation")

        raise HTTPException(
            status_code=500,
            detail="Unable to save conversation"
        )

    return {
        "reply": answer,
        "history": updated_history
    }
