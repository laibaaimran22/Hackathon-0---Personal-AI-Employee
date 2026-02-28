"""
LinkedIn Poster Script
Automatically posts updates to LinkedIn using Playwright
Can run standalone or be triggered from needs_action .md files with keyword "post_linkedin"
"""

import asyncio
import os
import time
from dotenv import load_dotenv
from playwright.async_api import async_playwright
import re
import random
import sys
from pathlib import Path


# Load environment variables
load_dotenv()
BASE_DIR = Path(__file__).resolve().parent
SHARED_ENV_PATH = BASE_DIR.parent / "Shared" / ".env"
if SHARED_ENV_PATH.exists():
    load_dotenv(dotenv_path=SHARED_ENV_PATH, override=False)

async def delay_random(min_seconds=1, max_seconds=3):
    """Add a random delay to simulate human-like behavior"""
    delay = random.uniform(min_seconds, max_seconds)
    await asyncio.sleep(delay)

async def login_to_linkedin(page, email, password):
    """Login to LinkedIn with provided credentials"""
    print("Navigating to LinkedIn login page...")
    await page.goto("https://www.linkedin.com/login")
    
    # Wait for the page to load
    await page.wait_for_load_state("networkidle")
    
    # Fill in email
    print("Entering email...")
    email_input = page.locator("#username")
    await email_input.fill(email)
    await delay_random(1, 2)
    
    # Fill in password
    print("Entering password...")
    password_input = page.locator("#password")
    await password_input.fill(password)
    await delay_random(1, 2)
    
    # Click login button
    print("Clicking login button...")
    login_button = page.locator("button[type='submit']")
    await login_button.click()
    
    # Wait for login to complete
    await page.wait_for_load_state("networkidle")
    await delay_random(3, 5)
    
    # Check if login was successful by looking for elements on the homepage
    try:
        await page.wait_for_selector("input[placeholder='Search']", timeout=10000)
        print("Successfully logged in to LinkedIn!")
        return True
    except:
        print("Failed to login to LinkedIn. Check credentials.")
        return False

async def create_post(page, post_text):
    """Create a LinkedIn post with the given text"""
    print("Creating a new post...")
    
    # Find the share box and click it
    share_box = page.locator("[data-test-id='profile-nav-item']")
    if await share_box.count() == 0:
        share_box = page.locator("text=Start a post")
    
    if await share_box.count() > 0:
        await share_box.first.click()
    else:
        # Alternative selector for the share box
        share_box_alt = page.locator(".share-box__open-share-modal")
        if await share_box_alt.count() > 0:
            await share_box_alt.first.click()
        else:
            print("Could not find share box. Trying alternative method...")
            # Try clicking the "Post" button in the navigation bar
            nav_post_btn = page.locator("nav li a[href='/feed/?doFeedRefresh=false&flagship3=true']")
            if await nav_post_btn.count() > 0:
                await nav_post_btn.first.click()
    
    await delay_random(2, 4)
    
    # Wait for the post modal to appear
    try:
        await page.wait_for_selector("div[contenteditable='true'][data-testid='post-content-editor-container']", timeout=10000)
    except:
        # Try alternative selectors
        try:
            await page.wait_for_selector("div[contenteditable='true']", timeout=10000)
        except:
            print("Could not find post content editor")
            return False
    
    # Fill in the post content
    print("Filling in post content...")
    content_editable = page.locator("div[contenteditable='true']").first
    await content_editable.focus()
    await delay_random(1, 2)
    await content_editable.fill(post_text)
    await delay_random(2, 3)
    
    # Find and click the post button
    print("Looking for the post button...")
    post_button = page.locator("button[data-testid='share-posting__post-action-button']")
    if await post_button.count() > 0:
        await post_button.click()
    else:
        # Alternative selector for the post button
        post_button_alt = page.locator("button:has-text('Post')")
        if await post_button_alt.count() > 0:
            await post_button_alt.first.click()
        else:
            print("Could not find post button")
            return False
    
    print("Post submitted successfully!")
    await delay_random(3, 5)
    
    return True

async def run_linkedin_poster(post_text=None):
    """Main function to run the LinkedIn poster"""
    # Get credentials from environment variables
    email = os.getenv("LINKEDIN_EMAIL")
    password = os.getenv("LINKEDIN_PASSWORD")
    
    if not email or not password:
        print("Error: LINKEDIN_EMAIL and LINKEDIN_PASSWORD must be set in .env file")
        return False
    
    if not post_text:
        post_text = "Business update: New sales opportunity!"
    
    async with async_playwright() as p:
        # Launch browser
        print("Launching browser...")
        browser = await p.chromium.launch(headless=False)  # Set to True to run in background
        page = await browser.new_page()
        
        try:
            # Set viewport size
            await page.set_viewport_size({"width": 1280, "height": 720})
            
            # Login to LinkedIn
            login_success = await login_to_linkedin(page, email, password)
            if not login_success:
                await browser.close()
                return False
            
            # Create the post
            post_success = await create_post(page, post_text)
            
            # Wait a bit before closing
            await delay_random(5, 10)
            
            await browser.close()
            return post_success
            
        except Exception as e:
            print(f"An error occurred: {str(e)}")
            await browser.close()
            return False

def scan_needs_action_folder():
    """Scan the needs_action folder for files containing 'post_linkedin' keyword"""
    needs_action_path = BASE_DIR / "needs_action"
    needs_action_path.mkdir(exist_ok=True)
    
    linkedin_posts = []
    for file_path in needs_action_path.glob("*.md"):
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            if "post_linkedin" in content.lower():
                # Extract potential post content from the file
                lines = content.split('\n')
                post_content = ""
                for line in lines:
                    if line.strip() and not line.startswith('#') and not line.startswith('-'):
                        post_content += line.strip() + " "
                
                if post_content.strip():
                    linkedin_posts.append({
                        'file_path': file_path,
                        'content': post_content.strip()
                    })
    
    return linkedin_posts

async def process_linkedin_requests():
    """Process any LinkedIn posting requests found in needs_action folder"""
    posts_to_make = scan_needs_action_folder()
    
    if not posts_to_make:
        print("No LinkedIn posting requests found in needs_action folder")
        return
    
    print(f"Found {len(posts_to_make)} LinkedIn posting request(s)")
    
    for post_request in posts_to_make:
        print(f"Processing: {post_request['file_path'].name}")
        success = await run_linkedin_poster(post_request['content'])
        
        if success:
            print(f"Successfully posted content from {post_request['file_path'].name}")
            # Optionally move the file to done folder after successful processing
            done_dir = BASE_DIR / "done"
            done_dir.mkdir(exist_ok=True)
            done_path = done_dir / post_request['file_path'].name
            post_request['file_path'].rename(done_path)
            print(f"Moved {post_request['file_path'].name} to done folder")
        else:
            print(f"Failed to post content from {post_request['file_path'].name}")

# Main execution
async def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--scan":
        # Scan needs_action folder for LinkedIn posting requests
        await process_linkedin_requests()
    else:
        # Run standalone with default post
        post_text = "Business update: New sales opportunity!" if len(sys.argv) <= 1 else " ".join(sys.argv[1:])
        success = await run_linkedin_poster(post_text)
        if success:
            print("LinkedIn post created successfully!")
        else:
            print("Failed to create LinkedIn post.")

if __name__ == "__main__":
    asyncio.run(main())
