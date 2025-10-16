import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
import os

def scrape_ground_data():
    """
    Scrape ground data from ESPN Cricinfo's stats page
    
    Returns:
        DataFrame containing ground names, links, and IDs
    """
    url = "https://stats.espncricinfo.com/ci/engine/stats/index.html?class=6;filter=advanced;orderby=matches;size=200;template=results;trophy=117;type=aggregate;view=ground"
    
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
        
        if len(tables) < 3:
            print(f"Found only {len(tables)} tables with class 'engineTable'. Need at least 3.")
            return None
            
        # Get the third table which contains the ground data
        table = tables[2]
        
        # Initialize lists to store data
        ground_names = []
        ground_links = []
        ground_ids = []
        
        # Find all tr tags with class="title" in the table
        title_rows = table.find_all("tr", {"class": "title"})
        
        print(f"Found {len(title_rows)} ground entries.")
        
        for row in title_rows:
            # Get the first anchor tag in each row
            anchor_tags = row.find_all("a")
            
            if anchor_tags and len(anchor_tags) > 0:
                # Get the first anchor tag
                link_tag = anchor_tags[0]
                
                if link_tag and link_tag.get("href"):
                    # Get the ground name
                    ground_name = link_tag.get_text().strip()
                    
                    # Get the relative link
                    relative_link = link_tag.get("href")
                    
                    # Convert to absolute URL
                    base_url = "https://stats.espncricinfo.com"
                    absolute_link = f"{base_url}{relative_link}"
                    
                    # Extract ground ID using regex
                    id_match = re.search(r'ground/(\d+)\.html', absolute_link)
                    ground_id = id_match.group(1) if id_match else ""
                    
                    # Add to lists
                    ground_names.append(ground_name)
                    ground_links.append(absolute_link)
                    ground_ids.append(ground_id)
        
        # Create a dataframe
        ground_df = pd.DataFrame({
            "Ground Name": ground_names,
            "Link": ground_links,
            "ground_id": ground_ids
        })
        
        return ground_df
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching the webpage: {e}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None

def main():
    # Run the scraper
    print("Starting Cricinfo ground data scraper...")
    ground_data = scrape_ground_data()
    
    if ground_data is not None and not ground_data.empty:
        print(f"Successfully scraped data for {len(ground_data)} grounds.")
        
        # Display first few rows
        print("\nFirst 5 grounds:")
        print(ground_data.head())
        
        # Save to CSV file
        output_path = os.path.join(os.path.dirname(__file__), "ESPN_ground_name_id.csv")
        ground_data.to_csv(output_path, index=False)
        print(f"\nGround data saved to: {output_path}")
    else:
        print("Failed to scrape ground data.")

if __name__ == "__main__":
    main()