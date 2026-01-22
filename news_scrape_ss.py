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

# ============================================
# CONFIGURATION - CHANGE THIS VARIABLE
# ============================================
# Set which website to scrape: "dawn" or "kawish"
WEBSITE_TO_SCRAPE = "dawn"  # Change this to "kawish" to scrape Kawish only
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
    
    # Store article URLs in a list
    article_urls = []
    for link in article_links:
        # Get href attribute from each link
        url = link.get_attribute('href')
        # Only add if URL is not empty and not already in list
        if url and url not in article_urls:
            article_urls.append(url)
    
    # Print number of articles found
    print(f"Found {len(article_urls)} articles on Dawn")
    
    # Loop through each article URL
    for index, url in enumerate(article_urls):
        try:
            # Print progress message
            print(f"\nProcessing article {index + 1}/{len(article_urls)}")
            print(f"URL: {url}")
            
            # Open the article page
            driver.get(url)
            
            # Wait for page to load
            time.sleep(3)
            
            # Scroll page to load all content
            print("Scrolling page...")
            scroll_page(driver)
            
            # Get article title for filename
            try:
                title_element = driver.find_element(By.TAG_NAME, "h1")
                title = title_element.text
            except:
                # If title not found, use generic name
                title = f"dawn_article_{index + 1}"
            
            # Clean title for valid filename
            clean_title = clean_filename(title)
            
            # Create full filename path
            filename = f"screenshots/dawn/{clean_title}.png"
            
            # Take full page screenshot
            take_screenshot(driver, filename)
            
        except Exception as e:
            # Print error message and continue with next article
            print(f"Error processing article: {str(e)}")
            continue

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
    
    # Store article URLs in a list
    article_urls = []
    for link in article_links:
        # Get href attribute from each link
        url = link.get_attribute('href')
        # Only add if URL is not empty and not already in list
        if url and url not in article_urls:
            article_urls.append(url)
    
    # Print number of articles found
    print(f"Found {len(article_urls)} articles on Kawish")
    
    # Loop through each article URL
    for index, url in enumerate(article_urls):
        try:
            # Print progress message
            print(f"\nProcessing article {index + 1}/{len(article_urls)}")
            print(f"URL: {url}")
            
            # Open the article page
            driver.get(url)
            
            # Wait for page to load
            time.sleep(3)
            
            # Scroll page to load all content
            print("Scrolling page...")
            scroll_page(driver)
            
            # Get article title for filename
            try:
                title_element = driver.find_element(By.TAG_NAME, "h1")
                title = title_element.text
            except:
                # If title not found, use generic name
                title = f"kawish_article_{index + 1}"
            
            # Clean title for valid filename
            clean_title = clean_filename(title)
            
            # Create full filename path
            filename = f"screenshots/kawish/{clean_title}.png"
            
            # Take full page screenshot
            take_screenshot(driver, filename)
            
        except Exception as e:
            # Print error message and continue with next article
            print(f"Error processing article: {str(e)}")
            continue

# Main function to run the script
def main():
    # Print start message
    print("Starting news screenshot automation...")
    print(f"Website selected: {WEBSITE_TO_SCRAPE.upper()}")
    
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
        print(f"\n=== {WEBSITE_TO_SCRAPE.upper()} screenshots completed successfully ===")
        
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