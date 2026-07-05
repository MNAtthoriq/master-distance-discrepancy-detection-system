"""
Configuration module for Master Distance Discrepancy Detection System.
Contains constants and configuration settings
"""
import os
import logging
from dotenv import load_dotenv

# get environment variables
env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
load_dotenv(env_path)

# ==============================================================
# LOGGING CONFIGURATION (used in utils.py)
# ==============================================================
LOG_FILE_PATH = "logs/master_distance_discrepancy_detection.log"
LOG_LEVEL = logging.INFO
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# ==============================================================
# PATH CONFIGURATION
# ==============================================================
MAIN_PATH = os.path.join(os.path.dirname(__file__), "..")
DATA_PATH = os.path.join(MAIN_PATH, "data")
LOGS_PATH = os.path.join(MAIN_PATH, "logs", "master_distance_discrepancy_detection.log")
CREDENTIALS_PATH = os.path.join(MAIN_PATH, "credentials.json")
ENV_PATH = os.path.join(MAIN_PATH, ".env")

# ==============================================================
# GOOGLE SHEETS CONFIGURATION
# ==============================================================
UPDATED_WORKSHEET = "Master Distance Manual Recommendations"

# ==============================================================
# DATA PREPROCESSING CONFIGURATION
# ==============================================================
# CTHC = convert_to_hub_code
CTHC_SHEETS_NAME = "Master Hub"
CTHC_METHOD_DEFAULT = "complete"
CTHC_DF_HUB_NAME = "Hub"
CTHC_MASTER_HUB_NAME = "Hub Name"
CTHC_MASTER_HUB_CODE = "Hub Code"

# CSN = correct_scientific_notation
CSN_SHEETS_NAME = "Scientific Store Code Mapping"
CSN_DF_HUB_CODE = "Hub"
CSN_DF_MASTER_DISTANCE = "Master Distance"
CSN_DF_SCIENTIFIC_STORE = "Store Code"
CSN_DF_CORRECTED_STORE = CSN_DF_SCIENTIFIC_STORE
CSN_MASTER_HUB_CODE = "Hub Code"
CSN_MASTER_MASTER_DISTANCE = "Master Distance"
CSN_MASTER_SCIENTIFIC_STORE = "Scientific Store Code"
CSN_MASTER_CORRECTED_STORE = "Corrected Store Code"

# ==============================================================
# UTILS CONFIGURATION
# ==============================================================
SYMBOLS_TO_PRESERVE = (',', '.', '%', ' ', '+', '-')
IQR_COLUMN = "Distance Deviation (%)"
LOWER_IQR_CONSTANT = 1.5
UPPER_IQR_CONSTANT = 1.5
LOWER_ZOOM_CONSTANT = 10.0
UPPER_ZOOM_CONSTANT = 10.0
COUNT_STORE = 1
UNIQUE_STORE_COLUMNS = ['Hub', 'Store Code']
HIDE_VALUES = True

# ==============================================================
# ANALYSIS CONFIGURATION
# ==============================================================
# User-configurable analysis parameters.
# Modify these values to achieve the desired analysis results.
# Every different dataset may require different parameter values to achieve optimal results.
RIGHT_DEV_DISTANCE_TRESHOLD = 3.0 # in %
MZN_FREQ_STORE_THRESHOLD = 1 # in count
MZN_DIFF_DISTANCE_TRESHOLD = 9 # in km

