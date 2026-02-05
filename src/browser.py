import os
import time
import logging
import threading
import io
import random
from PIL import Image
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import boto3

logger = logging.getLogger(__name__)

class BrowserAutomation:
    def __init__(self):
        self.driver = None
        s3_endpoint = os.getenv('S3_ENDPOINT_URL')
        self.s3_client = boto3.client('s3', endpoint_url=s3_endpoint)
        self.bucket_name = os.getenv('S3_BUCKET_NAME')
        self.frames = []
        self.recording = False
        self.record_thread = None

    def start_session(self):
        """
        Starts a new Chrome session with undetected-chromedriver for CAPTCHA evasion.
        Running in headless mode with advanced anti-detection.
        """
        options = uc.ChromeOptions()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-blink-features=AutomationControlled")
        
        # More realistic headers
        options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36")
        options.add_argument("--lang=pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7")
        
        # Proxy configuration (if needed)
        proxy_url = os.getenv('PROXY_URL')
        if proxy_url:
            options.add_argument(f'--proxy-server={proxy_url}')

        # Use UC's native headless mode - it handles stealth automatically
        self.driver = uc.Chrome(options=options, version_main=141, headless=True)
        
        # Additional JavaScript evasion after driver starts
        self.driver.execute_cdp_cmd('Network.setUserAgentOverride', {
            "userAgent": 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
        })
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
        logger.info("Browser session started (Undetected ChromeDriver - Advanced Headless Mode).")

    def _record_loop(self):
        """Background loop to capture screenshots."""
        while self.recording and self.driver:
            try:
                png_data = self.driver.get_screenshot_as_png()
                image = Image.open(io.BytesIO(png_data))
                self.frames.append(image)
                time.sleep(0.5)  # Capture every 500ms
            except Exception as e:
                logger.warning(f"Frame capture failed: {e}")
                break

    def start_recording(self):
        """Starts the recording thread."""
        # Prevent starting recording multiple times
        if self.recording or (self.record_thread and self.record_thread.is_alive()):
            logger.warning("Recording already active, skipping start")
            return
            
        self.frames = []
        self.recording = True
        self.record_thread = threading.Thread(target=self._record_loop)
        self.record_thread.start()
        logger.info("Recording started.")

    def stop_recording(self):
        """Stops the recording thread."""
        self.recording = False
        if self.record_thread:
            self.record_thread.join()
        logger.info(f"Recording stopped. Captured {len(self.frames)} frames.")

    def human_type(self, element, text):
        """Simulates human typing with random delays."""
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(0.05, 0.2)) # Random delay between keystrokes

    def human_click(self, element):
        """Simulates human mouse movement and click."""
        action = ActionChains(self.driver)
        action.move_to_element(element)
        action.pause(random.uniform(0.1, 0.5))
        action.click()
        action.perform()

    def generate_password(self, length=12):
        """Generates a strong random password."""
        import string
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        return ''.join(random.choice(chars) for _ in range(length))

    def perform_registration(self, url, phone_number):
        """
        Navigates to the URL and attempts to register.
        Handles generic forms by looking for common input types.
        """
        if not self.driver:
            raise Exception("Browser not started")

        self.start_recording()
        
        try:
            logger.info(f"Navigating to {url}")
            self.driver.get(url)
            
            # Random delay to simulate human behavior (reading, thinking)
            time.sleep(random.uniform(2, 4))
            
            if "google.com" in url:
                # ... (Google logic kept for testing/demo) ...
                logger.info("Detected Google URL, performing search...")
                wait = WebDriverWait(self.driver, 10)
                search_box = wait.until(EC.presence_of_element_located((By.NAME, "q")))
                self.human_type(search_box, phone_number)
                search_box.submit()
                wait.until(EC.presence_of_element_located((By.ID, "search")))
                logger.info(f"Search for '{phone_number}' completed.")
                first_result = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "h3")))
                self.human_click(first_result)
                time.sleep(3)
                self.scroll_to_section(3)
                return True

            # --- Gemini Vision AI Registration Loop ---
            logger.info("Starting AI-driven registration loop...")
            from ai_form_analyzer import FormAnalyzer
            
            max_steps = 10
            step = 0
            password = self.generate_password() # Generate once to use consistently
            
            while step < max_steps:
                step += 1
                logger.info(f"--- Step {step}/{max_steps} ---")
                
                # Capture screenshot for visual analysis
                screenshot_bytes = self.driver.get_screenshot_as_png()
                
                analyzer = FormAnalyzer(self.driver.page_source, screenshot_bytes)
                if not analyzer.api_key:
                    logger.error("GEMINI_API_KEY not found! Aborting.")
                    return False

                result = analyzer.analyze_form()
                if not result:
                    logger.warning("AI analysis returned None. Retrying...")
                    time.sleep(2)
                    continue

                page_state = result.get("page_state", "unknown")
                logger.info(f"AI detected page state: {page_state}")
                
                # 1. Check for Success
                if page_state == "success" or result.get("completion_detected"):
                    logger.info("SUCCESS! Registration completed.")
                    return True
                
                # 2. Check for Error
                if page_state == "error":
                    error_msg = result.get("error_message", "Unknown error")
                    logger.error(f"Registration failed with error on page: {error_msg}")
                    # We could return False here, or try to recover. For now, let's fail.
                    return False

                # 3. Handle Obstacles (highest priority)
                obstacles = result.get("obstacles", [])
                if obstacles:
                    logger.info(f"Found {len(obstacles)} obstacles.")
                    for obs in obstacles:
                        selector = obs.get("close_selector")
                        if selector:
                            try:
                                logger.info(f"Closing obstacle: {obs.get('description')} ({selector})")
                                btn = self.driver.find_element(By.CSS_SELECTOR, selector)
                                self.human_click(btn)
                                time.sleep(1)
                            except Exception as e:
                                logger.warning(f"Failed to close obstacle: {e}")
                    # Reload/Re-analyze after closing obstacles
                    time.sleep(2)
                    continue 

                # 4. Interact with Form Fields
                fields = result.get("fields", {})
                
                # Phone
                if fields.get("phone"):
                    try:
                        el = self.driver.find_element(By.CSS_SELECTOR, fields["phone"])
                        # Only type if empty
                        if not el.get_attribute("value"):
                            logger.info(f"Filling phone: {phone_number}")
                            self.human_click(el)
                            el.clear()
                            self.human_type(el, phone_number)
                    except Exception as e:
                        logger.warning(f"Error filling phone: {e}")

                # Password
                if fields.get("password"):
                    try:
                        el = self.driver.find_element(By.CSS_SELECTOR, fields["password"])
                        if not el.get_attribute("value"):
                            logger.info("Filling password...")
                            self.human_click(el)
                            self.human_type(el, password)
                    except Exception as e:
                        logger.warning(f"Error filling password: {e}")

                # Terms
                if fields.get("terms_checkbox"):
                    try:
                        el = self.driver.find_element(By.CSS_SELECTOR, fields["terms_checkbox"])
                        if not el.is_selected():
                            logger.info("Accepting terms...")
                            self.human_click(el)
                    except Exception as e:
                        logger.warning(f"Error checking terms: {e}")

                # Submit
                if fields.get("submit_btn"):
                    try:
                        el = self.driver.find_element(By.CSS_SELECTOR, fields["submit_btn"])
                        logger.info("Clicking submit button...")
                        self.human_click(el)
                        # Wait for navigation/action
                        time.sleep(5)
                    except Exception as e:
                        logger.warning(f"Error clicking submit: {e}")
                
                # Wait before next loop iteration
                time.sleep(3)

            logger.warning("Max steps reached without success confirmation.")
            return False

        except Exception as e:
            logger.error(f"Error during registration: {e}")
            return False
        finally:
            self.stop_recording()

    def scroll_to_section(self, section_index):
        """
        Scrolls to the nth section of the page.
        If <section> tags are found, uses them. Otherwise scrolls by viewport height.
        """
        try:
            sections = self.driver.find_elements(By.TAG_NAME, "section")
            if len(sections) >= section_index:
                logger.info(f"Scrolling to section {section_index} (by tag)...")
                target = sections[section_index - 1]
                self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'start'});", target)
                time.sleep(2) # Wait for scroll
            else:
                logger.info(f"Sections not found, scrolling down {section_index} screens...")
                for i in range(section_index):
                    self.driver.execute_script("window.scrollBy({top: window.innerHeight, behavior: 'smooth'});")
                    time.sleep(1.5)
        except Exception as e:
            logger.warning(f"Scroll failed: {e}")

    def capture_gif(self, attempt_id):
        """
        Saves the captured frames as a GIF in the evidence folder.
        """
        if not self.frames:
            logger.warning("No frames captured.")
            return None
        
        # Create evidence folder if it doesn't exist
        evidence_dir = "evidence"
        os.makedirs(evidence_dir, exist_ok=True)
        
        filename = f"evidence_{attempt_id}.gif"
        path = os.path.join(evidence_dir, filename)
        
        try:
            # Save as GIF
            self.frames[0].save(
                path,
                save_all=True,
                append_images=self.frames[1:],
                optimize=True,
                duration=500,
                loop=0
            )
            logger.info(f"GIF saved to {path}")
            return path
        except Exception as e:
            logger.error(f"Failed to save GIF: {e}")
            return None

    def upload_evidence_to_s3(self, attempt_id):
        """
        Uploads the evidence to S3 and returns the URL.
        If S3 is not configured, it just saves the GIF locally.
        """
        file_path = self.capture_gif(attempt_id)
        if not file_path:
            return None

        if not self.bucket_name:
            logger.warning("S3_BUCKET_NAME not set, skipping upload. GIF saved locally.")
            return file_path

        s3_key = f"evidence/{os.path.basename(file_path)}"
        
        try:
            self.s3_client.upload_file(file_path, self.bucket_name, s3_key)
            url = f"https://{self.bucket_name}.s3.amazonaws.com/{s3_key}"
            logger.info(f"Evidence uploaded to {url}")
            return url
        except Exception as e:
            logger.error(f"Failed to upload evidence: {e}")
            return None

    def close(self):
        if self.driver:
            try:
                self.driver.quit()
            except OSError as e:
                # Windows-specific issue with undetected-chromedriver cleanup
                logger.warning(f"Browser close warning (can be ignored): {e}")
            logger.info("Browser session closed.")
