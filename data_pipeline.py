import asyncio
import aiohttp
import json
import time
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, asdict


@dataclass
class ScrapedData:
    """Data structure for scraped information"""
    url: str
    title: str
    content: Dict[str, Any]
    timestamp: float
    metadata: Dict[str, Any]


class DataPipeline:
    """
    Manages asyncio.Queue for data buffering and API integration
    Handles real-time data processing and delivery
    """
    
    def __init__(self, api_endpoint: str = None, batch_size: int = 10, 
                 max_workers: int = 3):
        self.api_endpoint = api_endpoint
        self.batch_size = batch_size
        self.max_workers = max_workers
        
        # Async queues for data flow
        self.data_queue = asyncio.Queue()
        self.failed_queue = asyncio.Queue()
        
        # Worker management
        self.workers = []
        self.is_running = False
        
        # Statistics
        self.stats = {
            'total_processed': 0,
            'total_success': 0,
            'total_failed': 0,
            'queue_size': 0,
            'last_processed': None
        }
        
        # Callbacks for GUI updates
        self.on_data_processed: Optional[Callable] = None
        self.on_stats_updated: Optional[Callable] = None
        
    async def start_pipeline(self):
        """Start the data processing pipeline"""
        if self.is_running:
            return
            
        self.is_running = True
        
        # Start worker tasks
        for i in range(self.max_workers):
            worker = asyncio.create_task(self._worker(f"worker-{i}"))
            self.workers.append(worker)
            
        print(f"Data pipeline started with {self.max_workers} workers")
        
    async def stop_pipeline(self):
        """Stop the data processing pipeline"""
        self.is_running = False
        
        # Cancel all workers
        for worker in self.workers:
            worker.cancel()
            
        # Wait for workers to finish
        await asyncio.gather(*self.workers, return_exceptions=True)
        self.workers.clear()
        
        print("Data pipeline stopped")
    
    async def add_data(self, scraped_data: ScrapedData):
        """Add scraped data to processing queue"""
        await self.data_queue.put(scraped_data)
        self.stats['queue_size'] = self.data_queue.qsize()
        
        if self.on_stats_updated:
            self.on_stats_updated(self.stats)
    
    async def add_raw_data(self, url: str, title: str, content: Dict[str, Any], 
                          metadata: Dict[str, Any] = None):
        """Convenience method to add raw data"""
        scraped_data = ScrapedData(
            url=url,
            title=title,
            content=content,
            timestamp=time.time(),
            metadata=metadata or {}
        )
        await self.add_data(scraped_data)
    
    async def _worker(self, worker_name: str):
        """Worker task for processing data"""
        print(f"Worker {worker_name} started")
        
        while self.is_running:
            try:
                # Get data from queue with timeout
                try:
                    data_batch = []
                    
                    # Collect batch of data
                    for _ in range(self.batch_size):
                        try:
                            data = await asyncio.wait_for(
                                self.data_queue.get(), timeout=1.0
                            )
                            data_batch.append(data)
                        except asyncio.TimeoutError:
                            break
                    
                    if not data_batch:
                        continue
                    
                    # Process the batch
                    await self._process_batch(data_batch, worker_name)
                    
                except Exception as e:
                    print(f"Worker {worker_name} error: {e}")
                    await asyncio.sleep(1)
                    
            except asyncio.CancelledError:
                break
        
        print(f"Worker {worker_name} stopped")
    
    async def _process_batch(self, data_batch: List[ScrapedData], worker_name: str):
        """Process a batch of scraped data"""
        if not data_batch:
            return
            
        try:
            # Process locally first (save to file, cache, etc.)
            await self._save_data_locally(data_batch)
            
            # Send to API if endpoint is configured
            if self.api_endpoint:
                await self._send_to_api(data_batch)
            
            # Update statistics
            self.stats['total_processed'] += len(data_batch)
            self.stats['total_success'] += len(data_batch)
            self.stats['last_processed'] = time.time()
            self.stats['queue_size'] = self.data_queue.qsize()
            
            # Notify callbacks
            if self.on_data_processed:
                for data in data_batch:
                    self.on_data_processed(data)
                    
            if self.on_stats_updated:
                self.on_stats_updated(self.stats)
                
            print(f"{worker_name} processed {len(data_batch)} items")
            
        except Exception as e:
            print(f"Batch processing error in {worker_name}: {e}")
            
            # Add failed items to retry queue
            for data in data_batch:
                await self.failed_queue.put(data)
                
            self.stats['total_failed'] += len(data_batch)
            
    async def _save_data_locally(self, data_batch: List[ScrapedData]):
        """Save data to local JSON file"""
        try:
            # Convert to serializable format
            serializable_data = [asdict(data) for data in data_batch]
            
            # Append to JSON file
            filename = f"scraped_data_{int(time.time())}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(serializable_data, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            print(f"Local save error: {e}")
    
    async def _send_to_api(self, data_batch: List[ScrapedData]):
        """Send data batch to external API"""
        if not self.api_endpoint:
            return
            
        try:
            # Prepare data for API
            api_data = [asdict(data) for data in data_batch]
            
            # Create HTTP session
            timeout = aiohttp.ClientTimeout(total=30)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                
                # Send POST request
                headers = {
                    'Content-Type': 'application/json',
                    'User-Agent': 'WebScraper/1.0'
                }
                
                async with session.post(
                    self.api_endpoint,
                    json=api_data,
                    headers=headers
                ) as response:
                    
                    if response.status == 200:
                        print(f"Successfully sent {len(data_batch)} items to API")
                    else:
                        raise Exception(f"API error: {response.status}")
                        
        except Exception as e:
            print(f"API send error: {e}")
            raise
    
    async def retry_failed_data(self):
        """Retry processing failed data"""
        retry_count = 0
        
        while not self.failed_queue.empty():
            try:
                failed_data = await self.failed_queue.get()
                await self.add_data(failed_data)
                retry_count += 1
            except Exception as e:
                print(f"Retry error: {e}")
                break
        
        if retry_count > 0:
            print(f"Retried {retry_count} failed items")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get current pipeline statistics"""
        self.stats['queue_size'] = self.data_queue.qsize()
        self.stats['failed_queue_size'] = self.failed_queue.qsize()
        return self.stats.copy()
    
    def set_api_endpoint(self, endpoint: str):
        """Set or update API endpoint"""
        self.api_endpoint = endpoint
        print(f"API endpoint set to: {endpoint}")
    
    def set_callbacks(self, on_data_processed: Callable = None, 
                     on_stats_updated: Callable = None):
        """Set callback functions for GUI updates"""
        self.on_data_processed = on_data_processed
        self.on_stats_updated = on_stats_updated
    
    async def export_data(self, filename: str, format: str = 'json'):
        """Export all processed data to file"""
        try:
            # This is a simple implementation
            # In a real application, you'd want to read from a database
            all_data = []
            
            # For now, return current stats as export
            export_data = {
                'export_timestamp': time.time(),
                'stats': self.get_stats(),
                'note': 'Full data export requires database integration'
            }
            
            if format.lower() == 'json':
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(export_data, f, indent=2, ensure_ascii=False)
            else:
                raise ValueError(f"Unsupported format: {format}")
                
            print(f"Data exported to {filename}")
            
        except Exception as e:
            print(f"Export error: {e}")
            raise