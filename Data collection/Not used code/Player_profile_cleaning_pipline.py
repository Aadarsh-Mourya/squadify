import pandas as pd
import re
from datetime import datetime
# import numpy as np
import logging
import os
from typing import Optional, Tuple


class IPLDataCleaner:
    """
    A class for cleaning and transforming IPL player data.
    
    This class implements a robust data cleaning pipeline for IPL player profiles
    with proper error handling and logging.
    """
    # Default current year for active players
    CURRENT_YEAR = datetime.now().year

    def __init__(self, log_level: int = logging.INFO, current_year: int = CURRENT_YEAR):
        """
        Initialize the IPLDataCleaner with logging configuration.
        
        Args:
            log_level: The logging level (default: logging.INFO)
            current_year: The current year to use for active players (default: 2025)
        """
        self.current_year = current_year
        self._setup_logging(log_level)
        self.logger.info("IPLDataCleaner initialized")
        
        # Define month mapping for date conversion
        self.month_dict = {
            'January': 1, 'February': 2, 'March': 3, 'April': 4,
            'May': 5, 'June': 6, 'July': 7, 'August': 8,
            'September': 9, 'October': 10, 'November': 11, 'December': 12
        }

    def _setup_logging(self, log_level: int) -> None:
        """
        Set up logging configuration.
        
        Args:
            log_level: The logging level to use
        """
        self.logger = logging.getLogger("IPL_Player_Profile_DataCleaner")
        self.logger.setLevel(log_level)
        
        # Create logs directory if it doesn't exist
        os.makedirs("logs", exist_ok=True)
        
        # File handler for logging to file
        file_handler = logging.FileHandler("logs/ipl_data_cleaner.log")
        file_handler.setLevel(log_level)
        
        # Console handler for logging to console
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)
        
        # Create formatter and add it to the handlers
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers to logger
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)

    def clean_data(self, input_file: str) -> pd.DataFrame:
        """
        Clean and transform IPL player data from a CSV file.
        
        Args:
            input_file: Path to the CSV file containing the data
            
        Returns:
            pd.DataFrame: Cleaned and transformed DataFrame
        
        Raises:
            FileNotFoundError: If the input file does not exist
            pd.errors.EmptyDataError: If the CSV file is empty
            pd.errors.ParserError: If the CSV file cannot be parsed
        """
        try:
            self.logger.info(f"Starting data cleaning process for file: {input_file}")
            
            # Check if file exists
            if not os.path.exists(input_file):
                self.logger.error(f"Input file not found: {input_file}")
                raise FileNotFoundError(f"Input file not found: {input_file}")
            
            # Read the CSV file
            df = pd.read_csv(input_file)
            self.logger.info(f"Successfully loaded data with {len(df)} records")
            
            # Apply cleaning operations
            df = self._remove_url_column(df)
            df = self._convert_born_dates(df)
            df = self._extract_current_age(df)
            df = self._process_matches_data(df)
            
            # Reorder columns for better readability
            columns_order = [
                'Player_ID', 'Player', 'Full_Name', 'Born', 'Current_Age', 
                'Bats', 'Bowls', 'Matches', 'start_year', 'last_played_year', 'Died'
            ]
            
            # Check if all expected columns exist
            missing_columns = [col for col in columns_order if col not in df.columns]
            if missing_columns:
                self.logger.warning(f"Missing columns in output: {missing_columns}")
                # Only include columns that exist
                columns_order = [col for col in columns_order if col in df.columns]
            
            df = df[columns_order]
            self.logger.info("Data cleaning completed successfully")
            
            return df
            
        except pd.errors.EmptyDataError:
            self.logger.error(f"The file {input_file} is empty")
            raise
        except pd.errors.ParserError:
            self.logger.error(f"Error parsing the CSV file: {input_file}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error during data cleaning: {str(e)}", exc_info=True)
            raise

    def _remove_url_column(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove the URL column from the DataFrame.
        
        Args:
            df: Input DataFrame
            
        Returns:
            pd.DataFrame: DataFrame without the URL column
        """
        try:
            if 'URL' in df.columns:
                df = df.drop('URL', axis=1)
                self.logger.info("Removed URL column")
            else:
                self.logger.warning("URL column not found in the dataset")
            return df
        except Exception as e:
            self.logger.error(f"Error removing URL column: {str(e)}")
            raise

    def _convert_born_dates(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Convert Born column to standard date format (DD-MM-YYYY).
        
        Args:
            df: Input DataFrame
            
        Returns:
            pd.DataFrame: DataFrame with converted Born dates
        """
        try:
            if 'Born' not in df.columns:
                self.logger.warning("Born column not found in the dataset")
                return df
            
            # Make a copy of the original Born column for error tracking
            df['Original_Born'] = df['Born']
            
            # Apply the conversion function with error handling
            df['Born'] = df['Born'].apply(self._convert_date)
            
            # Log any conversion failures
            failed_conversions = df[pd.isna(df['Born']) & ~pd.isna(df['Original_Born'])]
            if not failed_conversions.empty:
                self.logger.warning(f"Failed to convert {len(failed_conversions)} Born dates")
                for idx, row in failed_conversions.iterrows():
                    self.logger.debug(f"Failed date conversion for Player_ID {row.get('Player_ID', 'Unknown')}: '{row['Original_Born']}'")
            
            # Drop the temporary column
            df = df.drop('Original_Born', axis=1)
            
            self.logger.info("Converted Born dates to standard format")
            return df
        except Exception as e:
            self.logger.error(f"Error converting Born dates: {str(e)}")
            raise

    def _convert_date(self, date_str: Optional[str]) -> Optional[str]:
        """
        Convert a date string from format like "18th June, 1987" to "18-06-1987".
        
        Args:
            date_str: Date string to convert
            
        Returns:
            str: Converted date string or None if conversion fails
        """
        if pd.isna(date_str) or not isinstance(date_str, str):
            return None
        
        try:
            # Extract day, month, and year using regex
            pattern = r'(\d+)(?:st|nd|rd|th)?\s+([A-Za-z]+),\s+(\d{4})'
            match = re.search(pattern, date_str)
            
            if match:
                day, month, year = match.groups()
                day = int(day)
                
                # Convert month name to number
                month_num = self.month_dict.get(month, None)
                
                if month_num is None:
                    self.logger.warning(f"Unknown month in date: '{date_str}'")
                    return None
                
                # Format as DD-MM-YYYY
                return f"{day:02d}-{month_num:02d}-{year}"
            
            self.logger.warning(f"Date string '{date_str}' does not match expected format")
            return None
        except Exception as e:
            self.logger.warning(f"Error converting date '{date_str}': {str(e)}")
            return None

    def _extract_current_age(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Extract integer years from Current_Age column.
        
        Args:
            df: Input DataFrame
            
        Returns:
            pd.DataFrame: DataFrame with extracted Current_Age
        """
        try:
            if 'Current_Age' not in df.columns:
                self.logger.warning("Current_Age column not found in the dataset")
                return df
            
            # Make a copy of the original Current_Age column for error tracking
            df['Original_Age'] = df['Current_Age']
            
            # Apply the extraction function with error handling
            df['Current_Age'] = df['Current_Age'].apply(self._extract_age)
            
            # Log any extraction failures
            failed_extractions = df[pd.isna(df['Current_Age']) & ~pd.isna(df['Original_Age'])]
            if not failed_extractions.empty:
                self.logger.warning(f"Failed to extract age from {len(failed_extractions)} records")
                for idx, row in failed_extractions.iterrows():
                    self.logger.debug(f"Failed age extraction for Player_ID {row.get('Player_ID', 'Unknown')}: '{row['Original_Age']}'")
            
            # Drop the temporary column
            df = df.drop('Original_Age', axis=1)
            
            self.logger.info("Extracted integer years from Current_Age")
            return df
        except Exception as e:
            self.logger.error(f"Error extracting Current_Age: {str(e)}")
            raise

    def _extract_age(self, age_str: Optional[str]) -> Optional[int]:
        """
        Extract the integer years part from an age string like "35 years 214 days".
        
        Args:
            age_str: Age string to extract from
            
        Returns:
            int: Extracted age in years or None if extraction fails
        """
        if pd.isna(age_str) or not isinstance(age_str, str):
            return None
        
        try:
            # Extract the years part
            match = re.search(r'(\d+)\s+years', age_str)
            if match:
                return int(match.group(1))
            
            self.logger.warning(f"Age string '{age_str}' does not match expected format")
            return None
        except Exception as e:
            self.logger.warning(f"Error extracting age from '{age_str}': {str(e)}")
            return None

    def _process_matches_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Process Matches column to extract matches count, start_year, and last_played_year.
        
        Args:
            df: Input DataFrame
            
        Returns:
            pd.DataFrame: DataFrame with processed matches data
        """
        try:
            if 'Matches' not in df.columns:
                self.logger.warning("Matches column not found in the dataset")
                return df
            
            # Make a copy of the original Matches column for error tracking
            df['Original_Matches'] = df['Matches']
            
            # Apply the extraction function with error handling
            matches_info = df['Matches'].apply(self._extract_matches_info)
            
            # Create new columns from the extracted information
            df['Matches_Count'] = matches_info.apply(lambda x: x[0])
            df['start_year'] = matches_info.apply(lambda x: x[1])
            df['last_played_year'] = matches_info.apply(lambda x: x[2])
            
            # Log any extraction failures
            failed_extractions = df[pd.isna(df['Matches_Count']) & ~pd.isna(df['Original_Matches'])]
            if not failed_extractions.empty:
                self.logger.warning(f"Failed to extract matches info from {len(failed_extractions)} records")
                for idx, row in failed_extractions.iterrows():
                    self.logger.debug(f"Failed matches extraction for Player_ID {row.get('Player_ID', 'Unknown')}: '{row['Original_Matches']}'")
            
            # Drop the original and temporary columns
            df = df.drop(['Matches', 'Original_Matches'], axis=1)
            
            # Rename Matches_Count to Matches
            df = df.rename(columns={'Matches_Count': 'Matches'})
            
            self.logger.info("Processed matches data and created start_year and last_played_year columns")
            return df
        except Exception as e:
            self.logger.error(f"Error processing matches data: {str(e)}")
            raise

    def _extract_matches_info(self, matches_str: Optional[str]) -> Tuple[Optional[int], Optional[int], Optional[int]]:
        """
        Extract matches count, start_year, and last_played_year from a matches string.
        
        Args:
            matches_str: Matches string to extract from (e.g., "52 (2011-2022)")
            
        Returns:
            Tuple[Optional[int], Optional[int], Optional[int]]: 
                Extracted matches count, start_year, and last_played_year
        """
        if pd.isna(matches_str) or not isinstance(matches_str, str):
            return None, None, None
        
        try:
            # Extract matches count and year span
            matches_pattern = r'(\d+)\s*\((\d{4})(?:-(\d{4}|\s*))?\)'
            match = re.search(matches_pattern, matches_str)
            
            if match:
                matches = int(match.group(1))
                start_year = int(match.group(2))
                
                # Handle cases where the player is still active (e.g., "52 (2011-)")
                last_played_year = match.group(3)
                if last_played_year and last_played_year.strip():
                    last_played_year = int(last_played_year)
                else:
                    # If there's no end year specified, assume the player is still active
                    last_played_year = self.current_year
                    
                return matches, start_year, last_played_year
            
            # If the pattern doesn't match, try to extract just the number
            matches_pattern = r'(\d+)'
            match = re.search(matches_pattern, matches_str)
            
            if match:
                matches = int(match.group(1))
                self.logger.warning(f"Found matches count ({matches}) but no year information in '{matches_str}'")
                return matches, None, None
            
            self.logger.warning(f"Matches string '{matches_str}' does not match expected format")
            return None, None, None
        except Exception as e:
            self.logger.warning(f"Error extracting matches info from '{matches_str}': {str(e)}")
            return None, None, None

    def save_cleaned_data(self, df: pd.DataFrame, output_file: str) -> None:
        """
        Save the cleaned DataFrame to a CSV file.
        
        Args:
            df: DataFrame to save
            output_file: Path to save the cleaned data
            
        Raises:
            PermissionError: If the output file cannot be written due to permission issues
        """
        try:
            # Create output directory if it doesn't exist
            output_dir = os.path.dirname(output_file)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)
                self.logger.info(f"Created output directory: {output_dir}")
            
            # Save to CSV
            df.to_csv(output_file, index=False)
            self.logger.info(f"Saved cleaned data to {output_file} ({len(df)} records)")
        except PermissionError:
            self.logger.error(f"Permission denied when writing to {output_file}")
            raise
        except Exception as e:
            self.logger.error(f"Error saving cleaned data: {str(e)}")
            raise


def main():
    """
    Main function to run the IPL data cleaning process.
    """
    try:
        # Define input and output file paths
        input_file = 'ipl_player_profiles.csv'
        output_file = 'cleaned_ipl_player_profiles.csv'
        
        # Create cleaner instance
        cleaner = IPLDataCleaner(log_level=logging.INFO)
        
        # Clean the data
        cleaned_df = cleaner.clean_data(input_file)
        
        # Save the cleaned data
        cleaner.save_cleaned_data(cleaned_df, output_file)
        
        print(f"Data cleaning completed. Cleaned data saved to {output_file}")
        print(f"Total records processed: {len(cleaned_df)}")
        
    except FileNotFoundError as e:
        print(f"Error: {str(e)}")
        sys.exit(1)
    except Exception as e:
        print(f"An unexpected error occurred: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    import sys
    main()