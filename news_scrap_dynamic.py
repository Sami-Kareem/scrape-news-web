# Import required libraries
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import os
import re
from datetime import datetime, timedelta

# ============================================
# CONFIGURATION - CHANGE THESE VARIABLES
# ============================================
# Set which website to scrape: "dawn" or "kawish"
WEBSITE_TO_SCRAPE = "dawn"  # Change this to "kawish" to scrape Kawish only

# Set how many days back to scrape news from
# 0 = today only
# 1 = today + yesterday
# 7 = last week
# 30 = last month
DAYS_BACK = 0  # Change this number to scrape older news

# Set keyword filter (leave empty "" to scrape all news)
# Example: "imran khan" will only scrape news with "imran khan" in title
# Example: "gul plaza" will only scrape news with "gul plaza" in title
KEYWORD_FILTER = "gull plaza karachi "  # Change this to filter specific news (case insensitive)
# ============================================

# Function to create folder structure for saving screenshots
def create_folders():
    # Create main screenshots folder if it doesn't exist
    if not os.path.exists('screenshots'):
        os.makedirs('screenshots')
    
    # Create dawn subfolder
    if not os.path.exists('screenshots/dawn'):
        os.makedirs('screenshots/dawn')
    
    # Create kawish subfolder
    if not os.path.exists('screenshots/kawish'):
        os.makedirs('screenshots/kawish')
    
    print("Folders created successfully")

# Function to clean article title for valid filename
def clean_filename(title):
    # Remove invalid characters from filename
    title = re.sub(r'[<>:"/\\|?*]', '', title)
    
    # Replace spaces with underscores
    title = title.replace(' ', '_')
    
    # Limit filename length to 100 characters
    if len(title) > 100:
        title = title[:100]
    
    # Return cleaned filename
    return title

# Function to check if article matches keyword filter
def matches_keyword(title):
    # If no keyword filter is set, return True (include all articles)
    if KEYWORD_FILTER == "":
        return True
    
    # Check if keyword exists in title (case insensitive)
    if KEYWORD_FILTER.lower() in title.lower():
        return True
    
    # Article doesn't match keyword
    return False

# Function to check if article date is within allowed range
def is_article_recent(article_date_text, website_name):
    # Calculate the cutoff date based on DAYS_BACK variable
    cutoff_date = datetime.now() - timedelta(days=DAYS_BACK)
    
    try:
        # For Dawn website - parse date format
        if website_name == "dawn":
            # Dawn uses format like "January 22, 2026" or "22 Jan 2026"
            # Try to extract date from text
            # This is a simple check - adjust based on actual date format on site
            article_date_text = article_date_text.strip()
            
            # Check if article was published today
            today_keywords = ["today", "hours ago", "hour ago", "minutes ago", "minute ago"]
            for keyword in today_keywords:
                if keyword in article_date_text.lower():
                    return True
            
            # Try to parse actual date
            # Format examples: "Jan 22, 2026" or "January 22, 2026"
            for date_format in ["%B %d, %Y", "%b %d, %Y", "%d %B %Y", "%d %b %Y"]:
                try:
                    article_date = datetime.strptime(article_date_text, date_format)
                    if article_date >= cutoff_date:
                        return True
                    else:
                        return False
                except:
                    continue
        
        # For Kawish website - parse date format
        elif website_name == "kawish":
            # Similar logic for Kawish date format
            article_date_text = article_date_text.strip()
            
            # Check if article was published today
            today_keywords = ["today", "hours ago", "hour ago", "minutes ago", "minute ago"]
            for keyword in today_keywords:
                if keyword in article_date_text.lower():
                    return True
            
            # Try to parse actual date for Kawish format
            for date_format in ["%B %d, %Y", "%b %d, %Y", "%d %B %Y", "%d %b %Y"]:
                try:
                    article_date = datetime.strptime(article_date_text, date_format)
                    if article_date >= cutoff_date:
                        return True
                    else:
                        return False
                except:
                    continue
        
        # If we can't parse the date, include the article by default
        return True
        
    except Exception as e:
        # If there's any error parsing date, include article by default
        print(f"Date parsing error: {str(e)}")
        return True

# Function to scroll page fully to load all content
def scroll_page(driver):
    # Get initial page height
    last_height = driver.execute_script("return document.body.scrollHeight")
    
    # Keep scrolling until page height stops increasing
    while True:
        # Scroll to bottom of page
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        
        # Wait for page to load after scrolling
        time.sleep(2)
        
        # Get new page height after scrolling
        new_height = driver.execute_script("return document.body.scrollHeight")
        
        # If height hasn't changed, we've reached the bottom
        if new_height == last_height:
            break
        
        # Update last height for next iteration
        last_height = new_height

# Function to take full page screenshot
def take_screenshot(driver, filename):
    # Get total page height
    total_height = driver.execute_script("return document.body.scrollHeight")
    
    # Set window size to capture full page
    driver.set_window_size(1920, total_height)
    
    # Wait a moment for page to adjust
    time.sleep(1)
    
    # Take screenshot and save to file
    driver.save_screenshot(filename)
    
    # Print success message
    print(f"Screenshot saved: {filename}")

# Function to scrape Dawn news website
def scrape_dawn(driver):
    print("\n=== Starting Dawn.com scraping ===")
    
    # Open Dawn homepage
    print("Opening Dawn homepage...")
    driver.get("https://www.dawn.com")
    
    # Wait for page to load
    time.sleep(3)
    
    # Maximize browser window
    driver.maximize_window()
    
    # Find all article links using CSS selector
    print("Finding article links...")
    article_links = driver.find_elements(By.CSS_SELECTOR, "a.story__link")
    
    # Store article data in a list (URL and title)
    article_data = []
    for link in article_links:
        # Get href attribute from each link
        url = link.get_attribute('href')
        
        # Get title text from link
        title = link.text.strip()
        
        # Only add if URL is not empty and title is not empty
        if url and title:
            # Check if title matches keyword filter
            if matches_keyword(title):
                article_data.append({"url": url, "title": title})
    
    # Print number of articles found after filtering
    print(f"Found {len(article_data)} articles on Dawn (after keyword filter)")
    
    # Counter for screenshots taken
    screenshots_taken = 0
    
    # Loop through each article
    for index, article in enumerate(article_data):
        try:
            # Print progress message
            print(f"\nProcessing article {index + 1}/{len(article_data)}")
            print(f"Title: {article['title']}")
            print(f"URL: {article['url']}")
            
            # Open the article page
            driver.get(article['url'])
            
            # Wait for page to load
            time.sleep(3)
            
            # Try to get article date from the page
            try:
                # Dawn date selector - adjust this based on actual HTML structure
                date_element = driver.find_element(By.CSS_SELECTOR, "span.timestamp--date")
                date_text = date_element.text
                print(f"Article date: {date_text}")
                
                # Check if article is within date range
                if not is_article_recent(date_text, "dawn"):
                    print(f"Skipping article - outside date range (older than {DAYS_BACK} days)")
                    continue
                    
            except:
                # If date not found, assume it's recent and continue
                print("Date not found - assuming recent article")
            
            # Scroll page to load all content
            print("Scrolling page...")
            scroll_page(driver)
            
            # Get article title for filename
            try:
                title_element = driver.find_element(By.TAG_NAME, "h1")
                title = title_element.text
            except:
                # If title not found on page, use title from link
                title = article['title']
                if not title:
                    title = f"dawn_article_{index + 1}"
            
            # Clean title for valid filename
            clean_title = clean_filename(title)
            
            # Create full filename path
            filename = f"screenshots/dawn/{clean_title}.png"
            
            # Take full page screenshot
            take_screenshot(driver, filename)
            
            # Increment screenshot counter
            screenshots_taken += 1
            
        except Exception as e:
            # Print error message and continue with next article
            print(f"Error processing article: {str(e)}")
            continue
    
    # Print summary
    print(f"\n=== Dawn scraping complete: {screenshots_taken} screenshots saved ===")

# Function to scrape Kawish news website
def scrape_kawish(driver):
    print("\n=== Starting Kawish scraping ===")
    
    # Open Kawish homepage
    print("Opening Kawish homepage...")
    driver.get("https://dailykawish.com")
    
    # Wait for page to load
    time.sleep(3)
    
    # Maximize browser window
    driver.maximize_window()
    
    # Find all article links using CSS selector
    print("Finding article links...")
    article_links = driver.find_elements(By.CSS_SELECTOR, "h3 a")
    
    # Store article data in a list (URL and title)
    article_data = []
    for link in article_links:
        # Get href attribute from each link
        url = link.get_attribute('href')
        
        # Get title text from link
        title = link.text.strip()
        
        # Only add if URL is not empty and title is not empty
        if url and title:
            # Check if title matches keyword filter
            if matches_keyword(title):
                article_data.append({"url": url, "title": title})
    
    # Print number of articles found after filtering
    print(f"Found {len(article_data)} articles on Kawish (after keyword filter)")
    
    # Counter for screenshots taken
    screenshots_taken = 0
    
    # Loop through each article
    for index, article in enumerate(article_data):
        try:
            # Print progress message
            print(f"\nProcessing article {index + 1}/{len(article_data)}")
            print(f"Title: {article['title']}")
            print(f"URL: {article['url']}")
            
            # Open the article page
            driver.get(article['url'])
            
            # Wait for page to load
            time.sleep(3)
            
            # Try to get article date from the page
            try:
                # Kawish date selector - adjust this based on actual HTML structure
                # Common selectors: ".entry-date", ".post-date", "time", "span.date"
                date_element = driver.find_element(By.CSS_SELECTOR, ".entry-date")
                date_text = date_element.text
                print(f"Article date: {date_text}")
                
                # Check if article is within date range
                if not is_article_recent(date_text, "kawish"):
                    print(f"Skipping article - outside date range (older than {DAYS_BACK} days)")
                    continue
                    
            except:
                # If date not found, assume it's recent and continue
                print("Date not found - assuming recent article")
            
            # Scroll page to load all content
            print("Scrolling page...")
            scroll_page(driver)
            
            # Get article title for filename
            try:
                title_element = driver.find_element(By.TAG_NAME, "h1")
                title = title_element.text
            except:
                # If title not found on page, use title from link
                title = article['title']
                if not title:
                    title = f"kawish_article_{index + 1}"
            
            # Clean title for valid filename
            clean_title = clean_filename(title)
            
            # Create full filename path
            filename = f"screenshots/kawish/{clean_title}.png"
            
            # Take full page screenshot
            take_screenshot(driver, filename)
            
            # Increment screenshot counter
            screenshots_taken += 1
            
        except Exception as e:
            # Print error message and continue with next article
            print(f"Error processing article: {str(e)}")
            continue
    
    # Print summary
    print(f"\n=== Kawish scraping complete: {screenshots_taken} screenshots saved ===")

# Main function to run the script
def main():
    # Print start message
    print("=" * 60)
    print("NEWS SCREENSHOT AUTOMATION")
    print("=" * 60)
    print(f"Website selected: {WEBSITE_TO_SCRAPE.upper()}")
    print(f"Days back to scrape: {DAYS_BACK} days")
    if KEYWORD_FILTER:
        print(f"Keyword filter: '{KEYWORD_FILTER}'")
    else:
        print("Keyword filter: None (all news)")
    print("=" * 60)
    
    # Check if valid website name is provided
    if WEBSITE_TO_SCRAPE not in ["dawn", "kawish"]:
        print("ERROR: Invalid website name. Please use 'dawn' or 'kawish'")
        return
    
    # Create folder structure
    create_folders()
    
    # Setup Chrome driver using webdriver-manager
    print("\nSetting up Chrome driver...")
    service = Service(ChromeDriverManager().install())
    
    # Create Chrome driver instance
    driver = webdriver.Chrome(service=service)
    
    try:
        # Check which website to scrape based on variable
        if WEBSITE_TO_SCRAPE == "dawn":
            # Scrape Dawn website only
            scrape_dawn(driver)
        elif WEBSITE_TO_SCRAPE == "kawish":
            # Scrape Kawish website only
            scrape_kawish(driver)
        
        # Print completion message
        print("\n" + "=" * 60)
        print(f"{WEBSITE_TO_SCRAPE.upper()} SCRAPING COMPLETED SUCCESSFULLY")
        print("=" * 60)
        
    except Exception as e:
        # Print error if something goes wrong
        print(f"An error occurred: {str(e)}")
    
    finally:
        # Close the browser
        print("\nClosing browser...")
        driver.quit()
        print("Browser closed. Script finished.")

# Run the main function when script is executed
if __name__ == "__main__":
    main()