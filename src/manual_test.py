import logging
from browser import BrowserAutomation

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_google_search():
    browser = BrowserAutomation()
    result_log = []
    try:
        browser.start_session()
        # Using 'megateck' as the "phone_number" (search query)
        browser.perform_registration("https://www.google.com", "megateck")
        
        # Capture evidence locally to verify
        evidence_path = browser.capture_gif("test_run")
        msg = f"Evidence saved to: {evidence_path}"
        print(msg)
        result_log.append(msg)
        result_log.append("Test Passed")
        
    except Exception as e:
        msg = f"Test failed: {e}"
        print(msg)
        result_log.append(msg)
    finally:
        browser.close()
        with open("test_result.txt", "w") as f:
            f.write("\n".join(result_log))

if __name__ == "__main__":
    test_google_search()
