"""
Re-export FixtureProvider as MockProvider for legacy test fixtures only.
"""

from engine.tests.fixtures.fixture_provider import FixtureProvider, MockProvider

__all__ = ["FixtureProvider", "MockProvider"]
