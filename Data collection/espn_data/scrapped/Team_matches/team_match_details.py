import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import re

def scrape_espn_cricinfo_matches():
    """
    Scrape IPL match details from ESPN Cricinfo
    """
    base_url = "https://stats.espncricinfo.com/ci/engine/stats/index.html"
    params = {
        'class': '6',
        'filter': 'advanced',
        'orderby': 'start',
        'page': '1',
        'size': '200',  # Max results per page
        'template': 'results',
        'trophy': '117',  # IPL trophy ID
        'type': 'team',
        'view': 'results'
    }
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36'
    }
    
    # First, get the first page to determine total number of pages
    response = requests.get(base_url, params=params, headers=headers)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Find the pagination info (Page X of Y)
    total_pages = 1
    page_table = soup.find_all('table', class_='engineTable')
    if page_table:
        pagination_info = page_table[3].find_all('td', class_='left')
        if pagination_info:
            pagination_text = pagination_info[0].text.strip()
            match = re.search(r'Page \d+ of (\d+)', pagination_text)
            if match:
                total_pages = int(match.group(1))
                print(f"Total pages to scrape: {total_pages}")
            else:
                print("Could not determine total pages. Defaulting to 1.")
        else:
            print("No pagination info found. Defaulting to 1 page.")
    else:
        print("No pagination table found. Defaulting to 1 page.")

    all_matches = []
    
    # Now iterate through all pages
    for current_page in range(1, total_pages + 1):
        try:
            params['page'] = str(current_page)
            print(f"Scraping page {current_page} of {total_pages}...")
            
            # Skip fetching page 1 again since we already have it
            
            response = requests.get(base_url, params=params, headers=headers)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Find the match data table - in ESPN Cricinfo it's usually in class='engineTable'
            engine_tables = soup.find_all('table', class_='engineTable')
            
            if not engine_tables:
                print("No data tables found on page. Exiting.")
                break
            
            # Find the table with match results (usually the first one with data)
            match_table = None
            for table in engine_tables:
                if table.find('th', string=re.compile('Team|Result')):
                    match_table = table
                    break
            
            if not match_table:
                print("Could not find match results table. Exiting.")
                continue
            
            # Parse table rows
            rows = match_table.find_all('tr')
            headers_row = rows[0]
            header_cells = headers_row.find_all('th')
            header_texts = [cell.text.strip() for cell in header_cells]
            
            # Process data rows
            data_rows = rows[1:]  # Skip header row
            match_count = 0
            
            for row in data_rows:
                cells = row.find_all('td')
                
                # Skip rows without expected number of cells
                if len(cells) < len(header_texts):
                    continue
                
                match_count += 1
                match_data = {}
                
                for i, header in enumerate(header_texts):
                    cell_value = cells[i].text.strip()
                    match_data[header] = cell_value
                    
                    # Extract date from link if available
                    if header == 'Start Date':
                        # Try to extract match ID or date from the link
                        date_link = cells[i].find('a')
                        if date_link and 'href' in date_link.attrs:
                            match_data['match_link'] = date_link['href']
                
                all_matches.append(match_data)
            
            print(f"Found {match_count} matches on page {current_page}")
            
            # Add a pause between requests to be respectful to the server
            if current_page < total_pages:
                time.sleep(1)
                
        except Exception as e:
            print(f"Error on page {current_page}: {e}")
            continue
    
    # Save results
    if all_matches:
        df = pd.DataFrame(all_matches)
        output_file = 'espn_cricinfo_ipl_matches.csv'
        df.to_csv(output_file, index=False)
        print(f"Successfully scraped {len(all_matches)} IPL matches. Data saved to {output_file}")
        return df
    else:
        print("No match data collected.")
        return None

if __name__ == "__main__":
    scrape_espn_cricinfo_matches()