#!/usr/bin/env python3
"""
Async Web Scraping Tool - Main Application
Integrates BrowserManager, ScrapingLogic, DataPipeline with PyQt6 GUI
"""

import sys
import os
import asyncio
from PyQt6.QtWidgets import QApplication

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from gui_interface import WebScrapingGUI, main as gui_main
    from browser_manager import BrowserManager
    from scraping_logic import ScrapingLogic
    from data_pipeline import DataPipeline
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure all modules are in the same directory")
    sys.exit(1)


def main():
    """Main application entry point"""
    print("Starting Async Web Scraping Tool...")
    print("Modules imported successfully:")
    print("- BrowserManager: ✓")
    print("- ScrapingLogic: ✓") 
    print("- DataPipeline: ✓")
    print("- GUI Interface: ✓")
    
    try:
        # Start the PyQt6 application
        app = QApplication(sys.argv)
        
        print("PyQt6 application initialized")
        print("Creating main window...")
        
        window = WebScrapingGUI()
        window.show()
        
        print("GUI started successfully!")
        print("Application ready for use.")
        
        # Run the application
        return app.exec()
        
    except Exception as e:
        print(f"Application error: {e}")
        return 1


async def test_modules():
    """Test individual modules functionality"""
    print("\nTesting modules...")
    
    try:
        # Test BrowserManager
        print("Testing BrowserManager...")
        browser_manager = BrowserManager()
        print("BrowserManager initialized ✓")
        
        # Test ScrapingLogic
        print("Testing ScrapingLogic...")
        scraping_logic = ScrapingLogic()
        print("ScrapingLogic initialized ✓")
        
        # Test DataPipeline
        print("Testing DataPipeline...")
        data_pipeline = DataPipeline()
        await data_pipeline.start_pipeline()
        await data_pipeline.stop_pipeline()
        print("DataPipeline test completed ✓")
        
        print("All modules tested successfully!")
        
    except Exception as e:
        print(f"Module test error: {e}")


if __name__ == "__main__":
    print("=" * 50)
    print("ASYNC WEB SCRAPING TOOL")
    print("=" * 50)
    
    # Run module tests first
    try:
        asyncio.run(test_modules())
    except Exception as e:
        print(f"Module test failed: {e}")
    
    # Start the main GUI application
    print("\nStarting main application...")
    exit_code = main()
    
    print(f"\nApplication exited with code: {exit_code}")
    sys.exit(exit_code)