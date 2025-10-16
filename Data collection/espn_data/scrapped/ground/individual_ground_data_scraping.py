import requests
from bs4 import BeautifulSoup
import pandas as pd
import os
import time
from tqdm import tqdm

def scrape_ground_data(url, ground_name):
    """
    Scrape specific ground statistics data from a ground's page
    
    Args:
        url: URL of the ground's statistics page
        ground_name: Name of the ground
        
    Returns:
        Dictionary containing the ground's specific statistics
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    ground_data = {
        "Ground Name": ground_name,
        "City": "",
        "Country": "",
        "First Match": "",
        "Last T20 Match": "",
        "Matches Played": "",
        "Matches Won Batting First": "",
        "Matches Won Batting Second": "",
        "Matches Won Winning Toss": "",
        "Matches Won Losing Toss": "",
        "Matches with No Result": "",
        "Highest Individual Innings": "",
        "Best Bowling": "",
        "Highest Team Innings": "",
        "Lowest Team Innings": "",
        "Highest Run Chase Achieved": "",
        "Average Runs per Wicket": "",
        "Average Runs per Over": "",
        "Average Score Batting First": ""
    }
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        stat_tables = soup.find_all("table", {"class": "TableLined"})
        
        if not stat_tables:
            print(f"Warning: Not enough data tables found for {ground_name}")
            return ground_data
        
        # Extract basic info from first table
        for row in stat_tables[0].find_all("tr"):
            cells = row.find_all("td")
            if len(cells) >= 2:
                key = cells[0].get_text().strip().rstrip(':')
                value = cells[1].get_text().strip()
                
                # Map keys to our standardized column names
                if key == "City":
                    ground_data["City"] = value
                elif key == "Country":
                    ground_data["Country"] = value
                elif key == "First Match":
                    ground_data["First Match"] = value
                elif key == "Last T20 Match":
                    ground_data["Last T20 Match"] = value
                elif "Matches Played" in key:
                    ground_data["Matches Played"] = value
                elif "Won Batting First" in key:
                    ground_data["Matches Won Batting First"] = value
                elif "Won Batting Second" in key:
                    ground_data["Matches Won Batting Second"] = value
                elif "Won Winning Toss" in key:
                    ground_data["Matches Won Winning Toss"] = value
                elif "Won Losing Toss" in key:
                    ground_data["Matches Won Losing Toss"] = value
                elif "No Result" in key:
                    ground_data["Matches with No Result"] = value
                elif "Highest Individual Innings" in key:
                    ground_data["Highest Individual Innings"] = value
                elif "Best Bowling" in key:
                    ground_data["Best Bowling"] = value
                elif "Highest Team Innings" in key:
                    ground_data["Highest Team Innings"] = value
                elif "Lowest Team Innings" in key:
                    ground_data["Lowest Team Innings"] = value
                elif "Highest Run Chase Achieved" in key:
                    ground_data["Highest Run Chase Achieved"] = value
                elif "Average Runs per Wicket" in key:
                    ground_data["Average Runs per Wicket"] = value
                elif "Average Runs per Over" in key:
                    ground_data["Average Runs per Over"] = value
                elif "Average Score Batting First" in key:
                    ground_data["Average Score Batting First"] = value
        
        # Extract match statistics from second table
        ''' no seond table in the page
        for row in stat_tables[1].find_all("tr"):
            cells = row.find_all("td")
            if len(cells) >= 2:
                key = cells[0].get_text().strip().rstrip(':')
                value = cells[1].get_text().strip()
                
                # Map keys to our standardized column names
                if "Matches Played" in key:
                    ground_data["Matches Played"] = value
                elif "Won Batting First" in key:
                    ground_data["Matches Won Batting First"] = value
                elif "Won Batting Second" in key:
                    ground_data["Matches Won Batting Second"] = value
                elif "Won Winning Toss" in key:
                    ground_data["Matches Won Winning Toss"] = value
                elif "Won Losing Toss" in key:
                    ground_data["Matches Won Losing Toss"] = value
                elif "No Result" in key:
                    ground_data["Matches with No Result"] = value
                elif "Highest Individual Innings" in key:
                    ground_data["Highest Individual Innings"] = value
                elif "Best Bowling" in key:
                    ground_data["Best Bowling"] = value
                elif "Highest Team Innings" in key:
                    ground_data["Highest Team Innings"] = value
                elif "Lowest Team Innings" in key:
                    ground_data["Lowest Team Innings"] = value
                elif "Highest Run Chase Achieved" in key:
                    ground_data["Highest Run Chase Achieved"] = value
                elif "Average Runs per Wicket" in key:
                    ground_data["Average Runs per Wicket"] = value
                elif "Average Runs per Over" in key:
                    ground_data["Average Runs per Over"] = value
                elif "Average Score Batting First" in key:
                    ground_data["Average Score Batting First"] = value
        '''       
        return ground_data
        
    except Exception as e:
        print(f"Error scraping {ground_name}: {e}")
        return ground_data

def main():
    # Read the CSV file with ground links
    csv_path = os.path.join(os.path.dirname(__file__), "ground_name_data.csv")
    grounds_df = pd.read_csv(csv_path)
    
    print(f"Found {len(grounds_df)} grounds to scrape.")
    
    # List to store data for all grounds
    all_grounds_data = []
    
    # Scrape data for each ground
    for idx, row in tqdm(grounds_df.iterrows(), total=len(grounds_df), desc="Scraping ground data"):
        ground_name = row["Ground Name"]
        link = row["Link"]
        
        print(f"Scraping data for: {ground_name}")
        ground_data = scrape_ground_data(link, ground_name)
        all_grounds_data.append(ground_data)
        
        # Be respectful with rate limiting
        time.sleep(1.5)
    
    # Convert to DataFrame
    result_df = pd.DataFrame(all_grounds_data)
    
    # Save to CSV file
    output_path = os.path.join(os.path.dirname(__file__), "cricket_ground_statistics.csv")
    result_df.to_csv(output_path, index=False)
    print(f"\nGround statistics data saved to: {output_path}")

if __name__ == "__main__":
    main()
