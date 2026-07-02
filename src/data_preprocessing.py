"""
Data Preprocessing for Master Distance Discrepancy Detection
"""

from google_sheets_io import sheets_loader
from utils import mask_numeric_value
import pandas as pd
import config
import logging   

# set up logging
logging.basicConfig(
    level=config.LOG_LEVEL, format=config.LOG_FORMAT
) # get override from utils.py later (force=True)
logger = logging.getLogger(__name__)

def convert_to_hub_code(
    df:pd.DataFrame, sheets_url:str, hide_values:bool = config.HIDE_VALUES,
    sheets_name:str = config.CTHC_SHEETS_NAME, method:str = config.CTHC_METHOD_DEFAULT,
    left_on:str = config.CTHC_DF_HUB_NAME, 
    right_on_0:str = config.CTHC_MASTER_HUB_NAME, right_on_1:str = config.CTHC_MASTER_HUB_CODE
) -> pd.DataFrame:
  """
  Rename Hub name to Hub code by merging it with master Hub data from Google Sheets.

  Example:
  Hub name: 'Hub 1' -> Hub code: 'CH1'

  Parameters:
  -----------
  df : pd.DataFrame
    DataFrame containing Hub name column.
  sheets_url : str
    URL of the Google Sheets.
  hide_values : bool
    Whether to hide numeric values in logs.
  sheets_name : str
    Name of the Google Sheets.
  method : str
    Method of dealing with Hub who doesn't use the Hub Code. Can be either 'complete' or 'partial'. 
    'complete' will raise an error if there is an Hub who doesn't use the Hub Code, while 'partial' will drop the Hub.
  left_on : str
    Name of the column in df containing Hub name.
  right_on_0 : str
    Name of the column in master Hub containing Hub name.
  right_on_1 : str
    Name of the column in master Hub containing Hub code.

  Returns:
  --------
  pd.DataFrame
    DataFrame with Hub name column changed to Hub code.

  Raises:
  -------
  ValueError
    If method is not 'complete' or 'partial'.
    If method is 'complete' and unmapped Hubs exist.
  """
  logger.info(f"Converting Hub names to Hub codes using method: {method}")

  # import data master Hub
  sh = sheets_loader(sheets_url)
  worksheet = sh.worksheet(sheets_name)
  df_master_hub = pd.DataFrame(worksheet.get_all_records())  
  df_master_hub = df_master_hub[[right_on_0, right_on_1]].copy()
  
  logger.info(f"Loaded {mask_numeric_value(f'{len(df_master_hub):,}')} Hub codes from sheets {sheets_name}")

  # convert Hub name to Hub code
  df_merged_0 = pd.merge(
      df, df_master_hub, left_on=left_on, right_on=right_on_0, how='left'
  )
  unmatched = df_merged_0[df_merged_0[right_on_1].isna()].copy()
  matched = df_merged_0[~df_merged_0[right_on_1].isna()].copy()

  # handle cases where Hub name is already Hub code
  if not unmatched.empty:
    unmatched_merged = pd.merge(
        unmatched.drop(columns=[right_on_0, right_on_1]), 
        df_master_hub, left_on=left_on, right_on=right_on_1, how='left'
    )
    df_merged = pd.concat(
        [matched, unmatched_merged], ignore_index=True
    ).drop(columns=[right_on_0, left_on])
  else:
    df_merged = df_merged_0.drop(columns=[right_on_0, left_on])

  df_merged = df_merged.rename(
      columns={right_on_1: left_on}
  ).drop_duplicates().reset_index(drop=True)

  # handle unmapped Hub codes
  if method == "complete":
    df_na = df_merged[df_merged[left_on].isna()].copy()
    if df_na.empty:
      logger.info("All Hub names successfully converted to Hub codes")

      return df_merged

    else:
      unmapped_hubs = df_na[left_on].unique()
      logger.error(f"Unmapped Hubs detected: {mask_numeric_value(f'{len(unmapped_hubs):,}')} items.")
      # hide values if configured
      if hide_values:
        raise ValueError(
          f"{mask_numeric_value(f'{len(unmapped_hubs):,}')} unmapped Hub(s) found."
          f"Please update sheets {sheets_name}: {sheets_url[:30]} [REDACTED]")
      else:
        raise ValueError(
          f"{len(unmapped_hubs)} unmapped Hub(s) found: {unmapped_hubs}."
          f"Please update sheets {sheets_name}: {sheets_url}")

      return df

  elif method == "partial":
    rows_before = len(df_merged)
    df_merged = df_merged.dropna(subset=[left_on]).reset_index(drop=True)
    rows_after = len(df_merged)
    rows_dropped = rows_before - rows_after

    logger.info(f"Dropped {mask_numeric_value(f'{rows_dropped:,}')} rows with unmapped Hub codes ({f'{rows_dropped/rows_before*100:.2f}%'})")

    return df_merged

  else:
    raise ValueError("method must be 'complete' or 'partial'")

def correct_scientific_notation(
    df:pd.DataFrame, sheets_url:str,
    sheets_name:str = config.CSN_SHEETS_NAME, hide_values:bool = config.HIDE_VALUES,
    df_column_0:str = config.CSN_DF_HUB_CODE, df_column_1:str = config.CSN_DF_MASTER_DISTANCE,
    df_column_2:str = config.CSN_DF_SCIENTIFIC_STORE, df_column_3:str = config.CSN_DF_CORRECTED_STORE,
    master_column_0:str = config.CSN_MASTER_HUB_CODE, master_column_1:str = config.CSN_MASTER_MASTER_DISTANCE,
    master_column_2:str = config.CSN_MASTER_SCIENTIFIC_STORE, master_column_3:str = config.CSN_MASTER_CORRECTED_STORE
) -> pd.DataFrame:
  """
  Change the store code that changes due to scientific format when exporting from database to the actual store code.
  
  Example:
  Store code: '8.00E+34' -> Store code: '8E34'

  Parameters:
  -----------
  df : pd.DataFrame
    DataFrame containing 'Corrected Store' column.
  sheets_url : str
    URL of the Google Sheets.
  sheets_name : str
    Name of the Google Sheets.
  hide_values : bool
    Whether to hide numeric values in logs.
  df_column_0 : str
    Name of the column containing Hub code.
  df_column_1 : str
    Name of the column containing Master Distance.
  df_column_2 : str
    Name of the column containing Scientific Store.
  df_column_3 : str
    Name of the column containing Corrected Store.
  master_column_0 : str
    Name of the column containing Hub code in master store.
  master_column_1 : str
    Name of the column containing Master Distance in master store.
  master_column_2 : str
    Name of the column containing Scientific Store in master store.
  master_column_3 : str
    Name of the column containing Corrected Store in master store.

  Returns:
  --------
  pd.DataFrame
    DataFrame with store codes fixed.
  
  Raises:
  -------
  TypeError
    If any of the specified columns are not of string type.
  """
  logger.info("Starting scientific notation correction for store codes")

  # check data types for df
  for col in [df_column_0, df_column_1, df_column_2, df_column_3]:
    if df[col].dtype != 'object':
      raise TypeError(f"Column '{col}' must be string type, got {df[col].dtype}")
    
  # import master store data
  sh = sheets_loader(sheets_url)
  worksheet = sh.worksheet(sheets_name)
  df_master = pd.DataFrame(worksheet.get_all_values())
  df_master.columns = df_master.iloc[0]
  df_master = df_master[1:]
  df_master = df_master.reset_index(drop=True)
  df_master = df_master[
      [master_column_0, master_column_1, master_column_2, master_column_3]
  ].copy()

  logger.info(f"Loaded {mask_numeric_value(f'{len(df_master):,}')} store mappings from sheets {sheets_name}")

  # check data types for df_master
  for col in [master_column_0, master_column_1, master_column_2, master_column_3]:
    if df_master[col].dtype != 'object':
      raise TypeError(f"Master column '{col}' must be string type, got {df_master[col].dtype}")

  # count data that has a store with the symbol ',' or '.' (scientific notation, example: 8.00E+34)
  df_comma = df[df[df_column_3].astype(str).str.contains(r'\,')].copy()
  df_period = df[df[df_column_3].astype(str).str.contains(r'\.')].copy()
  rows_comma = len(df_comma)
  rows_period = len(df_period)

  logger.info(f"Found {mask_numeric_value(f'{rows_comma:,}')} stores with comma delimiter, {mask_numeric_value(f'{rows_period:,}')} with period delimiter")

  # rename scientific notation to store code
  # if scientific code with delimiter ',' example 8,00E+34
  if rows_comma > 0:
    mapping = {
        (
          row[master_column_0], row[master_column_1], 
          row[master_column_2].replace(".", ",")
        ): 
        row[master_column_3] for _, row in df_master.iterrows()
    }
    df[df_column_3] = df.apply(
        lambda r: mapping.get(
          (r[df_column_0], r[df_column_1], r[df_column_2]), r[df_column_3]
        ), axis=1
    )
  # if scientific code with delimiter '.' example 8.00E+34
  elif rows_period > 0:
    mapping = {
        (
          row[master_column_0], row[master_column_1], 
          row[master_column_2].replace(",", ".")
        ): 
        row[master_column_3] for _, row in df_master.iterrows()
    }
    df[df_column_3] = df.apply(
        lambda r: mapping.get(
          (r[df_column_0], r[df_column_1], r[df_column_2]), r[df_column_3]
        ), axis=1
    )

  # store a list of store codes in df_master that is not scientific to avoid repeating master fixes
  not_scientific_list = list(df_master[
      df_master[master_column_3].astype(str).str.contains(r'\.')
      ][master_column_3]
  )

  # check for remaining scientific notation
  df_comma_period = df[df[df_column_3].astype(str).str.contains(r'\,|\.')].copy()
  df_comma_period = df_comma_period[
      ~df_comma_period[df_column_3].isin(not_scientific_list)
  ].copy()
  rows_comma_period = len(df_comma_period)
  sample_comma_period = df_comma_period[df_column_3].head(5).tolist()

  if rows_comma_period > 0:
    # hide values if configured
    if hide_values:
      logger.warning(f"Found {mask_numeric_value(f'{rows_comma_period:,}')} invalid store codes containing '.' or ','. ")
      raise ValueError(
          f"{mask_numeric_value(f'{rows_comma_period:,}')} invalid store codes containing '.' or ','. "
          f"Please update sheets {sheets_name}: {sheets_url[:30]} [REDACTED]")
    else:
      logger.warning(
      f"Found {rows_comma_period} invalid store codes containing '.' or ','. "
      f"Sample: {sample_comma_period}")
      raise ValueError(
          f"{rows_comma_period} invalid store codes contain '.' or ','. "
          f"Please update sheets {sheets_name}: {sheets_url}")

  else:
    logger.info("All store codes successfully corrected.")

  return df

if __name__ == "__main__":
  from dotenv import load_dotenv
  import os

  # get environment variables
  env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
  load_dotenv(env_path)
  sheets_url = os.getenv("SHEETS_URL")

  # get data
  data_path = os.path.join(os.path.dirname(__file__), "..", "data", "raw", os.getenv("OP_DATA_FILES").split("|")[0])
  df = pd.read_csv(data_path, sep=';', low_memory=False, dtype=str)

  # # run
  df = convert_to_hub_code(df, sheets_url)
  print(correct_scientific_notation(df, sheets_url))