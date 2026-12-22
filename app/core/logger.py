import logging
import sys

from app.core.json_formatter import JSONFormatter

logger = logging.getLogger("ai_fde")
logger.setLevel(logging.INFO)

handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JSONFormatter())

logger.addHandler(handler)
