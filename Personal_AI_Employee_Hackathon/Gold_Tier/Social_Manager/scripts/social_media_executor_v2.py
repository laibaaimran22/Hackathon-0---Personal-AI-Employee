#!/usr/bin/env python3
"""
Social media executor with persistent session and robust selectors.

No prompt-based flow:
- Uses saved Playwright profile first.
- Optional credential-based auto-login via env vars.
"""

import os
import random
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright


class SocialMediaExecutor:
    def __init__(self, base_dir=None):
        self.base_dir = Path(base_dir) if base_dir else Path(__file__).resolve().parent.parent
        self._load_env_files()
        self.session_dir = self.base_dir / "session"
        self.logs_dir = self.base_dir / "Logs"
        self.session_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.storage_state_file = self.session_dir / "linkedin_storage_state.json"

        self.playwright = None
        self.context = None
        self.page = None
        self._persistent_mode = True

        self.linkedin_email = os.getenv("LINKEDIN_EMAIL", "")
        self.linkedin_password = os.getenv("LINKEDIN_PASSWORD", "")

    def _load_env_files(self):
        candidates = [
            self.base_dir / ".env",  # Social_Manager/.env (optional)
            self.base_dir.parent / ".env",  # Gold_Tier/.env
            self.base_dir.parent.parent / ".env",  # project root fallback
        ]
        for env_path in candidates:
            if env_path.exists():
                load_dotenv(dotenv_path=env_path, override=False)

    def _ts(self):
        return datetime.now().strftime("%H:%M:%S")

    def _jitter(self, low=0.4, high=1.2):
        time.sleep(random.uniform(low, high))

    def start_browser(self, headless=False):
        print(f"[{self._ts()}] Starting browser...")
        try:
            self.playwright = sync_playwright().start()
            self.context = self.playwright.chromium.launch_persistent_context(
                user_data_dir=str(self.session_dir),
                headless=headless,
                viewport={"width": 1366, "height": 900},
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--disable-dev-shm-usage",
                    "--disable-background-networking",
                    "--no-first-run",
                    "--disable-default-apps",
                    "--disable-sync",
                    "--start-maximized",
                ],
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/125.0.0.0 Safari/537.36"
                ),
            )
            self.page = self.context.pages[0] if self.context.pages else self.context.new_page()
            self._persistent_mode = True
            self.page.add_init_script(
                """
                Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
                window.chrome = window.chrome || { runtime: {} };
                Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
                Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4] });
                """
            )
            print(f"[{self._ts()}] Browser ready")
            return True
        except Exception as exc:
            print(f"[{self._ts()}] Browser start error: {exc}")
            # Fallback for locked/corrupt persistent profile: ephemeral context.
            try:
                if self.playwright is None:
                    self.playwright = sync_playwright().start()
                browser = self.playwright.chromium.launch(headless=headless, args=["--start-maximized"])
                ctx_kwargs = {
                    "viewport": {"width": 1366, "height": 900},
                    "user_agent": (
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/125.0.0.0 Safari/537.36"
                    ),
                }
                if self.storage_state_file.exists():
                    ctx_kwargs["storage_state"] = str(self.storage_state_file)
                self.context = browser.new_context(**ctx_kwargs)
                self.page = self.context.new_page()
                self._persistent_mode = False
                print(f"[{self._ts()}] Browser ready (fallback context)")
                return True
            except Exception as inner:
                print(f"[{self._ts()}] Browser fallback error: {inner}")
                return False

    def stop_browser(self):
        try:
            if self.context:
                self.context.close()
            if self.playwright:
                self.playwright.stop()
        except Exception:
            pass

    def restart_browser(self, headless=False):
        self.stop_browser()
        time.sleep(1)
        return self.start_browser(headless=headless)

    def is_browser_alive(self):
        try:
            _ = self.page.url
            return True
        except Exception:
            return False

    def _take_screenshot(self, tag):
        try:
            path = self.logs_dir / f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{tag}.png"
            self.page.screenshot(path=str(path), full_page=True)
        except Exception:
            pass

    def ensure_linkedin_ready(self):
        try:
            self.page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded", timeout=45000)
            self._jitter()
            url = (self.page.url or "").lower()
            if "linkedin.com/feed" in url:
                return True
            if "/login" in url or "/uas/login" in url or "session_redirect" in url:
                return self._auto_login_linkedin()
            return False
        except Exception:
            self._take_screenshot("linkedin_ready_error")
            return False

    def _auto_login_linkedin(self):
        if not (self.linkedin_email and self.linkedin_password):
            # Keep non-interactive requirement: return failure, no prompt.
            return False
        try:
            self.page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded", timeout=45000)
            email_selectors = [
                'input[name="session_key"]',
                'input#username',
                'input[autocomplete="username"]',
                'input[type="email"]',
            ]
            password_selectors = [
                'input[name="session_password"]',
                'input#password',
                'input[autocomplete="current-password"]',
                'input[type="password"]',
            ]
            submit_selectors = [
                'button[type="submit"]',
                'button:has-text("Sign in")',
                'button[data-id="sign-in-form__submit-btn"]',
            ]

            email_filled = False
            for s in email_selectors:
                try:
                    loc = self.page.locator(s).first
                    if loc.is_visible(timeout=5000):
                        loc.fill(self.linkedin_email)
                        email_filled = True
                        break
                except Exception:
                    continue
            password_filled = False
            for s in password_selectors:
                try:
                    loc = self.page.locator(s).first
                    if loc.is_visible(timeout=5000):
                        loc.fill(self.linkedin_password)
                        password_filled = True
                        break
                except Exception:
                    continue
            if not (email_filled and password_filled):
                self._take_screenshot("linkedin_login_fields_not_found")
                return False
            self._jitter()
            clicked = False
            for s in submit_selectors:
                try:
                    loc = self.page.locator(s).first
                    if loc.is_visible(timeout=3000):
                        loc.click()
                        clicked = True
                        break
                except Exception:
                    continue
            if not clicked:
                self._take_screenshot("linkedin_login_submit_not_found")
                return False
            self.page.wait_for_timeout(5000)
            self.page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded", timeout=45000)
            if "linkedin.com/feed" in self.page.url:
                self._persist_storage_state()
                return True
            # Retry once if redirected through /checkpoint/challenge then returns feed.
            self.page.wait_for_timeout(5000)
            self.page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded", timeout=45000)
            if "linkedin.com/feed" in self.page.url:
                self._persist_storage_state()
                return True
            blocked_markers = [
                "checkpoint",
                "challenge",
                "captcha",
                "security verification",
                "two-step verification",
            ]
            page_state = f"{self.page.url} {self.page.title()}".lower()
            if any(m in page_state for m in blocked_markers):
                self._take_screenshot("linkedin_login_challenge_blocked")
            return False
        except Exception:
            self._take_screenshot("linkedin_login_error")
            return False

    def _persist_storage_state(self):
        try:
            if self.context and not self._persistent_mode:
                self.context.storage_state(path=str(self.storage_state_file))
        except Exception:
            pass

    def _click_first_visible(self, selectors, timeout_ms=4000):
        for selector in selectors:
            try:
                loc = self.page.locator(selector)
                count = min(loc.count(), 8)
                for i in range(count):
                    cand = loc.nth(i)
                    if cand.is_visible(timeout=timeout_ms):
                        try:
                            cand.click(timeout=timeout_ms)
                        except Exception:
                            cand.click(force=True, timeout=timeout_ms)
                        self._jitter()
                        return True
            except Exception:
                continue
        return False

    def _fill_editor(self, content):
        editor_selectors = [
            'div[role="dialog"] div[contenteditable="true"][role="textbox"]',
            'div[role="dialog"] div[contenteditable="true"]',
            'div[role="textbox"][contenteditable="true"]',
            'div.ql-editor[contenteditable="true"]',
            'div[data-placeholder*="talk"][contenteditable="true"]',
            'div[data-placeholder*="share"][contenteditable="true"]',
            'div[contenteditable="true"][data-placeholder*="talk"]',
            'div[contenteditable="true"]',
            'textarea',
        ]
        for selector in editor_selectors:
            try:
                loc = self.page.locator(selector).first
                if loc.is_visible(timeout=4000):
                    loc.click()
                    self.page.keyboard.press("Control+A")
                    self.page.keyboard.type(content, delay=18)
                    self._jitter(0.8, 1.6)
                    return True
            except Exception:
                continue
        # Last resort: focus active dialog and type.
        try:
            self.page.keyboard.press("Tab")
            self._jitter(0.2, 0.4)
            self.page.keyboard.type(content, delay=18)
            self._jitter(0.8, 1.4)
            return True
        except Exception:
            pass
        return False

    def post_linkedin(self, content):
        print(f"[{self._ts()}] LinkedIn posting...")
        try:
            if not self.ensure_linkedin_ready():
                self._take_screenshot("linkedin_not_ready")
                return False

            # Direct composer fallback path for newer LinkedIn UIs.
            try:
                self.page.goto(
                    "https://www.linkedin.com/feed/?shareActive=true",
                    wait_until="domcontentloaded",
                    timeout=30000,
                )
                self._jitter(0.8, 1.4)
            except Exception:
                pass

            start_post_selectors = [
                'button:has-text("Start a post")',
                'button[aria-label*="Start a post"]',
                'div[aria-label*="Start a post"]',
                'div[role="button"]:has-text("Start a post")',
                'text=Start a post',
                'div.share-box-feed-entry__trigger',
                'button.share-box-feed-entry__trigger',
                'button:has-text("Create post")',
                'button[aria-label*="Create a post"]',
            ]
            clicked_start = self._click_first_visible(start_post_selectors)

            if not clicked_start:
                # Composer may already be open from shareActive URL.
                pass

            if not self._fill_editor(content):
                self._take_screenshot("linkedin_editor_not_found")
                return False

            post_btn_selectors = [
                'button:has-text("Post")',
                'button[aria-label="Post"]',
                '[aria-label="Post"]',
                '[aria-label*="Post"]',
                'div[role="button"]:has-text("Post")',
                'button.share-actions__primary-action',
                'button:has-text("Share")',
            ]
            if not self._click_first_visible(post_btn_selectors):
                self._take_screenshot("linkedin_post_button_not_found")
                return False

            self.page.wait_for_timeout(2500)
            print(f"[{self._ts()}] LinkedIn post success")
            return True
        except Exception:
            self._take_screenshot("linkedin_post_error")
            return False

    def post_facebook(self, content):
        try:
            self.page.goto("https://www.facebook.com/", wait_until="domcontentloaded", timeout=30000)
            self._jitter()
            if "login" in self.page.url:
                return False
            self.page.locator('[aria-label*="What\'s on your mind"]').first.click()
            self._jitter()
            self.page.keyboard.type(content, delay=20)
            self._jitter()
            self.page.locator('button:has-text("Post")').first.click()
            self.page.wait_for_timeout(2500)
            return True
        except Exception:
            self._take_screenshot("facebook_post_error")
            return False
