from datetime import datetime, timezone
import uuid
from services.bigquery_service import BigQueryService

class LoggingService:

    def __init__(self):
        self.bq = BigQueryService("questionnaire_extraction_state")

    def log(
        self,
        department,
        table_name,
        rows_processed,
        status,
        error_message=None,
        request_id=None,
    ):
        if not request_id:
            request_id = str(uuid.uuid4())

        row = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "department": department,
            "table_name": table_name,
            "rows_processed": rows_processed,
            "status": status,
            "error_message": error_message,
            "request_id": request_id,
        }

        self.bq.insert_rows([row])

        return request_id
