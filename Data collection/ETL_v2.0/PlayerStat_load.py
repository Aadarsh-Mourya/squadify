import pandas as pd
import sqlalchemy
import logging
import os
import yaml
import sys
from datetime import datetime
from typing import Dict, Optional, Union, List, Any, Tuple
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import inspect, MetaData, Table, Column, Integer, String, Float, Boolean, DateTime, text


class PlayerStatLoader:
    """
        Enhanced class for loading player statistics into a PostgreSQL database.
        Features:
        - Config file support
        - Data validation
        - Transaction management
        - Detailed logging
        - Error handling
    """
    
    # Column data types mapping for validation
    COLUMN_TYPES = {
        'player_id': int,
        'player_name': str,
        'matches_played': int,
        'innings_batting': float,
        'not_outs': float,
        'runs': float,
        'highest_score': float,
        'average_batting': float,
        'balls_faced': float,
        'strike_rate_batting': float,
        'hundreds': float,
        'fifties': float,
        'zeroes': float,
        'fours': float,
        'sixes': float,
        'innings_bowling': float,
        'overs': float,
        'maidens': float,
        'runs_conceded': float,
        'wickets_taken': float,
        'best_bowling_inning': str,
        'average_bowling': float,
        'economy': float,
        'strike_rate_bowling': float,
        'four_wkt': float,
        'five_wkt': float,
        'innings_fielding': float,
        'dismissals_made': float,
        'catches': float,
        'stumpings_made': float,
        'catches_wicketkeeper': float,
        'catches_fielder': float,
        'max_dismissals': float,
        'dismissals_per_innings': float,
        'highest_score_out': bool,
        'start_year': int,
        'last_played_year': int,
        'max_dismissal_ct': float,
        'max_dismissal_st': float
    }
    
    def __init__(self, config_path: Optional[str] = None, df: Optional[pd.DataFrame] = None):
        """
        Initialize the PlayerStatLoader with optional configuration path and DataFrame.
        
        Args:
            config_path (str, optional): Path to configuration YAML file
            df (pd.DataFrame, optional): DataFrame containing player statistics
        """
        # Set up logger first for any initialization errors
        self.logger = self._setup_logger()
        
        # Load configuration
        self.config = self._load_config(config_path)
        
        # Store the DataFrame
        self.df = df
        
        # Initialize database connection
        self.engine = None
        self.connection = None
        
        # Connection success flag
        self.is_connected = False
        
        self.logger.info("PlayerStatLoader initialized successfully")
        
    def _setup_logger(self) -> logging.Logger:
        """Set up and configure logger with file and console handlers"""
        logger = logging.getLogger(self.__class__.__name__)
        if not logger.handlers:
            # Configure logging if not already configured
            logging.basicConfig(
                level=logging.INFO,
                format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                handlers=[
                    logging.FileHandler('player_stats_load.log'),
                    logging.StreamHandler()
                ]
            )
        return logger
        
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """
        Load configuration from YAML file or use default settings.
        
        Args:
            config_path (str, optional): Path to configuration YAML file
            
        Returns:
            Dict[str, Any]: Configuration dictionary
        """
        default_config = {
            'database': {
                'host': os.environ.get('DB_HOST', 'localhost'),
                'port': os.environ.get('DB_PORT', '5432'),
                'name': os.environ.get('DB_NAME', 'Squadify_database'),
                'user': os.environ.get('DB_USER', 'postgres'),
                'password': os.environ.get('DB_PASSWORD', 'root'),
                'schema': os.environ.get('DB_SCHEMA', 'public'),
                'table': os.environ.get('DB_TABLE', 'player_stats')
            },
            'options': {
                'batch_size': 1000,
                'validate_data': True,
                'create_schema': True,
                'timeout': 60
            }
        }
        
        if config_path:
            try:
                with open(config_path, 'r') as config_file:
                    user_config = yaml.safe_load(config_file)
                    # Deep merge default config with user config
                    for section in default_config:
                        if section in user_config:
                            default_config[section].update(user_config[section])
                    
                self.logger.info(f"Configuration loaded from {config_path}")
            except Exception as e:
                self.logger.error(f"Error loading configuration from {config_path}: {e}")
                self.logger.info("Using default configuration")
        else:
            self.logger.info("No configuration file provided. Using default/environment settings")
            
        return default_config
    
    def validate_data(self) -> Tuple[bool, Optional[str]]:
        """
        Validate the DataFrame to ensure it has the correct structure and data types.
        
        Returns:
            Tuple[bool, Optional[str]]: (is_valid, error_message)
        """
        if self.df is None or self.df.empty:
            return False, "DataFrame is empty or None"
            
        # Check required columns
        required_columns = ['player_id', 'player_name']
        missing_columns = [col for col in required_columns if col not in self.df.columns]
        
        if missing_columns:
            return False, f"Missing required columns: {', '.join(missing_columns)}"
            
        # Check primary key column data type
        if 'player_id' in self.df.columns:
            try:
                # Check if player_id can be converted to integer
                if not pd.api.types.is_numeric_dtype(self.df['player_id']):
                    if not all(pd.to_numeric(self.df['player_id'], errors='coerce').notna()):
                        return False, "player_id column contains non-numeric values"
            except Exception as e:
                return False, f"Error validating player_id column: {e}"
        
        # Ensure no duplicate player_ids
        if self.df['player_id'].duplicated().any():
            return False, "DataFrame contains duplicate player_id values"
            
        self.logger.info("Data validation passed")
        return True, None
        
    def connect(self) -> bool:
        """
        Establish connection to the PostgreSQL database.
        
        Returns:
            bool: Connection success status
        """
        db_config = self.config['database']
        
        host = db_config['host']
        port = db_config['port']
        database = db_config['name']
        user = db_config['user']
        password = db_config['password']
        
        try:
            # Create connection string
            conn_str = f"postgresql://{user}:{password}@{host}:{port}/{database}"
            
            # Create engine with timeout
            self.engine = sqlalchemy.create_engine(
                conn_str, 
                connect_args={'connect_timeout': self.config['options'].get('timeout', 60)}
            )
            
            # Test connection
            with self.engine.connect() as conn:
                self.logger.info("Database connection established successfully")
                self.is_connected = True
                return True
                
        except SQLAlchemyError as e:
            self.logger.error(f"Database connection error: {e}")
            self.is_connected = False
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error during database connection: {e}")
            self.is_connected = False
            return False
            
    def check_schema_exists(self) -> bool:
        """
        Check if the schema exists in the database.
        
        Returns:
            bool: True if schema exists, False otherwise
        """
        if not self.is_connected and not self.connect():
            return False
            
        schema = self.config['database']['schema']
        
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(
                    f"SELECT EXISTS(SELECT 1 FROM information_schema.schemata WHERE schema_name = '{schema}')"
                ))
                exists = result.scalar()
                self.logger.info(f"Schema '{schema}' exists: {exists}")
                return exists
        except SQLAlchemyError as e:
            self.logger.error(f"Error checking schema existence: {e}")
            return False
            
    def create_schema(self) -> bool:
        """
        Create schema if it doesn't exist.
        
        Returns:
            bool: Success status
        """
        if not self.config['options'].get('create_schema', True):
            self.logger.info("Schema creation is disabled in configuration")
            return True
            
        if not self.is_connected and not self.connect():
            return False
            
        schema = self.config['database']['schema']
        
        try:
            if not self.check_schema_exists():
                with self.engine.connect() as conn:
                    conn.execute(text(f"CREATE SCHEMA IF NOT EXISTS {schema}"))
                    conn.commit()
                    self.logger.info(f"Schema '{schema}' created successfully")
                return True
            return True  # Schema already exists
        except SQLAlchemyError as e:
            self.logger.error(f"Error creating schema: {e}")
            return False
            
    def check_table_exists(self) -> bool:
        """
        Check if the table exists in the schema.
        
        Returns:
            bool: True if table exists, False otherwise
        """
        if not self.is_connected and not self.connect():
            return False
            
        schema = self.config['database']['schema']
        table = self.config['database']['table']
        
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(
                    f"SELECT EXISTS(SELECT 1 FROM information_schema.tables "
                    f"WHERE table_schema = '{schema}' AND table_name = '{table}')"
                ))
                exists = result.scalar()
                self.logger.info(f"Table '{schema}.{table}' exists: {exists}")
                return exists
        except SQLAlchemyError as e:
            self.logger.error(f"Error checking table existence: {e}")
            return False
            
    def create_table(self) -> bool:
        """
        Create table with player_id as primary key using direct SQL.
        
        Returns:
            bool: Success status
        """
        if self.df is None or self.df.empty:
            self.logger.error("Cannot create table: DataFrame is empty or None")
            return False
            
        if not self.is_connected and not self.connect():
            return False
            
        schema = self.config['database']['schema']
        table = self.config['database']['table']
        full_table_name = f"{schema}.{table}"
        
        try:
            # Build CREATE TABLE statement manually
            column_defs = []
            
            # Get column types from DataFrame
            for col in self.df.columns:
                if col == 'player_id':
                    column_defs.append(f"{col} INTEGER PRIMARY KEY")
                elif col in self.COLUMN_TYPES:
                    if self.COLUMN_TYPES[col] == str:
                        column_defs.append(f"{col} TEXT")
                    elif self.COLUMN_TYPES[col] == int:
                        column_defs.append(f"{col} INTEGER")
                    elif self.COLUMN_TYPES[col] == float:
                        column_defs.append(f"{col} REAL")
                    elif self.COLUMN_TYPES[col] == bool:
                        column_defs.append(f"{col} BOOLEAN")
                    else:
                        column_defs.append(f"{col} TEXT")  # Default to TEXT
                else:
                    # Default type based on pandas dtype
                    dtype = str(self.df[col].dtype)
                    if 'int' in dtype:
                        column_defs.append(f"{col} INTEGER")
                    elif 'float' in dtype:
                        column_defs.append(f"{col} REAL")
                    elif 'bool' in dtype:
                        column_defs.append(f"{col} BOOLEAN")
                    else:
                        column_defs.append(f"{col} TEXT")
            
            # Create table SQL
            create_table_sql = f"CREATE TABLE {full_table_name} (\n  " + ",\n  ".join(column_defs) + "\n)"
            
            # Execute the SQL
            with self.engine.connect() as conn:
                with conn.begin():
                    # Drop table if exists
                    conn.execute(text(f"DROP TABLE IF EXISTS {full_table_name}"))
                    
                    # Create the table
                    conn.execute(text(create_table_sql))
                    
                    # Insert data in batches
                    batch_size = self.config['options'].get('batch_size', 1000)
                    total_rows = len(self.df)
                    
                    for i in range(0, total_rows, batch_size):
                        batch_df = self.df.iloc[i:i+batch_size]
                        
                        # Convert batch to list of tuples for values
                        records = batch_df.to_dict('records')
                        
                        if not records:
                            continue
                        
                        # Create column list and placeholders for INSERT
                        columns = list(records[0].keys())
                        placeholders = ", ".join([f":{col}" for col in columns])
                        
                        # Build INSERT statement
                        insert_sql = f"INSERT INTO {full_table_name} ({', '.join(columns)}) VALUES ({placeholders})"
                        
                        # Execute batch insert
                        conn.execute(text(insert_sql), records)
                        
                        self.logger.info(f"Inserted batch {i//batch_size + 1} ({min(i+batch_size, total_rows)}/{total_rows} rows)")
            
            self.logger.info(f"Table {full_table_name} created with {total_rows} rows")
            return True
        except SQLAlchemyError as e:
            self.logger.error(f"Error creating table: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error creating table: {e}")
            return False
            
    def upsert_data(self) -> bool:
        """
        Update existing data with new data based on player_id as key using UPSERT.
        
        Returns:
            bool: Success status
        """
        if self.df is None or self.df.empty:
            self.logger.error("Cannot upsert data: DataFrame is empty or None")
            return False
            
        if not self.is_connected and not self.connect():
            return False
            
        schema = self.config['database']['schema']
        table = self.config['database']['table']
        full_table_name = f"{schema}.{table}"
        temp_table = f"{table}_temp"
        temp_full_name = f"{schema}.{temp_table}"
        
        try:
            # Create temp table with the new data - use engine directly for pandas
            self.df.to_sql(
                name=temp_table,
                con=self.engine,  # Use engine instead of connection
                schema=schema,
                if_exists='replace',
                index=False
            )
            
            # Get column names for the update statement
            columns = self.df.columns.tolist()
            update_columns = [col for col in columns if col != 'player_id']
            update_stmt = ", ".join([f"{col} = excluded.{col}" for col in update_columns])
            
            # Execute the UPSERT operation with proper transaction management
            with self.engine.connect() as conn:
                # Start a transaction
                with conn.begin():
                    # Execute the UPSERT operation
                    conn.execute(text(
                        f"""
                        INSERT INTO {full_table_name} 
                        SELECT * FROM {temp_full_name}
                        ON CONFLICT (player_id) 
                        DO UPDATE SET {update_stmt}
                        """
                    ))
                    
                    # Clean up the temporary table
                    conn.execute(text(f"DROP TABLE IF EXISTS {temp_full_name}"))
        
            self.logger.info(f"Data upserted successfully into {full_table_name}")
            return True
            
        except SQLAlchemyError as e:
            self.logger.error(f"Error during upsert operation: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error during upsert: {e}")
            return False
            
    def load_data(self, data_source: Optional[Union[pd.DataFrame, str]] = None) -> bool:
        """
        Main method to load data from DataFrame or CSV file into the database.
        
        Args:
            data_source (Union[pd.DataFrame, str], optional): DataFrame or path to CSV file
            
        Returns:
            bool: Success status
        """
        # Start timing the operation
        start_time = datetime.now()
        self.logger.info(f"Starting data load operation at {start_time}")
        
        # Load data if provided
        if data_source is not None:
            if isinstance(data_source, pd.DataFrame):
                self.df = data_source
                self.logger.info("Using provided DataFrame")
            elif isinstance(data_source, str) and data_source.endswith('.csv'):
                try:
                    self.df = pd.read_csv(data_source)
                    self.logger.info(f"Loaded data from CSV file: {data_source}")
                except Exception as e:
                    self.logger.error(f"Error loading CSV file: {e}")
                    return False
            else:
                self.logger.error("Invalid data source. Must be DataFrame or path to CSV file")
                return False
        
        # Ensure we have data to load
        if self.df is None or self.df.empty:
            self.logger.error("No data to load. Please provide a non-empty DataFrame")
            return False
            
        # Validate data if enabled
        if self.config['options'].get('validate_data', True):
            valid, error_msg = self.validate_data()
            if not valid:
                self.logger.error(f"Data validation failed: {error_msg}")
                return False
                
        # Connect to database
        if not self.is_connected and not self.connect():
            return False
                
        # Ensure schema exists
        if not self.create_schema():
            return False
            
        # Check if table exists
        table_exists = self.check_table_exists()
        
        # Execute appropriate data loading strategy
        result = False
        try:
            if not table_exists:
                self.logger.info(f"Table does not exist. Creating new table...")
                result = self.create_table()
            else:
                self.logger.info(f"Table exists. Performing upsert operation...")
                result = self.upsert_data()
                
            # Calculate and log duration
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            if result:
                self.logger.info(f"Data load completed successfully in {duration:.2f} seconds")
            else:
                self.logger.error(f"Data load failed after {duration:.2f} seconds")
                
            return result
            
        except Exception as e:
            self.logger.error(f"Unexpected error during data loading: {e}")
            return False
            
    def load_from_csv(self, csv_path: str = "PlayerStat_transformed.csv") -> bool:
        """
        Load data from the specified CSV file into the database.
        
        Args:
            csv_path (str): Path to the CSV file
            
        Returns:
            bool: Success status
        """
        return self.load_data(csv_path)
        
    def close(self):
        """Close database connection and release resources"""
        if self.engine:
            try:
                self.engine.dispose()
                self.logger.info("Database connection closed")
            except Exception as e:
                self.logger.error(f"Error closing database connection: {e}")
        
        
# Example usage in main block
if __name__ == "__main__":
    start_time = datetime.now()
    success = False
    
    try:
        # Create the loader with default settings
        loader = PlayerStatLoader()
        
        # Load data from the CSV file
        success = loader.load_from_csv("PlayerStat_transformed.csv")
        
    except Exception as e:
        print(f"❌ Uncaught error: {e}")
        logging.error(f"Uncaught error: {e}", exc_info=True)
        
    finally:
        # Close connections
        if 'loader' in locals():
            loader.close()
            
        # Calculate and display duration
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        if success:
            print(f"✅ Data loaded successfully in {duration:.2f} seconds!")
        else:
            print(f"❌ Error loading data after {duration:.2f} seconds")
            
        sys.exit(0 if success else 1)

if __name__ == "__main__":
    # Example usage of PlayerStatLoader
    loader = PlayerStatLoader()
    
    # Load data from a CSV file
    if loader.load_from_csv("PlayerStat_transformed.csv"):
        print("Data loaded successfully")
    else:
        print("Failed to load data")
    
    # Close the loader
    loader.close()