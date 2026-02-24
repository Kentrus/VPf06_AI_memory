"""OCR изображений через EasyOCR (русский + английский, без внешнего Tesseract)."""
from pathlib import Path
from typing import Optional

import easyocr
from log_helper import get_log

log = get_log()

_reader: Optional[easyocr.Reader] = None


def _get_reader():
    """Ленивая инициализация Reader (первый вызов загружает модели)."""
    global _reader
    if _reader is None:
        log.info("Загрузка моделей EasyOCR (русский, английский)...")
        _reader = easyocr.Reader(["ru", "en"], gpu=False)
    return _reader


def extract_text_from_image(image_path: Path) -> Optional[str]:
    """Вернуть распознанный текст или None."""
    try:
        path_str = str(Path(image_path).resolve())
        reader = _get_reader()
        result = reader.readtext(path_str)
        text = " ".join(item[1] for item in result).strip()
        log.info("OCR: извлечено %s символов", len(text))
        return text if text else None
    except Exception as e:
        log.info("Ошибка OCR: %s", e)
        return None
