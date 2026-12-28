import json
import os
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.db import get_db

from app.models.idea_md import Idea
from app.models.project_conversation_md import ProjectHelperConversation

from app.schemas.idea_sc  import (ConverstationMessage)
from app.core.prromt import (project_helper_conversation_prompt)

from ollama import chat

router = APIRouter(prefix="/project-helper-conversation", tags=["Project Helper Chatboat"])


@router.get("/{idea_id}")
def get_conversation(idea_id: UUID, db: Session = Depends(get_db)):
    existing_idea = db.query(Idea).filter(
        Idea.id == idea_id
    ).first()
# 
    if not existing_idea:
        raise HTTPException(status_code=404, detail="Idea not found")

    existing_conversation = db.query(ProjectHelperConversation).filter(
        ProjectHelperConversation.idea_id == idea_id
    ).first()

    if not existing_conversation:
        return {
            "idea_id": idea_id,
            "history": []
        }

    
    folder = "helper-conversations"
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
    
@router.post("/")
def conversation(convo: ConverstationMessage, db: Session = Depends(get_db)):
    # Existing Idea
    existing_idea = db.query(Idea).filter(
            Idea.id == convo.idea_id
        ).first()
    
    if not existing_idea:
        raise HTTPException(
            status_code=404,
            detail="Idea not found"
        )

    
    # Get Existing Conversation
    conversation_folder = "conversations"
    conversation_file_path = os.path.join(conversation_folder, f"{convo.idea_id}.json")
    
    if not os.path.exists(conversation_file_path):
        conversation_history = []
    else:
        with open(conversation_file_path, "r", encoding="utf-8") as file:
            conversation_history = json.load(file)


    # Hekper Conversation
    helper_folder = "helper-conversations"
    os.makedirs(helper_folder, exist_ok=True)

    helper_convo_file_path = os.path.join(helper_folder, f"{convo.idea_id}.json")

    if not os.path.exists(helper_convo_file_path):
         history = []
    else:
        with open(helper_convo_file_path, "r", encoding="utf-8") as file:
            history = json.load(file)
    

    response = chat(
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

    history.extend([
        {"role": "user", "content": convo.message},
        {"role": "assistant", "content": answer}
    ])

    with open(helper_convo_file_path, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4, ensure_ascii=False)


    existing_conversation = db.query(ProjectHelperConversation).filter(
            ProjectHelperConversation.idea_id == convo.idea_id
        ).first()
    
    if not existing_conversation:
        new_conversation = ProjectHelperConversation(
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
