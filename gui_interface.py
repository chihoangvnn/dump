import sys
import asyncio
import json
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                             QWidget, QPushButton, QTextEdit, QLabel, QLineEdit, 
                             QProgressBar, QTabWidget, QGroupBox, QSpinBox, 
                             QCheckBox, QComboBox, QTableWidget, QTableWidgetItem,
                             QSplitter, QFileDialog, QMessageBox)
from PyQt6.QtCore import QThread, pyqtSignal, QTimer, Qt
from PyQt6.QtGui import QFont
from typing import Dict, Any
import time


class ScrapingWorker(QThread):
    """Worker thread for async scraping operations"""
    
    progress_update = pyqtSignal(str)
    stats_update = pyqtSignal(dict)
    data_scraped = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.is_running = False
        self.target_url = ""
        self.scraping_config = {}
        
    def configure(self, url: str, config: Dict[str, Any]):
        """Configure scraping parameters"""
        self.target_url = url
        self.scraping_config = config
        
    def run(self):
        """Main scraping loop"""
        try:
            # Create new event loop for this thread
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # Run the async scraping
            loop.run_until_complete(self._async_scraping())
            
        except Exception as e:
            self.error_occurred.emit(f"Scraping error: {str(e)}")
        finally:
            if hasattr(self, 'loop'):
                self.loop.close()
    
    async def _async_scraping(self):
        """Async scraping implementation"""
        try:
            from browser_manager import BrowserManager
            from scraping_logic import ScrapingLogic
            from data_pipeline import DataPipeline
            
            self.progress_update.emit("Initializing browser...")
            browser_manager = BrowserManager()
            scraping_logic = ScrapingLogic()
            data_pipeline = DataPipeline()
            
            # Start components
            await browser_manager.start_browser(
                headless=self.scraping_config.get('headless', False)
            )
            await data_pipeline.start_pipeline()
            
            self.progress_update.emit("Browser started, navigating to target...")
            
            # Navigate to target URL
            page = await browser_manager.get_current_page()
            await browser_manager.navigate_to(self.target_url, page)
            
            self.progress_update.emit("Page loaded, starting data extraction...")
            
            # Example scraping loop
            for i in range(self.scraping_config.get('max_pages', 5)):
                if not self.is_running:
                    break
                    
                # Simulate human scrolling
                await scraping_logic.simulate_human_scrolling(page)
                
                # Extract data (example selectors)
                selectors = {
                    'title': 'h1, .title, [data-title]',
                    'content': 'p, .content, .description',
                    'links': 'a[href]'
                }
                
                extracted_data = await scraping_logic.extract_page_data(page, selectors)
                
                # Send to data pipeline
                await data_pipeline.add_raw_data(
                    url=self.target_url,
                    title=extracted_data.get('title', 'Unknown'),
                    content=extracted_data,
                    metadata={'page_number': i + 1}
                )
                
                # Emit signals for GUI updates
                self.data_scraped.emit(extracted_data)
                self.stats_update.emit(data_pipeline.get_stats())
                
                self.progress_update.emit(f"Processed page {i + 1}")
                
                # Random delay between pages
                await asyncio.sleep(2)
            
            self.progress_update.emit("Scraping completed!")
            
            # Cleanup
            await data_pipeline.stop_pipeline()
            await browser_manager.close_browser()
            
        except Exception as e:
            self.error_occurred.emit(f"Async scraping error: {str(e)}")
    
    def stop_scraping(self):
        """Stop the scraping process"""
        self.is_running = False


class WebScrapingGUI(QMainWindow):
    """Main GUI application for web scraping tool"""
    
    def __init__(self):
        super().__init__()
        self.scraping_worker = None
        self.init_ui()
        
        # Timer for real-time updates
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_display)
        self.update_timer.start(1000)  # Update every second
        
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("Async Web Scraping Tool")
        self.setGeometry(100, 100, 1200, 800)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        
        # Create tabs
        tab_widget = QTabWidget()
        main_layout.addWidget(tab_widget)
        
        # Configuration tab
        config_tab = self.create_config_tab()
        tab_widget.addTab(config_tab, "Configuration")
        
        # Control tab
        control_tab = self.create_control_tab()
        tab_widget.addTab(control_tab, "Control & Monitor")
        
        # Data tab
        data_tab = self.create_data_tab()
        tab_widget.addTab(data_tab, "Data & Results")
        
        # Status bar
        self.statusBar().showMessage("Ready")
        
    def create_config_tab(self):
        """Create configuration tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # URL Configuration
        url_group = QGroupBox("Target Configuration")
        url_layout = QVBoxLayout(url_group)
        
        url_layout.addWidget(QLabel("Target URL:"))
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://example.com")
        url_layout.addWidget(self.url_input)
        
        layout.addWidget(url_group)
        
        # Browser Configuration
        browser_group = QGroupBox("Browser Settings")
        browser_layout = QVBoxLayout(browser_group)
        
        self.headless_checkbox = QCheckBox("Headless Mode")
        browser_layout.addWidget(self.headless_checkbox)
        
        browser_layout.addWidget(QLabel("User Agent:"))
        self.user_agent_combo = QComboBox()
        self.user_agent_combo.addItems([
            "Default",
            "Chrome Windows",
            "Chrome Mac", 
            "Firefox",
            "Safari"
        ])
        browser_layout.addWidget(self.user_agent_combo)
        
        layout.addWidget(browser_group)
        
        # Scraping Configuration
        scraping_group = QGroupBox("Scraping Settings")
        scraping_layout = QVBoxLayout(scraping_group)
        
        scraping_layout.addWidget(QLabel("Max Pages:"))
        self.max_pages_spinbox = QSpinBox()
        self.max_pages_spinbox.setRange(1, 100)
        self.max_pages_spinbox.setValue(5)
        scraping_layout.addWidget(self.max_pages_spinbox)
        
        scraping_layout.addWidget(QLabel("Delay between actions (seconds):"))
        self.delay_spinbox = QSpinBox()
        self.delay_spinbox.setRange(1, 30)
        self.delay_spinbox.setValue(3)
        scraping_layout.addWidget(self.delay_spinbox)
        
        layout.addWidget(scraping_group)
        
        # API Configuration
        api_group = QGroupBox("API Settings")
        api_layout = QVBoxLayout(api_group)
        
        api_layout.addWidget(QLabel("API Endpoint (optional):"))
        self.api_endpoint_input = QLineEdit()
        self.api_endpoint_input.setPlaceholderText("https://api.example.com/webhook")
        api_layout.addWidget(self.api_endpoint_input)
        
        layout.addWidget(api_group)
        
        return widget
    
    def create_control_tab(self):
        """Create control and monitoring tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Control buttons
        button_layout = QHBoxLayout()
        
        self.start_button = QPushButton("Start Scraping")
        self.start_button.clicked.connect(self.start_scraping)
        button_layout.addWidget(self.start_button)
        
        self.stop_button = QPushButton("Stop Scraping")
        self.stop_button.clicked.connect(self.stop_scraping)
        self.stop_button.setEnabled(False)
        button_layout.addWidget(self.stop_button)
        
        self.export_button = QPushButton("Export Data")
        self.export_button.clicked.connect(self.export_data)
        button_layout.addWidget(self.export_button)
        
        layout.addLayout(button_layout)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        layout.addWidget(self.progress_bar)
        
        # Statistics
        stats_group = QGroupBox("Statistics")
        stats_layout = QVBoxLayout(stats_group)
        
        self.stats_labels = {
            'processed': QLabel("Processed: 0"),
            'success': QLabel("Success: 0"),
            'failed': QLabel("Failed: 0"),
            'queue_size': QLabel("Queue Size: 0")
        }
        
        for label in self.stats_labels.values():
            stats_layout.addWidget(label)
            
        layout.addWidget(stats_group)
        
        # Log display
        log_group = QGroupBox("Activity Log")
        log_layout = QVBoxLayout(log_group)
        
        self.log_display = QTextEdit()
        self.log_display.setMaximumHeight(200)
        self.log_display.setFont(QFont("Courier", 9))
        log_layout.addWidget(self.log_display)
        
        layout.addWidget(log_group)
        
        return widget
    
    def create_data_tab(self):
        """Create data display tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Data table
        self.data_table = QTableWidget()
        self.data_table.setColumnCount(4)
        self.data_table.setHorizontalHeaderLabels(["URL", "Title", "Content", "Timestamp"])
        layout.addWidget(self.data_table)
        
        return widget
    
    def start_scraping(self):
        """Start the scraping process"""
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "Warning", "Please enter a target URL")
            return
        
        # Configure scraping
        config = {
            'headless': self.headless_checkbox.isChecked(),
            'max_pages': self.max_pages_spinbox.value(),
            'delay': self.delay_spinbox.value(),
            'api_endpoint': self.api_endpoint_input.text().strip()
        }
        
        # Start worker thread
        self.scraping_worker = ScrapingWorker()
        self.scraping_worker.configure(url, config)
        
        # Connect signals
        self.scraping_worker.progress_update.connect(self.update_progress)
        self.scraping_worker.stats_update.connect(self.update_stats)
        self.scraping_worker.data_scraped.connect(self.add_data_to_table)
        self.scraping_worker.error_occurred.connect(self.handle_error)
        
        # Update UI
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        
        # Start scraping
        self.scraping_worker.is_running = True
        self.scraping_worker.start()
        
        self.log_message("Scraping started...")
    
    def stop_scraping(self):
        """Stop the scraping process"""
        if self.scraping_worker:
            self.scraping_worker.stop_scraping()
            self.scraping_worker.wait()
        
        # Update UI
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.progress_bar.setRange(0, 1)
        self.progress_bar.setValue(1)
        
        self.log_message("Scraping stopped")
    
    def update_progress(self, message: str):
        """Update progress display"""
        self.statusBar().showMessage(message)
        self.log_message(message)
    
    def update_stats(self, stats: Dict[str, Any]):
        """Update statistics display"""
        self.stats_labels['processed'].setText(f"Processed: {stats.get('total_processed', 0)}")
        self.stats_labels['success'].setText(f"Success: {stats.get('total_success', 0)}")
        self.stats_labels['failed'].setText(f"Failed: {stats.get('total_failed', 0)}")
        self.stats_labels['queue_size'].setText(f"Queue Size: {stats.get('queue_size', 0)}")
    
    def add_data_to_table(self, data: Dict[str, Any]):
        """Add scraped data to the table"""
        row = self.data_table.rowCount()
        self.data_table.insertRow(row)
        
        # Add data to table
        url = data.get('_metadata', {}).get('url', 'Unknown')
        title = data.get('title', 'Unknown')
        content = str(data.get('content', ''))[:100] + "..."  # Truncate
        timestamp = time.strftime('%H:%M:%S', time.localtime())
        
        self.data_table.setItem(row, 0, QTableWidgetItem(url))
        self.data_table.setItem(row, 1, QTableWidgetItem(title))
        self.data_table.setItem(row, 2, QTableWidgetItem(content))
        self.data_table.setItem(row, 3, QTableWidgetItem(timestamp))
    
    def handle_error(self, error_message: str):
        """Handle errors from worker thread"""
        self.log_message(f"ERROR: {error_message}")
        QMessageBox.critical(self, "Error", error_message)
        self.stop_scraping()
    
    def log_message(self, message: str):
        """Add message to log display"""
        timestamp = time.strftime('%H:%M:%S')
        formatted_message = f"[{timestamp}] {message}"
        self.log_display.append(formatted_message)
        
        # Auto-scroll to bottom
        scrollbar = self.log_display.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def export_data(self):
        """Export scraped data to file"""
        filename, _ = QFileDialog.getSaveFileName(
            self, "Save Data", "scraped_data.json", "JSON Files (*.json)"
        )
        
        if filename:
            try:
                # Export table data
                data = []
                for row in range(self.data_table.rowCount()):
                    row_data = {}
                    for col in range(self.data_table.columnCount()):
                        item = self.data_table.item(row, col)
                        header = self.data_table.horizontalHeaderItem(col).text()
                        row_data[header] = item.text() if item else ""
                    data.append(row_data)
                
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                
                self.log_message(f"Data exported to {filename}")
                QMessageBox.information(self, "Success", f"Data exported to {filename}")
                
            except Exception as e:
                error_msg = f"Export failed: {str(e)}"
                self.log_message(error_msg)
                QMessageBox.critical(self, "Export Error", error_msg)
    
    def update_display(self):
        """Periodic display updates"""
        # This can be used for real-time updates
        pass
    
    def closeEvent(self, event):
        """Handle application close"""
        if self.scraping_worker and self.scraping_worker.isRunning():
            self.stop_scraping()
        event.accept()


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    window = WebScrapingGUI()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())