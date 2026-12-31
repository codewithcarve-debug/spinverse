from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.db import get_db
from app.core.dependencies import get_current_user

from app.models.idea_md import (Idea)
from app.schemas.idea_sc import (IdeaCreate, IdeaResponse)

router = APIRouter(prefix="/ideas", tags=["Ideas"])


@router.post("/", response_model=IdeaResponse, status_code=status.HTTP_201_CREATED)
def create_idea(
    idea_data: IdeaCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    new_idea = Idea(
        user_id=current_user.id,
        category=idea_data.category,
        title=idea_data.title,
        description=idea_data.description
    )

    try:
        db.add(new_idea)
        db.commit()
        db.refresh(new_idea)
        return new_idea

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to create idea"
        )

@router.get("/", response_model=list[IdeaResponse])
def get_ideas(
    db: Session = Depends(get_db)
):
    return (
        db.query(Idea)
        .order_by(Idea.created_at.desc())
        .all()
    )


@router.patch("/{idea_id}/completed", response_model=IdeaResponse)
def update_idea_completed(
    idea_id: UUID,
    completed: bool,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    existing_idea = db.query(Idea).filter(
        Idea.id == idea_id
    ).first()

    if not existing_idea:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Idea not found"
        )

    existing_idea.completed = completed

    try:
        db.commit()
        db.refresh(existing_idea)
        return existing_idea

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to update idea"
        )

@router.delete("/{idea_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_idea(
    idea_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    existing_idea = db.query(Idea).filter(
        Idea.id == idea_id
    ).first()

    if not existing_idea:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Idea not found"
        )

    try:
        db.delete(existing_idea)
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to delete idea"
        )

    return None