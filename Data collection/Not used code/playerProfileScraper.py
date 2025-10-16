from base64 import b64decode
import requests
import pandas as pd
import time
import random
import os
from bs4 import BeautifulSoup
import json

class ESPNPlayerScraper:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.zyte.com/v1/extract"
        
    def extract_player_data(self, html_content):
        """Extract player data from the HTML content"""
        soup = BeautifulSoup(html_content, 'html.parser')
        player_data = {}
        
        try:
            # Extract player name
            name_element = soup.find('h1', class_='ds-text-title-xl ds-font-bold ds-text-typo')
            if name_element:
                player_data['player_name'] = name_element.get_text(strip=True)
            
            # Extract basic profile information
            profile_info = soup.find('div', class_='ds-grid ds-grid-cols-3 ds-gap-4 ds-mb-4')
            if profile_info:
                info_items = profile_info.find_all('div')
                for item in info_items:
                    label_elem = item.find('p', class_='ds-text-tight-m')
                    value_elem = item.find('span', class_='ds-text-title-s')
                    
                    if label_elem and value_elem:
                        label = label_elem.get_text(strip=True)
                        value = value_elem.get_text(strip=True)
                        player_data[label.lower().replace(' ', '_')] = value
            
            # Extract playing role
            role_section = soup.find('div', string='Playing Role')
            if role_section:
                role_value = role_section.find_next('span')
                if role_value:
                    player_data['playing_role'] = role_value.get_text(strip=True)
            
            # Extract batting style
            batting_section = soup.find('div', string='Batting Style')
            if batting_section:
                batting_value = batting_section.find_next('span')
                if batting_value:
                    player_data['batting_style'] = batting_value.get_text(strip=True)
            
            # Extract bowling style
            bowling_section = soup.find('div', string='Bowling Style')
            if bowling_section:
                bowling_value = bowling_section.find_next('span')
                if bowling_value:
                    player_data['bowling_style'] = bowling_value.get_text(strip=True)
            
            # Extract teams
            teams_section = soup.find('div', string='Teams')
            if teams_section:
                teams_value = teams_section.find_next('span')
                if teams_value:
                    player_data['teams'] = teams_value.get_text(strip=True)
            
            # Extract career stats if available
            stats_tables = soup.find_all('table', class_='ds-w-full ds-table')
            for table in stats_tables:
                # You can extract specific stats here based on table headers
                pass
                
        except Exception as e:
            print(f"Error extracting data: {e}")
        
        return player_data
    
    def scrape_player_profile(self, url, retries=3):
        """Scrape a single player profile using Zyte API"""
        for attempt in range(retries):
            try:
                response = requests.post(
                    self.base_url,
                    auth=(self.api_key, ""),
                    json={
                        "url": url,
                        "httpResponseBody": True,
                        "followRedirect": True,
                        "httpResponseHeaders": True,
                        "browserHtml": True,
                        "javascript": True,
                        "geolocation": "US",
                        "customHeaders": {
                            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                        }
                    },
                    timeout=60
                )
                
                if response.status_code == 200:
                    response_data = response.json()
                    
                    # Get HTML content
                    if 'httpResponseBody' in response_data:
                        html_content = b64decode(response_data['httpResponseBody'])
                    elif 'browserHtml' in response_data:
                        html_content = response_data['browserHtml'].encode('utf-8')
                    else:
                        raise Exception("No HTML content found in response")
                    
                    # Extract player data
                    player_data = self.extract_player_data(html_content)
                    player_data['url'] = url
                    player_data['status'] = 'success'
                    player_data['http_status'] = response_data.get('httpResponseStatus', 'Unknown')
                    
                    return player_data
                    
                else:
                    raise Exception(f"HTTP {response.status_code}: {response.text}")
                    
            except Exception as e:
                print(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt < retries - 1:
                    time.sleep(random.uniform(5, 10))
                else:
                    return {
                        'url': url, 
                        'status': 'failed', 
                        'error': str(e),
                        'http_status': 'Failed'
                    }

def main():
    # Configuration
    API_KEY = "35fb113c12b74b388e748f8dd0af87ab"  # Replace with your actual Zyte API key
    input_csv = "ESPN_player_name_id_new_links.csv"
    output_csv = "player_profiles_scraped_zyte.csv"
    backup_csv = "player_profiles_backup_zyte.csv"
    
    # Initialize scraper
    scraper = ESPNPlayerScraper(API_KEY)
    
    # Read the input CSV
    try:
        df = pd.read_csv(input_csv)
        # Remove rows with N/A links
        df = df[df['link'] != '#N/A'].reset_index(drop=True)
        print(f"Loaded {len(df)} valid players from {input_csv}")
    except FileNotFoundError:
        print(f"Error: {input_csv} not found!")
        return
    
    # Check if backup exists and resume from where we left off
    start_idx = 0
    results = []
    
    if os.path.exists(backup_csv):
        try:
            backup_df = pd.read_csv(backup_csv)
            processed_urls = set(backup_df['url'].tolist())
            
            # Find first unprocessed URL
            for i, row in df.iterrows():
                if row['link'] not in processed_urls:
                    start_idx = i
                    break
            
            results = backup_df.to_dict('records')
            print(f"Resuming from index {start_idx}. {len(results)} players already processed.")
        except Exception as e:
            print(f"Error reading backup file: {e}")
            start_idx = 0
            results = []
    
    # Start scraping
    total_players = len(df)
    
    for idx in range(start_idx, total_players):
        row = df.iloc[idx]
        url = row['link']
        player_name = row['player_name']
        player_id = row['player_id']
        
        print(f"\n[{idx + 1}/{total_players}] Scraping {player_name} (ID: {player_id})")
        print(f"URL: {url}")
        
        # Scrape player data
        player_data = scraper.scrape_player_profile(url)
        player_data['csv_player_name'] = player_name
        player_data['player_id'] = player_id
        
        results.append(player_data)
        
        if player_data['status'] == 'success':
            print(f"✅ Successfully scraped {player_name}")
            # Print some extracted data for verification
            if 'player_name' in player_data:
                print(f"   Name: {player_data['player_name']}")
            if 'playing_role' in player_data:
                print(f"   Role: {player_data['playing_role']}")
        else:
            print(f"❌ Failed to scrape {player_name}: {player_data.get('error', 'Unknown error')}")
        
        # Save backup every 10 players
        if len(results) % 10 == 0:
            backup_df = pd.DataFrame(results)
            backup_df.to_csv(backup_csv, index=False)
            print(f"📁 Backup saved: {len(results)} players processed")
        
        # Random delay between requests (2-5 seconds for API)
        delay = random.uniform(2, 5)
        print(f"⏳ Waiting {delay:.1f} seconds before next request...")
        time.sleep(delay)
    
    # Save final results
    final_df = pd.DataFrame(results)
    final_df.to_csv(output_csv, index=False)
    print(f"\n🎉 Scraping completed! Results saved to {output_csv}")
    print(f"Total players processed: {len(results)}")
    
    # Print summary
    successful = sum(1 for r in results if r.get('status') == 'success')
    failed = len(results) - successful
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    
    # Save success/failure summary
    summary = {
        'total_players': len(results),
        'successful': successful,
        'failed': failed,
        'success_rate': f"{(successful/len(results)*100):.2f}%" if results else "0%"
    }
    
    with open('scraping_summary.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"\nSummary saved to scraping_summary.json")

if __name__ == "__main__":
    main()