"""Location spoofing module for Vimigo check-in."""
from typing import Dict, Tuple
from config import settings


class LocationSpoofer:
    """Handles GPS coordinate spoofing for check-in requests."""

    def __init__(self, latitude: float = None, longitude: float = None):
        """
        Initialize location spoofer with fixed coordinates.

        Args:
            latitude: Fixed latitude coordinate (defaults to config value)
            longitude: Fixed longitude coordinate (defaults to config value)
        """
        self.latitude = latitude or settings.fixed_latitude
        self.longitude = longitude or settings.fixed_longitude

    def get_spoofed_location(self) -> Dict[str, float]:
        """
        Get the spoofed GPS coordinates.

        Returns:
            Dictionary with latitude and longitude
        """
        return {
            "latitude": self.latitude,
            "longitude": self.longitude
        }

    def get_location_tuple(self) -> Tuple[float, float]:
        """
        Get location as a tuple (lat, long).

        Returns:
            Tuple of (latitude, longitude)
        """
        return (self.latitude, self.longitude)

    def update_location(self, latitude: float, longitude: float) -> None:
        """
        Update the fixed location coordinates.

        Args:
            latitude: New latitude value
            longitude: New longitude value
        """
        self.latitude = latitude
        self.longitude = longitude

    def format_for_api(self) -> Dict[str, any]:
        """
        Format location data for Vimigo API request.
        Note: The exact format may need to be adjusted based on actual API requirements.

        Returns:
            Dictionary formatted for API payload
        """
        return {
            "lat": self.latitude,
            "lng": self.longitude,
            "latitude": self.latitude,
            "longitude": self.longitude
        }

    def __repr__(self) -> str:
        """String representation of the location."""
        return f"LocationSpoofer(lat={self.latitude}, lng={self.longitude})"


# Global location spoofer instance
location_spoofer = LocationSpoofer()
