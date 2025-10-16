import requests
from bs4 import BeautifulSoup
import json
import re
import time
from urllib.parse import urljoin

def extract_ipl_teams():
    url = "https://stats.espncricinfo.com/ci/engine/stats/index.html?class=6;filter=advanced;orderby=team_high_score;size=200;template=results;trophy=117;type=team"
    
    # Add headers to mimic a real browser
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Cache-Control': 'max-age=0'
    }
    
    try:
        # Add delay to avoid being blocked
        time.sleep(2)
        
        session = requests.Session()
        response = session.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        teams = []
        
        # Find all team links in the stats table
        # Look for different possible selectors
        team_links = soup.find_all('a', href=re.compile(r'/ci/content/team/\d+\.html'))
        
        # If no links found, try alternative selectors
        if not team_links:
            # Try finding links in table cells
            team_links = soup.select('td a[href*="/ci/content/team/"]')
        
        print(f"Found {len(team_links)} team links")
        
        for link in team_links:
            team_name = link.text.strip()
            href = link.get('href')
            
            if not href:
                continue
                
            # Make sure href is absolute
            if href.startswith('/'):
                href = urljoin('https://www.espncricinfo.com', href)
            
            # Extract team ID from URL
            team_id_match = re.search(r'/ci/content/team/(\d+)\.html', href)
            if team_id_match:
                team_id = team_id_match.group(1)
                
                # Skip if team name is empty or just whitespace
                if not team_name or len(team_name.strip()) == 0:
                    continue
                
                # Map short names to full names
                full_name = get_full_team_name(team_name)
                
                team_data = {
                    "team_id": team_id,
                    "short_name": team_name,
                    "full_name": full_name
                }
                
                teams.append(team_data)
                print(f"Found team: {team_name} (ID: {team_id})")
        
        # Remove duplicates based on team_id
        unique_teams = []
        seen_ids = set()
        for team in teams:
            if team["team_id"] not in seen_ids:
                unique_teams.append(team)
                seen_ids.add(team["team_id"])
        
        return unique_teams
        
    except requests.RequestException as e:
        print(f"Error fetching data: {e}")
        print("Falling back to manual team data...")
        
    except Exception as e:
        print(f"Unexpected error: {e}")
        print("Falling back to manual team data...")
        



def get_full_team_name(short_name):
    """Map short team names to full names"""
    team_mapping = {
        "CSK": "Chennai Super Kings",
        "MI": "Mumbai Indians",
        "RCB": "Royal Challengers Bangalore",
        "KKR": "Kolkata Knight Riders",
        "SRH": "Sunrisers Hyderabad",
        "RR": "Rajasthan Royals",
        "GT": "Gujarat Titans",
        "LSG": "Lucknow Super Giants",
        # Legacy teams
        "Supergiant": "Rising Pune Supergiant",
        "Guj Lions": "Gujarat Lions",
        "Warriors": "Pune Warriors India",
        "Kochi": "Kochi Tuskers Kerala",
        "Daredevils": "Delhi Capitals",
        "Punjab Kings": "Punjab Kings",
        "Chargers": "Deccan Chargers",
    }
    
    return team_mapping.get(short_name, short_name)

if __name__ == "__main__":
    print("Extracting IPL team data...")
    teams_data = extract_ipl_teams()
    
    if teams_data:
        # Save to JSON file
        with open('ipl_team.json', 'w', encoding='utf-8') as f:
            json.dump({"teams": teams_data}, f, indent=2, ensure_ascii=False)
        
        print(f"Successfully extracted {len(teams_data)} teams")
        print("Data saved to ipl_team.json")
        
        # Display the data
        for team in teams_data:
            print(f"ID: {team['team_id']}, Short: {team['short_name']}, Full: {team['full_name']}")
    else:
        print("No team data extracted")