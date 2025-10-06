"""
data_ingestion.py

This module provides functions for ingesting data from a local SQLite database and remote CSV files.
It includes error handling and logging to ensure robust and traceable execution.

Functions:
- create_db_engine: Establishes a connection to a SQLite database.
- query_data: Executes a SQL query and returns the result as a Pandas DataFrame.
- read_from_web_CSV: Loads a CSV file from a web URL into a Pandas DataFrame.
"""

from sqlalchemy import create_engine, text
import logging
import pandas as pd

# Name our logger so we know that logs from this module come from the data_ingestion module
logger = logging.getLogger('data_ingestion')

# Set a basic logging message up that prints out a timestamp, the name of our logger, and the message
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')


def create_db_engine(db_path):
    """
    Creates a SQLAlchemy engine for a given SQLite database path.

    Parameters:
        db_path (str): The database connection string (e.g., 'sqlite:///path/to/database.db').

    Returns:
        sqlalchemy.engine.Engine: A SQLAlchemy engine object.

    Raises:
        Exception: If the engine creation or connection test fails.
    """
    try:
        db_path = r"C:\Users\rouai\OneDrive\Desktop\code\ALX\Maji_Ndogo_farm_survey_small.db"
        engine = create_engine(f"sqlite:///{db_path}")
        # Test connection
        with engine.connect() as conn:
            pass
        # test if the database engine was created successfully
        logger.info("Database engine created successfully.")
        return engine # Return the engine object if it all works well
    except ImportError: #If we get an ImportError, inform the user SQLAlchemy is not installed
        logger.error("SQLAlchemy is required to use this function. Please install it first.")
        raise e
    except Exception as e:# If we fail to create an engine inform the user
        logger.error(f"Failed to create database engine. Error: {e}")
        raise e
    
def query_data(engine, sql_query):
    """
    Executes a SQL query using a provided SQLAlchemy engine and returns the result as a DataFrame.

    Parameters:
        engine (sqlalchemy.engine.Engine): A valid SQLAlchemy engine.
        sql_query (str): A SQL query string.

    Returns:
        pd.DataFrame: The result of the query.

    Raises:
        ValueError: If the query returns an empty DataFrame.
        Exception: For any other errors during query execution.
    """
    try:
        with engine.connect() as connection:
            df = pd.read_sql_query(text(sql_query), connection)
        if df.empty:
            # Log a message or handle the empty DataFrame scenario as needed
            msg = "The query returned an empty DataFrame."
            logger.error(msg)
            raise ValueError(msg)
        logger.info("Query executed successfully.")
        return df
    except ValueError as e: 
        logger.error(f"SQL query failed. Error: {e}")
        raise e
    except Exception as e:
        logger.error(f"An error occurred while querying the database. Error: {e}")
        raise e
    
def read_from_web_CSV(URL):
    """
    Reads a CSV file from a given web URL and returns it as a Pandas DataFrame.

    Parameters:
        URL (str): The URL pointing to the CSV file.

    Returns:
        pd.DataFrame: The loaded data.

    Raises:
        pd.errors.EmptyDataError: If the CSV file is empty or invalid.
        Exception: For any other errors during file retrieval.
    """
    try:
        df = pd.read_csv(URL)
        logger.info("CSV file read successfully from the web.")
        return df
    except pd.errors.EmptyDataError as e:
        logger.error("The URL does not point to a valid CSV file. Please check the URL and try again.")
        raise e
    except Exception as e:
        logger.error(f"Failed to read CSV from the web. Error: {e}")
        raise e
    