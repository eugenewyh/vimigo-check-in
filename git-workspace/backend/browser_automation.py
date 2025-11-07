"""Browser automation module for Vimigo check-in using Playwright."""
import asyncio
from typing import Dict, Optional, Any
from datetime import datetime
from playwright.async_api import async_playwright, Browser, BrowserContext, Page, Playwright, TimeoutError
import logging

from location_spoofer import location_spoofer

logger = logging.getLogger(__name__)


class VimigoBrowserAutomation:
    """Automates Vimigo check-in using headless Chrome browser."""

    def __init__(self, email: str = None, password: str = None, headless: bool = True):
        """
        Initialize browser automation.

        Args:
            email: Vimigo account email
            password: Vimigo account password
            headless: Run browser in headless mode (default: True)
        """
        self.email = email
        self.password = password
        self.headless = headless
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.is_logged_in = False

    async def start_browser(self):
        """Start the browser and create a new context with geolocation spoofing."""
        try:
            # Start Playwright
            self.playwright = await async_playwright().start()

            # Launch Chrome browser
            self.browser = await self.playwright.chromium.launch(
                headless=self.headless,
                args=[
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                ]
            )

            # Get spoofed location
            location = location_spoofer.get_spoofed_location()

            # Create browser context with geolocation permissions and spoofed location
            self.context = await self.browser.new_context(
                geolocation={
                    "latitude": location["latitude"],
                    "longitude": location["longitude"]
                },
                permissions=["geolocation"],
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            )

            # Create new page
            self.page = await self.context.new_page()

            logger.info(f"Browser started with spoofed location: {location}")
            return True

        except Exception as e:
            logger.error(f"Failed to start browser: {str(e)}")
            raise Exception(f"Browser initialization failed: {str(e)}")

    async def login(self, email: str = None, password: str = None) -> Dict[str, Any]:
        """
        Login to Vimigo using the web interface.

        Args:
            email: Vimigo email (optional, uses instance email if not provided)
            password: Vimigo password (optional, uses instance password if not provided)

        Returns:
            Dictionary with login result
        """
        login_email = email or self.email
        login_password = password or self.password

        if not login_email or not login_password:
            raise Exception("Email and password are required for login")

        try:
            # Start browser if not already started
            if not self.browser:
                await self.start_browser()

            logger.info("Navigating to Vimigo login page...")

            # Navigate to login page
            from config import settings
            await self.page.goto(settings.vimigo_login_url, wait_until="networkidle")

            # Wait for login form to be visible
            await self.page.wait_for_selector("#email", timeout=10000)

            logger.info("Filling login credentials...")

            # Fill email
            await self.page.fill("#email", login_email)

            # Fill password
            await self.page.fill("#password", login_password)

            logger.info("Submitting login form...")

            # Click login button
            await self.page.click("#login-btn")

            # Wait for navigation after login
            try:
                # Wait for URL to change from login page (more flexible)
                await self.page.wait_for_url(lambda url: "dashboard" in url or "login" not in url, timeout=20000)

                # Additional check: verify we're actually on dashboard
                current_url = self.page.url
                logger.info(f"Current URL after login: {current_url}")

                if "dashboard" in current_url:
                    self.is_logged_in = True
                    logger.info("Login successful!")

                    return {
                        "success": True,
                        "message": "Login successful",
                        "timestamp": datetime.now().isoformat()
                    }
                else:
                    # Still on login page or error
                    error_msg = await self._get_error_message()
                    raise Exception(error_msg or "Did not navigate to dashboard")

            except Exception as e:
                # Check if there's an error message on the page
                error_msg = await self._get_error_message()
                logger.error(f"Login failed: {error_msg or str(e)}")

                return {
                    "success": False,
                    "message": f"Login failed: {error_msg or 'Invalid credentials or timeout'}",
                    "timestamp": datetime.now().isoformat()
                }

        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            raise Exception(f"Login failed: {str(e)}")

    async def check_in(self, latitude: float = None, longitude: float = None) -> Dict[str, Any]:
        """
        Perform check-in on Vimigo using browser automation.

        Args:
            latitude: Custom latitude (uses fixed location if not provided)
            longitude: Custom longitude (uses fixed location if not provided)

        Returns:
            Dictionary with check-in result
        """
        if not self.is_logged_in:
            raise Exception("Not logged in. Please login first.")

        try:
            # Update location if custom coordinates provided
            if latitude is not None and longitude is not None:
                await self._update_geolocation(latitude, longitude)
                location = {"latitude": latitude, "longitude": longitude}
            else:
                location = location_spoofer.get_spoofed_location()

            logger.info(f"Performing check-in with location: {location}")

            # Navigate straight to the vimiCheck-in timeSheet page
            from config import settings
            logger.info("Navigating directly to timeSheet page after login...")
            await self.page.goto(settings.vimigo_timesheet_url, wait_until="networkidle")
            logger.info(f"Now on timeSheet page: {settings.vimigo_timesheet_url}")

            # Wait for and click the Add Check-in button on the timeSheet page
            add_check_in_selectors = [
                "button:has-text('Add Check-in')",
                "button:has-text('Add check-in')",
                "button:has-text('Add Check-In')",
                "text=Add Check-in",
                "a:has-text('Add Check-in')",
                "[data-testid='add-check-in-button']"
            ]

            try:
                await self._click_first_visible(add_check_in_selectors, description="Add Check-in button", timeout=6000)
            except Exception as e:
                await self.page.screenshot(path="checkin_page_debug.png")
                raise Exception(f"Could not find Add Check-in button. Screenshot saved to checkin_page_debug.png ({e})")

            # Wait for navigation to the timeLog page where the actual check-in button lives
            try:
                await self.page.wait_for_url(lambda url: "attendance/timeLog" in url, timeout=10000)
                logger.info("Detected navigation to timeLog page after Add Check-in")
            except Exception as nav_error:
                logger.warning(f"Did not detect automatic navigation to timeLog: {nav_error}. Navigating manually...")
                await self.page.goto(settings.vimigo_timelog_url, wait_until="networkidle")

            logger.info(f"Ready to click final check-in button on {self.page.url}")

            # Wait for and click the actual check-in button on timeLog
            # Include legacy fallbacks just in case
            check_in_selectors = [
                "button:has-text('Check In')",
                "button:has-text('Check in')",
                "button:has-text('CHECK IN')",
                "text=Check In",
                "[data-action='checkin']",
                "[data-action='check-in']",
                ".checkin-button",
                ".check-in-button",
                "#checkin-btn",
                "#check-in-btn",
                "button.btn-checkin",
                "input#update-location-btn",
                "input[type='submit'][value='Check In']",
                "input.btn.btn-secondary[value='Check In']",
                "input[value='Check In']",
                "button:has-text('Clock In')",
                "button:has-text('Punch In')",
                "button:has-text('Start')",
                "button:has-text('check in')",
                "button:has-text('clock in')",
                "button[type='button']:has-text('In')",
                ".btn-primary:has-text('In')",
                ".btn-success:has-text('In')"
            ]

            try:
                await self._click_first_visible(check_in_selectors, description="Check In button", timeout=5000)
            except Exception as first_error:
                logger.warning(f"First attempt to click Check In button failed: {first_error}. Retrying after refreshing timeLog page.")
                await self.page.goto(settings.vimigo_timelog_url, wait_until="networkidle")
                try:
                    await self._click_first_visible(check_in_selectors, description="Check In button (retry)", timeout=5000)
                except Exception as retry_error:
                    await self.page.screenshot(path="checkin_page_debug.png")
                    raise Exception(f"Could not find final Check In button on timeLog page after retry. Screenshot saved to checkin_page_debug.png ({retry_error})")

            # Wait for success confirmation
            # This might be a toast message, modal, or page change
            await asyncio.sleep(2)  # Give it time to process

            # Check for success message
            success = await self._check_success_message()

            if success:
                logger.info("Check-in successful!")
                return {
                    "success": True,
                    "message": "Check-in successful",
                    "location": location,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "success": False,
                    "message": "Check-in may have failed - please verify in Vimigo",
                    "location": location,
                    "timestamp": datetime.now().isoformat()
                }

        except Exception as e:
            logger.error(f"Check-in error: {str(e)}")
            # Take screenshot for debugging
            if self.page:
                await self.page.screenshot(path="checkin_error.png")
            raise Exception(f"Check-in failed: {str(e)}")

    async def check_out(self, latitude: float = None, longitude: float = None) -> Dict[str, Any]:
        """
        Perform check-out on Vimigo using browser automation.

        Args:
            latitude: Custom latitude (uses fixed location if not provided)
            longitude: Custom longitude (uses fixed location if not provided)

        Returns:
            Dictionary with check-out result
        """
        if not self.is_logged_in:
            raise Exception("Not logged in. Please login first.")

        try:
            # Update location if custom coordinates provided
            if latitude is not None and longitude is not None:
                await self._update_geolocation(latitude, longitude)
                location = {"latitude": latitude, "longitude": longitude}
            else:
                location = location_spoofer.get_spoofed_location()

            logger.info(f"Performing check-out with location: {location}")

            # Navigate to attendance page if not already there
            from config import settings
            # Try timeLog page first
            await self.page.goto(settings.vimigo_timelog_url, wait_until="networkidle")
            logger.info(f"Navigated to timeLog page: {settings.vimigo_timelog_url}")

            # Wait for and click the check-out button
            check_out_selectors = [
                "button:has-text('Check Out')",
                "button:has-text('Clock Out')",
                "button:has-text('Punch Out')",
                "button:has-text('End')",
                "button:has-text('check out')",
                "button:has-text('clock out')",
                "[data-action='checkout']",
                "[data-action='check-out']",
                ".checkout-button",
                ".check-out-button",
                "#checkout-btn",
                "#check-out-btn",
                "button.btn-checkout",
                "button[type='button']:has-text('Out')",
                ".btn-danger:has-text('Out')",
                ".btn-warning:has-text('Out')"
            ]

            clicked = False
            for selector in check_out_selectors:
                try:
                    await self.page.wait_for_selector(selector, timeout=3000)
                    await self.page.click(selector)
                    clicked = True
                    logger.info(f"Clicked check-out button: {selector}")
                    break
                except:
                    continue

            if not clicked:
                await self.page.screenshot(path="checkout_page_debug.png")
                raise Exception("Could not find check-out button. Screenshot saved to checkout_page_debug.png")

            # Wait for confirmation
            await asyncio.sleep(2)

            # Check for success message
            success = await self._check_success_message()

            if success:
                logger.info("Check-out successful!")
                return {
                    "success": True,
                    "message": "Check-out successful",
                    "location": location,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "success": False,
                    "message": "Check-out may have failed - please verify in Vimigo",
                    "location": location,
                    "timestamp": datetime.now().isoformat()
                }

        except Exception as e:
            logger.error(f"Check-out error: {str(e)}")
            if self.page:
                await self.page.screenshot(path="checkout_error.png")
            raise Exception(f"Check-out failed: {str(e)}")

    async def _update_geolocation(self, latitude: float, longitude: float):
        """Update the browser's geolocation."""
        if self.context:
            await self.context.set_geolocation({
                "latitude": latitude,
                "longitude": longitude
            })
            logger.info(f"Updated geolocation to: {latitude}, {longitude}")

    async def _get_error_message(self) -> Optional[str]:
        """Try to extract error message from the page."""
        try:
            # Common error message selectors
            error_selectors = [
                ".alert-danger",
                ".error-message",
                ".text-danger",
                "[role='alert']",
                ".invalid-feedback"
            ]

            for selector in error_selectors:
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        text = await element.inner_text()
                        if text.strip():
                            return text.strip()
                except:
                    continue

            return None

        except:
            return None

    async def _check_success_message(self) -> bool:
        """Check if there's a success message on the page."""
        try:
            # Common success message indicators
            success_selectors = [
                ".alert-success",
                ".success-message",
                ".text-success",
                "text=/success/i",
                "text=/checked in/i",
                "text=/checked out/i"
            ]

            for selector in success_selectors:
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        return True
                except:
                    continue

            # If no explicit success message, assume success if no error
            error = await self._get_error_message()
            return error is None

        except:
            return False

    async def get_status(self) -> Dict[str, Any]:
        """Get current session status."""
        return {
            "browser_running": self.browser is not None,
            "logged_in": self.is_logged_in,
            "email": self.email,
            "headless": self.headless,
            "current_location": location_spoofer.get_spoofed_location()
        }

    async def close(self):
        """Close the browser and cleanup."""
        try:
            if self.page:
                await self.page.close()
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()

            self.is_logged_in = False
            logger.info("Browser closed successfully")

        except Exception as e:
            logger.error(f"Error closing browser: {str(e)}")

    async def take_screenshot(self, filename: str = "screenshot.png") -> str:
        """Take a screenshot of the current page."""
        if not self.page:
            raise Exception("Browser not started")

        await self.page.screenshot(path=filename)
        logger.info(f"Screenshot saved to: {filename}")
        return filename

    def __del__(self):
        """Cleanup when object is destroyed."""
        try:
            loop = asyncio.get_event_loop()
            if self.browser and loop.is_running():
                loop.create_task(self.close())
        except Exception:
            pass

    async def _click_first_visible(self, selectors, *, timeout: int = 4000, description: str = "element"):
        """
        Click the first selector that becomes visible.

        Args:
            selectors: Iterable of selectors to try.
            timeout: Timeout per selector in milliseconds.
            description: Human readable description for logging and errors.

        Returns:
            The selector string that was successfully clicked.

        Raises:
            Exception: If none of the selectors can be clicked.
        """
        last_error: Optional[Exception] = None

        for selector in selectors:
            locator = self.page.locator(selector).first
            try:
                await locator.wait_for(state="visible", timeout=timeout)
                await locator.click(timeout=timeout)
                logger.info(f"Clicked {description} using selector: {selector}")
                return selector
            except TimeoutError as e:
                last_error = e
            except Exception as e:
                last_error = e
                logger.debug(f"Failed to click {description} with selector {selector}: {e}")

        raise Exception(f"Unable to locate {description}. Last error: {last_error}")
