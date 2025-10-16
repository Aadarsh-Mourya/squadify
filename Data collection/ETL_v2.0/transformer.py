from abc import ABC, abstractmethod
import pandas as pd
import numpy as np
import os
import re
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
import traceback

from config_loader import ConfigLoader
from logger import LoggerClass


class BaseTransformer(ABC):
    """Base class containing core transformation functions"""
    
    def __init__(self, ):
        """Initialize the base transformer with logger"""
        self.logger = self._setup_logger()
        
    def _setup_logger(self):
        """Set up and configure logger"""
        logHandler = [
            logging.FileHandler('transformer.log'),
            logging.StreamHandler()
        ]
        logs = LoggerClass()
        return logs.setup_logger(logHandler)
    
    @abstractmethod
    def transform_data(self, df: pd.DataFrame, columns_datatypes: Dict[str, Any]) -> pd.DataFrame:
        """Abstract method to transform data"""
        pass
    # correct code for handling null values
    def handle_null_values(self, df_copy: pd.DataFrame) -> pd.DataFrame:
        """Replace empty strings, '-', and 'DNB' with np.nan"""
        try:
            self.logger.info("Handling null values")
            
            
            # Replace empty strings, '-', and 'DNB' with np.nan
            null_values = ["", "-", "DNB", "TDNB", "TDNF", "sub", "absent"]
            df_copy.replace(null_values, np.nan, inplace=True)
            
            # Handle whitespace-only strings
            for col in df_copy.columns:
                if df_copy[col].dtype == object:
                    df_copy[col] = df_copy[col].apply(
                        lambda x: np.nan if isinstance(x, str) and x.strip() == "" else x
                    )
            
            return df_copy
        
        except Exception as e:
            self.logger.error(f"Error in handle_null_values: {e}")
            self.logger.error(traceback.format_exc())
            return df_copy
    
    # correct code for splitting span column
    def split_span_column(self, df_copy: pd.DataFrame) -> pd.DataFrame:
        """
        Split the span column into start_year and last_year
        Example: "2009-2024" -> start_year=2009, last_year=2024
        """
        try:
            self.logger.info("Splitting span column")
            
            
            if 'span' in df_copy.columns:
                df_copy['span'] = df_copy['span'].astype(str) # Ensure span is treated as string
                
                # Extract years using regex
                # Create new columns
                df_copy['start_year'] = df_copy['span'].str.extract(r'(\d{4})-', expand=False)
                df_copy['last_year'] = df_copy['span'].str.extract(r'-(\d{4})', expand=False)
                
                # Drop the original span column if requested
                df_copy.drop('span', axis=1, inplace=True)
            
            return df_copy
        
        except Exception as e:
            self.logger.error(f"Error in split_span_column: {e}")
            self.logger.error(traceback.format_exc())
            return df_copy
    
    # correct code for splitting max_dismissals column
    def split_max_dismissals(self, df_copy: pd.DataFrame) -> pd.DataFrame:
        """
        Split max_dismissals column into max_dismissals, max_dismissals_ct, max_dismissals_st
        Example: "3 (1ct 2st)" -> max_dismissals=3, max_dismissals_ct=1, max_dismissals_st=2
        """
        try:
            self.logger.info("Splitting max_dismissals column")
            
            if 'max_dismissals' in df_copy.columns:
                                
                # Extract catches
                df_copy['max_dismissals_ct'] = df_copy['max_dismissals'].str.extract(r'(\d+)ct', expand=False).fillna(0).astype(int)
                
                # Extract stumpings
                df_copy['max_dismissals_st'] = df_copy['max_dismissals'].str.extract(r'(\d+)st', expand=False).fillna(0).astype(int)
                
                # Extract the total dismissals (number before the parenthesis)
                df_copy['max_dismissals'] = df_copy['max_dismissals'].str.extract(r'(\d+)', expand=False).astype(int)
            
            return df_copy
        
        except Exception as e:
            self.logger.error(f"Error in split_max_dismissals: {e}")
            self.logger.error(traceback.format_exc())
            return df_copy
    
    # correct code for splitting margin column
    def split_margin_column(self, df_copy: pd.DataFrame) -> pd.DataFrame:
        """
        Split margin column into margin and margin_type
        Examples: 
        - "120 runs" -> margin=120, margin_type="runs"
        - "5 wickets" -> margin=5, margin_type="wickets"
        """
        try:
            self.logger.info("Splitting margin column")
            
            if 'margin' in df_copy.columns:          
                                
                # Extract the numeric part and the text part
                df_copy['margin_type'] = df_copy['margin'].str.extract(r'\d+\s*(.+)', expand=False)
                df_copy['margin'] = df_copy['margin'].str.extract(r'(\d+)', expand=False)
                
                # Clean up the margin_type column
                df_copy['margin_type'] = df_copy['margin_type'].str.strip()
                
                # Convert margin to numeric
                df_copy['margin'] = pd.to_numeric(df_copy['margin'], errors='raise')
                
            return df_copy
        
        except Exception as e:
            self.logger.error(f"Error in split_margin_column: {e}")
            self.logger.error(traceback.format_exc())
            return df_copy
    
    # correct code for creating match_id
    def create_match_id(self, df_copy: pd.DataFrame) -> pd.DataFrame:
        """
        Create match_id column from ground_id and match_date
        Example: ground_id=1070094, match_date="12 May 2009" -> match_id=107009412052009
        """
        try:
            self.logger.info("Creating match_id")
            
            
            if 'ground_id' in df_copy.columns and 'match_date' in df_copy.columns:

                # Convert ground_id and match_date to string
                df_copy['match_date'] = df_copy['match_date'].astype(str)  # Ensure match_date is treated as string
                df_copy['ground_id'] = df_copy['ground_id'].astype(str)

                # Format match_date to ddmmyyyy
                df_copy['formatted_date'] = pd.to_datetime(df_copy['match_date'], errors='raise', format='%d %b %Y').dt.strftime('%d%m%Y')
                logging.info(f"Formatted match_date: {df_copy['formatted_date'].head(1)}")

                # Create match_id by concatenating ground_id and formatted_date
                df_copy['match_id'] = df_copy['ground_id'] + df_copy['formatted_date']

                logging.info(f"Created match_id: {df_copy['match_id'].head(1)}")

                # Normalize match_date to a standard format
                df_copy['match_date'] = pd.to_datetime(df_copy['match_date'], errors='raise', format='%d %b %Y').dt.strftime('%d-%m-%Y')
                
                # Drop intermediate columns
                df_copy.drop('formatted_date', axis=1, inplace=True)

            return df_copy
        
        except Exception as e:
            self.logger.error(f"Error in create_match_id: {e}")
            self.logger.error(traceback.format_exc())
            return df_copy

    def handle_asterisk_values(self, df_copy: pd.DataFrame, columns: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Handle asterisk (*) values and create 'out' column
        Example: runs_batting="102*" -> runs_batting=102, out=False
        """
        try:
            self.logger.info("Handling asterisk values")
            
            
            # Initialize 'out' column if we find any not-out indicators
            out_column_created = False
            
            for column in df_copy.columns:
                # Check if column contains any asterisks
                if df_copy[column].astype(str).str.contains(r'\*', regex=True).any():
                    # Create 'out' column if not already created
                    if not out_column_created:
                        df_copy['out'] = True  # Default to out (True)
                        out_column_created = True
                    
                    # Mark not out entries
                    not_out_mask = df_copy[column].astype(str).str.contains(r'\*', regex=True)
                    df_copy.loc[not_out_mask, 'out'] = False
                    
                    # Remove asterisk and convert to appropriate type
                    df_copy[column] = df_copy[column].astype(str).str.replace(r'\*', '', regex=True)
                    
                    # Try to convert back to numeric if appropriate
                    try:
                        df_copy[column] = pd.to_numeric(df_copy[column], errors='raise').astype('Int64')  # Use 'Int64' for nullable integers
                    except:
                        logging.warning(f"Could not convert column {column} to numeric after handling asterisk values")
                        pass
            
            return df_copy
        
        except Exception as e:
            self.logger.error(f"Error in handle_asterisk_values: {e}")
            self.logger.error(traceback.format_exc())
            return df_copy

    def convert_data_types(self, df_copy: pd.DataFrame, columns_datatypes: Dict[str, Any]) -> pd.DataFrame:
        """Convert column data types as specified in the config"""
        try:
            self.logger.info("Converting data types")
            
            
            for column, dtype in columns_datatypes.items():
                if column in df_copy.columns:
                    try:
                        if dtype == int:
                            df_copy[column] = pd.to_numeric(df_copy[column], errors='raise').astype('Int64')  # Use 'Int64' for nullable integers
                        elif dtype == float:
                            df_copy[column] = pd.to_numeric(df_copy[column], errors='raise').astype('Float64')  # Use 'Float64' for nullable floats
                        elif dtype == bool:
                            df_copy[column] = df_copy[column].astype(bool)
                        elif dtype == str:
                            df_copy[column] = df_copy[column].astype("string") # Use "string" dtype for better handling of missing values
                    except Exception as type_error:
                        self.logger.warning(f"Could not convert column {column} to {dtype}: {type_error}")
            
            return df_copy
        
        except Exception as e:
            self.logger.error(f"Error in convert_data_types: {e}")
            self.logger.error(traceback.format_exc())
            return df_copy

class PlayerInningStatTransformer(BaseTransformer):
    """Transformer for player innings statistics"""
    
    def transform_data(self, df: pd.DataFrame, columns_datatypes: Dict[str, Any]) -> pd.DataFrame:
        """Apply transformations specific to player innings statistics"""
        try:
            self.logger.info("Transforming player innings statistics")
            
            # Apply the transformations in sequence
            df = self.handle_null_values(df)
            df = self.handle_asterisk_values(df, ['runs_batting', 'highest_score'])
            df = self.create_match_id(df)
            df = self.convert_data_types(df, columns_datatypes)

            # Check and remove duplicate rows
            duplicate_count = df.duplicated().sum()
            if duplicate_count > 0:
                self.logger.info(f"Found {duplicate_count} duplicate rows. Removing them...")
                df = df.drop_duplicates()
                self.logger.info(f"After removing duplicates: {df.shape[0]} rows")
            
            return df
        
        except Exception as e:
            self.logger.error(f"Error transforming player innings statistics: {e}")
            self.logger.error(traceback.format_exc())
            return df

class PlayerCareerTransformer(BaseTransformer):
    """Transformer for player career statistics"""
    
    def transform_data(self, df: pd.DataFrame, columns_datatypes: Dict[str, Any]) -> pd.DataFrame:
        """Apply transformations specific to player career statistics"""
        try:
            self.logger.info("Transforming player career statistics")
            
            # Apply the transformations in sequence
            df = self.handle_null_values(df)
            df = self.split_span_column(df)
            df = self.handle_asterisk_values(df, ['highest_score'])
            
            # Check if this is fielding data that needs max_dismissals handling
            if 'max_dismissals' in df.columns:
                df = self.split_max_dismissals(df)
            
            df = self.convert_data_types(df, columns_datatypes)
            
            return df
        
        except Exception as e:
            self.logger.error(f"Error transforming player career statistics: {e}")
            self.logger.error(traceback.format_exc())
            return df

class MatchStatTransformer(BaseTransformer):
    """Transformer for match statistics"""
    
    def transform_data(self, df: pd.DataFrame, columns_datatypes: Dict[str, Any]) -> pd.DataFrame:
        """Apply transformations specific to match statistics"""
        try:
            self.logger.info("Transforming match statistics")
            
            # Apply the transformations in sequence
            df = self.handle_null_values(df)
            df = self.split_margin_column(df)
            df = self.create_match_id(df)
            df = self.convert_data_types(df, columns_datatypes)
            
            return df
        
        except Exception as e:
            self.logger.error(f"Error transforming match statistics: {e}")
            self.logger.error(traceback.format_exc())
            return df

class VenueStatsTransformer(BaseTransformer):
    """Transformer for venue statistics"""
    
    def transform_data(self, df: pd.DataFrame, columns_datatypes: Dict[str, Any]) -> pd.DataFrame:
        """Apply transformations specific to venue statistics"""
        try:
            self.logger.info("Transforming venue statistics")
            
            # Apply the transformations in sequence
            df = self.handle_null_values(df)
            df = self.split_span_column(df)
            df = self.handle_asterisk_values(df, ['highest_score_inning_venue'])
            df = self.convert_data_types(df, columns_datatypes)
            
            return df
        
        except Exception as e:
            self.logger.error(f"Error transforming venue statistics: {e}")
            self.logger.error(traceback.format_exc())
            return df

class GenericTransformer(BaseTransformer):
    """Generic transformer for handling common transformations"""
    
    def transform_data(self, df: pd.DataFrame, columns_datatypes: Dict[str, Any]) -> pd.DataFrame:
        """Apply generic transformations"""
        try:
            self.logger.info("Applying generic transformations")
            
            # Apply the transformations in sequence
            df = self.handle_null_values(df)
            df = self.handle_asterisk_values(df)
            df = self.convert_data_types(df, columns_datatypes)
            
            return df
        
        except Exception as e:
            self.logger.error(f"Error in generic transformation: {e}")
            self.logger.error(traceback.format_exc())
            return df

class TransformationManager:
    """Manager class to coordinate transformations"""
    
    def __init__(self, output_folder: str = "transformed_data"):
        """Initialize the transformation manager"""
        self.logger = self._setup_logger()
        self.output_folder = output_folder
        self.transformers = {
            'playerInningStat_transform': PlayerInningStatTransformer(),
            'playerCareer_transform': PlayerCareerTransformer(),
            'matchStat_transform': MatchStatTransformer(),
            'venueStats_transform': VenueStatsTransformer()
        }
        
        # Create output folder if it doesn't exist
        os.makedirs(self.output_folder, exist_ok=True)
    
    def _setup_logger(self):
        """Set up and configure logger"""
        logHandler = [
            logging.FileHandler('transformer_manager.log'),
            logging.StreamHandler()
        ]
        logs = LoggerClass()
        return logs.setup_logger(logHandler)

    def get_transformer(self, transform_type: str) -> BaseTransformer:
        """Get the appropriate transformer based on the type"""
        if transform_type in self.transformers:
            return self.transformers[transform_type]
        else:
            self.logger.warning(f"No transformer found for {transform_type}")
            return GenericTransformer()  # Return a generic transformer if not found

    def transform(self, transform_type: str, df: pd.DataFrame, columns_datatypes: Dict[str, Any]) -> pd.DataFrame:
        """Transform the data using the appropriate transformer"""
        try:
            self.logger.info(f"Transforming data using {transform_type}")
            
            df_copy = df.copy()

            transformer = self.get_transformer(transform_type)
            # create object of the transformer class
            self.logger.info(f"Using transformer: {transform_type}")

            transformed_data = transformer.transform_data(df_copy, columns_datatypes) # transform function is called on the transformer instance
            self.save_transformed_data(transformed_data, f"{transform_type}_transformed.csv")
            return transformed_data
            
        except Exception as e:
            self.logger.error(f"Error in transform: {e}")
            self.logger.error(traceback.format_exc())
            return df
    
    def save_transformed_data(self, df: pd.DataFrame, filename: str) -> bool:
        """Save the transformed data to a CSV file"""
        try:
            if df.empty:
                self.logger.warning(f"DataFrame is empty, not saving {filename}")
                return False
            
            file_path = os.path.join(self.output_folder, filename)
            df.to_csv(file_path, index=False)
            self.logger.info(f"Saved transformed data to {file_path}")
            return True
        
        except Exception as e:
            self.logger.error(f"Error saving transformed data to {filename}: {e}")
            self.logger.error(traceback.format_exc())
            return False


# Example usage
if __name__ == "__main__":
    try:
        # Load sample data
        '''use config_loader to load the config file and extract the data path'''
        config_loader = ConfigLoader('config')
        config = config_loader.load_config()
        # load columns_datatypes from config
        columns_datatypes = config_loader.get_grouped_configs().get('playerCareerStat', [{}])[0].get('columns_datatypes', {})
        
        data_path = "espn_single_table_Data"
        output_path = "transformed_data"
        
        # Create output directory if it doesn't exist
        os.makedirs(output_path, exist_ok=True)
        
        # Initialize transformation manager
        manager = TransformationManager(output_folder=output_path)
        
        
        
    
    except Exception as e:
        print(f"Error in main: {e}")
        print(traceback.format_exc())