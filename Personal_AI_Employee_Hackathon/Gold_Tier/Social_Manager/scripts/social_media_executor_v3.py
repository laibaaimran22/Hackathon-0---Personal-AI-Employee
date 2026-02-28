#!/usr/bin/env python3
"""
Social Media Executor v3 - LinkedIn 2026 Production Ready
Uses persistent sessions, stealth mode, and updated selectors

Features:
- Persistent browser session (login once)
- Stealth mode (anti-detection)
- Updated LinkedIn selectors (2026)
- Automatic retry with screenshots
- Human-like behavior
"""

import os
import sys
import time
import json
import random
from datetime import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout


class SocialMediaExecutor:
    """Production-ready LinkedIn poster with persistent sessions"""
    
    def __init__(self, base_dir=None):
        """Initialize executor with directory structure"""
        if base_dir is None:
            base_dir = Path(__file__).resolve().parent.parent
        
        self.base_dir = Path(base_dir)
        self.session_dir = self.base_dir / "session"
        self.logs_dir = self.base_dir / "Logs"
        
        # Ensure directories exist
        self.session_dir.mkdir(exist_ok=True, parents=True)
        self.logs_dir.mkdir(exist_ok=True, parents=True)
        
        # Browser configuration
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        
        # LinkedIn configuration
        self.linkedin_url = 'https://www.linkedin.com/login'
        self.feed_url = 'https://www.linkedin.com/feed/'
        
        # Retry configuration
        self.max_retries = 3
        self.retry_delay = 3
    
    def start_browser(self, headless=False):
        """Start browser with persistent session and stealth"""
        print(f"[{self._timestamp()}] Starting browser with persistent session...")
        
        try:
            self.playwright = sync_playwright().start()
            
            # Stealth arguments
            stealth_args = [
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-web-security',
                '--disable-features=IsolateOrigins,site-per-process',
                '--disable-extensions',
                '--disable-gpu',
                '--window-size=1920,1080'
            ]
            
            # Random user agent
            user_agents = [
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
            ]
            
            # Launch persistent context (saves login session)
            self.context = self.playwright.chromium.launch_persistent_context(
                user_data_dir=str(self.session_dir),
                headless=headless,
                args=stealth_args,
                viewport={'width': 1920, 'height': 1080},
                user_agent=random.choice(user_agents),
                ignore_https_errors=True,
                java_script_enabled=True
            )
            
            self.page = self.context.pages[0]
            
            # Hide automation flags
            self.page.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5],
                });
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en'],
                });
            """)
            
            print(f"[{self._timestamp()}] Browser started successfully")
            return True
            
        except Exception as e:
            print(f"[{self._timestamp()}] Error starting browser: {e}")
            self._screenshot('browser_start_error')
            return False
    
    def stop_browser(self):
        """Stop browser and save session"""
        try:
            if self.context:
                self.context.close()
            if self.playwright:
                self.playwright.stop()
            print(f"[{self._timestamp()}] Browser stopped, session saved")
        except Exception as e:
            print(f"[{self._timestamp()}] Error stopping browser: {e}")
    
    def check_linkedin_login(self):
        """Check if already logged in to LinkedIn"""
        try:
            self.page.goto(self.feed_url, wait_until='networkidle', timeout=30000)
            time.sleep(3)
            
            # Check if on feed page (logged in)
            if 'feed' in self.page.url:
                print(f"[{self._timestamp()}] Already logged in to LinkedIn")
                return True
            
            # Check if on login page
            if 'login' in self.page.url:
                print(f"[{self._timestamp()}] Need to login to LinkedIn")
                return False
            
            return False
            
        except Exception as e:
            print(f"[{self._timestamp()}] Error checking login: {e}")
            return False
    
    def login_linkedin(self, email=None, password=None):
        """Login to LinkedIn (manual or auto)"""
        print(f"[{self._timestamp()}] Checking LinkedIn login status...")
        
        try:
            self.page.goto(self.linkedin_url, wait_until='networkidle', timeout=30000)
            time.sleep(3)
            
            # Check if already logged in
            if self.check_linkedin_login():
                return True
            
            # Need to login
            print(f"[{self._timestamp()}] Please login to LinkedIn manually...")
            print(f"[{self._timestamp()}] You have 5 minutes to login...")
            
            # Wait for user to login manually (5 minutes timeout)
            for i in range(300):
                time.sleep(1)
                
                # Check every 5 seconds
                if i % 5 == 0:
                    try:
                        if 'feed' in self.page.url:
                            print(f"[{self._timestamp()}] LinkedIn login successful!")
                            time.sleep(2)
                            return True
                    except:
                        continue
            
            print(f"[{self._timestamp()}] LinkedIn login timeout")
            self._screenshot('linkedin_login_timeout')
            return False
            
        except Exception as e:
            print(f"[{self._timestamp()}] LinkedIn login error: {e}")
            self._screenshot('linkedin_login_error')
            return False
    
    def post_linkedin(self, content):
        """Post content to LinkedIn with retry logic

        Performs a quick login check and forces re-login if necessary before
        attempting to publish.  This handles cases where the saved session has
        expired or cookies have been cleared.
        """
        print(f"[{self._timestamp()}] Posting to LinkedIn...")
        
        # ensure still logged in
        if not self.check_linkedin_login():
            print(f"[{self._timestamp()}] Session appears logged out, re-login needed")
            if not self.login_linkedin():
                print(f"[{self._timestamp()}] Re-login failed, aborting post")
                return False
        
        for attempt in range(1, self.max_retries + 1):
            print(f"[{self._timestamp()}] Attempt {attempt}/{self.max_retries}")
            
            try:
                success = self._post_linkedin_internal(content)
                
                if success:
                    print(f"[{self._timestamp()}] LinkedIn post successful!")
                    self._screenshot('linkedin_post_success')
                    return True
                else:
                    print(f"[{self._timestamp()}] Post attempt {attempt} failed")
                    self._screenshot(f'linkedin_post_fail_{attempt}')
                    
            except Exception as e:
                print(f"[{self._timestamp()}] Post attempt {attempt} error: {e}")
                self._screenshot(f'linkedin_post_error_{attempt}')
            
            # Wait before retry
            if attempt < self.max_retries:
                print(f"[{self._timestamp()}] Retrying in {self.retry_delay} seconds...")
                time.sleep(self.retry_delay)
        
        print(f"[{self._timestamp()}] All {self.max_retries} attempts failed")
        return False
    
    def _post_linkedin_internal(self, content):
        """Internal LinkedIn posting logic"""
        try:
            # Navigate to feed
            self.page.goto(self.feed_url, wait_until='networkidle', timeout=30000)
            time.sleep(3)
            
            # Check if logged in
            if 'login' in self.page.url:
                print(f"[{self._timestamp()}] Not logged in (login page detected)")
                # try to re-login once
                if self.login_linkedin():
                    # after manual login proxy, try again by navigating back
                    self.page.goto(self.feed_url, wait_until='networkidle', timeout=30000)
                    time.sleep(3)
                else:
                    return False
                # if still on login page, give up
                if 'login' in self.page.url:
                    return False
            
            # Human-like mouse movement
            self._human_mouse_move()
            
            # Find and click "Start a post" button
            print(f"[{self._timestamp()}] Finding post creation button...")
            
            post_button_clicked = False
            post_selectors = [
                'button:has-text("Start a post")',
                'button:has-text("Create a post")',
                '.org-share-box-create-button',
                'div.share-box-feed-entry__trigger',
                '[aria-label*="Create a post"]',
                '[aria-label*="Start a post"]',
                'button[aria-label*="post" i]',
                'div[data-control-name="share_post"]',
                'button.share-box__open',
                'button[role="button"][data-ember-action*="share"]'
            ]
            
            # attempt clicking candidates; if none visible try keyboard shortcut 'p'
            for selector in post_selectors:
                try:
                    post_button = self.page.locator(selector).first
                    if post_button.is_visible(timeout=3000):
                        post_button.click()
                        time.sleep(2)
                        post_button_clicked = True
                        print(f"[{self._timestamp()}] Found post button with: {selector}")
                        break
                except:
                    continue
            
            if not post_button_clicked:
                # reload feed and try once more
                print(f"[{self._timestamp()}] Could not find post button, refreshing and retrying")
                self.page.reload(wait_until='networkidle')
                time.sleep(2)
                for selector in post_selectors:
                    try:
                        post_button = self.page.locator(selector).first
                        if post_button.is_visible(timeout=3000):
                            post_button.click()
                            time.sleep(2)
                            post_button_clicked = True
                            print(f"[{self._timestamp()}] (retry) Found post button with: {selector}")
                            break
                    except:
                        continue
            
            if not post_button_clicked:
                # final fallback: press 'p' which often opens the create-post modal
                try:
                    self.page.keyboard.press('p')
                    time.sleep(2)
                    post_button_clicked = True
                    print(f"[{self._timestamp()}] Fallback: pressed 'p' to open post editor")
                except:
                    pass
            
            if not post_button_clicked:
                print(f"[{self._timestamp()}] Could not find post button")
                return False
            
            # Find text editor
            print(f"[{self._timestamp()}] Finding text editor...")
            
            editor_found = False
            editor_selectors = [
                'div[contenteditable="true"]',
                'div[role="textbox"]',
                '.editor-content-area',
                '.ql-editor[contenteditable="true"]',
                'div[id*="editable"]',
                'div[class*="editor"]',
                'div[data-article-id] div[contenteditable="true"]',
                '.share-box__text-editor'
            ]
            
            for selector in editor_selectors:
                try:
                    editor = self.page.locator(selector).first
                    if editor.is_visible(timeout=3000):
                        editor.click()
                        time.sleep(1)
                        editor_found = True
                        print(f"[{self._timestamp()}] Found editor with: {selector}")
                        break
                except:
                    continue
            
            if not editor_found:
                # try pressing TAB or typing to focus
                print(f"[{self._timestamp()}] Could not find editor, attempting keyboard focus")
                try:
                    self.page.keyboard.press('Tab')
                    time.sleep(1)
                    self.page.keyboard.press('Tab')
                    time.sleep(1)
                    editor_found = True  # assume focus now inside editor
                except:
                    pass
                if not editor_found:
                    print(f"[{self._timestamp()}] Could not find editor")
                    return False
            
            # Clear editor
            self.page.keyboard.press('Control+a')
            time.sleep(0.5)
            self.page.keyboard.press('Delete')
            time.sleep(0.5)
            
            # Type content (human-like typing)
            print(f"[{self._timestamp()}] Typing content...")
            
            # Type in chunks with random delays
            for i in range(0, len(content), 20):
                chunk = content[i:i+20]
                self.page.keyboard.type(chunk, delay=random.randint(50, 150))
                time.sleep(random.uniform(0.1, 0.3))
            
            time.sleep(2)
            
            # Human-like mouse movement
            self._human_mouse_move()
            
            # Find and click Post button
            print(f"[{self._timestamp()}] Finding Post button...")
            
            post_submit_clicked = False
            post_button_selectors = [
                'button:has-text("Post")',
                'button:has-text("Share")',
                'button:has-text("Share now")',
                '.share-box-actions__submit',
                '[aria-label*="Post"]',
                '[aria-label*="Share"]',
                'button[type="submit"]',
                'button[data-test-id*="post"]'
            ]
            
            for selector in post_button_selectors:
                try:
                    submit_button = self.page.locator(selector).first
                    if submit_button.is_visible(timeout=3000):
                        submit_button.click()
                        time.sleep(3)
                        post_submit_clicked = True
                        print(f"[{self._timestamp()}] Clicked post button with: {selector}")
                        break
                except:
                    continue
            
            if not post_submit_clicked:
                print(f"[{self._timestamp()}] Could not find submit button")
                return False
            
            # Wait for post to complete
            time.sleep(3)
            
            # Check if post was successful
            if 'feed' in self.page.url:
                print(f"[{self._timestamp()}] Post appears successful")
                return True
            else:
                print(f"[{self._timestamp()}] Post status unknown")
                return False
                
        except Exception as e:
            print(f"[{self._timestamp()}] Internal posting error: {e}")
            return False
    
    def _human_mouse_move(self):
        """Simulate human-like mouse movement"""
        try:
            # Move mouse to random position
            viewport = self.page.viewport_size
            if viewport:
                x = random.randint(100, viewport['width'] - 100)
                y = random.randint(100, viewport['height'] - 100)
                self.page.mouse.move(x, y)
                time.sleep(random.uniform(0.5, 1.5))
        except:
            pass
    
    def _screenshot(self, name):
        """Take screenshot and save to Logs folder"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{timestamp}_{name}.png"
            filepath = self.logs_dir / filename
            
            self.page.screenshot(path=str(filepath), full_page=True)
            print(f"[{self._timestamp()}] Screenshot saved: {filename}")
            
        except Exception as e:
            print(f"[{self._timestamp()}] Could not take screenshot: {e}")
    
    def _timestamp(self):
        """Get current timestamp string"""
        return datetime.now().strftime('%H:%M:%S')


def main():
    """Test the executor"""
    print("=" * 70)
    print("Social Media Executor v3 - LinkedIn 2026 Ready")
    print("=" * 70)
    
    executor = SocialMediaExecutor()
    
    try:
        # Start browser
        executor.start_browser(headless=False)
        
        # Check/login LinkedIn
        if not executor.check_linkedin_login():
            executor.login_linkedin()
        
        # Test post
        test_content = """🚀 Testing AI Employee System v3!

This is an automated test post from my Personal AI Employee project.

Features:
✅ Autonomous file processing
✅ Human-in-the-loop approval
✅ LinkedIn API integration
✅ Comprehensive logging

#AI #Automation #LinkedIn #Panaversity"""
        
        success = executor.post_linkedin(test_content)
        
        if success:
            print("\n[OK] Test post successful!")
        else:
            print("\n[ERR] Test post failed - check Logs/ folder")
        
    finally:
        executor.stop_browser()


if __name__ == "__main__":
    main()
