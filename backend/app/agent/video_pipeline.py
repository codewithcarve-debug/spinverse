import time
import random

from app.agent.video_agent import (
    load_requirements,
    ServiceError
)

from app.agent.tools.excel_tool import (
    append_idea_log,
    update_idea_log
)

from app.agent.tools.logger import get_agent_logger

from app.core.db import SessionLocal
from app.models.categories_md import Category
from app.models.idea_md import Idea
from app.schemas.idea_sc import GenerateIdeaRequest, AiIdeaCreate
from app.core.config import Settings

def run_video_agent_pipeline():

    logger = get_agent_logger(folder_name="video-generator")
    db = SessionLocal()

    try:
        result = load_requirements(idea_id="631e5b30-301d-4f67-b201-8888aed370d9",db=db)

        idea = result.get("idea")
        conversation = result.get("conversation")

        logger.info(f"Idea ID: {idea}")

        if not idea:
            raise ServiceError(404, "Idea Not Found")

        logger.info("=" * 60)
        logger.info("LOADED IDEA RECORD")
        logger.info("=" * 60)

        logger.info(f"Idea ID: {idea.id}")
        logger.info(f"Title: {idea.title}")
        logger.info(f"Description: {idea.description}")
        logger.info(f"Category: {idea.category}")


        logger.info(f"Conversation: {conversation}")

        logger.info("=" * 60)

        return idea

    except ServiceError as error:

        logger.exception(
            "Pipeline error [%s]: %s",
            error.status_code,
            error.detail
        )
        raise

    except Exception:

        logger.exception("Unexpected pipeline error.")
        raise

    finally:

        db.close()
        logger.info("Database session closed.")

        for handler in logger.handlers[:]:
            handler.close()
            logger.removeHandler(handler)


if __name__ == "__main__":

    data = run_video_agent_pipeline()