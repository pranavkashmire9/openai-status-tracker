import asyncio
import aiohttp
import json
from datetime import datetime
import sys

class StatusMonitor:
    def __init__(self, urls, interval=60):
        """
        :param urls: List of Statuspage.io summary API URLs
        :param interval: Polling interval in seconds
        """
        self.urls = urls
        self.interval = interval
        self.states = {}  # Store last known state for each URL
        self.session = None

    async def fetch_status(self, url):
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    print(f"[{datetime.now()}] Error: Failed to fetch {url} (Status: {response.status})")
                    return None
        except Exception as e:
            print(f"[{datetime.now()}] Error fetching {url}: {e}")
            return None

    def process_update(self, url, data):
        if not data:
            return

        page_name = data.get("page", {}).get("name", "Unknown Page")
        components = data.get("components", [])
        incidents = data.get("incidents", [])

        if url not in self.states:
            # Initial load - just store the current state
            self.states[url] = {
                "components": {c["id"]: c["status"] for c in components},
                "incidents": {i["id"]: i["updated_at"] for i in incidents}
            }
            print(f"[{datetime.now()}] Started monitoring: {page_name}")
            return

        prev_state = self.states[url]
        
        # Check for component changes
        for component in components:
            c_id = component["id"]
            c_name = component["name"]
            c_status = component["status"]
            
            if c_id in prev_state["components"]:
                if prev_state["components"][c_id] != c_status:
                    print(f"[{datetime.now()}] Product: {page_name} - {c_name}")
                    print(f"Status: {c_status.replace('_', ' ').capitalize()}")
                    prev_state["components"][c_id] = c_status
            else:
                # New component detected
                prev_state["components"][c_id] = c_status

        # Check for incident updates
        for incident in incidents:
            i_id = incident["id"]
            i_updated = incident["updated_at"]
            i_name = incident["name"]
            latest_update = incident["incident_updates"][0]["body"] if incident.get("incident_updates") else "No details available"
            
            if i_id in prev_state["incidents"]:
                if prev_state["incidents"][i_id] != i_updated:
                    print(f"[{datetime.now()}] Product: {page_name} - {i_name}")
                    print(f"Status: UPDATE - {latest_update}")
                    prev_state["incidents"][i_id] = i_updated
            else:
                # New incident detected
                print(f"[{datetime.now()}] Product: {page_name} - NEW INCIDENT: {i_name}")
                print(f"Status: {latest_update}")
                prev_state["incidents"][i_id] = i_updated

    async def fetch_current_status(self):
        async with aiohttp.ClientSession() as session:
            self.session = session
            tasks = [self.fetch_status(url) for url in self.urls]
            results = await asyncio.gather(*tasks)
            
            # Simple aggregation for API response
            status_data = []
            for url, data in zip(self.urls, results):
                if data:
                    page_name = data.get("page", {}).get("name", "Unknown Page")
                    status_data.append({
                        "page": page_name,
                        "status": data.get("status", {}),
                        "components": data.get("components", []),
                        "incidents": data.get("incidents", [])
                    })
            return status_data

    async def run(self):
        async with aiohttp.ClientSession() as session:
            self.session = session
            while True:
                results = await asyncio.gather(*[self.fetch_status(url) for url in self.urls])
                for url, data in zip(self.urls, results):
                    self.process_update(url, data)
                await asyncio.sleep(self.interval)

if __name__ == "__main__":
    # OpenAI Status Page Summary API URL
    OPENAI_STATUS_URL = "https://status.openai.com/api/v2/summary.json"
    MONITORED_URLS = [OPENAI_STATUS_URL]
    POLL_INTERVAL = 60
    
    monitor = StatusMonitor(MONITORED_URLS, interval=POLL_INTERVAL)
    
    print("--- OpenAI Status Tracker ---")
    print(f"Monitoring {len(MONITORED_URLS)} page(s) every {POLL_INTERVAL} seconds...")
    try:
        asyncio.run(monitor.run())
    except KeyboardInterrupt:
        print("\nTracker stopped.")
        sys.exit(0)
