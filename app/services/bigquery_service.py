import logging
from google.cloud import bigquery
import os 
import json
import pandas as pd

logger = logging.getLogger(__name__)

class BigQueryService:

    def __init__(self, table_name):
        self.project_id = os.environ.get("PROJECT_ID")
        self.dataset = os.environ.get("DATASET")
        self.client = bigquery.Client()
        self.table_id = f"{self.project_id}.{self.dataset}.{table_name}"

    def ensure_table(self, fixed_cols):
        try:
            self.client.get_table(self.table_id)
            logger.info("Table already exists. No action taken.")
            return
        except Exception:
            logger.info(f"Table does not exist. Creating new table {self.table_id}.")
            pass

        schema = [bigquery.SchemaField(col, "STRING") for col in fixed_cols]
        schema.extend([
                bigquery.SchemaField("question", "STRING"),
                bigquery.SchemaField("answer", "STRING"),
                bigquery.SchemaField("quiz_name", "STRING"),
                bigquery.SchemaField("data_source", "STRING"),
                bigquery.SchemaField("ingested_at", "TIMESTAMP"),
            ])

        # schema = []

        # for col in fixed_cols:
        #     schema.append(bigquery.SchemaField(col, "STRING"))

        # schema.append(bigquery.SchemaField("question", "STRING"))
        # schema.append(bigquery.SchemaField("answer", "STRING"))

        # # Metadata columns
        # schema.append(bigquery.SchemaField("quiz_name", "STRING"))
        # schema.append(bigquery.SchemaField("data_source", "STRING"))
        # schema.append(bigquery.SchemaField("ingested_at", "TIMESTAMP"))

        table = bigquery.Table(self.table_id, schema=schema)

        # Partition by ingested_at
        table.time_partitioning = bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY,
            field="ingested_at"
        )
        
        table.clustering_fields = ["quiz_name"]
        
        self.client.create_table(table)
        logger.info(f"Table {self.table_id} created successfully.")

    def insert(self, df):
      
        job = self.client.load_table_from_dataframe(
            df,
            self.table_id,
            job_config=bigquery.LoadJobConfig(write_disposition="WRITE_APPEND")
        )
        job.result()

    def insert_rows(self, rows: list[dict]):
        errors = self.client.insert_rows_json(self.table_id, rows)

        if errors:
            raise Exception(f"BigQuery insert errors: {errors}")