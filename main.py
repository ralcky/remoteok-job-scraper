"""
Main entry point for RemoteOK job scraper
CLI interface and orchestration
"""

import asyncio
import argparse
from pathlib import Path
from utils import setup_logging
from scraper import scrape_remoteok
from exporter import export_jobs


def print_banner():
    """Print startup banner."""
    print("=" * 70)
    print("🚀 RemoteOK Tech Jobs Scraper")
    print("   Portfolio Project - Professional Web Scraping")
    print("=" * 70)
    print()


def print_summary(jobs_count: int, export_results: dict):
    """
    Print final summary statistics.
    
    Args:
        jobs_count: Total number of jobs scraped
        export_results: Dictionary with export status
    """
    print()
    print("=" * 70)
    print("✅ SCRAPING COMPLETE")
    print("=" * 70)
    print(f"📊 Total jobs collected: {jobs_count}")
    print(f"💾 CSV Export: {'✅ Success' if export_results.get('csv') else '❌ Failed'}")
    print(f"💾 JSON Export: {'✅ Success' if export_results.get('json') else '❌ Failed'}")
    print("=" * 70)
    print()
    
    if jobs_count > 0:
        print("📁 Output files:")
        print("   - output/remoteok_tech_jobs.csv")
        print("   - output/remoteok_tech_jobs.json")
        print()


async def main(url: str, csv_output: str, json_output: str):
    """
    Main async orchestration function.
    
    Args:
        url: RemoteOK URL to scrape
        csv_output: Path to CSV output file
        json_output: Path to JSON output file
    """
    # Setup logging
    logger = setup_logging()
    
    print_banner()
    
    logger.info("Starting RemoteOK scraper...")
    logger.info(f"Target URL: {url}")
    
    # Run scraper
    jobs = await scrape_remoteok(url)
    
    # Export results
    if jobs:
        logger.info(f"Exporting {len(jobs)} jobs...")
        export_results = export_jobs(jobs, csv_output, json_output)
    else:
        logger.warning("No jobs scraped - nothing to export")
        export_results = {'csv': False, 'json': False}
    
    # Print summary
    print_summary(len(jobs), export_results)
    
    logger.info("Scraper finished")


def cli():
    """Command-line interface setup."""
    parser = argparse.ArgumentParser(
        description='RemoteOK Tech Jobs Scraper - Extract remote job listings',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py
  python main.py --url https://remoteok.com
  python main.py --csv-output custom_jobs.csv --json-output custom_jobs.json
        """
    )
    
    parser.add_argument(
        '--url',
        type=str,
        default='https://remoteok.com',
        help='RemoteOK URL to scrape (default: https://remoteok.com)'
    )
    
    parser.add_argument(
        '--csv-output',
        type=str,
        default='output/remoteok_tech_jobs.csv',
        help='Path to CSV output file (default: output/remoteok_tech_jobs.csv)'
    )
    
    parser.add_argument(
        '--json-output',
        type=str,
        default='output/remoteok_tech_jobs.json',
        help='Path to JSON output file (default: output/remoteok_tech_jobs.json)'
    )
    
    args = parser.parse_args()
    
    # Ensure output directories exist
    Path(args.csv_output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.json_output).parent.mkdir(parents=True, exist_ok=True)
    
    # Run main async function
    asyncio.run(main(args.url, args.csv_output, args.json_output))


if __name__ == "__main__":
    cli()