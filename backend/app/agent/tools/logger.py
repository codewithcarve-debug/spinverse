
import logging
from pathlib import Path
from datetime import datetime


BACKEND_DIR = Path(__file__).resolve().parents[3]
LOG_DIR = BACKEND_DIR / "log" / "agent"


def get_agent_logger():

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")

    log_file = LOG_DIR / f"agent_{timestamp}.log"

    logger = logging.getLogger(f"agent_pipeline_{timestamp}")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    # File handler
    file_handler = logging.FileHandler(
        log_file,
        encoding="utf-8"
    )
    file_handler.setFormatter(formatter)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger
