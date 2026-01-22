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

# STEP 1: Choose which news website to scrape
# Options: "dawn" or "kawish"
# Example: WEBSITE_TO_SCRAPE = "dawn"
# Example: WEBSITE_TO_SCRAPE = "kawish"
WEBSITE_TO_SCRAPE = "dawn"

# STEP 2: Enter the topic/keyword you want to search for
# This will filter news articles that contain this keyword in their title
# Leave empty "" to get ALL news without filtering
# Example: SEARCH_TOPIC = "imran khan" (will find all news about Imran Khan)
# Example: SEARCH_TOPIC = "gul plaza" (will find all news about Gul Plaza)
# Example: SEARCH_TOPIC = "karachi" (will find all news about Karachi)
# Example: SEARCH_TOPIC = "" (will get ALL news without filtering)
SEARCH_TOPIC = "karachi"

# STEP 3: Choose how many days back you want to scrape news from
# 0 = Today only (news published today)
# 1 = Today + Yesterday (last 2 days)
# 2 = Last 3 days
# 7 = Last 7 days (1 week)
# 30 = Last 30 days (1 month)
# Example: DAYS_BACK = 0 (today's news only)
# Example: DAYS_BACK = 7 (last week's news)
DAYS_BACK = 7

# ============================================
# END OF CONFIGURATION
# ============================================

# Function to create folder structure for saving screenshots
def create_folders():
    # Create main screenshots folder if it doesn't exist
    if not os.path.exists('screenshots'):
        os.makedirs('screenshots')
        print("Created 'screenshots' folder")
    
    # Create folder name based on search topic
    # If search topic is empty, use "all_news" as folder name
    if SEARCH_TOPIC:
        # Clean the search topic to make it a valid folder name
        folder_topic = re.sub(r'[<>:"/\\|?*]', '', SEARCH_TOPIC)
        folder_topic = folder_topic.replace(' ', '_')
        folder_topic = folder_topic.lower()
    else:
        # If no search topic, use "all_news" as folder name
        folder_topic = "all_news"
    
    # Create the path: screenshots/search_topic/website_name
    # Example: screenshots/imran_khan/dawn
    # Example: screenshots/gul_plaza/kawish
    topic_folder = f"screenshots/{folder_topic}"
    if not os.path.exists(topic_folder):
        os.makedirs(topic_folder)
        print(f"Created '{topic_folder}' folder")
    
    # Create website folder inside topic folder
    website_folder = f"{topic_folder}/{WEBSITE_TO_SCRAPE}"
    if not os.path.exists(website_folder):
        os.makedirs(website_folder)
        print(f"Created '{website_folder}' folder")
    
    print("All folders are ready!")
    
    # Return the path where screenshots will be saved
    return website_folder

# Function to clean article title so it can be used as a valid filename
def clean_filename(title):
    # Remove invalid characters that cannot be used in filenames
    # Characters like <, >, :, ", /, \, |, ?, * are not allowed in filenames
    title = re.sub(r'[<>:"/\\|?*]', '', title)
    
    # Replace spaces with underscores to make filename more readable
    title = title.replace(' ', '_')
    
    # Remove extra underscores if any
    title = re.sub(r'_+', '_', title)
    
    # Remove leading/trailing underscores
    title = title.strip('_')
    
    # Limit filename length to 100 characters to avoid file system issues
    if len(title) > 100:
        title = title[:100]
    
    # Return the cleaned filename
    return title

# Function to check if article title matches the search topic
def matches_search_topic(title):
    # If no search topic is set (empty string), return True to include all articles
    if SEARCH_TOPIC == "":
        return True
    
    # Convert both title and search topic to lowercase for case-insensitive matching
    # This means "Imran Khan", "imran khan", "IMRAN KHAN" will all match
    if SEARCH_TOPIC.lower() in title.lower():
        return True
    
    # If search topic is not found in title, return False to skip this article
    return False

# Function to check if article date is within the allowed time range
def is_article_recent(article_date_text, website_name):
    # Calculate the cutoff date based on DAYS_BACK variable
    # If DAYS_BACK = 0, cutoff is today
    # If DAYS_BACK = 7, cutoff is 7 days ago
    cutoff_date = datetime.now() - timedelta(days=DAYS_BACK)
    
    try:
        # For Dawn website - parse the date format used by Dawn
        if website_name == "dawn":
            # Clean the date text
            article_date_text = article_date_text.strip()
            
            # Check if article was published very recently (today)
            # Keywords like "today", "hours ago", "minutes ago" mean it's today's article
            today_keywords = ["today", "hours ago", "hour ago", "minutes ago", "minute ago", "just now"]
            for keyword in today_keywords:
                if keyword in article_date_text.lower():
                    return True  # Article is from today
            
            # Try to parse the actual date from the text
            # Dawn might use formats like "Jan 22, 2026" or "January 22, 2026"
            date_formats = ["%B %d, %Y", "%b %d, %Y", "%d %B %Y", "%d %b %Y", "%Y-%m-%d"]
            for date_format in date_formats:
                try:
                    # Try to parse the date using this format
                    article_date = datetime.strptime(article_date_text, date_format)
                    # Check if article date is within our range
                    if article_date >= cutoff_date:
                        return True  # Article is recent enough
                    else:
                        return False  # Article is too old
                except:
                    # If this format doesn't work, try the next one
                    continue
        
        # For Kawish website - parse the date format used by Kawish
        elif website_name == "kawish":
            # Clean the date text
            article_date_text = article_date_text.strip()
            
            # Check if article was published very recently (today)
            today_keywords = ["today", "hours ago", "hour ago", "minutes ago", "minute ago", "just now"]
            for keyword in today_keywords:
                if keyword in article_date_text.lower():
                    return True  # Article is from today
            
            # Try to parse the actual date from the text
            date_formats = ["%B %d, %Y", "%b %d, %Y", "%d %B %Y", "%d %b %Y", "%Y-%m-%d"]
            for date_format in date_formats:
                try:
                    # Try to parse the date using this format
                    article_date = datetime.strptime(article_date_text, date_format)
                    # Check if article date is within our range
                    if article_date >= cutoff_date:
                        return True  # Article is recent enough
                    else:
                        return False  # Article is too old
                except:
                    # If this format doesn't work, try the next one
                    continue
        
        # If we can't parse the date, include the article by default
        # This ensures we don't accidentally skip articles
        return True
        
    except Exception as e:
        # If there's any error in date checking, include the article
        print(f"Date parsing error: {str(e)}")
        return True

# Function to scroll the page from top to bottom to load all content
def scroll_page(driver):
    # Get the initial page height before scrolling
    last_height = driver.execute_script("return document.body.scrollHeight")
    
    # Keep scrolling until we reach the bottom of the page
    while True:
        # Scroll to the bottom of the page using JavaScript
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        
        # Wait for 2 seconds to let new content load
        time.sleep(2)
        
        # Get the new page height after scrolling
        new_height = driver.execute_script("return document.body.scrollHeight")
        
        # If the height hasn't changed, we've reached the bottom
        if new_height == last_height:
            break  # Exit the loop
        
        # Update last_height for the next iteration
        last_height = new_height

# Function to take a full page screenshot and save it
def take_screenshot(driver, filename):
    # Get the total height of the webpage
    total_height = driver.execute_script("return document.body.scrollHeight")
    
    # Set the browser window size to capture the full page
    # Width = 1920 pixels, Height = total page height
    driver.set_window_size(1920, total_height)
    
    # Wait 1 second for the page to adjust to new size
    time.sleep(1)
    
    # Take the screenshot and save it to the specified filename
    driver.save_screenshot(filename)
    
    # Print success message showing where screenshot was saved
    print(f"✓ Screenshot saved: {filename}")

# Function to scrape news from Dawn website
def scrape_dawn(driver, save_folder):
    print("\n" + "="*70)
    print("STARTING DAWN.COM SCRAPING")
    print("="*70)
    
    # Open the Dawn homepage in the browser
    print("\n📰 Opening Dawn homepage...")
    driver.get("https://www.dawn.com")
    
    # Wait 3 seconds for the page to fully load
    time.sleep(3)
    
    # Maximize the browser window
    driver.maximize_window()
    
    # Find all article links on the homepage using CSS selector
    print("🔍 Finding article links on the homepage...")
    article_links = driver.find_elements(By.CSS_SELECTOR, "a.story__link")
    
    # Create an empty list to store article information (URL and title)
    article_data = []
    
    # Loop through each link found on the page
    for link in article_links:
        # Get the URL (href attribute) of the article
        url = link.get_attribute('href')
        
        # Get the title text of the article
        title = link.text.strip()
        
        # Only add article if both URL and title exist
        if url and title:
            # Check if the title matches our search topic
            if matches_search_topic(title):
                # Add this article to our list
                article_data.append({"url": url, "title": title})
    
    # Print how many articles matched our search topic
    print(f"✓ Found {len(article_data)} articles matching your search")
    if SEARCH_TOPIC:
        print(f"  Search topic: '{SEARCH_TOPIC}'")
    
    # Counter to track how many screenshots we actually take
    screenshots_taken = 0
    
    # Loop through each article we found
    for index, article in enumerate(article_data):
        try:
            # Print progress message
            print(f"\n📄 Processing article {index + 1}/{len(article_data)}")
            print(f"   Title: {article['title'][:80]}...")  # Show first 80 characters
            print(f"   URL: {article['url']}")
            
            # Open the article page in the browser
            driver.get(article['url'])
            
            # Wait 3 seconds for the article page to load
            time.sleep(3)
            
            # Try to get the article's publication date
            try:
                # Dawn shows date in an element with class "timestamp--date"
                # You might need to adjust this selector based on actual HTML
                date_element = driver.find_element(By.CSS_SELECTOR, "span.timestamp--date")
                date_text = date_element.text
                print(f"   📅 Article date: {date_text}")
                
                # Check if this article is within our date range
                if not is_article_recent(date_text, "dawn"):
                    print(f"   ⏭️  Skipping - article is older than {DAYS_BACK} days")
                    continue  # Skip this article and move to next one
                    
            except:
                # If we can't find the date, assume it's recent
                print("   📅 Date not found - assuming recent article")
            
            # Scroll the page to load all content (images, text, etc.)
            print("   📜 Scrolling page to load all content...")
            scroll_page(driver)
            
            # Get the article title from the page
            try:
                # Most articles have their title in an h1 tag
                title_element = driver.find_element(By.TAG_NAME, "h1")
                title = title_element.text
            except:
                # If h1 not found, use the title we got from the link
                title = article['title']
                # If that's also empty, use a generic name
                if not title:
                    title = f"dawn_article_{index + 1}"
            
            # Clean the title to make it a valid filename
            clean_title = clean_filename(title)
            
            # Create the full path where screenshot will be saved
            # Format: screenshots/search_topic/dawn/Article_Title_Here.png
            filename = f"{save_folder}/{clean_title}.png"
            
            # Take the screenshot and save it
            take_screenshot(driver, filename)
            
            # Increase the counter
            screenshots_taken += 1
            
        except Exception as e:
            # If any error occurs, print it and continue with next article
            print(f"   ❌ Error processing article: {str(e)}")
            continue
    
    # Print final summary
    print("\n" + "="*70)
    print(f"✓ DAWN SCRAPING COMPLETE")
    print(f"✓ Total screenshots saved: {screenshots_taken}")
    print("="*70)

# Function to scrape news from Kawish website
def scrape_kawish(driver, save_folder):
    print("\n" + "="*70)
    print("STARTING KAWISH SCRAPING")
    print("="*70)
    
    # Open the Kawish homepage in the browser
    print("\n📰 Opening Kawish homepage...")
    driver.get("https://dailykawish.com")
    
    # Wait 3 seconds for the page to fully load
    time.sleep(3)
    
    # Maximize the browser window
    driver.maximize_window()
    
    # Find all article links on the homepage using CSS selector
    print("🔍 Finding article links on the homepage...")
    article_links = driver.find_elements(By.CSS_SELECTOR, "h3 a")
    
    # Create an empty list to store article information (URL and title)
    article_data = []
    
    # Loop through each link found on the page
    for link in article_links:
        # Get the URL (href attribute) of the article
        url = link.get_attribute('href')
        
        # Get the title text of the article
        title = link.text.strip()
        
        # Only add article if both URL and title exist
        if url and title:
            # Check if the title matches our search topic
            if matches_search_topic(title):
                # Add this article to our list
                article_data.append({"url": url, "title": title})
    
    # Print how many articles matched our search topic
    print(f"✓ Found {len(article_data)} articles matching your search")
    if SEARCH_TOPIC:
        print(f"  Search topic: '{SEARCH_TOPIC}'")
    
    # Counter to track how many screenshots we actually take
    screenshots_taken = 0
    
    # Loop through each article we found
    for index, article in enumerate(article_data):
        try:
            # Print progress message
            print(f"\n📄 Processing article {index + 1}/{len(article_data)}")
            print(f"   Title: {article['title'][:80]}...")  # Show first 80 characters
            print(f"   URL: {article['url']}")
            
            # Open the article page in the browser
            driver.get(article['url'])
            
            # Wait 3 seconds for the article page to load
            time.sleep(3)
            
            # Try to get the article's publication date
            try:
                # Kawish might show date in different elements
                # Common selectors: ".entry-date", ".post-date", "time"
                # You might need to adjust this based on actual HTML structure
                date_element = driver.find_element(By.CSS_SELECTOR, ".entry-date")
                date_text = date_element.text
                print(f"   📅 Article date: {date_text}")
                
                # Check if this article is within our date range
                if not is_article_recent(date_text, "kawish"):
                    print(f"   ⏭️  Skipping - article is older than {DAYS_BACK} days")
                    continue  # Skip this article and move to next one
                    
            except:
                # If we can't find the date, assume it's recent
                print("   📅 Date not found - assuming recent article")
            
            # Scroll the page to load all content (images, text, etc.)
            print("   📜 Scrolling page to load all content...")
            scroll_page(driver)
            
            # Get the article title from the page
            try:
                # Most articles have their title in an h1 tag
                title_element = driver.find_element(By.TAG_NAME, "h1")
                title = title_element.text
            except:
                # If h1 not found, use the title we got from the link
                title = article['title']
                # If that's also empty, use a generic name
                if not title:
                    title = f"kawish_article_{index + 1}"
            
            # Clean the title to make it a valid filename
            clean_title = clean_filename(title)
            
            # Create the full path where screenshot will be saved
            # Format: screenshots/search_topic/kawish/Article_Title_Here.png
            filename = f"{save_folder}/{clean_title}.png"
            
            # Take the screenshot and save it
            take_screenshot(driver, filename)
            
            # Increase the counter
            screenshots_taken += 1
            
        except Exception as e:
            # If any error occurs, print it and continue with next article
            print(f"   ❌ Error processing article: {str(e)}")
            continue
    
    # Print final summary
    print("\n" + "="*70)
    print(f"✓ KAWISH SCRAPING COMPLETE")
    print(f"✓ Total screenshots saved: {screenshots_taken}")
    print("="*70)

# Main function - this is where the program starts
def main():
    # Print welcome message and configuration details
    print("\n" + "="*70)
    print("NEWS SCREENSHOT AUTOMATION TOOL")
    print("="*70)
    print("\n📋 CURRENT CONFIGURATION:")
    print(f"   Website: {WEBSITE_TO_SCRAPE.upper()}")
    print(f"   Search Topic: {SEARCH_TOPIC if SEARCH_TOPIC else 'ALL (no filter)'}")
    print(f"   Time Range: Last {DAYS_BACK} day(s)")
    print("="*70)
    
    # Validate that user entered a correct website name
    if WEBSITE_TO_SCRAPE not in ["dawn", "kawish"]:
        print("\n❌ ERROR: Invalid website name!")
        print("   Please use 'dawn' or 'kawish'")
        print("   Edit the WEBSITE_TO_SCRAPE variable at the top of the code")
        return  # Exit the program
    
    # Create the folder structure for saving screenshots
    print("\n📁 Setting up folders...")
    save_folder = create_folders()
    
    # Setup Chrome browser driver
    print("\n🌐 Setting up Chrome browser...")
    service = Service(ChromeDriverManager().install())
    
    # Create a new Chrome browser instance
    driver = webdriver.Chrome(service=service)
    
    try:
        # Check which website user wants to scrape
        if WEBSITE_TO_SCRAPE == "dawn":
            # Run Dawn scraping function
            scrape_dawn(driver, save_folder)
        elif WEBSITE_TO_SCRAPE == "kawish":
            # Run Kawish scraping function
            scrape_kawish(driver, save_folder)
        
        # Print final success message
        print("\n" + "="*70)
        print("✅ ALL DONE! SCRAPING COMPLETED SUCCESSFULLY")
        print("="*70)
        print(f"\n📂 Your screenshots are saved in: {save_folder}/")
        print("\n")
        
    except Exception as e:
        # If any error occurs during scraping, print the error
        print(f"\n❌ An error occurred: {str(e)}")
    
    finally:
        # Always close the browser when done (even if there was an error)
        print("\n🔒 Closing browser...")
        driver.quit()
        print("✅ Browser closed. Script finished.\n")

# This is the entry point of the program
# When you run "python main.py", this is what gets executed
if __name__ == "__main__":
    main()