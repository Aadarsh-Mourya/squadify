import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
import os

def scrape_player_data(url):
    """
    Returns:
        DataFrame containing player names, links, and IDs
    """

    try:
        # Add headers to mimic a browser request
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        # Send the request
        print("Sending request to Cricinfo...")
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Raise an exception for HTTP errors
        
        # Parse the HTML content
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Find all tables with class="engineTable" and get the 3rd one (index 2)
        tables = soup.find_all("table", {"class": "engineTable"})
        '''tables[0]'''
        
        if len(tables) < 3:
            print(f"Found only {len(tables)} tables with class 'engineTable'. Need at least 3.")
            return None
            
        # Get the third table which contains the ground data
        table = tables[2]
        
        # Initialize lists to store data
        player_names = []
        player_links = []
        player_ids = []
        
        # Find all tr tags with class="title" in the table
        title_rows = table.find_all("tr", {"class": "data2"})
        
        print(f"Found {len(title_rows)} player entries.")
        
        for row in title_rows:
            # Get the first anchor tag in each row
            anchor_tags = row.find_all("a")
            
            if anchor_tags and len(anchor_tags) > 0:
                # Get the first anchor tag
                link_tag = anchor_tags[0]
                
                if link_tag and link_tag.get("href"):
                    # Get the ground name
                    player_name = link_tag.get_text().strip()
                    
                    # Get the relative link
                    relative_link = link_tag.get("href")
                    
                    # Convert to absolute URL
                    base_url = "https://stats.espncricinfo.com"
                    absolute_link = f"{base_url}{relative_link}"
                    # Extract player ID using regex
                    id_match = re.search(r'player/(\d+)\.html', absolute_link)
                    player_id = id_match.group(1) if id_match else ""
                    
                    # Add to lists
                    player_ids.append(player_id)
                    player_names.append(player_name)
                    player_links.append(absolute_link)
        
        # Create a dataframe
        player_df = pd.DataFrame({
            "player_id": player_ids,
            "Player Name": player_names,
        })

        return player_df

    except requests.exceptions.RequestException as e:
        print(f"Error fetching the webpage: {e}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None

def get_total_pages(url):
    """
    Determine the total number of pages available for scraping
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Look for pagination links
        pagination_links = soup.find_all("a", {"class": "PaginationLink"})
        
        if pagination_links:
            # Try to get the last page number from pagination
            try:
                page_numbers = [int(link.text) for link in pagination_links if link.text.isdigit()]
                if page_numbers:
                    return max(page_numbers)
            except:
                pass
        
        # Fallback: Check for text like "Page 1 of X"
        page_text = soup.find(text=re.compile(r"Page \d+ of \d+"))
        if page_text:
            match = re.search(r"Page \d+ of (\d+)", page_text)
            if match:
                return int(match.group(1))
        
        # Default to 10 pages if unable to determine
        return 10
    
    except Exception as e:
        print(f"Error determining total pages: {e}")
        # Default to 5 pages if there's an error
        return 5

def main():
    # Run the scraper
    print("Starting Cricinfo player data scraper...")
    base_url = "https://stats.espncricinfo.com/ci/engine/stats/index.html?class=6;filter=advanced;orderby=player;season=2025;size=200;team=4343;template=results;trophy=117;type=batting"
    
    # Get the first page URL
    first_page_url = f"{base_url};page=1"
    
    # Determine total number of pages
    total_pages = get_total_pages(first_page_url)
    print(f"Detected {total_pages} pages to scrape.")
    
    player_data = pd.DataFrame()
    for i in range(1, total_pages + 1):
        main_url = f"{base_url};page={i}"
        print(f"Scraping page {i} of {total_pages}...")
        page_data = scrape_player_data(main_url)
        if page_data is not None and not page_data.empty:
            player_data = pd.concat([player_data, page_data], ignore_index=True)

    if player_data is not None and not player_data.empty:
        # Remove any duplicates that might have been scraped
        player_data = player_data.drop_duplicates(subset=['player_id'], keep='first')
        total_players = len(player_data)
        print(f"Successfully scraped data for {total_players} unique players.")

        # Display first few rows
        print("\nFirst 5 players:")
        print(player_data.head())

        # Create output directory if it doesn't exist
        output_dir = os.path.dirname(__file__)
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        # Import datetime for timestamp
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Function to safely save a dataframe to CSV with error handling
        def safe_save_csv(df, filepath, backup_suffix=""):
            try:
                df.to_csv(filepath, index=False)
                print(f"Data successfully saved to: {filepath}")
                return True
            except PermissionError:
                print(f"WARNING: Permission denied when saving to {filepath}")
                print("The file may be open in another program like Excel.")
                
                # Create alternative filename with timestamp
                filename = os.path.basename(filepath)
                name, ext = os.path.splitext(filename)
                alt_filename = f"{name}_{timestamp}{backup_suffix}{ext}"
                alt_path = os.path.join(output_dir, alt_filename)
                
                print(f"Trying alternative path: {alt_path}")
                try:
                    df.to_csv(alt_path, index=False)
                    print(f"Data successfully saved to alternative path: {alt_path}")
                    return True
                except Exception as e:
                    print(f"ERROR: Failed to save to alternative path: {e}")
                    return False
            except Exception as e:
                print(f"ERROR: Failed to save data: {e}")
                return False
        
        # Save the main file
        basic_output_path = os.path.join(output_dir, "CSK_players.csv")
        basic_saved = safe_save_csv(player_data, basic_output_path)
        
        # Create a more detailed CSV with additional information
        try:
            # Sort the data by player ID for better organization
            player_data_sorted = player_data.sort_values(by=['player_id'])
            
            # Save with timestamp to avoid conflicts
            detailed_filename = f"ESPN_player_data_{timestamp}.csv"
            detailed_output_path = os.path.join(output_dir, detailed_filename)
            
            # Save the detailed version
            detailed_saved = safe_save_csv(player_data_sorted, detailed_output_path)
            
            # Save stats summary
            files_generated = (1 if basic_saved else 0) + (1 if detailed_saved else 0)
            print(f"\nSummary Statistics:")
            print(f"- Total players scraped: {total_players}")
            print(f"- Files successfully generated: {files_generated}")
        except Exception as e:
            print(f"Error preparing or saving detailed data: {e}")
    else:
        print("Failed to scrape player data.")

if __name__ == "__main__":
    main()