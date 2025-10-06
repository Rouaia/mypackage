"""
weather_data_processor.py

This module defines the WeatherDataProcessor class, which ingests, parses, and analyzes
weather station data from a remote CSV source. It includes methods for extracting measurements
from text messages using regex patterns and calculating mean values per weather station.
"""

import re
import numpy as np
import pandas as pd
import logging
from data_ingestion import read_from_web_CSV

class WeatherDataProcessor:
    """
    A class to ingest, parse, and analyze weather station data from a remote CSV source.

    Attributes:
        weather_station_data (str): URL to the weather station CSV file.
        patterns (dict): Dictionary of regex patterns used to extract measurements from messages.
        weather_df (pd.DataFrame): DataFrame containing the loaded and processed weather data.
    """
    def __init__(self, config_params, logging_level="INFO"): # Now we're passing in the confi_params dictionary already
        """
        Initializes the WeatherDataProcessor with configuration parameters and logging.

        Args:
            config_params (dict): Dictionary containing the weather CSV path and regex patterns.
            logging_level (str): Logging verbosity level ("INFO", "DEBUG", or "NONE").
        """    
        self.weather_station_data = config_params['weather_csv_path']
        self.patterns = config_params['regex_patterns']
        self.weather_df = None  # Initialize weather_df as None or as an empty DataFrame
        self.initialize_logging(logging_level)

    def initialize_logging(self, logging_level):
        """
        Sets up logging for the WeatherDataProcessor instance.

        Args:
            logging_level (str): Logging verbosity level.
        """
        logger_name = __name__ + ".WeatherDataProcessor"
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

    def weather_station_mapping(self):
        """
        Loads weather station data from the web and stores it in the weather_df attribute.

        Raises:
            Exception: If the CSV cannot be loaded or parsed.
        """    
        self.weather_df = read_from_web_CSV(self.weather_station_data)
        self.logger.info("Successfully loaded weather station data from the web.") 
        # Here, you can apply any initial transformations to self.weather_df if necessary.

    
    def extract_measurement(self, message):
        """
        Extracts a measurement type and value from a message string using regex patterns.

        Args:
            message (str): A message string containing weather data.

        Returns:
            tuple: A tuple (measurement_type, value) if matched, otherwise (None, None).
        """
        for key, pattern in self.patterns.items():
            match = re.search(pattern, message)
            if match:
                self.logger.debug(f"Measurement extracted: {key}")
                return key, float(next((x for x in match.groups() if x is not None)))
        self.logger.debug("No measurement match found.")
        return None, None

    def process_messages(self):
        """
        Applies regex extraction to each message in the weather_df DataFrame and adds
        'Measurement' and 'Value' columns.

        Returns:
            pd.DataFrame: Updated DataFrame with extracted measurements.

        Raises:
            Warning: If weather_df is not initialized.
        """
        if self.weather_df is not None:
            result = self.weather_df['Message'].apply(self.extract_measurement)
            self.weather_df['Measurement'], self.weather_df['Value'] = zip(*result)
            self.logger.info("Messages processed and measurements extracted.")
        else:
            self.logger.warning("weather_df is not initialized, skipping message processing.")
        return self.weather_df

    def calculate_means(self):
        """
        Calculates the mean value of each measurement type per weather station.

        Returns:
            pd.DataFrame or None: A pivoted DataFrame of mean values, or None if weather_df is not initialized.
        """
        if self.weather_df is not None:
            means = self.weather_df.groupby(by=['Weather_station_ID', 'Measurement'])['Value'].mean()
            self.logger.info("Mean values calculated.")
            return means.unstack()
        else:
            self.logger.warning("weather_df is not initialized, cannot calculate means.")
            return None
    
    def process(self):
        """
        Executes the full weather data processing pipeline: loading and message parsing.

        Raises:
            Exception: If any step in the pipeline fails.
        """
        self.weather_station_mapping()  # Load and assign data to weather_df
        self.process_messages()  # Process messages to extract measurements
        self.logger.info("Data processing completed.")
