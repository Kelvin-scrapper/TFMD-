#!/usr/bin/env python3
"""
TFMD Orchestrator - Taiwan Fund Management Data Pipeline
Coordinates the complete workflow: Download -> Extract -> Process -> Output

This script runs the full pipeline:
1. Downloads latest BLF reports using main.py
2. Processes PDFs and extracts data using map.py
3. Generates structured CSV output

Usage:
    python orchestrator.py [options]
"""

import os
import sys
import subprocess
import argparse
import shutil
from datetime import datetime
from pathlib import Path

def print_banner():
    """Print the orchestrator banner."""
    print("=" * 60)
    print("TFMD Orchestrator - Taiwan Fund Management Data Pipeline")
    print("=" * 60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

def check_dependencies():
    """Check if required dependencies are installed."""
    print("Checking dependencies...")
    
    required_modules = [
        'undetected_chromedriver',
        'selenium', 
        'requests',
        'fitz'  # PyMuPDF
    ]
    
    missing = []
    for module in required_modules:
        try:
            __import__(module)
            print(f"  ✓ {module}")
        except ImportError:
            missing.append(module)
            print(f"  ✗ {module}")
    
    if missing:
        print(f"\n❌ Missing dependencies: {', '.join(missing)}")
        print("Install with: pip install -r requirements.txt")
        return False
    
    print("✓ All dependencies satisfied")
    return True

def run_downloader(headless=True, download_dir="blf_reports"):
    """Run the BLF report downloader."""
    print("\nSTEP 1: Downloading BLF Reports")
    print("-" * 40)
    
    # Import and run main.py functionality
    try:
        # Modify the import path if needed
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from main import BLFReportDownloader
        
        # Configure downloader
        downloader = BLFReportDownloader(
            download_dir=download_dir,
            headless=headless
        )
        
        print(f"Download directory: {os.path.abspath(download_dir)}")
        print(f"Headless mode: {'Enabled' if headless else 'Disabled'}")
        print()
        
        # Run download process
        results = downloader.download_latest_reports()
        
        # Print summary
        downloader.print_summary(results)
        
        # Check results
        if "error" in results:
            print(f"❌ Download failed: {results['error']}")
            return False
        
        successful_downloads = sum(1 for r in results.values() if r.get('status') == 'success')
        total_expected = 3  # Three fund types
        
        if successful_downloads < total_expected:
            print(f"⚠️  Warning: Only {successful_downloads}/{total_expected} reports downloaded")
        else:
            print(f"✅ Successfully downloaded all {successful_downloads} reports")
        
        return successful_downloads > 0
        
    except Exception as e:
        print(f"❌ Error running downloader: {e}")
        return False

def run_processor(source_dir="blf_reports"):
    """Run the PDF processor to extract data."""
    print("\nSTEP 2: Processing PDF Reports") 
    print("-" * 40)
    
    try:
        # Import and run map.py functionality
        from map import main as map_main
        
        # Check if download directory exists and has PDFs
        if not os.path.exists(source_dir):
            print(f"❌ Download directory '{source_dir}' not found")
            return False
        
        pdf_files = [f for f in os.listdir(source_dir) if f.lower().endswith('.pdf')]
        if not pdf_files:
            print(f"❌ No PDF files found in '{source_dir}'")
            return False
        
        print(f"Processing directory: {os.path.abspath(source_dir)}")
        print(f"Found {len(pdf_files)} PDF files:")
        for pdf_file in pdf_files:
            print(f"  - {pdf_file}")
        print()
        
        # Temporarily change working directory for map.py processing
        original_cwd = os.getcwd()
        os.chdir(source_dir)
        
        # Mock input for map.py (uses current directory)
        import io
        sys.stdin = io.StringIO("\n")  # Empty input = use current directory
        
        # Run the processor
        try:
            map_main()
            print("✅ PDF processing completed successfully")
            return True
        except Exception as e:
            print(f"❌ Error during PDF processing: {e}")
            return False
        finally:
            # Restore original state
            os.chdir(original_cwd)
            sys.stdin = sys.__stdin__
            
    except Exception as e:
        print(f"❌ Error importing processor: {e}")
        return False

def cleanup_old_files(directory, keep_days=7):
    """Clean up old files older than keep_days."""
    print(f"\nCleaning up files older than {keep_days} days...")
    
    if not os.path.exists(directory):
        return
    
    cutoff_time = datetime.now().timestamp() - (keep_days * 24 * 60 * 60)
    cleaned_count = 0
    
    for filename in os.listdir(directory):
        filepath = os.path.join(directory, filename)
        if os.path.isfile(filepath) and os.path.getmtime(filepath) < cutoff_time:
            try:
                os.remove(filepath)
                cleaned_count += 1
                print(f"  Removed: {filename}")
            except Exception as e:
                print(f"  Warning: Could not remove {filename}: {e}")
    
    if cleaned_count == 0:
        print("  No old files to clean up")
    else:
        print(f"  Cleaned up {cleaned_count} old files")

def main():
    """Main orchestrator function."""
    parser = argparse.ArgumentParser(
        description="TFMD Orchestrator - Complete BLF data pipeline"
    )
    parser.add_argument(
        "--headless", 
        action="store_true", 
        default=True,
        help="Run browser in headless mode (default: headless)"
    )
    parser.add_argument(
        "--download-dir", 
        default="blf_reports",
        help="Directory for downloaded files (default: blf_reports)"
    )
    parser.add_argument(
        "--skip-download", 
        action="store_true",
        help="Skip download step, only process existing files"
    )
    parser.add_argument(
        "--skip-processing", 
        action="store_true", 
        help="Skip processing step, only download files"
    )
    parser.add_argument(
        "--cleanup", 
        action="store_true",
        help="Clean up old files after processing"
    )
    
    args = parser.parse_args()
    
    # Print banner
    print_banner()
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Dependency check failed. Install requirements and try again.")
        return 1
    
    # Create download directory
    os.makedirs(args.download_dir, exist_ok=True)
    
    success = True
    
    # Step 1: Download (unless skipped)
    if not args.skip_download:
        if not run_downloader(args.headless, args.download_dir):
            print("\n❌ Download step failed")
            success = False
    else:
        print("\n⏭️  STEP 1: Download step skipped")
    
    # Step 2: Process (unless skipped or download failed)
    if success and not args.skip_processing:
        if not run_processor(args.download_dir):
            print("\n❌ Processing step failed")
            success = False
    elif args.skip_processing:
        print("\n⏭️  STEP 2: Processing step skipped")
    
    # Step 3: Cleanup (if requested)
    if args.cleanup:
        cleanup_old_files(args.download_dir)
    
    # Final summary
    print("\n" + "=" * 60)
    if success:
        print("PIPELINE COMPLETED SUCCESSFULLY!")
        print()
        print("Output files generated:")
        
        # Find generated CSV files
        csv_files = []
        for root, dirs, files in os.walk("."):
            for file in files:
                if file.startswith("IMPROVED_MAPPED_DATA_TFMD_DATA_") and file.endswith(".csv"):
                    csv_files.append(os.path.join(root, file))
        
        if csv_files:
            for csv_file in csv_files:
                print(f"  FILE: {csv_file}")
                # Show file size
                size = os.path.getsize(csv_file)
                print(f"     Size: {size:,} bytes")
        else:
            print("  No CSV output files found")
    else:
        print("PIPELINE FAILED - Check error messages above")
    
    print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())