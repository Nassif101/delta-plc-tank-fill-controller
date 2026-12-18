import pytest

from sim.plant import Plant
from sim.rig import Rig

FAST = {"refill_delay_irr": 0, "refill_delay_home": 0, "mains_stable": 0}


@pytest.fixture
def make_rig():
    """Rig with no refill delay and no mains-stable wait unless a test overrides them."""
    def _make(plant: Plant | None = None, **params) -> Rig:
        merged = {**FAST, **params}
        return Rig(plant=plant, params=merged)
    return _make

