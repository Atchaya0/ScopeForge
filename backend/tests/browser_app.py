"""Isolated Playwright server using real analysis pipeline and a labelled provider fixture."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.main import create_app
from app.providers import ProviderError, configured_provider
from test_analysis import FixtureProvider, candidate


class BrowserProvider:
    async def structured(self, instruction, data, schema):
        if data["source"] != "Build a dashboard. No login required.":
            raise ProviderError("Synthetic provider outage.")
        fixture = FixtureProvider([
            candidate("Dashboard", "Build a dashboard", "scope"),
            candidate("Login", "No login required", "functionality", "b", "negative"),
        ])
        return await fixture.structured(instruction, data, schema)


app = create_app(rate_limit=50)
app.dependency_overrides[configured_provider] = BrowserProvider
