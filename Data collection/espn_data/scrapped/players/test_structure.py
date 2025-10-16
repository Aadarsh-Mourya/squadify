import requests
from bs4 import BeautifulSoup

def test_website_structure():
    url = "https://stats.espncricinfo.com/ci/engine/stats/index.html?class=6;filter=advanced;orderby=player;season=2025;size=200;team=4343;template=results;trophy=117;type=batting"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    try:
        print("Fetching page...")
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        print(f"Response status: {response.status_code}")
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Check for tables
        all_tables = soup.find_all("table")
        print(f"\nTotal tables found: {len(all_tables)}")
        
        for i, table in enumerate(all_tables[:5]):  # Check first 5 tables
            print(f"\nTable {i+1}:")
            print(f"  Classes: {table.get('class', 'No class')}")
            print(f"  ID: {table.get('id', 'No ID')}")
            
            # Check for player links in this table
            links = table.find_all("a")
            player_links = [link for link in links if 'player' in link.get('href', '')]
            print(f"  Player links found: {len(player_links)}")
            
            if player_links:
                print(f"  Sample player link: {player_links[0].get('href')}")
                print(f"  Sample player name: {player_links[0].get_text().strip()}")
        
        # Also check for actual player profile links
        player_profile_links = soup.find_all("a", href=lambda x: x and '/ci/content/player/' in x)
        print(f"\nActual player profile links: {len(player_profile_links)}")
        
        if player_profile_links:
            print("Player profile links found:")
            for i, link in enumerate(player_profile_links[:10]):  # Show first 10
                print(f"  {i+1}. {link.get_text().strip()} -> {link.get('href')}")
        
        # Check for links with player IDs in different format
        player_id_links = soup.find_all("a", href=lambda x: x and 'player' in x and '.html' in x)
        print(f"\nPlayer ID links (.html format): {len(player_id_links)}")
        
        if player_id_links:
            print("Player ID links found:")
            for i, link in enumerate(player_id_links[:10]):  # Show first 10
                print(f"  {i+1}. {link.get_text().strip()} -> {link.get('href')}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_website_structure()
