import asyncio
import random
import nodriver as uc
from typing import Optional, Dict, Any


class BrowserManager:
    """
    Manages Nodriver browser initialization and configuration
    Handles stealth settings, proxy configuration, and browser lifecycle
    """
    
    def __init__(self):
        self.browser: Optional[uc.Browser] = None
        self.page: Optional[uc.Tab] = None
        self.config = {
            'headless': False,
            'user_agent': None,
            'proxy': None,
            'window_size': (1920, 1080),
            'lang': 'en-US,en;q=0.9'
        }
        
    async def start_browser(self, headless: bool = False, proxy: Optional[str] = None, 
                           custom_user_agent: Optional[str] = None) -> uc.Browser:
        """
        Initialize Nodriver browser with stealth configuration
        """
        try:
            # Update configuration
            self.config['headless'] = headless
            if proxy:
                self.config['proxy'] = proxy
            if custom_user_agent:
                self.config['user_agent'] = custom_user_agent
            
            # Prepare browser options
            options = []
            
            # Set window size for consistent behavior
            options.extend([
                f"--window-size={self.config['window_size'][0]},{self.config['window_size'][1]}",
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--no-first-run",
                "--disable-extensions",
                "--disable-plugins",
                "--disable-images",  # Speed optimization
                "--disable-javascript-harmony-shipping",
            ])
            
            # Set language preferences
            options.append(f"--lang={self.config['lang']}")
            
            # Proxy configuration
            if self.config['proxy']:
                options.append(f"--proxy-server={self.config['proxy']}")
            
            # User agent configuration
            if self.config['user_agent']:
                options.append(f"--user-agent={self.config['user_agent']}")
            
            # Start browser with configuration
            self.browser = await uc.start(
                headless=self.config['headless'],
                browser_args=options
            )
            
            # Get the first tab
            self.page = await self.browser.get('about:blank')
            
            # Apply additional stealth configurations
            await self._apply_stealth_settings()
            
            return self.browser
            
        except Exception as e:
            raise Exception(f"Failed to start browser: {str(e)}")
    
    async def _apply_stealth_settings(self):
        """
        Apply JavaScript-based stealth configurations to avoid detection
        """
        if not self.page:
            return
            
        # Remove webdriver property
        await self.page.evaluate("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined,
            });
        """)
        
        # Modify chrome property
        await self.page.evaluate("""
            window.chrome = {
                runtime: {},
                loadTimes: function() {},
                csi: function() {},
                app: {}
            };
        """)
        
        # Override permissions
        await self.page.evaluate("""
            const originalQuery = window.navigator.permissions.query;
            window.navigator.permissions.query = (parameters) => (
                parameters.name === 'notifications' ?
                Promise.resolve({ state: Notification.permission }) :
                originalQuery(parameters)
            );
        """)
        
        # Randomize navigator properties
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        ]
        
        if not self.config['user_agent']:
            selected_ua = random.choice(user_agents)
            await self.page.evaluate(f"""
                Object.defineProperty(navigator, 'userAgent', {{
                    get: () => '{selected_ua}',
                }});
            """)
    
    async def create_new_tab(self, url: str = 'about:blank') -> uc.Tab:
        """
        Create a new tab in the existing browser instance
        """
        if not self.browser:
            raise Exception("Browser not initialized. Call start_browser() first.")
        
        new_tab = await self.browser.get(url)
        await self._apply_stealth_settings_to_tab(new_tab)
        return new_tab
    
    async def _apply_stealth_settings_to_tab(self, tab: uc.Tab):
        """
        Apply stealth settings to a specific tab
        """
        # Similar stealth settings as main page
        await tab.evaluate("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined,
            });
        """)
    
    async def navigate_to(self, url: str, tab: Optional[uc.Tab] = None) -> uc.Tab:
        """
        Navigate to a URL with the specified or current tab
        """
        target_tab = tab or self.page
        if not target_tab:
            raise Exception("No tab available for navigation")
        
        await target_tab.get(url)
        
        # Wait for page to load
        await asyncio.sleep(random.uniform(2, 4))
        
        return target_tab
    
    async def get_current_page(self) -> Optional[uc.Tab]:
        """
        Get the current active page/tab
        """
        return self.page
    
    async def close_browser(self):
        """
        Close the browser and cleanup resources
        """
        if self.browser:
            try:
                self.browser.stop()
                self.browser = None
                self.page = None
            except Exception as e:
                print(f"Error closing browser: {e}")
    
    def is_browser_running(self) -> bool:
        """
        Check if browser is currently running
        """
        return self.browser is not None
    
    async def get_browser_info(self) -> Dict[str, Any]:
        """
        Get information about the current browser session
        """
        if not self.browser:
            return {"status": "not_running"}
        
        return {
            "status": "running",
            "headless": self.config['headless'],
            "proxy": self.config['proxy'],
            "user_agent": self.config['user_agent'],
            "window_size": self.config['window_size']
        }