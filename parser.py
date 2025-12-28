"""
HTML parsing and data extraction functions
"""

from playwright.async_api import Page, ElementHandle
from typing import Dict, Optional, List
from normalizer import clean_text, clean_salary, clean_tags, normalize_date
import logging

logger = logging.getLogger("RemoteOKScraper")


async def extract_job_data(job_element: ElementHandle) -> Optional[Dict[str, str]]:
    """
    Extract all fields from a single job listing element.
    
    Args:
        job_element: Playwright ElementHandle for a job row
        
    Returns:
        dict: Job data with all fields, or None if extraction fails
    """
    try:
        # Job Title
        try:
            title_elem = await job_element.query_selector('h2[itemprop="title"]')
            title = await title_elem.inner_text() if title_elem else None
            title = clean_text(title)
        except:
            title = "N/A"
        
        # Company Name
        try:
            company_elem = await job_element.query_selector('h3[itemprop="name"]')
            company = await company_elem.inner_text() if company_elem else None
            company = clean_text(company)
        except:
            company = "N/A"
        
        # Location
        try:
            location_elem = await job_element.query_selector('.location')
            location = await location_elem.inner_text() if location_elem else None
            location = clean_text(location) if location else "Remote"
        except:
            location = "Remote"
        
        # Tags/Skills
        try:
            tag_elements = await job_element.query_selector_all('.tag')
            tags_list = []
            for tag_elem in tag_elements:
                tag_text = await tag_elem.inner_text()
                if tag_text and tag_text.strip():
                    tags_list.append(tag_text.strip())
            tags = ", ".join(tags_list) if tags_list else "N/A"
            tags = clean_tags(tags)
        except:
            tags = "N/A"
        
        # Date Posted
        try:
            date_elem = await job_element.query_selector('.time')
            date_posted = await date_elem.inner_text() if date_elem else None
            date_posted = normalize_date(date_posted) if date_posted else "N/A"
        except:
            date_posted = "N/A"
        
        # Job Type (looking for full-time/contract indicators)
        try:
            # RemoteOK doesn't always have explicit job_type, check tags
            job_type = "Full-time"  # Default assumption for remote jobs
            if tags and tags != "N/A":
                tags_lower = tags.lower()
                if "contract" in tags_lower or "freelance" in tags_lower:
                    job_type = "Contract"
                elif "part-time" in tags_lower or "part time" in tags_lower:
                    job_type = "Part-time"
        except:
            job_type = "Full-time"
        
        # Salary
        try:
            salary_elem = await job_element.query_selector('.salary')
            salary = await salary_elem.inner_text() if salary_elem else None
            salary = clean_salary(salary)
        except:
            salary = "N/A"
        
        # Job URL
        try:
            job_url = await job_element.get_attribute('data-url')
            if job_url:
                job_url = f"https://remoteok.com{job_url}"
            else:
                job_url = "N/A"
        except:
            job_url = "N/A"
        
        # Company Logo URL
        try:
            logo_elem = await job_element.query_selector('img.logo')
            logo_url = await logo_elem.get_attribute('src') if logo_elem else None
            logo_url = clean_text(logo_url)
        except:
            logo_url = "N/A"
        
        # Only return job if we got critical fields
        if title == "N/A" or company == "N/A" or job_url == "N/A":
            logger.warning("Skipping job with missing critical fields")
            return None
        
        return {
            'job_title': title,
            'company_name': company,
            'location': location,
            'tags': tags,
            'date_posted': date_posted,
            'job_type': job_type,
            'salary': salary,
            'job_url': job_url,
            'logo_url': logo_url
        }
    
    except Exception as e:
        logger.error(f"Error extracting job data: {str(e)}")
        return None


async def get_all_jobs(page: Page) -> List[Dict[str, str]]:
    """
    Extract all job listings from the current page.
    
    Args:
        page: Playwright Page object
        
    Returns:
        list: List of job dictionaries
    """
    jobs = []
    
    try:
        # Find all job rows (excluding placeholders)
        job_elements = await page.query_selector_all('tr.job')
        
        logger.info(f"Found {len(job_elements)} job elements on page")
        
        for idx, job_elem in enumerate(job_elements, 1):
            # Check if it's a real job (not a placeholder)
            class_attr = await job_elem.get_attribute('class')
            if 'placeholder' in class_attr:
                continue
            
            job_data = await extract_job_data(job_elem)
            
            if job_data:
                jobs.append(job_data)
                logger.info(f"Extracted job {idx}: {job_data['job_title'][:50]}...")
        
        logger.info(f"Successfully extracted {len(jobs)} jobs")
        
    except Exception as e:
        logger.error(f"Error getting jobs from page: {str(e)}")
    
    return jobs