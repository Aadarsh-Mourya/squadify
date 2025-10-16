from playwright.sync_api import sync_playwright
import pandas as pd
import time
import random
import os
from bs4 import BeautifulSoup

def human_scroll(page):
    """Simulate human-like scrolling behavior"""
    for _ in range(random.randint(2, 5)):
        page.mouse.wheel(0, random.randint(200, 600))
        time.sleep(random.uniform(0.5, 1.2))

def extract_player_data(page_content):
    """Extract player data from the page HTML"""
    soup = BeautifulSoup(page_content, 'html.parser')
    player_data = {}
    
    try:
        # Extract player name
        name_element = soup.find('h1')
        if name_element:
            player_data['player_name'] = name_element.get_text(strip=True)
        
        # Extract profile information
        profile_sections = soup.find_all('div', class_='ds-p-4')
        for section in profile_sections:
            labels = section.find_all('p', class_='ds-text-tight-m ds-font-regular ds-uppercase ds-text-typo-mid3')
            for label in labels:
                key = label.get_text(strip=True)
                try:
                    # Find the corresponding value
                    value_element = label.find_next_sibling('span')
                    if value_element:
                        value = value_element.get_text(strip=True)
                        player_data[key] = value
                except:
                    continue
        
        # Extract batting and bowling stats if available
        stats_tables = soup.find_all('table')
        for table in stats_tables:
            # This is a simplified extraction - you might need to adjust based on the actual structure
            pass
            
    except Exception as e:
        print(f"Error extracting data: {e}")
    
    return player_data

def scrape_player(url, retries=3):
    """Scrape a single player's data with retry mechanism"""
    for attempt in range(retries):
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=False,  # Set to False for debugging
                )
                
                context = browser.new_context(
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    locale='en-US',
                    viewport={'width': 1920, 'height': 1080}
                )
                
                page = context.new_page()
                
                # Navigate to the page
                page.goto(url, timeout=60000, wait_until='domcontentloaded')
                
                # Wait for content to load
                page.wait_for_timeout(random.randint(2000, 4000))
                
                # Simulate human behavior
                human_scroll(page)
                page.wait_for_timeout(random.randint(1000, 2000))
                
                # Get page content
                content = page.content()
                
                # Extract data
                player_data = extract_player_data(content)
                player_data['url'] = url
                player_data['status'] = 'success'
                
                browser.close()
                return player_data
                
        except Exception as e:
            print(f"Attempt {attempt + 1} failed for {url}: {e}")
            if attempt < retries - 1:
                time.sleep(random.uniform(5, 10))
            else:
                return {'url': url, 'status': 'failed', 'error': str(e)}

def main():
    # Configuration
    input_csv = "ESPN_player_name_id_new_links.csv"
    output_csv = "player_profiles_scraped.csv"
    backup_csv = "player_profiles_backup.csv"
    
    # Read the input CSV
    try:
        df = pd.read_csv(input_csv)
        print(f"Loaded {len(df)} players from {input_csv}")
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
        url = row['New_Link']
        player_name = row['Player Name']
        player_id = row['player_id']
        
        print(f"\n[{idx + 1}/{total_players}] Scraping {player_name} (ID: {player_id})")
        print(f"URL: {url}")
        
        # Add player metadata to result
        player_data = scrape_player(url)
        player_data['csv_player_name'] = player_name
        player_data['player_id'] = player_id
        player_data['original_link'] = row['Link']
        
        results.append(player_data)
        
        if player_data['status'] == 'success':
            print(f"✅ Successfully scraped {player_name}")
        else:
            print(f"❌ Failed to scrape {player_name}: {player_data.get('error', 'Unknown error')}")
        
        # Save backup every 10 players
        if len(results) % 10 == 0:
            backup_df = pd.DataFrame(results)
            backup_df.to_csv(backup_csv, index=False)
            print(f"📁 Backup saved: {len(results)} players processed")
        
        # Random delay between requests (3-8 seconds)
        delay = random.uniform(3, 8)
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

if __name__ == "__main__":
    main()
