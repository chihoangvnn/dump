import asyncio
import random
import time
from typing import List, Dict, Any, Optional, Union
import nodriver as uc
from bs4 import BeautifulSoup


class ScrapingLogic:
    """
    Contains data extraction functions and human-like behavior simulation
    Implements stealth techniques to avoid bot detection
    """
    
    def __init__(self):
        self.scroll_pause_min = 1.0
        self.scroll_pause_max = 3.0
        self.action_delay_min = 0.5
        self.action_delay_max = 2.5
        self.page_load_timeout = 30
        
    async def simulate_human_scrolling(self, page: uc.Tab, scroll_count: int = 3, 
                                     direction: str = "down") -> None:
        """
        Simulate human-like scrolling behavior with random patterns
        """
        try:
            # Get page dimensions first
            page_height = await page.evaluate("document.body.scrollHeight")
            viewport_height = await page.evaluate("window.innerHeight")
            
            for i in range(scroll_count):
                # Random scroll distance (partial viewport)
                if direction == "down":
                    scroll_distance = random.randint(200, int(viewport_height * 0.8))
                    await page.evaluate(f"window.scrollBy(0, {scroll_distance})")
                elif direction == "up":
                    scroll_distance = random.randint(200, int(viewport_height * 0.8))
                    await page.evaluate(f"window.scrollBy(0, -{scroll_distance})")
                else:  # smooth scroll to specific position
                    target_position = random.randint(0, max(0, page_height - viewport_height))
                    await page.evaluate(f"""
                        window.scrollTo({{
                            top: {target_position},
                            behavior: 'smooth'
                        }});
                    """)
                
                # Random pause between scrolls
                pause_time = random.uniform(self.scroll_pause_min, self.scroll_pause_max)
                await asyncio.sleep(pause_time)
                
                # Occasionally pause longer (like reading)
                if random.random() < 0.3:  # 30% chance
                    reading_pause = random.uniform(2, 5)
                    await asyncio.sleep(reading_pause)
                    
        except Exception as e:
            print(f"Error during scrolling simulation: {e}")
    
    async def random_action_delay(self, min_delay: float = None, max_delay: float = None):
        """
        Apply random delay between actions to simulate human behavior
        """
        min_time = min_delay or self.action_delay_min
        max_time = max_delay or self.action_delay_max
        delay = random.uniform(min_time, max_time)
        await asyncio.sleep(delay)
    
    async def find_element_flexible(self, page: uc.Tab, 
                                  css_selector: str = None,
                                  xpath: str = None,
                                  text_content: str = None,
                                  tag_name: str = None) -> Optional[uc.Element]:
        """
        Flexible element finding using multiple strategies
        """
        try:
            await self.random_action_delay(0.5, 1.5)
            
            # Try CSS selector first
            if css_selector:
                try:
                    element = await page.select(css_selector)
                    if element:
                        return element
                except Exception as e:
                    print(f"CSS selector failed: {e}")
            
            # Try XPath
            if xpath:
                try:
                    element = await page.find(xpath)
                    if element:
                        return element
                except Exception as e:
                    print(f"XPath failed: {e}")
            
            # Try text-based finding
            if text_content:
                try:
                    element = await page.find(text_content)
                    if element:
                        return element
                except Exception as e:
                    print(f"Text-based finding failed: {e}")
            
            # Try tag name
            if tag_name:
                try:
                    elements = await page.select_all(tag_name)
                    if elements:
                        return elements[0]  # Return first match
                except Exception as e:
                    print(f"Tag name search failed: {e}")
                    
            return None
            
        except Exception as e:
            print(f"Element finding error: {e}")
            return None
    
    async def extract_page_data(self, page: uc.Tab, 
                              selectors: Dict[str, str]) -> Dict[str, Any]:
        """
        Extract data from page using provided selectors
        Returns extracted data in structured format
        """
        extracted_data = {}
        
        try:
            # Wait for page to be ready
            await self.random_action_delay(1, 3)
            
            # Get page HTML for BeautifulSoup parsing as backup
            html_content = await page.get_content()
            soup = BeautifulSoup(html_content, 'html.parser')
            
            for data_key, selector in selectors.items():
                try:
                    # Try Nodriver first
                    element = await page.select(selector)
                    if element:
                        # Extract text content
                        text_content = await element.get_attribute('textContent')
                        if text_content:
                            extracted_data[data_key] = text_content.strip()
                            continue
                    
                    # Fallback to BeautifulSoup
                    soup_element = soup.select_one(selector)
                    if soup_element:
                        extracted_data[data_key] = soup_element.get_text(strip=True)
                    else:
                        extracted_data[data_key] = None
                        
                except Exception as e:
                    print(f"Error extracting {data_key}: {e}")
                    extracted_data[data_key] = None
                
                # Small delay between extractions
                await self.random_action_delay(0.2, 0.8)
            
            # Add metadata
            extracted_data['_metadata'] = {
                'url': await page.evaluate('window.location.href'),
                'title': await page.evaluate('document.title'),
                'timestamp': time.time(),
                'page_height': await page.evaluate('document.body.scrollHeight')
            }
            
            return extracted_data
            
        except Exception as e:
            print(f"Data extraction error: {e}")
            return {'error': str(e)}
    
    async def simulate_human_click(self, page: uc.Tab, element: uc.Element,
                                 double_click: bool = False) -> bool:
        """
        Simulate human-like clicking with realistic timing
        """
        try:
            # Random pre-click delay (like hovering/thinking)
            await self.random_action_delay(0.5, 1.5)
            
            # Scroll element into view first
            await page.evaluate("""
                arguments[0].scrollIntoView({
                    behavior: 'smooth',
                    block: 'center'
                });
            """, element)
            
            # Wait for scroll to complete
            await asyncio.sleep(random.uniform(0.5, 1.0))
            
            # Perform click
            if double_click:
                await element.click()
                await asyncio.sleep(random.uniform(0.1, 0.3))
                await element.click()
            else:
                await element.click()
            
            # Post-click delay
            await self.random_action_delay(0.5, 2.0)
            
            return True
            
        except Exception as e:
            print(f"Click simulation error: {e}")
            return False
    
    async def simulate_typing(self, page: uc.Tab, element: uc.Element, 
                            text: str, typing_speed: str = "normal") -> bool:
        """
        Simulate human-like typing with realistic delays
        """
        try:
            # Click on element first
            await element.click()
            await self.random_action_delay(0.3, 0.8)
            
            # Clear existing content
            await element.clear_input()
            await self.random_action_delay(0.2, 0.5)
            
            # Set typing speed
            if typing_speed == "fast":
                char_delay_min, char_delay_max = 0.02, 0.1
            elif typing_speed == "slow":
                char_delay_min, char_delay_max = 0.1, 0.3
            else:  # normal
                char_delay_min, char_delay_max = 0.05, 0.15
            
            # Type character by character
            for char in text:
                await element.send_keys(char)
                
                # Random delay between characters
                char_delay = random.uniform(char_delay_min, char_delay_max)
                await asyncio.sleep(char_delay)
                
                # Occasionally pause longer (like thinking)
                if random.random() < 0.1:  # 10% chance
                    think_pause = random.uniform(0.3, 1.0)
                    await asyncio.sleep(think_pause)
            
            # Final delay after typing
            await self.random_action_delay(0.5, 1.5)
            
            return True
            
        except Exception as e:
            print(f"Typing simulation error: {e}")
            return False
    
    async def wait_for_element(self, page: uc.Tab, selector: str, 
                             timeout: int = 10, poll_interval: float = 0.5) -> Optional[uc.Element]:
        """
        Wait for element to appear with timeout
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                element = await page.select(selector)
                if element:
                    return element
            except Exception:
                pass
            
            await asyncio.sleep(poll_interval)
        
        return None
    
    async def check_page_loaded(self, page: uc.Tab, timeout: int = 30) -> bool:
        """
        Check if page has fully loaded
        """
        try:
            # Wait for document ready state
            await page.wait_for(lambda: page.evaluate('document.readyState') == 'complete', timeout=timeout)
            
            # Additional wait for potential AJAX content
            await self.random_action_delay(1, 3)
            
            return True
            
        except Exception as e:
            print(f"Page load check failed: {e}")
            return False
    
    async def detect_captcha_or_blocks(self, page: uc.Tab) -> Dict[str, bool]:
        """
        Detect common anti-bot mechanisms
        """
        detection_results = {
            'captcha_detected': False,
            'access_denied': False,
            'rate_limited': False,
            'suspicious_redirect': False
        }
        
        try:
            current_url = await page.evaluate('window.location.href')
            page_content = await page.get_content()
            page_title = await page.evaluate('document.title')
            
            # Common captcha indicators
            captcha_keywords = ['captcha', 'verify', 'robot', 'human', 'recaptcha']
            if any(keyword in page_content.lower() for keyword in captcha_keywords):
                detection_results['captcha_detected'] = True
            
            # Access denied indicators
            denied_keywords = ['access denied', 'forbidden', '403', 'blocked']
            if any(keyword in page_content.lower() or keyword in page_title.lower() 
                   for keyword in denied_keywords):
                detection_results['access_denied'] = True
            
            # Rate limiting indicators
            rate_limit_keywords = ['rate limit', 'too many requests', '429', 'slow down']
            if any(keyword in page_content.lower() for keyword in rate_limit_keywords):
                detection_results['rate_limited'] = True
            
            # Suspicious redirects
            if 'challenge' in current_url or 'verify' in current_url:
                detection_results['suspicious_redirect'] = True
                
        except Exception as e:
            print(f"Detection check error: {e}")
        
        return detection_results
    
    async def handle_popup_or_modal(self, page: uc.Tab) -> bool:
        """
        Handle common popups, modals, or cookie banners
        """
        try:
            # Common popup close selectors
            close_selectors = [
                '[aria-label*="close"]',
                '[aria-label*="Close"]',
                '.close-button',
                '.modal-close',
                '[data-dismiss="modal"]',
                '.popup-close',
                'button:contains("×")',
                'button:contains("Close")',
                'button:contains("Accept")',
                '.cookie-accept',
                '#cookie-accept'
            ]
            
            for selector in close_selectors:
                try:
                    element = await page.select(selector)
                    if element:
                        await self.simulate_human_click(page, element)
                        await self.random_action_delay(1, 2)
                        return True
                except Exception:
                    continue
            
            return False
            
        except Exception as e:
            print(f"Popup handling error: {e}")
            return False