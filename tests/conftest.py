import sys
from pathlib import Path

import pytest

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))

from navigator import CareerNavigator  # noqa: E402


@pytest.fixture(scope="session")
def navigator():
    return CareerNavigator()


@pytest.fixture
def sample():
    return lambda name: (PROJECT / "samples" / name).read_bytes()
