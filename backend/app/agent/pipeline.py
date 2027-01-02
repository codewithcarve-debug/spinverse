
import asyncio
import inspect
import random
import gc
import time

from fastapi import HTTPException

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


RETRY_DELAY = 3
SIMILARITY_RESULTS = 5


# ==========================================================
# MEMORY CLEANUP
# ==========================================================

def cleanup_memory(logger=None):

    try:
        collected = gc.collect()

        if logger:
            logger.info(
                f"Garbage collection completed. "
                f"Objects collected: {collected}"
            )

    except Exception as error:

        if logger:
            logger.exception(
                f"Memory cleanup failed: {error}"
            )


# ==========================================================
# ASYNC STAGE EXECUTION
# ==========================================================

async def execute_stage(operation, logger, stage_name):

    start_time = time.time()

    try:

        logger.info("=" * 60)
        logger.info(f"STARTING STAGE: {stage_name}")
        logger.info("=" * 60)

        result = operation()

        # Await asynchronous operations.
        if inspect.isawaitable(result):
            result = await result

        elapsed_time = round(time.time() - start_time, 2)

        logger.info(
            f"STAGE COMPLETED: {stage_name} "
            f"| Time: {elapsed_time} seconds"
        )

        return result

    except Exception as error:

        logger.exception(
            f"STAGE FAILED: {stage_name} | Error: {error}"
        )

        raise

    finally:

        cleanup_memory(logger)


# ==========================================================
# ASYNC RETRY OPERATION
# ==========================================================

async def retry_operation(operation, logger, operation_name):

    retry_attempt = 0

    while True:

        retry_attempt += 1

        try:

            logger.info(
                f"Executing {operation_name} "
                f"(Attempt {retry_attempt})..."
            )

            result = operation()

            if inspect.isawaitable(result):
                result = await result

            return result

        except Exception as error:

            logger.exception(
                f"{operation_name} failed "
                f"(Attempt {retry_attempt}): {error}"
            )

            retry_delay = getattr(
                error,
                "retry_after",
                RETRY_DELAY
            )

            logger.warning(
                f"Retrying {operation_name} "
                f"in {retry_delay} seconds..."
            )

            cleanup_memory(logger)

            await asyncio.sleep(retry_delay)


# ==========================================================
# LEVEL 1: FETCH CATEGORIES
# ==========================================================

def stage_fetch_categories(db, logger):

    categories = db.query(Category).order_by(
        Category.category
    ).all()

    if not categories:

        logger.warning(
            "No categories found in database."
        )

        return []

    available_categories = [
        category.category
        for category in categories
    ]

    logger.info(
        f"Available categories: {len(available_categories)}"
    )

    return available_categories


# ==========================================================
# LEVEL 2: SELECT CATEGORY
# ==========================================================

def stage_select_category(
    sel_category,
    available_categories,
    logger
):

    if sel_category == "RANDOM":

        selected_category = random.choice(
            available_categories
        )

    else:

        selected_category = sel_category

    logger.info(
        f"Selected Category: {selected_category}"
    )

    return selected_category


# ==========================================================
# LEVEL 3: GET RANDOM USER
# ==========================================================

async def stage_get_user(db, logger):

    user = await get_random_user(db)

    logger.info(
        f"User created: {user.username}"
    )

    return user


# ==========================================================
# LEVEL 4: INDEX EXISTING IDEAS
# ==========================================================

def stage_index_existing_ideas(db, logger):

    logger.info(
        "Fetching existing ideas from PostgreSQL..."
    )

    ideas = db.query(Idea).all()

    logger.info(
        f"Found {len(ideas)} existing ideas."
    )

    if not ideas:

        logger.info(
            "No existing ideas found. "
            "Skipping ChromaDB indexing."
        )

        return

    collection = get_idea_collection()

    collection.upsert(
        ids=[
            str(idea.id)
            for idea in ideas
        ],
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

    logger.info(
        f"Indexed {len(ideas)} ideas in ChromaDB."
    )


# ==========================================================
# LEVEL 5: SELECT GENERATOR
# ==========================================================

def stage_select_generator(idea_gen_kind, logger):

    idea_generators = [
        ("REGULAR", generate_idea),
        ("UNEXPLORED", generate_unexplored_idea)
    ]

    if idea_gen_kind == "RANDOM":

        selected = random.choice(
            idea_generators
        )

    else:

        selected = next(
            (
                item
                for item in idea_generators
                if item[0] == idea_gen_kind
            ),
            None
        )

        if selected is None:

            raise ValueError(
                f"Invalid generator type: {idea_gen_kind}"
            )

    logger.info(
        f"Selected Generator: {selected[0]}"
    )

    return selected


# ==========================================================
# LEVEL 6: GENERATE IDEA
# ==========================================================

async def stage_generate_idea(
    selected_generator,
    generate_payload,
    rejected_ideas,
    logger
):

    idea = await retry_operation(
        operation=lambda: selected_generator(
            generate_payload,
            rejected_ideas
        ),
        logger=logger,
        operation_name="Idea Generation"
    )

    logger.info(
        f"Generated Title: {idea['title']}"
    )

    logger.info(
        f"Generated Description: {idea['description']}"
    )

    return idea


# ==========================================================
# LEVEL 7: CATEGORY VALIDATION
# ==========================================================

async def stage_validate_category(
    selected_category,
    available_categories,
    idea,
    logger
):

    logger.info(
        "Running Category Validation Agent..."
    )

    result = await retry_operation(
        operation=lambda: validate_idea_category(
            selected_category=selected_category,
            available_categories=available_categories,
            idea=idea
        ),
        logger=logger,
        operation_name="Category Validation"
    )

    logger.info(
        f"Selected Category: {result['selected_category']}"
    )

    logger.info(
        f"Actual Category: {result['actual_category']}"
    )

    logger.info(
        f"Category Relevance: {result['relevance_score']}%"
    )

    logger.info(
        f"Category Status: {result['status']}"
    )

    logger.info(
        f"Category Reason: {result['reason']}"
    )

    return result


# ==========================================================
# CATEGORY MISMATCH LOGGING
# ==========================================================

def stage_log_category_mismatch(
    user,
    selected_category,
    idea,
    category_result,
    logger
):

    log_row = append_idea_log({

        "status": "REJECT",

        "user_id": user.id,
        "username": user.username,

        "category": selected_category,

        "title": idea["title"],
        "description": idea["description"],

        "category_status": category_result["status"],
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

    logger.info(
        f"Category mismatch Excel log created at row: {log_row}"
    )

    return log_row


# ==========================================================
# LEVEL 8: DIFFICULTY EVALUATION
# ==========================================================

async def stage_evaluate_difficulty(idea, logger):

    logger.info(
        "Running Project Difficulty Evaluation Agent..."
    )

    result = await retry_operation(
        operation=lambda: evaluate_project_difficulty(idea),
        logger=logger,
        operation_name="Difficulty Evaluation"
    )

    logger.info(
        f"Difficulty Level: {result['difficulty_level']}"
    )

    logger.info(
        f"Difficulty Score: {result['difficulty_score']}/100"
    )

    logger.info(
        f"Difficulty Reason: {result['difficulty_reason']}"
    )

    logger.info(
        f"Impact Level: {result['impact_level']}"
    )

    logger.info(
        f"Real World Impact: {result['real_world_impact']}"
    )

    logger.info("Project Use Cases:")

    for index, use_case in enumerate(
        result["project_use_cases"],
        start=1
    ):

        logger.info(
            f"{index}. {use_case}"
        )

    logger.info(
        f"Development Hours Without AI: "
        f"{result['development_hours_without_ai']}"
    )

    logger.info(
        f"Development Time Without AI: "
        f"{result['development_time_without_ai']}"
    )

    logger.info(
        f"Development Hours With AI: "
        f"{result['development_hours_with_ai']}"
    )

    logger.info(
        f"Development Time With AI: "
        f"{result['development_time_with_ai']}"
    )

    logger.info(
        f"Time Saved: {result['time_saved_hours']} "
        f"hours ({result['time_saved']})"
    )

    logger.info(
        f"Time Saved Percentage: "
        f"{result['time_saved_percentage']}%"
    )

    logger.info(
        f"Development Time Reason: "
        f"{result['development_time_reason']}"
    )

    return result


# ==========================================================
# LEVEL 9: CHROMADB SIMILARITY RETRIEVAL
# ==========================================================

def retrieve_similar_ideas(
    idea,
    logger,
    n_results=SIMILARITY_RESULTS
):

    try:

        query_text = (
            f"{idea['title']}. {idea['description']}"
        )

        logger.info(
            "Getting ChromaDB collection..."
        )

        collection = get_idea_collection()

        logger.info(
            "ChromaDB collection obtained."
        )

        logger.info(
            "Checking ChromaDB collection count..."
        )

        collection_count = collection.count()

        logger.info(
            f"ChromaDB Collection Count: {collection_count}"
        )

        if collection_count == 0:

            logger.info(
                "ChromaDB collection is empty. "
                "Skipping similarity retrieval."
            )

            return {
                "ids": [[]],
                "documents": [[]],
                "metadatas": [[]],
                "distances": [[]]
            }

        logger.info(
            "Executing ChromaDB similarity query..."
        )

        results = collection.query(
            query_texts=[query_text],
            n_results=min(
                n_results,
                collection_count
            ),
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        logger.info(
            "ChromaDB query completed successfully."
        )

        return results

    except Exception as error:

        logger.exception(
            f"ChromaDB retrieval failed: {error}"
        )

        raise


# ==========================================================
# LEVEL 10: SIMILARITY EVALUATION
# ==========================================================

async def stage_evaluate_similarity(idea, logger):

    logger.info(
        "Retrieving similar ideas from ChromaDB..."
    )

    similar_ideas = await asyncio.to_thread(
        retrieve_similar_ideas,
        idea,
        logger)

    logger.info(
        f"Retrieved Similar Ideas: {similar_ideas}"
    )

    logger.info(
        "Similar ideas retrieved successfully."
    )

    existing_ideas = []

    ids = similar_ideas["ids"][0]
    metadatas = similar_ideas["metadatas"][0]

    for index, idea_id in enumerate(ids):

        metadata = metadatas[index]

        existing_ideas.append({

            "id": idea_id,

            "title": metadata["title"],

            "description": metadata["description"],

            "category": metadata["category"]

        })

    logger.info(
        f"Found {len(existing_ideas)} similar ideas."
    )

    logger.info(
        "Calling Similarity Evaluation Agent..."
    )

    evaluation = await retry_operation(
        operation=lambda: evaluate_idea_similarity(
            idea,
            existing_ideas
        ),
        logger=logger,
        operation_name="Similarity Evaluation Agent"
    )

    logger.info(
        "Similarity Evaluation Agent completed."
    )

    matched_idea = None
    vector_similarity = None

    if ids:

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

    logger.info(
        f"Similarity Status: {evaluation['status']}"
    )

    logger.info(
        f"Similarity Reason: "
        f"{evaluation.get('decision_reason', 'No decision reason provided.')}"
    )

    if vector_similarity is not None:

        logger.info(
            f"Vector Similarity: {vector_similarity}%"
        )

    return (
        evaluation,
        matched_idea,
        vector_similarity
    )


# ==========================================================
# LEVEL 11: EXCEL LOGGING
# ==========================================================

def stage_log_idea(
    user,
    selected_category,
    idea,
    category_result,
    difficulty_result,
    evaluation,
    matched_idea,
    vector_similarity,
    logger
):

    log_row = append_idea_log({

        "status": evaluation["status"],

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

    logger.info(
        f"Excel log created at row: {log_row}"
    )

    return log_row


# ==========================================================
# LEVEL 12: SAVE IDEA TO POSTGRESQL
# ==========================================================

def stage_save_idea(
    db,
    user,
    selected_category,
    idea,
    logger
):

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

        logger.info(
            f"Saved idea: {saved_idea.title}"
        )

        logger.info(
            f"PostgreSQL Idea ID: {saved_idea.id}"
        )

        return saved_idea

    except Exception:

        db.rollback()

        raise


# ==========================================================
# LEVEL 13: UPDATE EXCEL
# ==========================================================

def stage_update_excel(log_row, saved_idea, logger):

    update_idea_log(
        log_row,
        saved_idea.id
    )

    logger.info(
        "Excel log updated with PostgreSQL Idea ID."
    )


# ==========================================================
# LEVEL 14: INDEX ACCEPTED IDEA IN CHROMADB
# ==========================================================

def stage_index_saved_idea(saved_idea, logger):

    collection = get_idea_collection()

    collection.upsert(

        ids=[
            str(saved_idea.id)
        ],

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

    logger.info(
        "Accepted idea indexed in ChromaDB."
    )


# ==========================================================
# MAIN ASYNC PIPELINE COORDINATOR
# ==========================================================

async def run_agent_pipeline(
    sel_category="RANDOM",
    idea_gen_kind="RANDOM"
):

    allow_generation = Settings.ALLOW_IDEA_GENERATION

    if not allow_generation:

        raise HTTPException(
            status_code=403,
            detail=(
                "Idea generation is not allowed from the live API. "
                "Please run the agent locally."
            )
        )

    logger = get_agent_logger(
        folder_name="idea-generator"
    )

    db = SessionLocal()

    try:

        logger.info("=" * 60)
        logger.info("AGENT PIPELINE STARTED")
        logger.info("=" * 60)

        # --------------------------------------------------
        # LEVEL 1: FETCH CATEGORIES
        # --------------------------------------------------

        available_categories = await execute_stage(

            operation=lambda: stage_fetch_categories(
                db,
                logger
            ),

            logger=logger,

            stage_name="Fetch Categories"

        )

        if not available_categories:

            logger.warning(
                "Pipeline stopped because no categories exist."
            )

            return None

        # --------------------------------------------------
        # LEVEL 2: SELECT CATEGORY
        # --------------------------------------------------

        selected_category = await execute_stage(

            operation=lambda: stage_select_category(
                sel_category,
                available_categories,
                logger
            ),

            logger=logger,

            stage_name="Select Category"

        )

        # --------------------------------------------------
        # LEVEL 3: GET RANDOM USER
        # --------------------------------------------------

        user = await execute_stage(

            operation=lambda: stage_get_user(
                db,
                logger
            ),

            logger=logger,

            stage_name="Get Random User"

        )

        # --------------------------------------------------
        # LEVEL 4: INDEX EXISTING IDEAS
        # --------------------------------------------------

        await execute_stage(

            operation=lambda: stage_index_existing_ideas(
                db,
                logger
            ),

            logger=logger,

            stage_name="Index Existing Ideas"

        )

        # --------------------------------------------------
        # LEVEL 5: SELECT GENERATOR
        # --------------------------------------------------

        generator_type, selected_generator = await execute_stage(

            operation=lambda: stage_select_generator(
                idea_gen_kind,
                logger
            ),

            logger=logger,

            stage_name="Select Generator"

        )

        # --------------------------------------------------
        # LEVEL 6: PREPARE PAYLOAD
        # --------------------------------------------------

        generate_payload = await execute_stage(

            operation=lambda: GenerateIdeaRequest(
                category=selected_category
            ),

            logger=logger,

            stage_name="Prepare Generation Payload"

        )

        attempt = 0
        rejected_ideas = []

        # --------------------------------------------------
        # GENERATION LOOP
        # --------------------------------------------------

        while True:

            attempt += 1

            logger.info("-" * 60)
            logger.info(
                f"GENERATION ATTEMPT: {attempt}"
            )
            logger.info("-" * 60)

            # ----------------------------------------------
            # LEVEL 7: GENERATE IDEA
            # ----------------------------------------------

            idea = await execute_stage(

                operation=lambda: stage_generate_idea(
                    selected_generator,
                    generate_payload,
                    rejected_ideas,
                    logger
                ),

                logger=logger,

                stage_name="Generate Idea"

            )

            # ----------------------------------------------
            # LEVEL 8: CATEGORY VALIDATION
            # ----------------------------------------------

            category_result = await execute_stage(

                operation=lambda: stage_validate_category(
                    selected_category,
                    available_categories,
                    idea,
                    logger
                ),

                logger=logger,

                stage_name="Category Validation"

            )

            category_status = category_result["status"]

            # ----------------------------------------------
            # CATEGORY MISMATCH
            # ----------------------------------------------

            if category_status == "MISMATCH":

                logger.warning(
                    "IDEA REJECTED: CATEGORY MISMATCH"
                )

                await execute_stage(

                    operation=lambda: stage_log_category_mismatch(
                        user,
                        selected_category,
                        idea,
                        category_result,
                        logger
                    ),

                    logger=logger,

                    stage_name="Category Mismatch Excel Logging"

                )

                rejected_ideas.append({

                    "title": idea["title"],

                    "description": idea["description"],

                    "rejection_reason": category_result["reason"],

                    "rejection_type": "CATEGORY_MISMATCH",

                    "actual_category": category_result["actual_category"],

                    "relevance_score": category_result["relevance_score"]

                })

                logger.info(
                    "Generating another idea..."
                )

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

                logger.warning(
                    "Unexpected category status. "
                    "Generating another idea..."
                )

                continue

            # ----------------------------------------------
            # LEVEL 9: DIFFICULTY EVALUATION
            # ----------------------------------------------

            difficulty_result = await execute_stage(

                operation=lambda: stage_evaluate_difficulty(
                    idea,
                    logger
                ),

                logger=logger,

                stage_name="Difficulty Evaluation"

            )

            # ----------------------------------------------
            # LEVEL 10: SIMILARITY EVALUATION
            # ----------------------------------------------

            evaluation, matched_idea, vector_similarity = await execute_stage(

                operation=lambda: stage_evaluate_similarity(
                    idea,
                    logger
                ),

                logger=logger,

                stage_name="Similarity Evaluation"

            )

            status = evaluation["status"]

            # ----------------------------------------------
            # INVALID SIMILARITY STATUS
            # ----------------------------------------------

            if status not in ("ACCEPT", "REJECT"):

                rejected_ideas.append({

                    "title": idea["title"],

                    "description": idea["description"],

                    "rejection_reason": (
                        f"Unexpected similarity status: {status}"
                    ),

                    "rejection_type": "SIMILARITY_EVALUATION_ERROR"

                })

                logger.warning(
                    "Unexpected similarity status. "
                    "Generating another idea..."
                )

                continue

            # ----------------------------------------------
            # LEVEL 11: EXCEL LOGGING
            # ----------------------------------------------

            log_row = await execute_stage(

                operation=lambda: stage_log_idea(
                    user,
                    selected_category,
                    idea,
                    category_result,
                    difficulty_result,
                    evaluation,
                    matched_idea,
                    vector_similarity,
                    logger
                ),

                logger=logger,

                stage_name="Similarity Excel Logging"

            )

            # ----------------------------------------------
            # SIMILARITY REJECTION
            # ----------------------------------------------

            if status == "REJECT":

                rejected_ideas.append({

                    "title": idea["title"],

                    "description": idea["description"],

                    "rejection_reason": evaluation.get(
                        "decision_reason"
                    ),

                    "rejection_type": "SIMILARITY",

                    "similarity_percentage": evaluation.get(
                        "max_similarity_percentage"
                    )

                })

                logger.warning(
                    f"Idea rejected! Similarity is above "
                    f"{Settings.IDEA_SIMILARITY_THRESHOLD}%."
                )

                logger.info(
                    "Generating another idea..."
                )

                continue

            # ----------------------------------------------
            # IDEA ACCEPTED
            # ----------------------------------------------

            logger.info(
                "IDEA PASSED CATEGORY AND SIMILARITY EVALUATION."
            )

            # ----------------------------------------------
            # LEVEL 12: POSTGRESQL SAVE
            # ----------------------------------------------

            saved_idea = await execute_stage(

                operation=lambda: stage_save_idea(
                    db,
                    user,
                    selected_category,
                    idea,
                    logger
                ),

                logger=logger,

                stage_name="PostgreSQL Save"

            )

            # ----------------------------------------------
            # LEVEL 13: UPDATE EXCEL
            # ----------------------------------------------

            try:

                await execute_stage(

                    operation=lambda: stage_update_excel(
                        log_row,
                        saved_idea,
                        logger
                    ),

                    logger=logger,

                    stage_name="Excel Update"

                )

            except Exception:

                logger.exception(
                    "Excel update failed, but idea is already "
                    "saved in PostgreSQL."
                )

            # ----------------------------------------------
            # LEVEL 14: CHROMADB INDEXING
            # ----------------------------------------------

            try:

                await execute_stage(

                    operation=lambda: stage_index_saved_idea(
                        saved_idea,
                        logger
                    ),

                    logger=logger,

                    stage_name="Accepted Idea ChromaDB Indexing"

                )

            except Exception:

                logger.exception(
                    "ChromaDB indexing failed, but idea is "
                    "already saved in PostgreSQL."
                )

            logger.info(
                "IDEA SAVED SUCCESSFULLY."
            )

            break

        # --------------------------------------------------
        # PIPELINE COMPLETED
        # --------------------------------------------------

        logger.info("=" * 60)
        logger.info(
            "AGENT PIPELINE COMPLETED SUCCESSFULLY"
        )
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

    except Exception as error:

        logger.exception(
            f"Unexpected pipeline error: {error}"
        )

        raise

    finally:

        try:

            db.close()

            logger.info(
                "Database session closed."
            )

        except Exception:

            logger.exception(
                "Database session close failed."
            )

        cleanup_memory(logger)

        # Do not close/remove shared logger handlers here.
