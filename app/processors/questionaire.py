from ..schemas import SCHEMA_REGISTRY
from ..services.bigquery_service import BigQueryService
from ..services.logging_service import LoggingService
import logging
import uuid
import pandas as pd


class QuestionnaireProcessor:

    def __init__(self, department):

        if department not in SCHEMA_REGISTRY:
            raise ValueError("Unknown department")

        self.schema = SCHEMA_REGISTRY[department]()
        self.fixed_mapping = self.schema.fixed_column_mapping()
        self.fixed_cols = list(self.fixed_mapping.values())
        self.department = department
        self.table_name = self.schema.table_name()

        self.bq = BigQueryService(self.table_name)
        self.logger = LoggingService()


    def transform(self, data, metadata):

        df = pd.DataFrame(data)

        # Rename raw → standardized
        df = df.rename(columns=self.fixed_mapping)

        # Identify question columns
        question_cols = [
            c for c in df.columns
            if c not in self.fixed_cols
        ]

        df_long = df.melt(
            id_vars=self.fixed_cols,
            value_vars=question_cols,
            var_name="question",
            value_name="answer"
        )

        # Metadata enrichment
        df_long["quiz_name"] = metadata.get("quiz_name")
        df_long["data_source"] = metadata.get("source")
        df_long["ingested_at"] = pd.Timestamp.utcnow()

        return df_long[df_long["answer"].notnull()]
        

    def process(self, data, metadata):

        request_id = str(uuid.uuid4())
        logging.info(f"[{request_id}] Processing started")

        try:
            if not isinstance(data, list):
                data = [data]

            df = self.transform(data, metadata)

            # Ensure the destination table exists (with partitioning) before loading
            self.bq.ensure_table(self.fixed_cols)

            self.bq.insert(df)

            self.logger.log(
                department=self.department,
                table_name=self.table_name,
                rows_processed=len(df),
                status="SUCCESS",
                request_id=request_id
            )

            logging.info(f"[{request_id}] Inserted {len(df)} rows")

        except Exception as e:

            logging.exception(f"[{request_id}] Failed")

            self.logger.log(
                department=self.department,
                table_name=self.table_name,
                rows_processed=0,
                status="FAILED",
                error_message=str(e),
                request_id=request_id
            )

            raise


    # def process(self, rows):
    #     df = pd.DataFrame(rows)
    #     df_long = self.transform(df)
    #     self.bq.ensure_table(self.fixed_cols)
    #     self.bq.insert(df_long)
