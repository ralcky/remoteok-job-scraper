"""
Data export functions for CSV and JSON formats
"""

import pandas as pd
import json
import logging
from typing import List, Dict
from pathlib import Path

logger = logging.getLogger("RemoteOKScraper")


def deduplicate_jobs(jobs: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """
    Remove duplicate jobs based on job_url.
    
    Args:
        jobs: List of job dictionaries
        
    Returns:
        list: Deduplicated job list
    """
    seen_urls = set()
    unique_jobs = []
    
    for job in jobs:
        url = job.get('job_url')
        
        if url and url != "N/A" and url not in seen_urls:
            seen_urls.add(url)
            unique_jobs.append(job)
        else:
            logger.debug(f"Skipping duplicate job: {job.get('job_title', 'Unknown')}")
    
    logger.info(f"Deduplication: {len(jobs)} total -> {len(unique_jobs)} unique jobs")
    
    return unique_jobs


def export_to_csv(jobs: List[Dict[str, str]], output_path: str = "output/remoteok_tech_jobs.csv") -> bool:
    """
    Export jobs to clean UTF-8 CSV file.
    
    Args:
        jobs: List of job dictionaries
        output_path: Path to output CSV file
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Ensure output directory exists
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Create DataFrame with specific column order
        df = pd.DataFrame(jobs, columns=[
            'job_title',
            'company_name',
            'location',
            'tags',
            'date_posted',
            'job_type',
            'salary',
            'job_url',
            'logo_url'
        ])
        
      # Export to CSV (UTF-8 with BOM for Excel compatibility)
df.to_csv(
    output_path,
    index=False,
    encoding='utf-8-sig',  # UTF-8 with BOM - Excel-friendly
    lineterminator='\n'  # Unix-style line endings
)
        
        logger.info(f"✅ CSV exported successfully: {output_path}")
        logger.info(f"   Total rows: {len(df)}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error exporting CSV: {str(e)}")
        return False


def export_to_json(jobs: List[Dict[str, str]], output_path: str = "output/remoteok_tech_jobs.json") -> bool:
    """
    Export jobs to JSON file (array format).
    
    Args:
        jobs: List of job dictionaries
        output_path: Path to output JSON file
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Ensure output directory exists
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Write JSON with pretty formatting
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(jobs, f, indent=2, ensure_ascii=False)
        
        logger.info(f"✅ JSON exported successfully: {output_path}")
        logger.info(f"   Total jobs: {len(jobs)}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error exporting JSON: {str(e)}")
        return False


def export_jobs(jobs: List[Dict[str, str]], 
                csv_path: str = "output/remoteok_tech_jobs.csv",
                json_path: str = "output/remoteok_tech_jobs.json") -> Dict[str, bool]:
    """
    Main export function - deduplicates and exports to both CSV and JSON.
    
    Args:
        jobs: List of job dictionaries
        csv_path: Path to output CSV file
        json_path: Path to output JSON file
        
    Returns:
        dict: Status of each export operation
    """
    logger.info(f"Starting export process for {len(jobs)} jobs...")
    
    # Deduplicate first
    unique_jobs = deduplicate_jobs(jobs)
    
    if not unique_jobs:
        logger.warning("No jobs to export after deduplication")
        return {'csv': False, 'json': False}
    
    # Export to both formats
    results = {
        'csv': export_to_csv(unique_jobs, csv_path),
        'json': export_to_json(unique_jobs, json_path)
    }
    
    logger.info("Export process complete")
    
    return results