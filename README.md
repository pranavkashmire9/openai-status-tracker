# OpenAI Status Tracker

An efficient, scalable Python-based solution for automatically tracking and logging service updates from the OpenAI Status Page.

## Features

- **Event-Based Monitoring**: Detects changes in service status and new incidents by comparing current states against the last known state from the OpenAI Status API.
- **Asynchronous & Scalable**: Built using `asyncio` and `aiohttp`, allowing the script to scale efficiently to monitor 100+ similar status pages without blocking.
- **Low Overhead**: Avoids inefficient page scraping by utilizing the standardized Statuspage.io JSON API (`summary.json`).
- **Clean Console Output**: Automatically logs affected products and the latest status messages in a structured timestamped format.

## Setup

### Prerequisites

- Python 3.7+
- `aiohttp` library

### Installation

```bash
pip install aiohttp
```

## Usage

### Running the Tracker

To start the live tracker, simply run:

```bash
python status_tracker.py
```

The script will:
1. Connect to the OpenAI Status Page.
2. Initialize its internal state.
3. Poll for updates every 60 seconds (configurable).
4. Print updates to the console only when a change is detected.

### Running Tests

A logic verification test script is included to demonstrate the event-based detection using mock data:

```bash
python test_status_tracker.py
```

## Project Structure

- `status_tracker.py`: Core logic for status monitoring and change detection.
- `test_status_tracker.py`: Verification suite with mock data for status updates.
- `README.md`: Project documentation and setup guide.

## Design Decisions

- **Asynchronous Polling**: Used `asyncio.gather` for fetching status updates, ensuring that even with hundreds of monitored pages, the script remains responsive and low on resource usage.
- **State Management**: Implemented a per-URL state dictionary for tracking component statuses and incident timestamps, enabling precise change detection.
- **Summary API**: Opted for the JSON Summary API over RSS for easier parsing and more structured access to component-level updates.
