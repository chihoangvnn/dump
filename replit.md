# Async Web Scraping Tool

## Overview

This is a sophisticated async web scraping tool built with Python that combines stealth browser automation, human-like interaction simulation, and real-time data pipeline management. The application uses Nodriver (undetected Chrome driver) for browser automation and provides both GUI and console interfaces for web scraping operations.

The tool is designed to scrape websites while avoiding bot detection through human-like behavior simulation, asynchronous processing for high performance, and real-time data delivery via API integration. It features modular architecture with separate components for browser management, scraping logic, data pipeline processing, and user interface.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Core Architecture Pattern
The application follows an async-first architecture built around Python's `asyncio` library for maximum I/O concurrency. All major operations are designed as async functions to handle network requests, browser interactions, and data processing in parallel without blocking.

### Component Architecture
The system is organized into four main modules:

**BrowserManager**: Handles Nodriver browser initialization and configuration. Manages stealth settings, proxy configuration, user agent rotation, and browser lifecycle. Uses headless/headed modes and implements anti-detection measures through browser options and window management.

**ScrapingLogic**: Contains data extraction functions and human-like behavior simulation. Implements stealth techniques including random scrolling patterns, variable timing delays, flexible element selection (CSS selectors, XPath, text-based finding), and natural interaction patterns to avoid bot detection.

**DataPipeline**: Manages real-time data processing using `asyncio.Queue` as a buffer between scraping and API delivery. Implements producer-consumer pattern with configurable batch processing, worker pool management, and statistics tracking for performance monitoring.

**GUI Interface**: PyQt6-based graphical interface running on separate worker threads. Uses Qt signals/slots for thread-safe communication between async scraping operations and UI updates.

### Threading and Concurrency Model
The application uses a hybrid threading approach:
- Main async event loop handles all I/O operations (browser automation, HTTP requests, data processing)
- Separate QThread for GUI operations to maintain responsive interface
- Worker pool pattern in DataPipeline for concurrent API requests using `aiohttp.ClientSession`

### Data Flow Architecture
Follows a pipeline pattern: Browser scraping → Queue buffering → Batch processing → API delivery. The `asyncio.Queue` serves as the primary data buffer, enabling decoupled processing where scraping speed doesn't depend on API response times.

### Stealth and Human-like Simulation
Implements multiple anti-detection strategies:
- Random timing delays between actions using `random.uniform()`
- Realistic scrolling patterns with `page.evaluate("window.scrollTo...")`
- Flexible element selection strategies (CSS, XPath, text-based)
- Browser fingerprint management through custom user agents and window sizing
- Natural interaction simulation (gradual scrolling, pause patterns)

## External Dependencies

### Browser Automation
- **nodriver**: Undetected Chrome driver for stealth browser automation
- **BeautifulSoup**: HTML parsing and content extraction

### Async HTTP and Networking
- **aiohttp**: Asynchronous HTTP client for API integration and concurrent requests
- **asyncio**: Python's built-in async I/O framework for concurrency

### GUI Framework
- **PyQt6**: Cross-platform GUI framework with widgets for interface components
- Qt threading model for async operation integration

### Data Processing
- **json**: Built-in JSON handling for data serialization
- Python **dataclasses**: Type-safe data structures for scraped content

### Development and Utilities
- **random**: Random number generation for human-like behavior simulation
- **time**: Timing utilities for delays and timestamps
- **typing**: Type hints for better code maintainability

The application is designed to work with configurable API endpoints for data delivery but doesn't require specific database technologies, making it adaptable to various backend systems.