"""
Playwright-based web scraper for RemoteOK
"""

from playwright.async_api import async_playwright, Browser, Page
from typing import List, Dict
import asyncio
import logging
from utils import get_random_user_agent, get_random_delay

logger = logging.getLogger("RemoteOKScraper")


async def create_browser_context(playwright):
    """
    Create a stealth browser context with anti-detection measures.
    
    Args:
        playwright: Playwright instance
        
    Returns:
        Browser: Configured browser instance
    """
    browser = await playwright.chromium.launch(
        headless=True,
        args=[
            '--disable-blink-features=AutomationControlled',
            '--no-sandbox',
            '--disable-setuid-sandbox'
        ]
    )
    
    return browser


async def setup_page(browser: Browser) -> Page:
    """
    Create and configure a new page with stealth settings.
    
    Args:
        browser: Browser instance
        
    Returns:
        Page: Configured page instance
    """
    context = await browser.new_context(
        user_agent=get_random_user_agent(),
        viewport={'width': 1920, 'height': 1080},
        locale='en-US',
        timezone_id='America/New_York'
    )
    
    page = await context.new_page()
    
    # Add extra headers for realism
    await page.set_extra_http_headers({
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Referer': 'https://remoteok.com/'
    })
    
    return page


async def scroll_to_load_all_jobs(page: Page) -> None:
    """
    Simulate scrolling to trigger lazy-loaded content.
    RemoteOK may load jobs progressively as user scrolls.
    
    Args:
        page: Playwright Page object
    """
    logger.info("Starting scroll simulation to load all jobs...")
    
    try:
        # Get initial height
        previous_height = await page.evaluate('document.body.scrollHeight')
        
        scroll_attempts = 0
        max_scrolls = 10  # Prevent infinite loop
        
        while scroll_attempts < max_scrolls:
            # Scroll to bottom
            await page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            
            # Random human-like delay
            delay = get_random_delay(2.0, 4.0)
            logger.info(f"Scroll {scroll_attempts + 1}: waiting {delay:.1f}s for content to load...")
            await asyncio.sleep(delay)
            
            # Check new height
            new_height = await page.evaluate('document.body.scrollHeight')
            
            # If height didn't change, we've loaded everything
            if new_height == previous_height:
                logger.info("No more content loading - all jobs loaded")
                break
            
            previous_height = new_height
            scroll_attempts += 1
        
        # Scroll back to top for clean extraction
        await page.evaluate('window.scrollTo(0, 0)')
        await asyncio.sleep(1)
        
        logger.info(f"Scroll complete after {scroll_attempts + 1} attempts")
        
    except Exception as e:
        logger.error(f"Error during scrolling: {str(e)}")


async def scrape_remoteok(url: str = "https://remoteok.com") -> List[Dict[str, str]]:
    """
    Main scraping function - orchestrates the entire scrape process.
    
    Args:
        url: RemoteOK URL to scrape
        
    Returns:
        list: List of job dictionaries
    """
    jobs = []
    
    async with async_playwright() as playwright:
        browser = None
        
        try:
            logger.info(f"Starting scraper for: {url}")
            
            # Create browser
            browser = await create_browser_context(playwright)
            
            # Setup page
            page = await setup_page(browser)
            
            # Navigate to RemoteOK
            logger.info("Navigating to RemoteOK...")
            await page.goto(url, wait_until='networkidle', timeout=30000)
            
            # Initial wait for page to stabilize
            logger.info("Waiting for initial page load...")
            await asyncio.sleep(3)
            
            # Wait for job listings to appear
            try:
                await page.wait_for_selector('tr.job', timeout=15000)
                logger.info("Job listings detected on page")
            except:
                logger.error("No job listings found - page may have changed structure")
                return jobs
            
            # Scroll to load all jobs
            await scroll_to_load_all_jobs(page)
            
            # Import parser here to avoid circular imports
            from parser import get_all_jobs
            
            # Extract all jobs
            logger.info("Extracting job data...")
            jobs = await get_all_jobs(page)
            
            logger.info(f"Scraping complete - collected {len(jobs)} jobs")
            
        except Exception as e:
            logger.error(f"Scraping error: {str(e)}")
            
        finally:
            if browser:
                await browser.close()
                logger.info("Browser closed")
    
    return jobs