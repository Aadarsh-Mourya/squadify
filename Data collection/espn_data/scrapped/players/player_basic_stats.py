import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

def scrape_player_basic_info(url):
    """
    Scrapes basic player information from an ESPN Cricinfo player page using Selenium
    
    Args:
        url (str): URL of the player profile page
        
    Returns:
        dict: Dictionary containing player's basic information
    """
    # Initialize dictionary for player info
    player_info = {
        'Full Name': None,
        'Playing Role': None,
        'Batting Style': None,
        'Bowling Style': None
    }
    
    try:
        # Set up Chrome options - without headless mode
        chrome_options = Options()
        # Removing headless mode to avoid detection
        #chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        # Add a realistic user agent
        chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        # Initialize the Chrome WebDriver
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
        
        # Randomize the timing to seem more human-like
        time.sleep(random.uniform(2, 4))
        
        # Navigate to the URL
        print(f"Navigating to {url}")
        driver.get(url)
        
        # Wait for the page to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        
        # Add a random wait time to simulate human browsing
        time.sleep(5 + random.uniform(0, 3))
        
        # Get the page source after JavaScript has loaded
        page_source = driver.page_source
        
        # Parse with BeautifulSoup
        soup = BeautifulSoup(page_source, 'html.parser')
        
        # Extract player name
        # For the new design
        # Find the player profile area first, then look for the name
        profile_area = soup.find('div', class_='ds-grid lg:ds-grid-cols-3 ds-grid-cols-2 ds-gap-4 md:ds-gap-5')
        if profile_area:
            name_element = profile_area.find('h1', class_='ds-text-title-l ds-font-bold')
            if name_element:
                player_info['Full Name'] = name_element.text.strip()
        
        # Try to find player info in the new design format
        # Find all the relevant text elements containing player info
        info_sections = soup.find_all('div', {'class': lambda x: x and 'ds-text-tight-m' in x})
        
        for section in info_sections:
            # Get the section title
            title_text = section.find('p').text.strip() if section.find('p') else ''
            
            # Find the corresponding value in the span tag
            value_span = section.find('span', class_='ds-text-title-s ds-font-bold ds-text-typo')
            value = value_span.text.strip() if value_span else ''
            
            # Map the values to the correct keys
            if 'Batting Style' in title_text:
                player_info['Batting Style'] = value
            elif 'Bowling Style' in title_text:
                player_info['Bowling Style'] = value
            elif 'Playing Role' in title_text:
                player_info['Playing Role'] = value
        
        # Fallback to old design if no data found
        if not any(player_info.values()):
            player_table = soup.find('div', class_='ciPlayerinformationtxt')
            if player_table:
                info_divs = player_table.find_all('div')
                for div in info_divs:
                    text = div.text.strip()
                    if 'Playing role' in text.lower():
                        player_info['Playing Role'] = text.split('Playing role')[-1].strip()
                    elif 'batting style' in text.lower():
                        player_info['Batting Style'] = text.split('Batting style')[-1].strip()
                    elif 'bowling style' in text.lower():
                        player_info['Bowling Style'] = text.split('Bowling style')[-1].strip()

        print("Done scraping, preparing to close browser")
        # Close the browser
        driver.quit()
        
        return player_info
        
    except Exception as e:
        print(f"Error scraping player data: {str(e)}")
        if 'driver' in locals():
            driver.quit()
        return None

if __name__ == "__main__":
    # Try both URLs
    urls = ["https://www.espncricinfo.com/cricketers/abdur-razzak-56283"]

    player_data = None
    for url in urls:
        print(f"Attempting to scrape from: {url}")
        player_data = scrape_player_basic_info(url)
        if player_data and any(player_data.values()):
            print("Successfully scraped player data!")
            break
    
    if player_data and any(player_data.values()):
        print("\nPlayer Information:")
        for key, value in player_data.items():
            print(f"{key}: {value if value else 'Not found'}")
    else:
        print("Failed to retrieve player information from all URLs.")