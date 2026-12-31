import time
import random

from app.agent.agent import (
    get_random_user,
    generate_idea,
    generate_unexplored_idea,
    create_idea,
    evaluate_idea_similarity,
    validate_idea_category,
    evaluate_project_difficulty,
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
from app.vector_db.chroma import get_idea_collection
from app.core.config import Settings


def index_existing_ideas(ideas, logger):

    if not ideas:
        logger.info("No existing ideas found.")
        return

    collection = get_idea_collection()

    collection.upsert(
        ids=[str(idea.id) for idea in ideas],
        documents=[
            f"{idea.title}. {idea.description}"
            for idea in ideas
        ],
        metadatas=[
            {
                "category": idea.category,
                "title": idea.title,
                "description": idea.description
            }
            for idea in ideas
        ]
    )

    logger.info(f"Indexed {len(ideas)} ideas in ChromaDB.")


def fetch_and_index_ideas(db, logger):

    logger.info("Fetching existing ideas from PostgreSQL...")

    ideas = db.query(Idea).all()

    logger.info(f"Found {len(ideas)} existing ideas.")

    index_existing_ideas(ideas, logger)


def retrieve_similar_ideas(idea, n_results=5):

    query_text = f"{idea['title']}. {idea['description']}"

    collection = get_idea_collection()

    results = collection.query(
        query_texts=[query_text],
        n_results=n_results,
        include=["documents", "metadatas", "distances"]
    )

    return results


def evaluate_generated_idea(idea, logger):

    similar_ideas = retrieve_similar_ideas(idea)

    existing_ideas = []

    for index, idea_id in enumerate(similar_ideas["ids"][0]):

        metadata = similar_ideas["metadatas"][0][index]

        existing_ideas.append({
            "id": idea_id,
            "title": metadata["title"],
            "description": metadata["description"],
            "category": metadata["category"]
        })

    evaluation = evaluate_idea_similarity(
        idea,
        existing_ideas
    )

    matched_idea = None
    vector_similarity = None

    if similar_ideas["ids"][0]:

        matched_idea = existing_ideas[0]

        distance = similar_ideas["distances"][0][0]

        vector_similarity = round(
            (1 - distance) * 100,
            2
        )

    logger.info(
        f"Conceptual Similarity: "
        f"{evaluation['max_similarity_percentage']}%"
    )

    logger.info(f"Similarity Status: {evaluation['status']}")

    logger.info(
        f"Similarity Reason: "
        f"{evaluation.get('decision_reason', 'No decision reason provided.')}"
    )

    if vector_similarity is not None:
        logger.info(f"Vector Similarity: {vector_similarity}%")

    return evaluation, matched_idea, vector_similarity


def display_categories(db, logger):

    categories = db.query(Category).order_by(
        Category.category
    ).all()

    if not categories:
        logger.warning("No categories found in database.")
        return []

    return categories


def run_agent_pipeline(sel_category="RANDOM", idea_gen_kind="RANDOM"):

    logger = get_agent_logger(folder_name="idea-generator")

    db = SessionLocal()

    try:

        logger.info("=" * 60)
        logger.info("AGENT PIPELINE STARTED")
        logger.info("=" * 60)

        # STEP 1: FETCH CATEGORIES

        logger.info("[1] Fetching categories...")

        categories = display_categories(db, logger)

        if not categories:
            logger.warning("No categories found.")
            return None

        available_categories = [
            category.category for category in categories
        ]

        # logger.info(
        #     f"Available Categories: {available_categories}"
        # )

        # STEP 2: SELECT CATEGORY

        if sel_category == "RANDOM":
            selected_category = random.choice(
                available_categories
            )
        else:
            selected_category = sel_category

        logger.info(f"Selected Category: {selected_category}")

        # STEP 3: GET RANDOM USER

        logger.info("[2] Fetching random user...")

        user = get_random_user(db)

        logger.info(f"User created: {user.username}")

        # STEP 4: INDEX EXISTING IDEAS

        logger.info("Indexing existing ideas...")

        fetch_and_index_ideas(db, logger)

        # STEP 5: SELECT GENERATOR

        idea_generators = [
            ("REGULAR", generate_idea),
            ("UNEXPLORED", generate_unexplored_idea)
        ]

        if idea_gen_kind == "RANDOM":

            generator_type, selected_generator = random.choice(
                idea_generators
            )

        else:

            generator_type, selected_generator = next(
                (name, generator)
                for name, generator in idea_generators
                if name == idea_gen_kind
            )

        logger.info(f"Selected Generator: {generator_type}")

        # STEP 6: PREPARE GENERATION

        logger.info("[3] Generating ideas using Ollama...")

        generate_payload = GenerateIdeaRequest(
            category=selected_category
        )

        attempt = 0
        rejected_ideas = []

        # STEP 7: GENERATE UNTIL SAVED

        while True:

            attempt += 1

            logger.info("-" * 60)
            logger.info(f"Generation attempt: {attempt}")
            logger.info("-" * 60)

            # IDEA GENERATION

            try:

                idea = selected_generator(
                    generate_payload,
                    rejected_ideas
                )

            except Exception as error:

                logger.exception(
                    "Idea generation failed. Retrying generation..."
                )

                logger.warning(
                    "No idea was generated. Trying again..."
                )

                continue

            logger.info(f"Generated title: {idea['title']}")
            logger.info(f"Generated description: {idea['description']}")

            # CATEGORY VALIDATION

            logger.info("Running Category Validation Agent...")

            try:

                category_result = validate_idea_category(
                    selected_category=selected_category,
                    available_categories=available_categories,
                    idea=idea
                )

            except Exception as error:

                logger.exception(
                    "Category validation failed. Rejecting current idea."
                )

                rejected_ideas.append({
                    "title": idea["title"],
                    "description": idea["description"],
                    "rejection_reason": str(error),
                    "rejection_type": "CATEGORY_VALIDATION_ERROR"
                })

                logger.warning("Generating another idea...")

                continue

            category_status = category_result["status"]

            logger.info(
                f"Selected Category: {category_result['selected_category']}"
            )

            logger.info(
                f"Actual Category: {category_result['actual_category']}"
            )

            logger.info(
                f"Category Relevance: {category_result['relevance_score']}%"
            )

            logger.info(f"Category Status: {category_status}")

            logger.info(f"Category Reason: {category_result['reason']}")

            # CATEGORY MISMATCH

            if category_status == "MISMATCH":

                logger.warning("IDEA REJECTED: CATEGORY MISMATCH")

                log_row = append_idea_log({
                    "status": "REJECT",
                    "user_id": user.id,
                    "username": user.username,
                    "category": selected_category,
                    "title": idea["title"],
                    "description": idea["description"],
                    "category_status": category_status,
                    "actual_category": category_result["actual_category"],
                    "category_relevance": category_result["relevance_score"],
                    "category_reason": category_result["reason"],
                    "difficulty_level": None,
                    "difficulty_score": None,
                    "difficulty_reason": None,
                    "conceptual_similarity": None,
                    "vector_similarity": None,
                    "matched_idea_id": None,
                    "matched_idea_title": None,
                    "matched_idea_category": None,
                    "matched_idea_description": None,
                    "decision_reason": category_result["reason"]
                })

                logger.info(f"Excel log created at row: {log_row}")

                rejected_ideas.append({
                    "title": idea["title"],
                    "description": idea["description"],
                    "rejection_reason": category_result["reason"],
                    "rejection_type": "CATEGORY_MISMATCH",
                    "actual_category": category_result["actual_category"],
                    "relevance_score": category_result["relevance_score"]
                })

                logger.info("Generating another idea...")

                continue

            if category_status != "MATCH":

                rejected_ideas.append({
                    "title": idea["title"],
                    "description": idea["description"],
                    "rejection_reason": (
                        f"Unexpected category status: {category_status}"
                    ),
                    "rejection_type": "CATEGORY_VALIDATION_ERROR"
                })

                logger.warning("Generating another idea...")

                continue

            # DIFFICULTY EVALUATION

            logger.info(
                "Running Project Difficulty Evaluation Agent..."
            )

            try:

                difficulty_result = evaluate_project_difficulty(idea)

            except Exception as error:

                logger.exception(
                    "Difficulty evaluation failed. Rejecting current idea."
                )

                rejected_ideas.append({
                    "title": idea["title"],
                    "description": idea["description"],
                    "rejection_reason": str(error),
                    "rejection_type": "DIFFICULTY_EVALUATION_ERROR"
                })

                logger.warning("Generating another idea...")

                continue

            logger.info(f"Difficulty Result: {difficulty_result}")

            logger.info(
                f"Difficulty Level: {difficulty_result['difficulty_level']}"
            )

            logger.info(
                f"Difficulty Score: {difficulty_result['difficulty_score']}/100"
            )

            logger.info(
                f"Difficulty Reason: {difficulty_result['difficulty_reason']}"
            )

            logger.info(
                f"Impact Level: {difficulty_result['impact_level']}"
            )

            logger.info(
                f"Real World Impact: {difficulty_result['real_world_impact']}"
            )

            logger.info("Project Use Cases:")

            for index, use_case in enumerate(
                difficulty_result["project_use_cases"],
                start=1
            ):
                logger.info(f"{index}. {use_case}")

            logger.info(
                f"Development Hours Without AI: "
                f"{difficulty_result['development_hours_without_ai']}"
            )

            logger.info(
                f"Development Time Without AI: "
                f"{difficulty_result['development_time_without_ai']}"
            )

            logger.info(
                f"Development Hours With AI: "
                f"{difficulty_result['development_hours_with_ai']}"
            )

            logger.info(
                f"Development Time With AI: "
                f"{difficulty_result['development_time_with_ai']}"
            )

            logger.info(
                f"Time Saved: {difficulty_result['time_saved_hours']} "
                f"hours ({difficulty_result['time_saved']})"
            )

            logger.info(
                f"Time Saved Percentage: "
                f"{difficulty_result['time_saved_percentage']}%"
            )

            logger.info(
                f"Development Time Reason: "
                f"{difficulty_result['development_time_reason']}"
            )

            # SIMILARITY EVALUATION

            logger.info("Evaluating idea similarity...")

            try:

                evaluation, matched_idea, vector_similarity = (
                    evaluate_generated_idea(idea, logger)
                )

            except Exception as error:

                logger.exception(
                    "Similarity evaluation failed. Rejecting current idea."
                )

                rejected_ideas.append({
                    "title": idea["title"],
                    "description": idea["description"],
                    "rejection_reason": str(error),
                    "rejection_type": "SIMILARITY_EVALUATION_ERROR"
                })

                logger.warning("Generating another idea...")

                continue

            status = evaluation["status"]

            # INVALID SIMILARITY STATUS

            if status not in ("ACCEPT", "REJECT"):

                rejected_ideas.append({
                    "title": idea["title"],
                    "description": idea["description"],
                    "rejection_reason": (
                        f"Unexpected similarity status: {status}"
                    ),
                    "rejection_type": "SIMILARITY_EVALUATION_ERROR"
                })

                logger.warning("Generating another idea...")

                continue

            # EXCEL LOGGING

            log_row = append_idea_log({
                "status": status,
                "user_id": user.id,
                "username": user.username,
                "category": selected_category,
                "title": idea["title"],
                "description": idea["description"],

                "category_status": category_result["status"],
                "actual_category": category_result["actual_category"],
                "category_relevance": category_result["relevance_score"],
                "category_reason": category_result["reason"],

                "difficulty_level": difficulty_result["difficulty_level"],
                "difficulty_score": difficulty_result["difficulty_score"],
                "difficulty_reason": difficulty_result["difficulty_reason"],

                "impact_level": difficulty_result["impact_level"],
                "real_world_impact": difficulty_result["real_world_impact"],

                "project_use_cases": "\n".join(
                    f"{index}. {use_case}"
                    for index, use_case in enumerate(
                        difficulty_result["project_use_cases"],
                        start=1
                    )
                ),

                "estimated_working_hours_per_day":
                    difficulty_result["estimated_working_hours_per_day"],

                "development_hours_without_ai":
                    difficulty_result["development_hours_without_ai"],

                "development_time_without_ai":
                    difficulty_result["development_time_without_ai"],

                "development_hours_with_ai":
                    difficulty_result["development_hours_with_ai"],

                "development_time_with_ai":
                    difficulty_result["development_time_with_ai"],

                "development_time_reason":
                    difficulty_result["development_time_reason"],

                "time_saved_hours":
                    difficulty_result["time_saved_hours"],

                "time_saved":
                    difficulty_result["time_saved"],

                "time_saved_percentage":
                    difficulty_result["time_saved_percentage"],

                "conceptual_similarity":
                    evaluation["max_similarity_percentage"],

                "vector_similarity": vector_similarity,

                "matched_idea_id":
                    matched_idea["id"] if matched_idea else None,

                "matched_idea_title":
                    matched_idea["title"] if matched_idea else None,

                "matched_idea_category":
                    matched_idea["category"] if matched_idea else None,

                "matched_idea_description":
                    matched_idea["description"] if matched_idea else None,

                "decision_reason":
                    evaluation.get("decision_reason")
            })

            logger.info(f"Excel log created at row: {log_row}")

            # SIMILARITY REJECTION

            if status == "REJECT":

                rejected_ideas.append({
                    "title": idea["title"],
                    "description": idea["description"],
                    "rejection_reason": evaluation.get("decision_reason"),
                    "rejection_type": "SIMILARITY",
                    "similarity_percentage": evaluation.get(
                        "max_similarity_percentage"
                    )
                })

                logger.warning(
                    f"Idea rejected! Similarity is above "
                    f"{Settings.IDEA_SIMILARITY_THRESHOLD}%."
                )

                logger.info("Generating another idea...")

                continue

            # IDEA ACCEPTED

            logger.info(
                "IDEA PASSED CATEGORY AND SIMILARITY EVALUATION."
            )

            logger.info(
                "Attempting to save accepted idea to PostgreSQL..."
            )

            # POSTGRESQL SAVE

            try:

                create_payload = AiIdeaCreate(
                    user_id=user.id,
                    category=selected_category,
                    title=idea["title"],
                    description=idea["description"]
                )

                saved_idea = create_idea(
                    create_payload,
                    db
                )

                logger.info(f"Saved idea: {saved_idea.title}")

                logger.info(f"PostgreSQL Idea ID: {saved_idea.id}")

            except Exception as error:

                db.rollback()

                logger.exception(
                    f"PostgreSQL save failed: {error}"
                )

                raise

            # POSTGRESQL SAVE SUCCESSFUL

            logger.info("POSTGRESQL SAVE SUCCESSFUL.")

            # UPDATE EXCEL LOG

            try:

                update_idea_log(
                    log_row,
                    saved_idea.id
                )

                logger.info(
                    "Excel log updated with PostgreSQL Idea ID."
                )

            except Exception:

                logger.exception(
                    "Excel update failed, but idea is already "
                    "saved in PostgreSQL."
                )

            # INDEX IN CHROMADB

            try:
                collection = get_idea_collection()
                
                collection.upsert(
                    ids=[str(saved_idea.id)],
                    documents=[
                        f"{saved_idea.title}. {saved_idea.description}"
                    ],
                    metadatas=[
                        {
                            "category": saved_idea.category,
                            "title": saved_idea.title,
                            "description": saved_idea.description
                        }
                    ]
                )

                logger.info("Accepted idea indexed in ChromaDB.")

            except Exception:

                logger.exception(
                    "ChromaDB indexing failed, but idea is "
                    "already saved in PostgreSQL."
                )

            logger.info("IDEA SAVED SUCCESSFULLY.")

            break

        # PIPELINE COMPLETED

        logger.info("=" * 60)
        logger.info("AGENT PIPELINE COMPLETED SUCCESSFULLY")
        logger.info("=" * 60)

        return {
            "user": user,
            "idea": saved_idea,
            "difficulty": difficulty_result
        }

    except ServiceError as error:

        logger.exception(
            f"Pipeline error [{error.status_code}]: {error.detail}"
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