import asyncio
import json
from status_tracker import StatusMonitor
from datetime import datetime

class MockResponse:
    def __init__(self, data):
        self._data = data
        self.status = 200

    async def json(self):
        return self._data

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass

class MockSession:
    def __init__(self, data_sequence):
        self.data_sequence = data_sequence
        self.call_count = 0

    def get(self, url):
        data = self.data_sequence[min(self.call_count, len(self.data_sequence)-1)]
        self.call_count += 1
        return MockResponse(data)

async def test_monitor():
    print("--- Running Status Tracker Logic Test ---")
    
    # Mock data sequence
    initial_data = {
        "page": {"name": "Test Status"},
        "components": [{"id": "c1", "name": "API", "status": "operational"}],
        "incidents": []
    }
    
    update_data = {
        "page": {"name": "Test Status"},
        "components": [{"id": "c1", "name": "API", "status": "degraded_performance"}],
        "incidents": [{
            "id": "i1",
            "name": "Degradation issue",
            "status": "investigating",
            "updated_at": "2025-11-03T14:32:00Z",
            "incident_updates": [{"body": "We are investigating degraded performance."}]
        }]
    }

    monitor = StatusMonitor(["http://mock.url"], interval=1)
    mock_session = MockSession([initial_data, update_data])
    monitor.session = mock_session

    # Step 1: Initial load
    print("\n[Step 1] Initial Load")
    monitor.process_update("http://mock.url", await mock_session.get("http://mock.url").json())
    
    # Step 2: Update detection
    print("\n[Step 2] Update Detection")
    monitor.process_update("http://mock.url", await mock_session.get("http://mock.url").json())

if __name__ == "__main__":
    asyncio.run(test_monitor())
