
import os
import json
import math
import asyncio
import httpx

from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.models import User, Idea
from app.schemas.idea_sc import GenerateIdeaRequest, AiIdeaCreate
from app.core.config import Settings

from app.core.prromt import (
    generate_idea_system_prompt,
    generate_unexplored_idea_system_prompt,
    evaluate_idea_similarity_prompt,
    generate_category_validation_prompt,
    evaluate_project_difficulty_prompt,
    calculate_development_time
)


# ==========================================================
# OLLAMA CONFIGURATION
# ==========================================================

OLLAMA_JOB_POLL_INTERVAL = 2
OLLAMA_JOB_MAX_WAIT = 1800

RANDOM_USER_API = "https://randomuser.me/api/"


# ==========================================================
# SERVICE ERROR
# ==========================================================

class ServiceError(Exception):

    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


# ==========================================================
# OLLAMA RESPONSE - ASYNC
# ==========================================================

async def generate_ollama_response(prompt, temperature=0):

    model = Settings.MODEL

    if not model:
        raise ServiceError(500, "MODEL is not configured")

    ollama_host = (
        getattr(Settings, "OLLAMA_HOST", None)
        or "http://127.0.0.1:11434"
    ).rstrip("/")

    use_proxy = Settings.ALLOW_OLLAMA_USE_PROXY

    proxy_token = getattr(Settings, "OLLAMA_PROXY_TOKEN", None)

    if use_proxy and not proxy_token:
        raise ServiceError(
            500,
            "OLLAMA_PROXY_TOKEN is required when ALLOW_OLLAMA_USE_PROXY=True"
        )

    payload = {
        "model": model,
        "prompt": prompt,
        "format": "json",
        "stream": False,
        "options": {
            "temperature": temperature
        }
    }

    timeout = httpx.Timeout(
        OLLAMA_JOB_MAX_WAIT,
        connect=30
    )

    try:

        async with httpx.AsyncClient(timeout=timeout) as client:

            # --------------------------------------------------
            # LOCAL OLLAMA
            # --------------------------------------------------

            if not use_proxy:

                response = await client.post(
                    f"{ollama_host}/api/generate",
                    json=payload
                )

                response.raise_for_status()

                result = response.json()

                generated_text = result.get("response", "")

                if (
                    not isinstance(generated_text, str)
                    or not generated_text.strip()
                ):
                    raise ServiceError(
                        502,
                        "Ollama returned an empty response"
                    )

                return generated_text

            # --------------------------------------------------
            # LIVE OLLAMA PROXY
            # --------------------------------------------------

            proxy_headers = {
                "Authorization": f"Bearer {proxy_token}"
            }

            # STEP 1: CREATE JOB

            response = await client.post(
                f"{ollama_host}/proxy/jobs/generate",
                json=payload,
                headers=proxy_headers
            )

            response.raise_for_status()

            job_data = response.json()
            job_id = job_data.get("job_id")

            if not job_id:
                raise ServiceError(
                    502,
                    "Proxy did not return a generation job ID"
                )

            # STEP 2: POLL JOB

            start_time = asyncio.get_running_loop().time()

            while True:

                elapsed_time = (
                    asyncio.get_running_loop().time() - start_time
                )

                if elapsed_time > OLLAMA_JOB_MAX_WAIT:
                    raise ServiceError(
                        504,
                        "Ollama generation exceeded maximum wait time"
                    )

                status_response = await client.get(
                    f"{ollama_host}/proxy/jobs/{job_id}",
                    headers=proxy_headers
                )

                status_response.raise_for_status()

                job_status = status_response.json()
                current_status = job_status.get("status")

                # COMPLETED

                if current_status == "completed":

                    result = job_status.get("result")

                    if not isinstance(result, dict):
                        raise ServiceError(
                            502,
                            "Invalid Ollama job result"
                        )

                    generated_text = result.get("response", "")

                    if (
                        not isinstance(generated_text, str)
                        or not generated_text.strip()
                    ):
                        raise ServiceError(
                            502,
                            "Ollama returned an empty response"
                        )

                    return generated_text

                # FAILED

                if current_status == "failed":
                    raise ServiceError(
                        502,
                        f"Ollama generation failed: {job_status.get('error')}"
                    )

                # UNKNOWN STATUS

                if current_status not in ("queued", "running"):
                    raise ServiceError(
                        502,
                        f"Unknown job status: {current_status}"
                    )

                await asyncio.sleep(OLLAMA_JOB_POLL_INTERVAL)

    except ServiceError:
        raise

    except httpx.HTTPStatusError as error:
        raise ServiceError(
            error.response.status_code,
            f"Ollama HTTP error: {error.response.text}"
        )

    except httpx.HTTPError as error:
        raise ServiceError(
            502,
            f"Unable to communicate with Ollama: {str(error)}"
        )

    except Exception as error:
        raise ServiceError(
            500,
            f"Unexpected Ollama error: {str(error)}"
        )


# ==========================================================
# GET RANDOM USER - ASYNC HTTP
# ==========================================================

async def get_random_user(db: Session):

    try:

        # RandomUser API call is asynchronous.

        async with httpx.AsyncClient(
            timeout=httpx.Timeout(10)
        ) as client:

            response = await client.get(
                RANDOM_USER_API,
                params={"results": 1}
            )

            response.raise_for_status()

            response_data = response.json()

        user_json = response_data["results"][0]

        email = user_json["email"].lower().strip()

        username = (
            f"@{user_json['login']['username'].strip().lstrip('@')}"
        )

        # NOTE:
        # These database operations are still synchronous.
        # They will become asynchronous after the AsyncSession migration.

        existing_user = db.query(User).filter(
            or_(
                User.email == email,
                User.username == username
            )
        ).first()

        if existing_user:
            raise ServiceError(
                409,
                "Email or username already registered"
            )

        user = User(
            username=username,
            email=email,
            password_hash=None,
            first_name=user_json["name"]["first"],
            last_name=user_json["name"]["last"],
            category="AI",
            role="USER",
            is_subscriber=False
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        return user

    except ServiceError:
        raise

    except (KeyError, IndexError, TypeError):

        db.rollback()

        raise ServiceError(
            502,
            "Invalid response from Random User API"
        )

    except httpx.HTTPError:

        db.rollback()

        raise ServiceError(
            502,
            "Unable to fetch user from Random User API"
        )

    except Exception:

        db.rollback()

        raise ServiceError(
            500,
            "Unable to create random user"
        )


# ==========================================================
# GENERATE IDEA - ASYNC
# ==========================================================

async def generate_idea(
    payload: GenerateIdeaRequest,
    rejected_ideas=None
):

    try:

        response_text = await generate_ollama_response(
            prompt=generate_idea_system_prompt(
                payload.category,
                rejected_ideas
            ),
            temperature=0.7
        )

        idea = json.loads(response_text)

        if not isinstance(idea, dict):
            raise ValueError("Invalid idea format")

        title = idea.get("type")
        description = idea.get("request")

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Invalid project title")

        if not isinstance(description, str) or not description.strip():
            raise ValueError("Invalid project request")

        return {
            "title": title.strip(),
            "description": description.strip()
        }

    except ServiceError:
        raise

    except (ValueError, KeyError, TypeError) as error:
        raise ServiceError(
            502,
            f"Invalid response generated by LLM: {str(error)}"
        )


# ==========================================================
# GENERATE UNEXPLORED IDEA - ASYNC
# ==========================================================

async def generate_unexplored_idea(
    payload: GenerateIdeaRequest,
    rejected_ideas=None
):

    try:

        response_text = await generate_ollama_response(
            prompt=generate_unexplored_idea_system_prompt(
                payload.category,
                rejected_ideas
            ),
            temperature=0.7
        )

        idea = json.loads(response_text)

        if not isinstance(idea, dict):
            raise ValueError("Invalid idea format")

        title = idea.get("type")
        description = idea.get("request")

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Invalid project title")

        if not isinstance(description, str) or not description.strip():
            raise ValueError("Invalid project request")

        return {
            "title": title.strip(),
            "description": description.strip()
        }

    except ServiceError:
        raise

    except (ValueError, KeyError, TypeError) as error:
        raise ServiceError(
            502,
            f"Invalid response generated by LLM: {str(error)}"
        )


# ==========================================================
# VALIDATE IDEA CATEGORY - ASYNC
# ==========================================================

async def validate_idea_category(
    selected_category,
    available_categories,
    idea
):

    try:

        response_text = await generate_ollama_response(
            prompt=generate_category_validation_prompt(
                selected_category=selected_category,
                available_categories=available_categories,
                title=idea["title"],
                description=idea["description"]
            ),
            temperature=0
        )

        result = json.loads(response_text)

        if not isinstance(result, dict):
            raise ValueError("Invalid response format")

        status = result.get("status")
        actual_category = result.get("actual_category")
        relevance_score = result.get("relevance_score")
        reason = result.get("reason")

        if status not in ["MATCH", "MISMATCH"]:
            raise ValueError("Invalid category status")

        if actual_category not in available_categories:
            raise ValueError(
                "Actual category is not present in database"
            )

        if (
            not isinstance(relevance_score, (int, float))
            or isinstance(relevance_score, bool)
            or not 0 <= relevance_score <= 100
        ):
            raise ValueError("Invalid relevance score")

        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("Invalid validation reason")

        return {
            "selected_category": selected_category,
            "actual_category": actual_category,
            "status": status,
            "relevance_score": relevance_score,
            "reason": reason.strip()
        }

    except ServiceError:
        raise

    except (ValueError, KeyError, TypeError) as error:
        raise ServiceError(
            502,
            f"Invalid category validation response: {str(error)}"
        )


# ==========================================================
# EVALUATE PROJECT DIFFICULTY - ASYNC
# ==========================================================

async def evaluate_project_difficulty(
    idea,
    daily_working_hours=7
):

    try:

        if (
            not isinstance(daily_working_hours, (int, float))
            or isinstance(daily_working_hours, bool)
            or not 6 <= daily_working_hours <= 8
        ):
            raise ValueError(
                "Daily working hours must be between 6 and 8."
            )

        response_text = await generate_ollama_response(
            prompt=evaluate_project_difficulty_prompt(
                title=idea["title"],
                description=idea["description"]
            ),
            temperature=0
        )

        result = json.loads(response_text)

        if not isinstance(result, dict):
            raise ValueError(
                "Response must be a JSON object."
            )

        level = result.get("difficulty_level")
        score = result.get("difficulty_score")
        difficulty_reason = result.get("difficulty_reason")

        valid_levels = [
            "EASY",
            "MEDIUM",
            "HARD",
            "VERY HARD"
        ]

        if level not in valid_levels:
            raise ValueError("Invalid difficulty level.")

        if (
            not isinstance(score, (int, float))
            or isinstance(score, bool)
            or not math.isfinite(score)
            or not 0 <= score <= 100
        ):
            raise ValueError(
                "Difficulty score must be between 0 and 100."
            )

        if (
            not isinstance(difficulty_reason, str)
            or not difficulty_reason.strip()
        ):
            raise ValueError(
                "Difficulty reason is missing."
            )

        expected_level = (
            "EASY" if score <= 25 else
            "MEDIUM" if score <= 50 else
            "HARD" if score <= 75 else
            "VERY HARD"
        )

        level = expected_level

        impact_level = result.get("impact_level")
        real_world_impact = result.get("real_world_impact")

        valid_impact_levels = [
            "LOW",
            "MEDIUM",
            "HIGH",
            "VERY HIGH"
        ]

        if impact_level not in valid_impact_levels:
            raise ValueError("Invalid impact level.")

        if (
            not isinstance(real_world_impact, str)
            or not real_world_impact.strip()
        ):
            raise ValueError(
                "Real-world impact explanation is missing."
            )

        project_use_cases = result.get("project_use_cases")

        if (
            not isinstance(project_use_cases, list)
            or not 3 <= len(project_use_cases) <= 5
        ):
            raise ValueError(
                "Project use cases must contain 3 to 5 items."
            )

        validated_use_cases = []

        for use_case in project_use_cases:

            if (
                not isinstance(use_case, str)
                or not use_case.strip()
            ):
                raise ValueError(
                    "Every project use case must be a non-empty string."
                )

            cleaned_use_case = use_case.strip()

            if cleaned_use_case not in validated_use_cases:
                validated_use_cases.append(cleaned_use_case)

        if not 3 <= len(validated_use_cases) <= 5:
            raise ValueError(
                "Project use cases must contain 3 to 5 unique items."
            )

        hours_without_ai = result.get(
            "development_hours_without_ai"
        )

        hours_with_ai = result.get(
            "development_hours_with_ai"
        )

        development_time_reason = result.get(
            "development_time_reason"
        )

        if (
            not isinstance(development_time_reason, str)
            or not development_time_reason.strip()
        ):
            raise ValueError(
                "Development time reason is missing."
            )

        development_time = calculate_development_time(
            hours_without_ai=hours_without_ai,
            hours_with_ai=hours_with_ai,
            daily_working_hours=daily_working_hours
        )

        return {
            "difficulty_level": level,
            "difficulty_score": score,
            "difficulty_reason": difficulty_reason.strip(),
            "impact_level": impact_level,
            "real_world_impact": real_world_impact.strip(),
            "project_use_cases": validated_use_cases,
            "estimated_working_hours_per_day": daily_working_hours,

            "development_hours_without_ai": development_time[
                "development_hours_without_ai"
            ],

            "development_time_without_ai": development_time[
                "development_time_without_ai"
            ],

            "development_hours_with_ai": development_time[
                "development_hours_with_ai"
            ],

            "development_time_with_ai": development_time[
                "development_time_with_ai"
            ],

            "development_time_reason": development_time_reason.strip(),

            "time_saved_hours": development_time[
                "time_saved_hours"
            ],

            "time_saved": development_time[
                "time_saved"
            ],

            "time_saved_percentage": development_time[
                "time_saved_percentage"
            ]
        }

    except ServiceError:
        raise

    except (ValueError, KeyError, TypeError) as error:
        raise ServiceError(
            502,
            f"Invalid project evaluation response: {str(error)}"
        )


# ==========================================================
# CREATE IDEA - CURRENTLY SYNCHRONOUS DATABASE
# ==========================================================

def create_idea(payload: AiIdeaCreate, db: Session):

    try:

        title = payload.title.strip()
        description = payload.description.strip()

        existing_idea = db.scalar(
            select(Idea).where(
                and_(
                    Idea.category == payload.category,
                    Idea.title == title,
                    Idea.description == description
                )
            )
        )

        if existing_idea:
            raise ServiceError(
                409,
                "Idea already created"
            )

        new_idea = Idea(
            user_id=payload.user_id,
            category=payload.category,
            title=title,
            description=description
        )

        db.add(new_idea)
        db.commit()
        db.refresh(new_idea)

        return new_idea

    except ServiceError:
        raise

    except Exception:

        db.rollback()

        raise ServiceError(
            500,
            "Unable to create idea"
        )


# ==========================================================
# EVALUATE IDEA SIMILARITY - ASYNC
# ==========================================================

async def evaluate_idea_similarity(idea, existing_ideas):

    try:

        response_text = await generate_ollama_response(
            prompt=evaluate_idea_similarity_prompt(
                idea,
                json.dumps(
                    existing_ideas,
                    indent=2
                ),
                Settings.IDEA_SIMILARITY_THRESHOLD
            ),
            temperature=0.7
        )

        result = json.loads(response_text)

        if not isinstance(result, dict):
            raise ValueError(
                "Invalid similarity evaluation response"
            )

        percentage = result.get(
            "max_similarity_percentage"
        )

        if (
            not isinstance(percentage, (int, float))
            or isinstance(percentage, bool)
            or not math.isfinite(percentage)
            or not 0 <= percentage <= 100
        ):
            raise ValueError(
                "Invalid similarity percentage"
            )

        result["status"] = (
            "REJECT"
            if percentage > Settings.IDEA_SIMILARITY_THRESHOLD
            else "ACCEPT"
        )

        return result

    except ServiceError:
        raise

    except (ValueError, KeyError, TypeError) as error:
        raise ServiceError(
            502,
            f"Invalid similarity evaluation response: {str(error)}"
        )
