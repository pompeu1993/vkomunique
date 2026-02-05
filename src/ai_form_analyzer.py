import os
import logging
import json
import base64
from PIL import Image
import io
import google.generativeai as genai
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

class FormAnalyzer:
    """
    Uses Google Gemini Vision AI to analyze form fields and identify obstacles using screenshots.
    """

    def __init__(self, page_source, screenshot_bytes=None):
        self.soup = BeautifulSoup(page_source, 'html.parser')
        self.screenshot_bytes = screenshot_bytes
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not set. AI analysis will fail.")
        else:
            genai.configure(api_key=self.api_key)
            # Use gemini-pro-vision (legacy stable)
            self.model = genai.GenerativeModel('gemini-pro-vision')

    def _simplify_html(self):
        """
        Extracts only relevant form elements to reduce token usage.
        """
        relevant_tags = ['input', 'button', 'select', 'textarea', 'label', 'form']
        simplified = []
        
        # Also include 'a' tags that look like buttons
        for element in self.soup.find_all(relevant_tags + ['a']):
            # Skip hidden inputs unless they seem important (usually not for interaction)
            if element.name == 'input' and element.get('type') == 'hidden':
                continue
                
            # Filter attributes
            attrs = {}
            for key in ['id', 'name', 'type', 'placeholder', 'aria-label', 'class', 'role', 'href']:
                if element.get(key):
                    attrs[key] = element.get(key)
            
            # Get text content (labels, button text)
            text = element.get_text(strip=True)[:50] # Truncate long text
            
            tag_str = f"<{element.name}"
            for k, v in attrs.items():
                tag_str += f' {k}="{v}"'
            
            if text:
                tag_str += f">{text}</{element.name}>"
            else:
                tag_str += "/>"
                
            simplified.append(tag_str)
            
        return "\n".join(simplified[:500]) # Limit to ~500 elements

    def analyze_form(self):
        """
        Sends screenshot + simplified HTML to Gemini Vision and asks for selectors and obstacle handling.
        Returns a JSON with selectors and instructions.
        """
        if not self.api_key:
            return None

        html_context = self._simplify_html()
        
        prompt = f"""
        You are an expert web automation agent analyzing a Brazilian betting/gambling site (casa de apostas) registration page.
        
        IMPORTANT CONTEXT:
        - This is a Portuguese-language betting website.
        - Goal: Complete user registration.
        - Language: Portuguese (pt-BR).
        
        YOUR TASKS:
        1. **ANALYZE PAGE STATE**:
           - `registration_form`: Visible form fields for phone/password.
           - `success`: Registration completed (welcome message, deposit page, "sucesso").
           - `error`: Visible error messages (red text, "inválido", "já cadastrado").
           - `blocked`: Popups, modals, or overlays preventing interaction.
           - `loading`: Spinner or blank.
        
        2. **IDENTIFY OBSTACLES**:
           - Look for cookie banners, age verification (+18), welcome bonuses.
           - Find the "Close", "X", "Aceitar", "Continuar" button to dismiss them.
        
        3. **LOCATE INTERACTION ELEMENTS**:
           - Phone input (Celular, Telefone, WhatsApp)
           - Password input (Senha)
           - Terms checkbox (Li e concordo)
           - Submit button (Cadastrar, Criar Conta, Registrar)
        
        RESPONSE FORMAT (raw JSON only, no markdown):
        {{
          "page_state": "registration_form|success|error|blocked|loading|unknown",
          "completion_detected": boolean,
          "obstacles": [
            {{"type": "modal|popup|banner", "close_selector": "CSS_SELECTOR", "description": "Brief description"}}
          ],
          "fields": {{
             "phone": "CSS_SELECTOR_OR_NULL",
             "password": "CSS_SELECTOR_OR_NULL",
             "terms_checkbox": "CSS_SELECTOR_OR_NULL",
             "submit_btn": "CSS_SELECTOR_OR_NULL"
          }},
          "error_message": "Content of error message if page_state is error",
          "reasoning": "Why you decided this state"
        }}
        
        - Use null for fields not found.
        - Be PRECISE with CSS selectors (prefer ID, name, or specific classes).
        
        HTML Elements Found:
        {html_context}
        """
        
        try:
            # Prepare content parts
            content_parts = [prompt]
            
            # Add screenshot if available
            if self.screenshot_bytes:
                # Convert bytes to PIL Image
                img = Image.open(io.BytesIO(self.screenshot_bytes))
                content_parts.append(img)
                logger.info(f"Sending screenshot ({len(self.screenshot_bytes)} bytes) + HTML to Gemini Vision model: gemini-pro-vision")
            else:
                logger.warning("No screenshot provided, using HTML-only analysis.")
            
            response = self.model.generate_content(content_parts)
            text = response.text.strip()
            
            logger.info(f"Gemini Vision raw response: {text[:500]}...")  # Log first 500 chars
            
            # Clean up markdown code blocks if present
            if text.startswith("```"):
                lines = text.split("\n")
                text = "\n".join(lines[1:-1]) if len(lines) > 2 else text
            if text.startswith("json"):
                text = text[4:].strip()
            
            result = json.loads(text)
            logger.info(f"Gemini Vision parsed result: {json.dumps(result, indent=2)}")
            return result
        except Exception as e:
            logger.error(f"Gemini Vision analysis failed: {e}")
            return None
