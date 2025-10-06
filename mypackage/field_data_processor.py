"""
field_data_processor.py

This module defines the FieldDataProcessor class, which ingests, cleans, and transforms
field survey data from a SQLite database and web sources. It includes methods for renaming
columns, applying data corrections, and merging weather station mapping data.
"""

import pandas as pd
import logging
from data_ingestion import create_db_engine, query_data, read_from_web_CSV

# Configuration dictionary
config_params = {
    "sql_query": """SELECT *
        FROM geographic_features
        LEFT JOIN weather_features USING (Field_ID)
        LEFT JOIN soil_and_crop_features USING (Field_ID)
        LEFT JOIN farm_management_features USING (Field_ID)
    """,
    "db_path": "sqlite:///Maji_Ndogo_farm_survey_small.db",
    "columns_to_rename": {
        "Annual_yield": "Crop_type",
        "Crop_type": "Annual_yield"
    },
    "values_to_rename": {
        "cassaval": "cassava",
        "wheatn": "wheat",
        "teaa": "tea"
    },
    "weather_csv_path": "https://raw.githubusercontent.com/Explore-AI/Public-Data/master/Maji_Ndogo/Weather_station_data.csv",
    "weather_mapping_csv": "https://raw.githubusercontent.com/Explore-AI/Public-Data/master/Maji_Ndogo/Weather_data_field_mapping.csv"
}

class FieldDataProcessor:
    """
    A class to ingest, clean, and transform field survey data from a SQLite database and web sources.

    Attributes:
        db_path (str): Path to the SQLite database.
        sql_query (str): SQL query to retrieve field data.
        columns_to_rename (dict): Mapping of column names to swap.
        values_to_rename (dict): Mapping of incorrect crop names to corrected ones.
        weather_map_data (str): URL to the weather station mapping CSV.
        df (pd.DataFrame): The main DataFrame holding field data.
        engine (sqlalchemy.Engine): SQLAlchemy engine for database connection.
    """

    def __init__(self, config_params, logging_level="INFO"):
        """
        Initializes the FieldDataProcessor with configuration parameters and logging.

        Args:
            config_params (dict): Dictionary containing SQL query, paths, and renaming rules.
            logging_level (str): Logging verbosity level ("INFO", "DEBUG", or "NONE").
        """  
        self.db_path = config_params['db_path']
        self.sql_query = config_params["sql_query"]
        self.columns_to_rename = config_params["columns_to_rename"]
        self.values_to_rename = config_params["values_to_rename"]
        self.weather_map_data = config_params["weather_mapping_csv"]


        self.initialize_logging(logging_level)

        # We create empty objects to store the DataFrame and engine in
        self.df = None
        self.engine = None
        
    # This method enables logging in the class.
    def initialize_logging(self, logging_level):
        """
        Sets up logging for the FieldDataProcessor instance.

        Args:
            logging_level (str): Logging verbosity level.
        """
        logger_name = __name__ + ".FieldDataProcessor"
        self.logger = logging.getLogger(logger_name)
        self.logger.propagate = False  # Prevents log messages from being propagated to the root logger

        # Set logging level
        if logging_level.upper() == "DEBUG":
            log_level = logging.DEBUG
        elif logging_level.upper() == "INFO":
            log_level = logging.INFO
        elif logging_level.upper() == "NONE":  # Option to disable logging
            self.logger.disabled = True
            return
        else:
            log_level = logging.INFO  # Default to INFO

        self.logger.setLevel(log_level)

        # Only add handler if not already added to avoid duplicate messages
        if not self.logger.handlers:
            ch = logging.StreamHandler()  # Create console handler
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            ch.setFormatter(formatter)
            self.logger.addHandler(ch)

        # Use self.logger.info(), self.logger.debug(), etc.


    # let's focus only on this part from now on
    def ingest_sql_data(self):
        """
        Connects to the SQLite database and executes the SQL query to load field data.

        Returns:
            pd.DataFrame: Loaded field data.

        Raises:
            Exception: If database connection or query execution fails.
        """
        try:
            self.engine = create_db_engine(self.db_path)
            self.df = query_data(self.engine, self.sql_query)
            self.logger.info("Successfully loaded data.")
            return self.df
        except Exception as e:
            self.logger.error(f"Failed to ingest SQL data: {e}")
            raise
    
    def rename_columns(self):   # Annual_yield and Crop_type must be swapped
        """
        Swaps the names of two columns in the DataFrame using a temporary placeholder.

        Raises:
            Exception: If renaming fails or columns are missing.
        """
        try:
            column1, column2 = list(self.columns_to_rename.keys())[0], list(self.columns_to_rename.values())[0]

            temp_name = "__temp_name_for_swap__"
            while temp_name in self.df.columns:
                temp_name += "_"

            self.df = self.df.rename(columns={column1: temp_name, column2: column1})
            self.df = self.df.rename(columns={temp_name: column2})

            self.logger.info(f"Swapped columns: {column1} with {column2}")
        except Exception as e:
            self.logger.error(f"Failed to rename columns: {e}")
            raise

    def apply_corrections(self, column_name='Crop_type', abs_column='Elevation'):
        """
        Applies corrections to crop type values and ensures elevation values are positive.

        Args:
            column_name (str): Column containing crop types to correct.
            abs_column (str): Column to apply absolute value transformation.

        Raises:
            Exception: If corrections fail or columns are missing.
        """
        try:
            # Ensure the crop map exists
            self.crop_map = self.values_to_rename

            # Apply absolute value correction
            self.df[abs_column] = self.df[abs_column].abs()

            # Apply crop type corrections
            self.df[column_name] = self.df[column_name].apply(lambda crop: self.crop_map.get(crop, crop))

            self.logger.info(f"Applied corrections to '{column_name}' and absolute values to '{abs_column}'.")
        except Exception as e:
            self.logger.error(f"Failed to apply corrections: {e}")
            raise
        
    def weather_station_mapping(self):  # Merge the weather station data to the main DataFrame
        """
        Loads weather station mapping data from a web CSV and merges it with the main DataFrame.

        Raises:
            Exception: If the web CSV cannot be loaded or merge fails.
        """
        try:
            mapping_df = read_from_web_CSV(self.weather_map_data)
            self.df = self.df.merge(mapping_df, on='Field_ID', how='left')
            self.logger.info("Successfully merged weather station mapping data.")
        except Exception as e:
            self.logger.error(f"Failed to merge weather station mapping data: {e}")
            raise
    
    def process(self):  # This process calls the correct methods and applies the changes, step by step. This is the method we will call, and it will call the other methods in order.
        """
        Executes the full data processing pipeline: ingestion, renaming, correction, and merging.

        Raises:
            Exception: If any step in the pipeline fails.
        """
        try:
            self.ingest_sql_data()
            self.rename_columns()
            self.apply_corrections()
            self.weather_station_mapping()
            self.logger.info("Data processing pipeline completed successfully.")
        except Exception as e:
            self.logger.error(f"Data processing failed: {e}")
            raise
            