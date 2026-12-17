import pytest

from src.data_loader import load


@pytest.fixture(scope="session")
def report():
    """Initialize both artifacts on clean checkouts, independent of test order."""
    return load()
