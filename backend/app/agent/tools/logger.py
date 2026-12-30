
import logging
from pathlib import Path
from datetime import datetime


def get_agent_logger(folder_name="default"):

    # Dynamic backend directory
    backend_dir = Path(__file__).resolve().parents[3]

    # Dynamic agent log directory
    log_dir = backend_dir / "log" / "agent" / folder_name
    log_dir.mkdir(parents=True, exist_ok=True)

    # Dynamic log filename
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
    log_file = log_dir / f"agent_{timestamp}.log"

    # Logger
    logger = logging.getLogger(f"agent_{timestamp}")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    # Formatter
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    # File Handler
    file_handler = logging.FileHandler(
        log_file,
        encoding="utf-8"
    )
    file_handler.setFormatter(formatter)

    # Console Handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # Attach handlers
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger
