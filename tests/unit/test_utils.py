"""Tests for parser utils."""

import subprocess
import sys

import pytest

from circuit_maintenance_parser.utils import Geolocator

geolocator = Geolocator()


@pytest.mark.parametrize(
    "city, timezone",
    [
        ("North Bergen, NJ", "America/New_York"),
        ("Carlstadt, NJ", "America/New_York"),
        ("Atlanta, GA", "America/New_York"),
        ("New York, NY", "America/New_York"),
        ("Worcester, MA", "America/New_York"),
        ("Salt Lake City, Utah", "America/Denver"),
        ("Los Angeles, CA", "America/Los_Angeles"),
        ("Dublin, Ireland", "Europe/Dublin"),
        ("Barcelona, Spain", "Europe/Madrid"),
        ("Sydney, Australia", "Australia/Sydney"),
        ("Guadalajara, Spain", "Europe/Madrid"),
        ("Guadalajara, Mexico", "America/Mexico_City"),
    ],
)
def test_city_timezones(city, timezone):
    """Tests for utility timezone function."""
    assert geolocator.city_timezone(city) == timezone


@pytest.mark.parametrize(
    "city, coordinates",
    [
        # The country selects between cities that share a name
        ("London, Canada", (42.9836, -81.2497)),
        # Without a matching country, the first (most populated) city wins
        ("London, Nowhere", (51.5072, -0.1275)),
        # The name also appears in the country and admin_name columns of other cities
        ("Luxembourg", (49.6106, 6.1328)),
    ],
)
def test_get_location_from_local_file(city, coordinates):
    """The local DB resolves a city by country first, and by name otherwise."""
    assert geolocator.get_location_from_local_file(city) == coordinates


def test_get_location_from_local_file_unknown_city():
    """A city missing from the local DB is reported, so that the API can be tried."""
    with pytest.raises(ValueError):
        geolocator.get_location_from_local_file("Nowhereville, Nowhere")


def test_import_does_not_load_heavy_dependencies():
    """Importing the library doesn't pay for dependencies that only a few notifications need."""
    code = "import sys, circuit_maintenance_parser; print(*sys.modules)"
    modules = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.split()

    assert "circuit_maintenance_parser" in modules
    assert not {"pandas", "numpy", "openai", "geopy", "timezonefinder"} & set(modules)
