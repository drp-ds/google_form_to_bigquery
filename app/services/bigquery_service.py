from google.cloud import bigquery
import os 
import json
import pandas as pd


class BigQueryService:

    def __init__(self, table_name):
        self.project_id = os.environ.get("PROJECT_ID")
        self.dataset = os.environ.get("DATASET")
        self.client = bigquery.Client()
        self.table_id = f"{self.project_id}.{self.dataset}.{table_name}"

    def ensure_table(self, fixed_cols):
        try:
            self.client.get_table(self.table_id)
            return
        except Exception:
            pass

        schema = []

        for col in fixed_cols:
            schema.append(bigquery.SchemaField(col, "STRING"))

        schema.append(bigquery.SchemaField("question", "STRING"))
        schema.append(bigquery.SchemaField("answer", "STRING"))

        # Metadata columns
        schema.append(bigquery.SchemaField("quiz_name", "STRING"))
        schema.append(bigquery.SchemaField("data_source", "STRING"))
        schema.append(bigquery.SchemaField("ingested_at", "TIMESTAMP"))

        table = bigquery.Table(self.table_id, schema=schema)

        # Partition by ingested_at
        table.time_partitioning = bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY,
            field="ingested_at"
        )
        
        self.client.create_table(table)

    def insert(self, df):
        # Make a copy and sanitize types so Arrow can convert the DataFrame
        df = df.copy()

        # Ensure ingested_at is a pandas datetime (naive UTC) or python datetime
        if "ingested_at" in df.columns:
            try:
                df["ingested_at"] = pd.to_datetime(df["ingested_at"]) 
            except Exception:
                # fallback: leave as-is and let BigQuery client surface errors
                pass

        # Convert any dict/list objects to JSON strings (Arrow can't handle nested Python objects)
        for col in df.columns:
            if df[col].dtype == object:
                if df[col].apply(lambda x: isinstance(x, (dict, list))).any():
                    df[col] = df[col].apply(lambda x: json.dumps(x) if isinstance(x, (dict, list)) else x)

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