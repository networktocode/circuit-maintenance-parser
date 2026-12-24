"""Utility functions for the library."""

import csv
import datetime
import functools
import logging
import os
from typing import Dict, List, Tuple

import pytz

from .errors import ParserError

logger = logging.getLogger(__name__)

dirname = os.path.dirname(__file__)


class classproperty:  # pylint: disable=invalid-name,too-few-public-methods
    """Simple class-level equivalent of an @property."""

    def __init__(self, method):
        """Wrap a method."""
        self.getter = method

    def __get__(self, _, cls):
        """Call the wrapped method."""
        return self.getter(cls)


@functools.lru_cache(maxsize=1024)
def find_city_rows(city_name: str) -> List[Dict[str, str]]:
    """Return the locations DB rows whose `city_ascii` is `city_name`, in file order.

    A notification refers to one city, so only the lines that mention it are parsed instead of the whole DB.
    """
    with open(os.path.join(dirname, "data", "worldcities.csv"), "rb") as csvfile:
        content = csvfile.read()

    needle = f',"{city_name}",'.encode("utf-8")
    lines = [content[: content.index(b"\n")]]
    position = content.find(needle)
    while position != -1:
        line_end = content.index(b"\n", position)
        lines.append(content[content.rindex(b"\n", 0, position) + 1 : line_end])
        position = content.find(needle, line_end)

    # The needle can also match other columns, such as the country.
    rows = csv.DictReader(line.decode("utf-8") for line in lines)
    return [row for row in rows if row["city_ascii"] == city_name]


class Geolocator:
    """Class to obtain Geo Location coordinates."""

    # Keeping caching of timezone in the class
    _timezone = None

    @classproperty
    def timezone(cls):  # pylint: disable=no-self-argument
        """Load the timezone resolver."""
        if cls._timezone is None:
            # Startup cost: timezonefinder loads numpy and only the providers that report a city need it.
            from timezonefinder import TimezoneFinder  # type: ignore  # pylint: disable=import-outside-toplevel

            cls._timezone = TimezoneFinder()
            logger.info("Loaded local timezone resolver.")
        return cls._timezone

    def get_location(self, city: str) -> Tuple[float, float]:
        """Get location."""
        try:
            location_coordinates = self.get_location_from_local_file(city)
        except ValueError:
            location_coordinates = self.get_location_from_api(city)

        logger.debug(
            "Resolved city %s to coordinates: lat %s - lon %s",
            city,
            location_coordinates[0],
            location_coordinates[1],
        )
        return location_coordinates

    def get_location_from_local_file(self, city: str) -> Tuple[float, float]:
        """Get location from Local DB."""
        city_name = city.split(", ")[0]
        country = city.split(", ")[-1]

        rows = find_city_rows(city_name)
        if rows:
            # Last entry wins for the same city and country, first entry wins if only the city matches
            in_country = [row for row in rows if row["country"] == country]
            row = in_country[-1] if in_country else rows[0]
            lat, lng = float(row["lat"]), float(row["lng"])
            if lat and lng:
                logger.debug("Resolved %s to lat %s, lon %s from local locations DB.", city, lat, lng)
                return (lat, lng)

        logger.debug("City %s was not resolvable in the local locations DB.", city)
        raise ValueError

    @staticmethod
    def get_location_from_api(city: str) -> Tuple[float, float]:
        """Get location from API."""
        # Startup cost: geopy loads requests and is only needed for cities missing from the local locations DB.
        import backoff  # type: ignore  # pylint: disable=import-outside-toplevel
        from geopy.exc import (  # type: ignore  # pylint: disable=import-outside-toplevel
            GeocoderServiceError,
            GeocoderTimedOut,
            GeocoderUnavailable,
        )
        from geopy.geocoders import Nominatim  # type: ignore  # pylint: disable=import-outside-toplevel

        geocode = backoff.on_exception(
            backoff.expo,
            (GeocoderUnavailable, GeocoderTimedOut, GeocoderServiceError),
            max_time=10,
            logger=logger,
        )(Nominatim(user_agent="circuit_maintenance").geocode)
        location = geocode(city)  # API call to OpenStreetMap web service
        logger.debug("Resolved %s to %s from OpenStreetMap webservice.", city, location)
        return (location.latitude, location.longitude)

    def city_timezone(self, city: str) -> str:
        """Get the timezone for a given city.

        Args:
            city (str): Geographic location name
        """
        if self.timezone is not None:
            try:
                latitude, longitude = self.get_location(city)
                timezone = self.timezone.timezone_at(lat=latitude, lng=longitude)  # pylint: disable=no-member
                if not timezone:
                    # In some cases, given a latitued and longitued, the tzwhere library returns
                    # an empty timezone, so we try with the coordinates from the API as an alternative
                    latitude, longitude = self.get_location_from_api(city)
                    timezone = self.timezone.timezone_at(lat=latitude, lng=longitude)  # pylint: disable=no-member

                if timezone:
                    logger.debug("Matched city %s to timezone %s", city, timezone)
                    return timezone
            except Exception as exc:
                logger.error("Cannot obtain the timezone for city %s: %s", city, exc)
                raise ParserError(  # pylint: disable=raise-missing-from
                    f"Cannot obtain the timezone for city {city}: {exc}"
                )
        raise ParserError("Timezone resolution not properly initalized.")


def convert_timezone(time_str) -> datetime.datetime:
    """
    Converts a string representing a date/time in the format 'MM/DD/YY HH:MM Timezone' to a datetime object in UTC.

    Args:
        time_str (str): A string representing a date/time followed by a timezone abbreviation.

    Returns:
        datetime: A datetime object representing the converted date/time in UTC.

    Example:
        convert_timezone("01/20/24 06:00 ET")
    """
    # Convert timezone abbreviation to timezone string for pytz.
    timezone_mapping = {
        "ET": "US/Eastern",
        "CT": "US/Central",
        "MT": "US/Mountain",
        "PT": "US/Pacific",
        # Add more mappings as needed
    }

    datetime_str, tz_abbr = time_str.rsplit(maxsplit=1)
    # Parse the datetime string
    dt_time = datetime.datetime.strptime(datetime_str, "%m/%d/%y %H:%M")

    timezone = timezone_mapping.get(tz_abbr)
    if timezone is None:
        try:
            # Get the timezone object
            tz_zone = pytz.timezone(tz_abbr)
        except ValueError as exc:
            raise ValueError("Timezone not found: " + str(exc))  # pylint: disable=raise-missing-from
    else:
        # Get the timezone object
        tz_zone = pytz.timezone(timezone)

    # Convert to the specified timezone
    dt_time = tz_zone.localize(dt_time)

    # Convert to UTC
    dt_utc = dt_time.astimezone(pytz.utc)

    return dt_utc


def rgetattr(obj, attr):
    """Recursive GetAttr to look for nested attributes."""
    nested_value = getattr(obj, attr)
    if not nested_value:
        return obj
    return rgetattr(nested_value, attr)
