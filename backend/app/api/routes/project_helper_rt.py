
import json
import os
from uuid import UUID

import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ollama import Client, ResponseError

from app.core.config import Settings
from app.core.db import get_db
from app.core.prromt import project_helper_conversation_prompt

from app.models.idea_md import Idea
from app.models.project_conversation_md import ProjectHelperConversation

from app.schemas.idea_sc import ConverstationMessage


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
    prefix="/project-helper-conversation",
    tags=["Project Helper Chatboat"]
)


# ==========================================
# GET HELPER CONVERSATION HISTORY
# ==========================================

@router.get("/{idea_id}")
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

    existing_conversation = db.query(ProjectHelperConversation).filter(
        ProjectHelperConversation.idea_id == idea_id
    ).first()

    if not existing_conversation:
        return {
            "idea_id": idea_id,
            "history": []
        }

    folder = "helper-conversations"

    file_path = os.path.join(
        folder,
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

        return {
            "idea_id": idea_id,
            "history": history
        }

    except (json.JSONDecodeError, OSError):
        raise HTTPException(
            status_code=500,
            detail="Unable to load helper conversation history"
        )


# ==========================================
# PROJECT HELPER CHAT
# ==========================================

@router.post("/")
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
    # LOAD MAIN PROJECT CONVERSATION
    # --------------------------------------

    conversation_folder = "conversations"

    conversation_file_path = os.path.join(
        conversation_folder,
        f"{convo.idea_id}.json"
    )

    conversation_history = []

    if os.path.exists(conversation_file_path):

        try:
            with open(
                conversation_file_path,
                "r",
                encoding="utf-8"
            ) as file:

                conversation_history = json.load(file)

            if not isinstance(conversation_history, list):
                conversation_history = []

        except (json.JSONDecodeError, OSError):
            raise HTTPException(
                status_code=500,
                detail="Unable to load project conversation history"
            )

    # --------------------------------------
    # LOAD PROJECT HELPER HISTORY
    # --------------------------------------

    helper_folder = "helper-conversations"

    os.makedirs(
        helper_folder,
        exist_ok=True
    )

    helper_convo_file_path = os.path.join(
        helper_folder,
        f"{convo.idea_id}.json"
    )

    history = []

    if os.path.exists(helper_convo_file_path):

        try:
            with open(
                helper_convo_file_path,
                "r",
                encoding="utf-8"
            ) as file:

                history = json.load(file)

            if not isinstance(history, list):
                history = []

        except (json.JSONDecodeError, OSError):
            raise HTTPException(
                status_code=500,
                detail="Unable to load helper conversation history"
            )

    # --------------------------------------
    # GENERATE HELPER RESPONSE
    # --------------------------------------

    try:

        response = ollama_client.chat(
            model=Settings.MODEL,
            messages=[
                {
                    "role": "system",
                    "content": project_helper_conversation_prompt(
                        title=existing_idea.title,
                        description=existing_idea.description,
                        conversation_history=conversation_history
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
            raise ValueError(
                "Empty response received from Ollama"
            )

    except ResponseError:
        raise HTTPException(
            status_code=502,
            detail="Ollama returned an error"
        )

    except (httpx.HTTPError, ConnectionError, TimeoutError):
        raise HTTPException(
            status_code=503,
            detail="Unable to connect to Ollama"
        )

    except ValueError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        )

    # --------------------------------------
    # UPDATE HELPER HISTORY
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
    # CREATE DATABASE RECORD IF NOT EXISTS
    # --------------------------------------

    try:

        existing_conversation = db.query(
            ProjectHelperConversation
        ).filter(
            ProjectHelperConversation.idea_id == convo.idea_id
        ).first()

        if not existing_conversation:

            new_conversation = ProjectHelperConversation(
                idea_id=convo.idea_id,
                user_id=existing_idea.user.id
            )

            db.add(new_conversation)
            db.commit()

        # ----------------------------------
        # SAVE HELPER HISTORY
        # ----------------------------------

        with open(
            helper_convo_file_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                updated_history,
                file,
                indent=4,
                ensure_ascii=False
            )

    except Exception:
        db.rollback()
        raise

    return {
        "reply": answer,
        "history": updated_history
    }
