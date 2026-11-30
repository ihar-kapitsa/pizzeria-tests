import logging
import re
from logging.handlers import RotatingFileHandler
from pathlib import Path


LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)


def setup_logger(name: str) -> logging.Logger:
    """Настраивает логгер: INFO в консоль, DEBUG в файл."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)
    formatter = logging.Formatter(
        "[%(levelname)s][%(asctime)s][%(name)s] %(message)s"
    )

    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        LOG_DIR / "tests.log", maxBytes=5_000_000, backupCount=3, encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    logger.addHandler(console)
    logger.addHandler(file_handler)
    return logger


def parse_price(text: str) -> float:
    """'435,00₽' → 435.0"""
    match = re.search(r"\d[\d\s]*(?:,\d{2})?", text)
    if not match:
        raise AssertionError(f"Не удалось распарсить цену: {text!r}")
    return float(match.group().replace(" ", "").replace("\n", "").replace(",", "."))