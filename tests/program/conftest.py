import pytest

from sim.plant import Plant
from sim.rig import Rig

FAST = {"refill_delay_irr": 0, "refill_delay_home": 0, "mains_stable": 0}


def _maker(pump_switch: bool):
    def _make(plant: Plant | None = None, **params) -> Rig:
        plant = plant or Plant()
        plant.pump_switch = pump_switch
        return Rig(plant=plant, params={**FAST, "pump_flow_switch_installed": int(pump_switch), **params})
    return _make


@pytest.fixture(params=["tank_switches_only", "with_pump_switch"])
def make_rig(request):
    """Rig with no refill delay and no mains-stable wait unless a test overrides them.
    Every test using it runs with and without the pump flow switch (X24, D522)."""
    return _maker(request.param == "with_pump_switch")


@pytest.fixture
def make_rig_with_pump_switch():
    """For behaviour that needs the pump flow switch (X24)."""
    return _maker(True)


@pytest.fixture
def make_rig_tanks_only():
    """The panel as first installed: flow switches on the two tank pipes only."""
    return _maker(False)
