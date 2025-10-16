import requests
from bs4 import BeautifulSoup
import pandas as pd
import os

def scrape_ground_links():
    """Scrape cricket ground links from HowStat IPL Ground List page"""
    
    url = "https://www.howstat.com/Cricket/Statistics/IPL/GroundList.asp"
    
    try:
        # Add headers to mimic a browser request
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        # Send the request
        response = requests.get(url, headers=headers)
        response.raise_for_status()  # Raise an exception for HTTP errors
        
        # Parse the HTML content
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Find the table containing ground information
        table = soup.find("table", {"class": "TableLined"})
        
        if not table:
            print("Could not find the ground table on the page.")
            return None
        
        # Initialize lists to store data
        ground_links = []
        ground_names = []
        
        # Extract links and names from the table
        for row in table.find_all("tr")[1:]:  # Skip header row
            link_tag = row.find("a")
            if link_tag and link_tag.get("href"):
                # Get the relative link
                relative_link = link_tag.get("href")
                # Convert to absolute URL
                absolute_link = f"https://www.howstat.com/Cricket/Statistics/IPL/{relative_link}"
                ground_links.append(absolute_link)
                ground_names.append(link_tag.get_text().strip())
        
        # Create a dataframe for easy viewing
        ground_df = pd.DataFrame({
            "Ground Name": ground_names,
            "Link": ground_links
        })
        
        print(f"Successfully scraped {len(ground_links)} ground links.")
        return ground_df
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching the webpage: {e}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None

if __name__ == "__main__":
    # Run the scraper
    ground_data = scrape_ground_links()
    
    if ground_data is not None:
        print("\nFirst 5 grounds:")
        print(ground_data.head())
        
        # Save to CSV file
        output_path = os.path.join(os.path.dirname(__file__), "ground_name_data.csv")
        ground_data.to_csv(output_path, index=False)
        print(f"\nGround data saved to: {output_path}")