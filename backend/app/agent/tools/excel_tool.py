
from pathlib import Path
from datetime import datetime
from uuid import uuid4

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment


BACKEND_DIR = Path(__file__).resolve().parents[3]

LOG_DIR = BACKEND_DIR / "agent_logs"
EXCEL_FILE = LOG_DIR / "idea_log.xlsx"


HEADERS = [
    "Log_ID",
    "Generated_At",
    "Status",
    "Idea_ID",
    "User_ID",
    "Username",
    "Category",
    "Idea_Title",
    "Idea_Description",

    # Category Validation
    "Category_Status",
    "Actual_Category",
    "Category_Relevance",
    "Category_Reason",

    # Similarity Evaluation
    "Conceptual_Similarity",
    "Vector_Similarity",
    "Matched_Idea_ID",
    "Matched_Idea_Title",
    "Matched_Idea_Category",
    "Matched_Idea_Description",

    # Idea Difficulty Evaluation
    "Difficulty_Level",
    "Difficulty_Score",
    "Difficulty_Reason",

    # Real World Impact Evaluation
    "Impact_Level",
    "Real_World_Impact",

    # Practical Project Use Cases
    "Project_Use_Cases",

    # Development Time Estimation
    "Estimated_Working_Hours_Per_Day",
    "Development_Hours_Without_AI",
    "Development_Time_Without_AI",
    "Development_Hours_With_AI",
    "Development_Time_With_AI",
    "Development_Time_Reason",
    "Time_Saved_Hours",
    "Time_Saved",
    "Time_Saved_Percentage",

    # Final Decision
    "Decision_Reason"
]


def style_header(cell):

    cell.font = Font(
        bold=True,
        color="FFFFFF"
    )

    cell.fill = PatternFill(
        start_color="FF7900",
        end_color="FF7900",
        fill_type="solid"
    )

    cell.alignment = Alignment(
        horizontal="center",
        vertical="center",
        wrap_text=True
    )


def get_workbook():

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    if EXCEL_FILE.exists():

        workbook = load_workbook(EXCEL_FILE)

        if "Idea_Log" in workbook.sheetnames:
            sheet = workbook["Idea_Log"]
        else:
            sheet = workbook.active
            sheet.title = "Idea_Log"

        existing_headers = [
            cell.value for cell in sheet[1]
        ]

        # Add missing columns without deleting old data
        for header in HEADERS:

            if header not in existing_headers:

                next_column = sheet.max_column + 1

                cell = sheet.cell(
                    row=1,
                    column=next_column,
                    value=header
                )

                style_header(cell)

                sheet.column_dimensions[
                    cell.column_letter
                ].width = 35

                existing_headers.append(header)

        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions

        workbook.save(EXCEL_FILE)

        return workbook, sheet

    workbook = Workbook()

    sheet = workbook.active
    sheet.title = "Idea_Log"

    sheet.append(HEADERS)

    for cell in sheet[1]:
        style_header(cell)

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions

    # Set column widths
    for cell in sheet[1]:

        column_letter = cell.column_letter

        if cell.value in [
            "Idea_Description",
            "Category_Reason",
            "Matched_Idea_Description",
            "Difficulty_Reason",
            "Real_World_Impact",
            "Project_Use_Cases",
            "Development_Time_Reason",
            "Decision_Reason"
        ]:
            sheet.column_dimensions[column_letter].width = 60

        else:
            sheet.column_dimensions[column_letter].width = 25

    workbook.save(EXCEL_FILE)

    return workbook, sheet


def append_idea_log(data):

    workbook, sheet = get_workbook()

    log_id = str(uuid4())

    project_use_cases = data.get("project_use_cases")

    # Convert use cases list into readable Excel cell text
    if isinstance(project_use_cases, list):

        project_use_cases = "\n".join(
            f"{index}. {use_case}"
            for index, use_case in enumerate(
                project_use_cases,
                start=1
            )
        )

    row_data = {
        "Log_ID": log_id,
        "Generated_At": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        "Status": data.get("status"),
        "Idea_ID": data.get("idea_id"),
        "User_ID": str(data.get("user_id")) if data.get("user_id") else None,
        "Username": data.get("username"),
        "Category": data.get("category"),
        "Idea_Title": data.get("title"),
        "Idea_Description": data.get("description"),

        # Category Validation
        "Category_Status": data.get("category_status"),
        "Actual_Category": data.get("actual_category"),
        "Category_Relevance": data.get("category_relevance"),
        "Category_Reason": data.get("category_reason"),

        # Similarity Evaluation
        "Conceptual_Similarity": data.get(
            "conceptual_similarity"
        ),
        "Vector_Similarity": data.get("vector_similarity"),
        "Matched_Idea_ID": data.get("matched_idea_id"),
        "Matched_Idea_Title": data.get("matched_idea_title"),
        "Matched_Idea_Category": data.get(
            "matched_idea_category"
        ),
        "Matched_Idea_Description": data.get(
            "matched_idea_description"
        ),

        # Idea Difficulty Evaluation
        "Difficulty_Level": data.get("difficulty_level"),
        "Difficulty_Score": data.get("difficulty_score"),
        "Difficulty_Reason": data.get("difficulty_reason"),

        # Real World Impact Evaluation
        "Impact_Level": data.get("impact_level"),
        "Real_World_Impact": data.get("real_world_impact"),

        # Practical Project Use Cases
        "Project_Use_Cases": project_use_cases,

        # Development Time Estimation
        "Estimated_Working_Hours_Per_Day": data.get(
            "estimated_working_hours_per_day"
        ),
        "Development_Hours_Without_AI": data.get(
            "development_hours_without_ai"
        ),
        "Development_Time_Without_AI": data.get(
            "development_time_without_ai"
        ),
        "Development_Hours_With_AI": data.get(
            "development_hours_with_ai"
        ),
        "Development_Time_With_AI": data.get(
            "development_time_with_ai"
        ),
        "Development_Time_Reason": data.get(
            "development_time_reason"
        ),
        "Time_Saved_Hours": data.get("time_saved_hours"),
        "Time_Saved": data.get("time_saved"),
        "Time_Saved_Percentage": data.get(
            "time_saved_percentage"
        ),

        # Final Decision
        "Decision_Reason": data.get("decision_reason")
    }

    headers = [
        cell.value for cell in sheet[1]
    ]

    row = [
        row_data.get(header)
        for header in headers
    ]

    sheet.append(row)

    row_number = sheet.max_row

    # Enable text wrapping for all cells in the new row
    for cell in sheet[row_number]:

        cell.alignment = Alignment(
            vertical="top",
            wrap_text=True
        )

    workbook.save(EXCEL_FILE)

    print(f"\nIdea logged in Excel: {EXCEL_FILE}")

    return row_number


def update_idea_log(row_number, idea_id):

    workbook, sheet = get_workbook()

    headers = [
        cell.value for cell in sheet[1]
    ]

    if "Idea_ID" not in headers:
        raise ValueError("Idea_ID column not found in Excel.")

    idea_id_column = headers.index("Idea_ID") + 1

    sheet.cell(
        row=row_number,
        column=idea_id_column,
        value=str(idea_id)
    )

    workbook.save(EXCEL_FILE)

    print("\nExcel log updated with PostgreSQL Idea ID.")


def clear_old_logs():

    if not EXCEL_FILE.exists():
        print("Excel log file does not exist.")
        return

    workbook, sheet = get_workbook()

    if sheet.max_row > 1:

        sheet.delete_rows(
            2,
            sheet.max_row - 1
        )

    sheet.auto_filter.ref = sheet.dimensions

    workbook.save(EXCEL_FILE)

    print("\nOld Excel log data cleared.")
    print("Headers preserved.")
