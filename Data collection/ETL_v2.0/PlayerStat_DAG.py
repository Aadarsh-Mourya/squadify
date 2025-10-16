'''this will be the DAG for the player stats to be extracted, transformed and loaded into the database'''
# PlayerStat_DAG.py

from airflow import DAG
from airflow.operators.python import PythonOperator

from datetime import datetime, timedelta

from transformer import PlayerStatTransform
from extractor import PlayerStatExtract
from PlayerStat_load import PlayerStatLoad

import pandas as pd

"""This script defines an Airflow DAG for extracting, transforming, and loading player statistics data.
It uses the PlayerStatExtract, PlayerStatTransform, and PlayerStatLoad classes to perform the ETL process."""


# Define default arguments for the DAG
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2023, 10, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# Define the DAG
dag = DAG(
    'player_stat_etl',
    default_args=default_args,
    description='ETL process for IPL player statistics',
    schedule_interval=timedelta(days=1),
)


# Define the extract task
def extract_player_stats():
    """Extract player statistics data. """
    extractor = PlayerStatExtract()
    df = extractor.scrape_all_stats()
    return df

# Define the transform task
def transform_player_stats(df: pd.DataFrame):
    """Transform player statistics data."""
    transformer = PlayerStatTransform(df)
    transformed_df = transformer.transformed_df
    return transformed_df

# Define the load task
def load_player_stats(df: pd.DataFrame):
    """Load player statistics data into the database."""
    loader = PlayerStatLoad(df)
    loader.load_to_database()


# Define the Airflow tasks
extract_task = PythonOperator(
    task_id='extract_player_stats',
    python_callable=extract_player_stats,
    dag=dag,
)
transform_task = PythonOperator(
    task_id='transform_player_stats',
    python_callable=transform_player_stats,
    op_kwargs={'df': '{{ task_instance.xcom_pull(task_ids="extract_player_stats") }}'},
    dag=dag,
)   

load_task = PythonOperator(
    task_id='load_player_stats',
    python_callable=load_player_stats,
    op_kwargs={'df': '{{ task_instance.xcom_pull(task_ids="transform_player_stats") }}'},
    dag=dag,
)

# Set task dependencies
extract_task >> transform_task >> load_task