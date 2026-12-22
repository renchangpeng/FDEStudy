import json
import logging

class JSONFormatter(logging.Formatter):
    def format(self, record:logging.LogRecord) -> str:
        log_data = {
            "level": record.levelname,
            "message": record.getMessage(),
            "time": self.formatTime(record),
        }

        return json.dumps(log_data, ensure_ascii=False)