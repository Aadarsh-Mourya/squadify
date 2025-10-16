import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import logging
import os
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any

# local imports
from logger import LoggerClass
from transformer import TransformationManager
from config_loader import ConfigLoader

class BaseESPNScraper(ABC):
    """Base abstract class for ESPN data scrapers"""
    
    def __init__(self, base_url: str, headers: Dict[str, str]):
        """Initialize the base scraper with URL and headers"""
        self.base_url = base_url
        self.headers = headers
        # Use the centralized logger
        self.logger = LoggerClass.get_logger(self.__class__.__name__, [
            logging.FileHandler('espn_scraper.log'),
            logging.StreamHandler()
        ])
    
    def extract_id(self, column_link) -> Optional[str]:
        """Extract ID from the column link"""
        try:
            if column_link and 'href' in column_link.attrs:
                href = column_link['href']
                # Extract ID from href like "/ci/content/player/851403.html"
                id = href.split('/')[-1].split('.')[0]
                return id
            
        except Exception as e:
            self.logger.error(f"Error extracting ID: {e}")
        return None
    
    def fetch_with_retry(self, params: Dict, max_retries: int = 5) -> Optional[requests.Response]:
        """Fetch data with retry mechanism"""
        for attempt in range(max_retries):
            try:
                # Add a random delay between 0.5-1 seconds to avoid detection
                time.sleep(random.uniform(0.5, 1))

                self.logger.debug(f"Fetching URL: {self.base_url} with params: {params}")
                response = requests.get(self.base_url, params=params, headers=self.headers)
                response.raise_for_status()
                return response
            except requests.exceptions.HTTPError as e:
                if hasattr(e, 'response') and e.response.status_code == 403:
                    self.logger.warning(f"Attempt {attempt+1}/{max_retries} - 403 Forbidden. Retrying with longer delay...")
                    # Add longer delay on 403 errors
                    time.sleep(random.uniform(7, 12))
                else:
                    self.logger.error(f"HTTP Error: {e}, attempt {attempt+1}/{max_retries}")
                    time.sleep(random.uniform(5, 10))
            except requests.exceptions.RequestException as e:
                self.logger.error(f"Request Error: {e}, attempt {attempt+1}/{max_retries}")
                time.sleep(random.uniform(5, 10))
                
        self.logger.error(f"Failed after {max_retries} attempts")
        return None
    
    @abstractmethod
    def process_row(self, row, config: Dict[str, Any]) -> Optional[Dict]:
        """Process a data row from the scraped table using config"""
        pass
    
    def scrape_data(self, config: Dict[str, Any]) -> List[Dict]:
        """Scrape data based on the provided configuration"""
        all_data = []
        page_num = 1
        has_next_page = True
        
        # Get params from config
        params = config.get('params', {}).copy()
        
        while has_next_page:
            params["page"] = page_num
            
            table_key = config.get('table_key', 'unknown')
            self.logger.info(f"Fetching page {page_num} for {table_key}...")
            
            response = self.fetch_with_retry(params)
            if not response:
                self.logger.error(f"Skipping page {page_num} for {table_key} due to failed requests")
                break
                
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find the data table
            data_table = soup.find_all('table', class_='engineTable')

            data_rows = data_table[2].find_all('tr') if data_table and len(data_table) > 2 else []

            if not data_rows:
                self.logger.warning(f"No data rows found on page {page_num} for {table_key}")
                break
            
            # check empty header row
            headers = data_rows[0].find_all('th')
            empty_header = None
            for i in range(len(headers)):
                if not headers[i].get_text(strip=True):
                    empty_header = i
                    break

            # Process data rows
            page_data = []
            for row in data_rows:
                try:
                    # remove empty header cells
                    cells = row.find_all('td')
                    if empty_header is not None and empty_header < len(cells):
                        cells.pop(empty_header)  # remove the empty header cell

                    data = self.process_row(cells, config)
                    if data:
                        page_data.append(data)
                except Exception as e:
                    self.logger.error(f"Error processing row: {e}")
            
            self.logger.info(f"Processed {len(page_data)} records from page {page_num}")
            all_data.extend(page_data)
            
            # Check if there's a next page
            try:
                tables = soup.find_all('table', class_='engineTable')
                has_next_page = False
                
                if len(tables) >= 4:
                    pagination_links = tables[3].find_all('a', class_='PaginationLink')
                    for link in pagination_links:
                        if link.text.strip() == 'Next':
                            has_next_page = True
                            page_num += 1
                            break
                
                if not has_next_page:
                    self.logger.info(f"Reached last page for {table_key}")
            except Exception as e:
                self.logger.error(f"Error checking for next page: {e}")
                has_next_page = False
        
        return all_data
    
    def save_to_csv(self, data: pd.DataFrame, filename: str, output_folder: str = "output") -> bool:
        """Save the collected data to a CSV file in the specified output folder"""
        try:
            if data.empty():
                self.logger.warning(f"No data to save to {filename}")
                return False
            
            # Create output folder if it doesn't exist
            os.makedirs(output_folder, exist_ok=True)
            
            # Create full path
            file_path = os.path.join(output_folder, filename)
                
            df = pd.DataFrame(data)
            df.to_csv(file_path, index=False)
            self.logger.info(f"Saved {len(df)} records to {file_path}")
            return True
        except Exception as e:
            self.logger.error(f"Error saving data to {filename}: {e}")
            return False


class GenericScraper(BaseESPNScraper):
    """Generic scraper for ESPN stats tables based on config"""
    
    def process_row(self, row, config: Dict[str, Any]) -> Optional[Dict]:
        """Process a row based on the configuration"""
        try:
            cells = row.find_all('td')
            #print(f"Number of cells: {len(cells)}")
            columns = config.get('columns', [])
            #print(f"Number of columns: {len(columns)}")


            if len(cells) < len(columns):
                return None
            
            # Map column names to values
            result = {}
            
            for i, column_name in enumerate(columns):
                if i < len(cells):
                    cell = cells[i]
                    if cell.find('a'):
            
                        id_value = self.extract_id(cell.find('a'))
                        if id_value:
                            result[column_name] = id_value

                    else:
                        cell_text = cell.text.strip()
                        if cell_text:
                            result[column_name] = cell_text
                            
            return result
            
        except Exception as e:
            self.logger.error(f"Error processing row: {e}")
            return None


class DataMerger:
    """Class to handle merging of data tables within the same group"""
    
    def __init__(self):
        """Initialize the data merger"""
        self.logger = LoggerClass.get_logger(self.__class__.__name__)
        self.group_merged_data = {}
    
    def merge_dataframes(self, df1: pd.DataFrame, df2: pd.DataFrame, merge_keys: List[str], how: str = 'outer') -> pd.DataFrame:
        """Merge two dataframes based on specified merge keys"""
        try:
            if df1.empty:
                return df2
            elif df2.empty:
                return df1
                
            # Ensure all merge keys exist in both dataframes
            missing_keys_df1 = [key for key in merge_keys if key not in df1.columns]
            missing_keys_df2 = [key for key in merge_keys if key not in df2.columns]
            
            if missing_keys_df1 or missing_keys_df2:
                self.logger.warning(f"Missing merge keys: DF1: {missing_keys_df1}, DF2: {missing_keys_df2}")
                
                # Add missing columns with NaN values
                for key in missing_keys_df1:
                    df1[key] = float('nan')
                for key in missing_keys_df2:
                    df2[key] = float('nan')
            
            # Perform the merge
            merged_df = pd.merge(df1, df2, on=merge_keys, how=how, suffixes=('', '_right'))
            
            # Remove duplicate columns (those ending with _right)
            duplicate_cols = [col for col in merged_df.columns if col.endswith('_right')]
            if duplicate_cols:
                merged_df = merged_df.drop(columns=duplicate_cols)
                
            return merged_df
            
        except Exception as e:
            self.logger.error(f"Error merging dataframes: {e}")
            # If merge fails, return the first dataframe
            return df1
    
    def add_table_to_group(self, group: str, table_key: str, df: pd.DataFrame, merge_keys: List[str]) -> pd.DataFrame:
        """Add a table to its group's merged data"""
        try:
            if group not in self.group_merged_data:
                self.logger.info(f"Creating new group data for {group} with table {table_key}")
                self.group_merged_data[group] = df
            else:
                self.logger.info(f"Merging table {table_key} into group {group}")
                self.group_merged_data[group] = self.merge_dataframes(
                    self.group_merged_data[group], 
                    df, 
                    merge_keys
                )
            
            return self.group_merged_data[group]
            
        except Exception as e:
            self.logger.error(f"Error adding table {table_key} to group {group}: {e}")
            return df
    
    def save_group_data(self, output_folder: str = "output") -> Dict[str, bool]:
        """Save all merged group data to CSV files"""
        results = {}
        try:
            # Create output folder if it doesn't exist
            os.makedirs(output_folder, exist_ok=True)
            
            for group, df in self.group_merged_data.items():
                file_path = os.path.join(output_folder, f"{group}_merged.csv")
                df.to_csv(file_path, index=False)
                self.logger.info(f"Saved merged data for group {group} to {file_path}")
                results[group] = True
                
        except Exception as e:
            self.logger.error(f"Error saving merged group data: {e}")
            results[group] = False
            
        return results


# Specialized scrapers for different table types
class PlayerCareerStatScraper(BaseESPNScraper):
    """Specialized scraper for player career statistics"""
    
    def process_row(self, cells, config: Dict[str, Any]) -> Optional[Dict]:
        """Process a player career stats row"""
        try:
            #print(f"Number of cells: {len(cells)}")
            columns = config.get('columns', [])
            #print(f"Number of columns: {len(columns)}")
            if len(cells) < len(columns):
                return None
            
            # Map column names to values
            result = {}
            
            for i, column_name in enumerate(columns):
                if i < len(cells):
                    cell = cells[i]
                    if cell.find('a'):
                        id_value = self.extract_id(cell.find('a'))
                        if id_value:
                            result[column_name] = id_value
                    else:
                        cell_text = cell.text.strip()
                        result[column_name] = cell_text
                            
            return result
            
        except Exception as e:
            self.logger.error(f"Error processing player career row: {e}")
            return None


class PlayerInningStatScraper(BaseESPNScraper):
    """Specialized scraper for player innings statistics"""   
    def process_row(self, cells, config: Dict[str, Any]) -> Optional[Dict]:
        """Process a player innings stats row"""
        try:
            #print(f"Number of cells: {len(cells)}")
            columns = config.get('columns', [])
            #print(f"Number of columns: {len(columns)}")


            if len(cells) < len(columns):
                return None
            # Map column names to values
            result = {}
            
            for i, column_name in enumerate(columns):
                if i < len(cells):
                    cell = cells[i]
                    if cell.find('a'):
            
                        id_value = self.extract_id(cell.find('a'))
                        if id_value:
                            result[column_name] = id_value

                    else:
                        cell_text = cell.text.strip()
                        result[column_name] = cell_text
                            
            return result
            
        except Exception as e:
            self.logger.error(f"Error processing player innings row: {e}")
            return None


class MatchStatScraper(BaseESPNScraper):
    """Specialized scraper for match statistics"""
    def process_row(self, cells, config: Dict[str, Any]) -> Optional[Dict]:
        """Process a match stats row"""
        try:
            
            # print(f"Number of cells: {len(cells)}")
            columns = config.get('columns', [])
            # print(f"Number of columns: {len(columns)}")
            
            if len(cells) < len(columns):
                return None
            
            result = {}
            
            for i, column_name in enumerate(columns):
                if i < len(cells):
                    cell = cells[i]
                    if cell.find('a'):
                        id_value = self.extract_id(cell.find('a'))
                        result[column_name] = id_value
                    else:
                        cell_text = cell.text.strip()
                        result[column_name] = cell_text
                            
            return result
            
        except Exception as e:
            self.logger.error(f"Error processing match row: {e}")
            return None


class VenueStatScraper(BaseESPNScraper):
    """Specialized scraper for venue statistics with split row structure"""
    
    def scrape_data(self, config: Dict[str, Any]) -> List[Dict]:
        """Override scrape_data to handle venue's unique table structure"""
        all_data = []
        page_num = 1
        has_next_page = True
        
        # Get params from config
        params = config.get('params', {}).copy()
        
        while has_next_page:
            params["page"] = page_num
            
            table_key = config.get('table_key', 'unknown')
            self.logger.info(f"Fetching page {page_num} for {table_key}...")
            
            response = self.fetch_with_retry(params)
            if not response:
                self.logger.error(f"Skipping page {page_num} for {table_key} due to failed requests")
                break
                
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find the main data table
            data_table = None
            tables = soup.find_all('table', class_='engineTable')
            for table in tables:
                if table.find('tr', class_='title') and table.find('tr', class_='data1'):
                    data_table = table
                    break
            
            if not data_table:
                self.logger.warning(f"No data table found on page {page_num} for {table_key}")
                break
            
            # Get all title and data rows
            title_rows = data_table.find_all('tr', class_='title')
            data_rows = data_table.find_all('tr', class_='data1')
            
            # Create combined row objects containing both title and data info
            combined_rows = []
            for i in range(min(len(title_rows), len(data_rows))):
                # We'll create a combined row object that includes both the title and data row
                # This will be passed to process_row instead of creating a new method
                combined_rows.append({
                    'title_row': title_rows[i],
                    'data_row': data_rows[i]
                })
            
            # Process the combined rows
            page_data = []
            for combined_row in combined_rows:
                try:
                    data = self.process_row(combined_row, config)
                    if data:
                        page_data.append(data)
                except Exception as e:
                    self.logger.error(f"Error processing venue row: {e}")
            
            self.logger.info(f"Processed {len(page_data)} records from page {page_num}")
            all_data.extend(page_data)
            
            # Check if there's a next page
            has_next_page = False
            
            if len(tables) >= 4:
                pagination_links = tables[3].find_all('a', class_='PaginationLink')
                for link in pagination_links:
                    if link.text.strip() == 'Next':
                        has_next_page = True
                        page_num += 1
                        break
            
            if not has_next_page:
                self.logger.info(f"Reached last page for {table_key}")
        
        return all_data
    
    def process_row(self, row, config: Dict[str, Any]) -> Optional[Dict]:
        """Process a venue stats row (now accepts a combined row dictionary)"""
        try:
            # Extract title row and data row from the combined row object
            title_row = row.get('title_row')
            data_row = row.get('data_row')
            
            # Handle the case where this is called with a normal row from parent class
            if title_row is None or data_row is None:
                # Fallback to standard row processing if we somehow get a regular row
                cells = row.find_all('td') if hasattr(row, 'find_all') else []
                if not cells:
                    return None
                    
                columns = config.get('columns', [])
                result = {}
                
                for i, column_name in enumerate(columns):
                    if i < len(cells):
                        cell_text = cells[i].text.strip()
                        if cell_text:
                            result[column_name] = cell_text
                
                return result
            
            # Extract venue ID and name from title row
            venue_link = title_row.find('a')
            venue_id = self.extract_id(venue_link)
            
            
            if not venue_id:
                return None
            
            # Extract statistics from data row
            data_cells = data_row.find_all('td')
            columns = config.get('columns', [])
            
            # Create result with venue ID
            result = {}
             # Assuming the first column is always the venue ID
            
            # Map the rest of the columns to cell values
            for i, column_name in enumerate(columns):
                if i == 0:
                    result[column_name] = venue_id
                else:
                    if i < len(data_cells):
                        cell_text = data_cells[i].text.strip()
                        if cell_text:
                            result[column_name] = cell_text
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error processing venue row: {e}")
            return None
    

# Main scraper manager class
class ESPNScraperManager:
    """Manager class for handling all ESPN scraping operations"""
    
    def __init__(self, config_loader, output_folder: str = "output"):
        """Initialize with a ConfigLoader instance"""
        self.config_loader = config_loader
        self.base_url = "https://stats.espncricinfo.com/ci/engine/stats/index.html"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Referer': 'https://www.espncricinfo.com/',
            'Connection': 'keep-alive',
            'Cache-Control': 'max-age=0',
            'DNT': '1',
            'Upgrade-Insecure-Requests': '1'
        }
        self.logger = logging.getLogger(self.__class__.__name__)
        self.output_folder = output_folder
        
        # Initialize data merger
        self.data_merger = DataMerger()
        # Initialize transformation manager
        self.transform_manager = TransformationManager()

        # Initialize specialized scrapers
        self.scrapers = {
            'playerCareerStat': PlayerCareerStatScraper(self.base_url, self.headers),
            'playerInningStat': PlayerInningStatScraper(self.base_url, self.headers),
            'matchStat': MatchStatScraper(self.base_url, self.headers),
            'venueStats': VenueStatScraper(self.base_url, self.headers),
            'matches': MatchStatScraper(self.base_url, self.headers),
            # Default scraper for any other type
            'default': GenericScraper(self.base_url, self.headers)
        }
    
    def get_scraper_for_group(self, group: str) -> BaseESPNScraper:
        """Get the appropriate scraper for a group"""
        if group in self.scrapers:
            return self.scrapers[group]
        else:
            self.logger.warning(f"No specific scraper found for group '{group}', creating generic scraper")
            return GenericScraper(self.base_url, self.headers)
    
    def scrape_table(self, config: Dict[str, Any], save_csv: bool = True) -> pd.DataFrame:
        """Scrape a table based on the provided configuration"""
        try:
            table_key = config.get('table_key', 'unknown')
            group = config.get('group', 'default')
            
            self.logger.info(f"Starting to scrape table: {table_key} from group: {group}")
            
            # Get the appropriate scraper
            scraper = self.get_scraper_for_group(group)
            
            # Scrape data
            data = scraper.scrape_data(config)
            
            if not data:
                self.logger.warning(f"No data was collected for {table_key}")
                return pd.DataFrame()
            
            df = pd.DataFrame(data)
            
            # Apply transform function if configured ---- edit tommorow
            transform_name = config.get('transform_type')
            if transform_name:
                columns_datatypes = config.get('columns_datatypes', {})
                df = self.transform_manager.transform(transform_name, df, columns_datatypes)
                
            else:
                self.logger.warning(f"Transform function '{transform_name}' not found")
            
            # Save individual table data if requested
            if save_csv:
                output_file = f"{table_key}.csv"
                scraper.save_to_csv(df, output_file, self.output_folder)
            
            # Merge with group data if merge keys are specified
            merge_keys = config.get('merge_keys', [])
            if merge_keys and group:
                self.data_merger.add_table_to_group(group, table_key, df, merge_keys)
                
            return df
        
        except Exception as e:
            self.logger.error(f"Error scraping table {table_key}: {e}")
            return pd.DataFrame()
    

    # Scrape a specific table by its key
    def scrape_table_by_key(self, table_key: str, save_csv: bool = True) -> pd.DataFrame:
        """Scrape a table by its configuration key"""
        results = self.scrape_by_scope('table', table_key, save_csv)
        return results.get(table_key, pd.DataFrame())

    def scrape_tables_by_group(self, group: str, save_csv: bool = True) -> Dict[str, pd.DataFrame]:
        """Scrape all tables in a specific group"""
        return self.scrape_by_scope('group', group, save_csv)

    def scrape_all_tables(self, save_csv: bool = True) -> Dict[str, pd.DataFrame]:
        """Scrape all configured tables"""
        return self.scrape_by_scope('all', None, save_csv) 
    
    def scrape_by_scope(self, scope_type: str = 'all', scope_value: str = None, save_csv: bool = True) -> Dict[str, pd.DataFrame]:
        """
        Scrape data based on the specified scope.
        
        Args:
            scope_type: Type of scope ('all', 'group', or 'table')
            scope_value: Value for the scope (group name or table key, not used for 'all')
            save_csv: Whether to save individual table results to CSV
            
        Returns:
            Dictionary of dataframes with table keys as dictionary keys
        """
        results = {}
        configs = []
        
        try:
            # Get configurations based on scope
            if scope_type == 'all':
                configs = self.config_loader.get_all_configs()
                self.logger.info("Scraping all configured tables")
            elif scope_type == 'group' and scope_value:
                grouped_configs = self.config_loader.get_grouped_configs()
                if scope_value not in grouped_configs:
                    self.logger.error(f"No configurations found for group: {scope_value}")
                    return {}
                configs = grouped_configs[scope_value]
                self.logger.info(f"Scraping all tables in group: {scope_value}")
            elif scope_type == 'table' and scope_value:
                all_configs = self.config_loader.get_all_configs()
                config = next((cfg for cfg in all_configs if cfg.get('table_key') == scope_value), None)
                if not config:
                    self.logger.error(f"No configuration found for table key: {scope_value}")
                    return {}
                configs = [config]
                self.logger.info(f"Scraping table: {scope_value}")
            else:
                self.logger.error(f"Invalid scope type: {scope_type} or missing scope value")
                return {}
            
            # Process each configuration
            for config in configs:
                table_key = config.get('table_key', 'unknown')
                self.logger.info(f"Scraping table {table_key}")
                
                df = self.scrape_table(config, save_csv)
                results[table_key] = df
            
            # Save merged group data
            self.data_merger.save_group_data(self.output_folder)
            return results
            
        except Exception as e:
            scope_info = f"{scope_type}:{scope_value}" if scope_value else scope_type
            self.logger.error(f"Error scraping with scope {scope_info}: {e}")
            return results

# Example of how to use the class
if __name__ == "__main__":
    try:
        # Initialize config loader
        config_loader = ConfigLoader('config')
        
        # Define output folder
        output_folder = "espn_data"
        
        # Initialize scraper manager
        scraper_manager = ESPNScraperManager(config_loader, output_folder)
        
        # Example: Scrape a specific table
        # batting_df = scraper_manager.scrape_table_by_key('playerInnings_batting')
        
        # Example: Scrape all tables in a group
        # player_innings_stats = scraper_manager.scrape_tables_by_group('playerInningStat')
        # player_career_stats = scraper_manager.scrape_tables_by_group('playerCareerStat')
        # venue_stats = scraper_manager.scrape_tables_by_group('venueStats')
        # match_stats = scraper_manager.scrape_tables_by_group('matchStat')

        # Example: Scrape all configured tables
        all_stats = scraper_manager.scrape_all_tables()

        if all_stats:
            logging.info("Scraping completed successfully")
            logging.info(f"Data saved to {output_folder} folder")
        else:
            logging.warning("No data found to save.")
    except Exception as e:
        logging.error(f"An error occurred during scraping: {e}")
        raise e