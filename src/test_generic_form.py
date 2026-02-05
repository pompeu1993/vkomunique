import os
import time
from dotenv import load_dotenv
from browser import BrowserAutomation

# Load environment variables
load_dotenv()

def test_generic_form():
    print("🚀 Starting Generic Form Test...")
    
    # Get absolute path to the test html file
    file_path = os.path.abspath("test_form.html")
    url = f"file:///{file_path}"
    
    browser = BrowserAutomation()
    try:
        browser.start_session()
        
        print(f"Navigating to local test form: {url}")
        success = browser.perform_registration(url, "48999999999")
        
        if success:
            print("✅ Generic Form Test Passed!")
            print("   - Check if fields were filled.")
            print("   - Check if 'Formulário enviado!' alert appeared (or would have).")
        else:
            print("❌ Generic Form Test Failed.")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        # Keep open briefly to see result if running visibly, but close for automated test
        time.sleep(2) 
        browser.close()

if __name__ == "__main__":
    test_generic_form()
