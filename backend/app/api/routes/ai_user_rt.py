import json
import re
import os
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.db import get_db

from app.models.idea_md import Idea
from app.models.conversation_md import Conversation

from app.schemas.idea_sc  import (ConverstationMessage, TranslateRequest)
from app.core.prromt import (conversation_system_prompt)

from ollama import chat, generate

router = APIRouter(prefix="/ai-users", tags=["Conversation"])


@router.get("/conversations/{idea_id}")
def get_conversation(idea_id: UUID, db: Session = Depends(get_db)):
    existing_idea = db.query(Idea).filter(
        Idea.id == idea_id
    ).first()

    if not existing_idea:
        raise HTTPException(status_code=404, detail="Idea not found")

    existing_conversation = db.query(Conversation).filter(
        Conversation.idea_id == idea_id
    ).first()

    if not existing_conversation:
        return {
            "idea_id": idea_id,
            "history": []
        }

    folder = "conversations"
    file_path = os.path.join(folder, f"{idea_id}.json")

    if not os.path.exists(file_path):
        return {
            "idea_id": idea_id,
            "history": []
        }

    with open(file_path, "r", encoding="utf-8") as file:
        history = json.load(file)

    return {
        "idea_id": idea_id,
        "history": history
    }
    
@router.post("/conversations")
def conversation(convo: ConverstationMessage, db: Session = Depends(get_db)):
    folder = "conversations"
    os.makedirs(folder, exist_ok=True)

    file_path = os.path.join(folder, f"{convo.idea_id}.json")

    history = []

    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as file:
            history = json.load(file)

    existing_idea = db.query(Idea).filter(
        Idea.id == convo.idea_id
    ).first()

    if not existing_idea:
        raise HTTPException(
            status_code=404,
            detail="Idea not found"
        )

    response = chat(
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

    history.extend([
        {"role": "user", "content": convo.message},
        {"role": "assistant", "content": answer}
    ])

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4, ensure_ascii=False)


    existing_conversation = db.query(Conversation).filter(
            Conversation.idea_id == convo.idea_id
        ).first()
    
    if not existing_conversation:
        new_conversation = Conversation(
                idea_id = convo.idea_id,
                user_id = existing_idea.user.id
            )
        db.add(new_conversation)
        db.commit()
        db.refresh(new_conversation)
        
    return {
        "reply": answer,
        "history": history
    }