import json
import math
import requests
import os

from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session
from ollama import generate, ResponseError

from app.models import Conversation, Idea
from app.core.config import Settings


class ServiceError(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


RANDOM_USER_API = "https://randomuser.me/api/"

# ==========================================
# GET IDEA
# ==========================================

def load_requirements(idea_id,db: Session):
    try:
        print("Loading idea...")
        print("Idea ID:", idea_id)

        existing_idea = db.query(Idea).filter(
            Idea.id == idea_id
        ).first()

        if not existing_idea:
            raise ServiceError(404, "Idea Not Found")

        # Load conversation
        existing_conversation = db.query(Conversation).filter(Conversation.idea_id == idea_id).first()
        
        if not existing_conversation:
            conversation_history = []
        
        folder = "conversations"
        file_path = os.path.join(folder, f"{idea_id}.json")
    
        if not os.path.exists(file_path):
            conversation_history = []
        else:
            with open(file_path, "r", encoding="utf-8") as file:
                conversation_history = json.load(file)

        # Load conversation
        existing_conversation = db.query(Conversation).filter(Conversation.idea_id == idea_id).first()
        
        if not existing_conversation:
            conversation_history = []
        
        folder = "conversations"
        file_path = os.path.join(folder, f"{idea_id}.json")
    
        if not os.path.exists(file_path):
            conversation_history = []
        else:
            with open(file_path, "r", encoding="utf-8") as file:
                conversation_history = json.load(file)

        return {
            "idea": existing_idea,
            "conversation": conversation_history
        }

    except ServiceError:
        raise

    except Exception as error:
        db.rollback()
        print("Load Idea Error:", repr(error))

        raise ServiceError(
            500,
            "Unable to load idea"
        )