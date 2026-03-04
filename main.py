import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
import requests
import re
import os
from datetime import datetime
import time
import tempfile
from urllib.parse import urljoin

class BLFReportDownloader:
    def __init__(self, download_dir="downloads", headless=True):
        """
        Initialize the BLF Report Downloader with undetected Chrome
        
        Args:
            download_dir (str): Directory to save downloaded files
            headless (bool): Run browser in headless mode
        """
        self.download_dir = os.path.abspath(download_dir)
        self.headless = headless
        self.driver = None
        
        # Debug: Confirm headless setting
        print(f"🔧 BLF Downloader initialized with headless={self.headless}")
        
        # Create download directory if it doesn't exist
        os.makedirs(self.download_dir, exist_ok=True)
        
        # Fund types and their URLs
        self.fund_urls = {
            "勞工退休基金": "https://www.blf.gov.tw/49200/49255/49261/49269/49273",
            "勞工保險基金": "https://www.blf.gov.tw/49200/49255/49281/49285/49289",
            "國民年金保險基金": "https://www.blf.gov.tw/49200/49255/49323/49327/49331"
        }
    
    def create_chrome_options(self):
        """Create fresh ChromeOptions object to avoid reuse issues."""
        options = uc.ChromeOptions()
        
        # Download preferences
        prefs = {
            "download.default_directory": self.download_dir,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True,
            "profile.default_content_settings.popups": 0,
            "profile.content_settings.pattern_pairs.*.multiple-automatic-downloads": 1
        }
        options.add_experimental_option("prefs", prefs)
        
        # Additional options for stability and compatibility
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--disable-web-security")
        options.add_argument("--disable-features=VizDisplayCompositor")
        
        if self.headless:
            # Multiple headless approaches for undetected_chromedriver
            options.add_argument("--headless")          # Standard headless
            options.add_argument("--headless=new")      # New headless mode
            options.add_argument("--disable-gpu")       # Disable GPU
            options.add_argument("--no-sandbox")        # No sandbox
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-extensions")
            options.add_argument("--disable-plugins")
            options.add_argument("--disable-images")
            options.add_argument("--no-first-run")
            options.add_argument("--disable-default-apps")
            options.add_argument("--disable-infobars")
            options.add_argument("--disable-notifications")
            options.add_argument("--hide-scrollbars")
            options.add_argument("--mute-audio")
            options.add_argument("--disable-background-timer-throttling")
            options.add_argument("--disable-renderer-backgrounding")
            options.add_argument("--disable-backgrounding-occluded-windows")
            options.add_argument("--window-position=-2000,-2000")  # Move window off-screen as backup
            print("  🔇 AGGRESSIVE headless mode enabled - browser WILL be hidden")
        else:
            print("  👁️ Visible mode - browser window will be shown")
        
        return options

    def setup_driver(self):
        """
        Setup undetected Chrome driver with universal Chrome version compatibility
        """
        # Try multiple initialization methods for maximum compatibility
        # Chrome 145 is the current version - try latest first, then fall back
        initialization_methods = [
            {"name": "Chrome 145 (exact match)", "params": {"version_main": 145}},
            {"name": "Chrome 144", "params": {"version_main": 144}},
            {"name": "Chrome 143", "params": {"version_main": 143}},
            {"name": "Chrome 142", "params": {"version_main": 142}},
            {"name": "Auto-detect version", "params": {}},
            {"name": "No version specified", "params": {"version_main": None}},
        ]
        
        for method in initialization_methods:
            try:
                print(f"Trying initialization method: {method['name']}...")
                # Create fresh options for each attempt
                options = self.create_chrome_options()
                # Force headless in undetected_chromedriver initialization
                if self.headless:
                    # Multiple approaches to enforce headless
                    self.driver = uc.Chrome(
                        options=options, 
                        headless=True,
                        use_subprocess=True,  # Force subprocess mode
                        **method['params']
                    )
                    # Additional post-initialization headless enforcement
                    if hasattr(self.driver, 'execute_cdp_cmd'):
                        try:
                            # Hide the browser window via Chrome DevTools Protocol
                            self.driver.execute_cdp_cmd('Browser.setWindowBounds', {
                                'windowId': 1,
                                'bounds': {'left': -2000, 'top': -2000, 'width': 1, 'height': 1}
                            })
                        except:
                            pass
                else:
                    self.driver = uc.Chrome(options=options, **method['params'])
                print(f"✓ Chrome driver initialized successfully using {method['name']}")
                return True
                
            except Exception as e:
                print(f"✗ {method['name']} failed: {str(e)[:100]}...")
                # Clean up any partial driver instance
                try:
                    if hasattr(self, 'driver') and self.driver:
                        self.driver.quit()
                except:
                    pass
                self.driver = None
                continue
        
        # Final fallback - basic initialization
        try:
            print("Trying basic initialization as final fallback...")
            options = self.create_chrome_options()
            if self.headless:
                self.driver = uc.Chrome(options=options, headless=True, use_subprocess=True, driver_executable_path=None, browser_executable_path=None)
            else:
                self.driver = uc.Chrome(options=options, driver_executable_path=None, browser_executable_path=None)
            print("✓ Chrome driver initialized successfully (basic fallback)")
            return True
        except Exception as e:
            print(f"✗ All initialization methods failed. Final error: {e}")
            import subprocess, re as _re
            try:
                result = subprocess.run(
                    ['reg', 'query', r'HKEY_CURRENT_USER\Software\Google\Chrome\BLBeacon', '/v', 'version'],
                    capture_output=True, text=True
                )
                m = _re.search(r'(\d+\.\d+\.\d+\.\d+)', result.stdout)
                detected = m.group(1) if m else "unknown"
            except Exception:
                detected = "unknown"
            print("\n🔧 TROUBLESHOOTING:")
            print(f"Your Chrome version: {detected}")
            print("1. Close ALL Chrome browser windows and processes")
            print("2. Run: taskkill /f /im chrome.exe")
            print("3. Run: taskkill /f /im chromedriver.exe")
            print("4. Delete ChromeDriver cache (stale driver mismatch):")
            print("   - Run: rmdir /s /q \"%USERPROFILE%\\.wdm\"")
            print("5. Try: pip install --upgrade undetected-chromedriver")
            return False
    
    def close_driver(self):
        """
        Clean up and close the Chrome driver
        """
        if self.driver:
            try:
                self.driver.quit()
                print("✓ Chrome driver closed")
            except Exception as e:
                print(f"Warning: Error closing driver: {e}")
    
    def get_latest_report_info(self, url):
        """
        Extract the latest report information from the page using Selenium
        
        Args:
            url (str): URL to scrape
            
        Returns:
            dict: Latest report info or None if not found
        """
        try:
            print(f"Loading page: {url}")
            self.driver.get(url)
            
            # Wait for page to load
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CLASS_NAME, "item_list2"))
            )
            
            # Find all report items
            report_items = self.driver.find_elements(By.CLASS_NAME, "item_list2")
            
            if not report_items:
                print("No report items found on page")
                return None
            
            latest_report = None
            latest_date = None
            
            for item in report_items:
                try:
                    # Extract the download link
                    link_element = item.find_element(By.CSS_SELECTOR, "a[href*='.pdf']")
                    href = link_element.get_attribute('href')
                    filename = link_element.text.strip()
                    
                    if not href or not filename:
                        continue
                    
                    # Extract update date
                    data_div = item.find_element(By.CLASS_NAME, "data")
                    date_spans = data_div.find_elements(By.TAG_NAME, "span")
                    
                    update_date = None
                    for span in date_spans:
                        span_text = span.text.strip()
                        if '更新日期：' in span_text:
                            date_text = span_text.replace('更新日期：', '').strip()
                            try:
                                update_date = datetime.strptime(date_text, '%Y-%m-%d')
                                break
                            except ValueError:
                                continue
                    
                    if update_date is None:
                        continue
                    
                    # Check if this is the latest report
                    if latest_date is None or update_date > latest_date:
                        latest_date = update_date
                        latest_report = {
                            'url': href,
                            'filename': filename,
                            'date': update_date.strftime('%Y-%m-%d'),
                            'element': link_element
                        }
                
                except Exception as e:
                    print(f"Error processing report item: {e}")
                    continue
            
            return latest_report
            
        except TimeoutException:
            print("✗ Page load timeout")
            return None
        except Exception as e:
            print(f"✗ Error loading page: {e}")
            return None
    
    def download_file_selenium(self, report_info, fund_type):
        """
        Download PDF file directly using requests with original filename
        
        Args:
            report_info (dict): Report information
            fund_type (str): Fund type name
            
        Returns:
            str: Path to downloaded file or None if failed
        """
        try:
            print(f"Downloading PDF: {report_info['filename']}")
            
            # Get the original filename from the link text (clean it up)
            original_filename = report_info['filename']
            if not original_filename.endswith('.pdf'):
                original_filename += '.pdf'
            
            # Clean filename for filesystem compatibility
            safe_filename = re.sub(r'[^\w\s.-]', '', original_filename).strip()
            safe_filename = re.sub(r'\s+', ' ', safe_filename)  # Replace multiple spaces with single space
            
            # Add fund type prefix to avoid conflicts
            safe_fund_type = re.sub(r'[^\w\s-]', '', fund_type).strip()
            final_filename = f"{safe_fund_type}_{safe_filename}"
            file_path = os.path.join(self.download_dir, final_filename)
            
            print(f"Saving as: {final_filename}")
            
            # Get cookies from current Selenium session
            cookies = {}
            for cookie in self.driver.get_cookies():
                cookies[cookie['name']] = cookie['value']
            
            # Setup headers to mimic browser request
            headers = {
                'User-Agent': self.driver.execute_script("return navigator.userAgent;"),
                'Accept': 'application/pdf,application/octet-stream,*/*',
                'Accept-Language': 'zh-TW,zh;q=0.9,en;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Referer': self.driver.current_url,
                'Upgrade-Insecure-Requests': '1'
            }
            
            # Download the PDF directly
            print(f"Downloading from: {report_info['url']}")
            response = requests.get(
                report_info['url'], 
                headers=headers, 
                cookies=cookies, 
                stream=True, 
                timeout=60,
                verify=False
            )
            response.raise_for_status()
            
            # Save the file
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            file_size = os.path.getsize(file_path)
            print(f"✓ Download completed: {final_filename} ({file_size:,} bytes)")
            return file_path
            
        except Exception as e:
            print(f"✗ Direct download failed: {e}")
            return None
    
    def download_file_requests(self, url, filename, fund_type):
        """
        Fallback download method using requests
        
        Args:
            url (str): Download URL
            filename (str): Original filename
            fund_type (str): Fund type name
            
        Returns:
            str: Path to downloaded file or None if failed
        """
        try:
            # Get cookies from Selenium session
            cookies = {}
            if self.driver:
                for cookie in self.driver.get_cookies():
                    cookies[cookie['name']] = cookie['value']
            
            # Create safe filename
            safe_fund_type = re.sub(r'[^\w\s-]', '', fund_type).strip()
            safe_filename = re.sub(r'[^\w\s.-]', '', filename).strip()
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            name, ext = os.path.splitext(safe_filename)
            final_filename = f"{safe_fund_type}_{name}_{timestamp}{ext}"
            file_path = os.path.join(self.download_dir, final_filename)
            
            print(f"Fallback download using requests...")
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'application/pdf,application/octet-stream,*/*',
                'Accept-Language': 'zh-TW,zh;q=0.9,en;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            }
            
            response = requests.get(url, headers=headers, cookies=cookies, stream=True, timeout=60, verify=False)
            response.raise_for_status()
            
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            file_size = os.path.getsize(file_path)
            print(f"✓ Fallback download successful: {final_filename} ({file_size:,} bytes)")
            return file_path
            
        except Exception as e:
            print(f"✗ Fallback download failed: {e}")
            return None
    
    def download_latest_reports(self):
        """
        Download the latest reports from all fund types
        
        Returns:
            dict: Results of download attempts
        """
        results = {}
        
        print("=== BLF Report Downloader (Undetected Chrome) ===")
        print(f"Download directory: {self.download_dir}")
        print()
        
        # Setup Chrome driver
        if not self.setup_driver():
            return {"error": "Failed to setup Chrome driver"}
        
        try:
            for fund_type, url in self.fund_urls.items():
                print(f"\n--- Processing {fund_type} ---")
                
                # Get latest report info
                report_info = self.get_latest_report_info(url)
                if not report_info:
                    results[fund_type] = {'status': 'failed', 'error': 'No reports found'}
                    continue
                
                print(f"Latest report: {report_info['filename']} (Updated: {report_info['date']})")
                
                # Try Selenium download first
                downloaded_path = self.download_file_selenium(report_info, fund_type)
                
                # If Selenium download failed, try requests as fallback
                if not downloaded_path:
                    print("Trying fallback download method...")
                    downloaded_path = self.download_file_requests(
                        report_info['url'], 
                        report_info['filename'], 
                        fund_type
                    )
                
                if downloaded_path:
                    results[fund_type] = {
                        'status': 'success',
                        'filename': report_info['filename'],
                        'date': report_info['date'],
                        'download_path': downloaded_path,
                        'url': report_info['url']
                    }
                else:
                    results[fund_type] = {
                        'status': 'failed',
                        'error': 'All download methods failed',
                        'filename': report_info['filename'],
                        'date': report_info['date'],
                        'url': report_info['url']
                    }
                
                # Small delay between downloads
                time.sleep(3)
        
        finally:
            # Always close the driver
            self.close_driver()
        
        return results
    
    def print_summary(self, results):
        """
        Print a summary of download results
        
        Args:
            results (dict): Results from download_latest_reports()
        """
        if "error" in results:
            print(f"✗ {results['error']}")
            return
        
        print("\n=== Download Summary ===")
        successful = 0
        failed = 0
        
        for fund_type, result in results.items():
            if result['status'] == 'success':
                successful += 1
                print(f"✓ {fund_type}: {result['filename']} ({result['date']})")
                print(f"  Saved to: {result['download_path']}")
            else:
                failed += 1
                print(f"✗ {fund_type}: {result.get('error', 'Unknown error')}")
                if 'filename' in result:
                    print(f"  Target: {result['filename']} ({result['date']})")
        
        print(f"\nTotal: {successful} successful, {failed} failed")


def main():
    """
    Main function to run the downloader
    """
    # Configuration - Change these settings as needed
    HEADLESS_MODE = True  # Set to True to run browser in background, False to see browser window
    DOWNLOAD_DIR = "blf_reports"  # Directory to save downloaded files
    
    print(f"=== BLF Report Downloader Configuration ===")
    print(f"Headless mode: {'Enabled' if HEADLESS_MODE else 'Disabled (browser window will be visible)'}")
    print(f"Download directory: {DOWNLOAD_DIR}")
    print()
    
    # Create downloader instance
    downloader = BLFReportDownloader(
        download_dir=DOWNLOAD_DIR,
        headless=HEADLESS_MODE
    )
    
    # Download latest reports
    results = downloader.download_latest_reports()
    
    # Print summary
    downloader.print_summary(results)
    
    return results


if __name__ == "__main__":
    # Install required packages if needed
    try:
        import undetected_chromedriver as uc
        from selenium import webdriver
    except ImportError:
        print("Installing required packages...")
        import subprocess
        import sys
        
        packages = ["undetected-chromedriver", "selenium", "requests"]
        for package in packages:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        
        print("Packages installed. Please run the script again.")
        sys.exit(1)
    
    main()