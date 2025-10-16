import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
import os
from datetime import datetime

def extract_csk_players(url):
    """
    Extract player names and IDs from CSK team stats page
    
    Args:
        url (str): The ESPN Cricinfo stats URL for CSK players
        
    Returns:
        DataFrame: Contains player_id and player_name columns
    """
    
    try:
        # Headers to mimic browser request
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        
        print("Fetching CSK player data from ESPN Cricinfo...")
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        # Parse HTML content
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Look for actual player profile links with the pattern /ci/content/player/XXXXXX.html
        player_profile_links = soup.find_all("a", href=lambda x: x and '/ci/content/player/' in x and '.html' in x)
        
        print(f"Found {len(player_profile_links)} CSK player profile links")
        
        if not player_profile_links:
            print("No player profile links found")
            return pd.DataFrame()
        
        # Lists to store extracted data
        player_ids = []
        player_names = []
        
        for i, player_link in enumerate(player_profile_links):
            player_name = player_link.get_text().strip()
            link_href = player_link.get("href")
            
            print(f"Processing player {i+1}: {player_name}")
            print(f"  Link: {link_href}")
            
            # Extract player ID from the link using regex for the new format
            # Pattern: /ci/content/player/XXXXXX.html
            id_match = re.search(r'/ci/content/player/(\d+)\.html', link_href)
            
            if id_match:
                player_id = id_match.group(1)
                
                # Add to lists
                player_ids.append(player_id)
                player_names.append(player_name)
                
                print(f"  ✅ Extracted ID: {player_id}")
            else:
                print(f"  ❌ No player ID found in link: {link_href}")
        
        # Create DataFrame
        csk_players_df = pd.DataFrame({
            "player_id": player_ids,
            "player_name": player_names
        })
        
        return csk_players_df
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data: {e}")
        return pd.DataFrame()
    except Exception as e:
        print(f"Unexpected error: {e}")
        return pd.DataFrame()

def save_csk_players_data(df, filename="CSK_players.csv"):
    """
    Save the CSK players data to CSV file
    
    Args:
        df (DataFrame): The players data
        filename (str): Output filename
    """
    
    if df.empty:
        print("No data to save")
        return False
    
    try:
        # Get current directory
        output_dir = os.path.dirname(__file__)
        output_path = os.path.join(output_dir, filename)
        
        # Save to CSV
        df.to_csv(output_path, index=False)
        print(f"✅ Successfully saved {len(df)} CSK players to: {output_path}")
        
        # Display summary
        print(f"\nSummary:")
        print(f"- Total CSK players: {len(df)}")
        print(f"- File saved: {filename}")
        
        # Show first few entries
        print(f"\nFirst 5 players:")
        print(df.head().to_string(index=False))
        
        return True
        
    except PermissionError:
        # Handle file permission issues
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"CSK_players_{timestamp}.csv"
        backup_path = os.path.join(output_dir, backup_filename)
        
        print(f"⚠️  Permission denied for {filename}")
        print(f"Saving as backup file: {backup_filename}")
        
        try:
            df.to_csv(backup_path, index=False)
            print(f"✅ Successfully saved to backup file: {backup_path}")
            return True
        except Exception as e:
            print(f"❌ Failed to save backup file: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Error saving file: {e}")
        return False

def main():
    """
    Main function to extract and save CSK players data
    """
    
    print("🏏 CSK Player Data Extractor")
    print("=" * 40)
    
    # CSK team URL for 2025 season
    csk_url = "https://stats.espncricinfo.com/ci/engine/stats/index.html?class=6;filter=advanced;orderby=player;season=2025;size=200;team=4343;template=results;trophy=117;type=batting"
    
    # Extract player data
    csk_players = extract_csk_players(csk_url)
    
    if not csk_players.empty:
        # Remove any duplicate players (if any)
        csk_players = csk_players.drop_duplicates(subset=['player_id'], keep='first')
        
        # Save to CSV
        save_csk_players_data(csk_players, "CSK_players.csv")
    else:
        print("❌ No player data extracted")

if __name__ == "__main__":
    main()
