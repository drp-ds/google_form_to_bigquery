from google.cloud import bigquery
import os 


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
        job = self.client.load_table_from_dataframe(
            df,
            self.table_id,
            job_config=bigquery.LoadJobConfig(write_disposition="WRITE_APPEND")
        )
        job.result()
