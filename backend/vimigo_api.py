"""Vimigo API client for authentication and check-in operations."""
import httpx
from typing import Dict, Optional, Any
from datetime import datetime
from config import settings
from location_spoofer import location_spoofer


class VimigoAPIError(Exception):
    """Custom exception for Vimigo API errors."""
    pass


class VimigoClient:
    """Client for interacting with Vimigo API."""

    def __init__(self, email: str = None, password: str = None):
        """
        Initialize Vimigo API client.

        Args:
            email: Vimigo account email (defaults to config)
            password: Vimigo account password (defaults to config)
        """
        self.base_url = settings.vimigo_base_url
        self.email = email or settings.vimigo_email
        self.password = password or settings.vimigo_password
        self.session_token: Optional[str] = None
        self.user_data: Optional[Dict] = None
        self.client = httpx.AsyncClient(timeout=30.0)

    async def login(self, email: str = None, password: str = None) -> Dict[str, Any]:
        """
        Authenticate with Vimigo API.

        Args:
            email: Account email (optional, uses instance email if not provided)
            password: Account password (optional, uses instance password if not provided)

        Returns:
            Dictionary containing authentication response data

        Raises:
            VimigoAPIError: If authentication fails
        """
        login_email = email or self.email
        login_password = password or self.password

        if not login_email or not login_password:
            raise VimigoAPIError("Email and password are required for login")

        login_url = f"{self.base_url}{settings.vimigo_login_endpoint}"

        # Prepare login payload
        # Note: This may need adjustment based on actual API requirements
        payload = {
            "email": login_email,
            "password": login_password
        }

        try:
            response = await self.client.post(
                login_url,
                json=payload,
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "User-Agent": "Vimigo-CheckIn-Client/1.0"
                }
            )

            response.raise_for_status()
            data = response.json()

            # Store session token and user data
            # Note: The exact keys may vary based on actual API response
            self.session_token = data.get("token") or data.get("access_token")
            self.user_data = data.get("user") or data.get("data")

            return {
                "success": True,
                "message": "Login successful",
                "data": data
            }

        except httpx.HTTPStatusError as e:
            error_msg = f"Login failed: {e.response.status_code}"
            try:
                error_detail = e.response.json()
                error_msg += f" - {error_detail}"
            except:
                error_msg += f" - {e.response.text}"
            raise VimigoAPIError(error_msg)

        except Exception as e:
            raise VimigoAPIError(f"Login request failed: {str(e)}")

    async def checkin(self, latitude: float = None, longitude: float = None) -> Dict[str, Any]:
        """
        Perform check-in with spoofed GPS location.

        Args:
            latitude: Custom latitude (uses fixed location if not provided)
            longitude: Custom longitude (uses fixed location if not provided)

        Returns:
            Dictionary containing check-in response data

        Raises:
            VimigoAPIError: If check-in fails or user is not authenticated
        """
        if not self.session_token:
            raise VimigoAPIError("Not authenticated. Please login first.")

        # Use provided coordinates or fall back to spoofed location
        if latitude is not None and longitude is not None:
            location_data = {"latitude": latitude, "longitude": longitude}
        else:
            location_data = location_spoofer.get_spoofed_location()

        # Note: This endpoint URL is an educated guess and needs to be verified
        checkin_url = f"{self.base_url}/api/v3/attendance/checkin"

        # Prepare check-in payload
        # Note: Format may need adjustment based on actual API requirements
        payload = {
            "latitude": location_data["latitude"],
            "longitude": location_data["longitude"],
            "timestamp": datetime.now().isoformat(),
            "type": "checkin"
        }

        try:
            response = await self.client.post(
                checkin_url,
                json=payload,
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "Authorization": f"Bearer {self.session_token}",
                    "User-Agent": "Vimigo-CheckIn-Client/1.0"
                }
            )

            response.raise_for_status()
            data = response.json()

            return {
                "success": True,
                "message": "Check-in successful",
                "location": location_data,
                "timestamp": datetime.now().isoformat(),
                "data": data
            }

        except httpx.HTTPStatusError as e:
            error_msg = f"Check-in failed: {e.response.status_code}"
            try:
                error_detail = e.response.json()
                error_msg += f" - {error_detail}"
            except:
                error_msg += f" - {e.response.text}"
            raise VimigoAPIError(error_msg)

        except Exception as e:
            raise VimigoAPIError(f"Check-in request failed: {str(e)}")

    async def checkout(self, latitude: float = None, longitude: float = None) -> Dict[str, Any]:
        """
        Perform check-out with spoofed GPS location.

        Args:
            latitude: Custom latitude (uses fixed location if not provided)
            longitude: Custom longitude (uses fixed location if not provided)

        Returns:
            Dictionary containing check-out response data

        Raises:
            VimigoAPIError: If check-out fails or user is not authenticated
        """
        if not self.session_token:
            raise VimigoAPIError("Not authenticated. Please login first.")

        # Use provided coordinates or fall back to spoofed location
        if latitude is not None and longitude is not None:
            location_data = {"latitude": latitude, "longitude": longitude}
        else:
            location_data = location_spoofer.get_spoofed_location()

        # Note: This endpoint URL is an educated guess and needs to be verified
        checkout_url = f"{self.base_url}/api/v3/attendance/checkout"

        # Prepare check-out payload
        payload = {
            "latitude": location_data["latitude"],
            "longitude": location_data["longitude"],
            "timestamp": datetime.now().isoformat(),
            "type": "checkout"
        }

        try:
            response = await self.client.post(
                checkout_url,
                json=payload,
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "Authorization": f"Bearer {self.session_token}",
                    "User-Agent": "Vimigo-CheckIn-Client/1.0"
                }
            )

            response.raise_for_status()
            data = response.json()

            return {
                "success": True,
                "message": "Check-out successful",
                "location": location_data,
                "timestamp": datetime.now().isoformat(),
                "data": data
            }

        except httpx.HTTPStatusError as e:
            error_msg = f"Check-out failed: {e.response.status_code}"
            try:
                error_detail = e.response.json()
                error_msg += f" - {error_detail}"
            except:
                error_msg += f" - {e.response.text}"
            raise VimigoAPIError(error_msg)

        except Exception as e:
            raise VimigoAPIError(f"Check-out request failed: {str(e)}")

    async def get_status(self) -> Dict[str, Any]:
        """
        Get current authentication and session status.

        Returns:
            Dictionary containing status information
        """
        return {
            "authenticated": self.session_token is not None,
            "email": self.email,
            "has_token": bool(self.session_token),
            "user_data": self.user_data
        }

    async def close(self):
        """Close the HTTP client session."""
        await self.client.aclose()

    def __del__(self):
        """Cleanup when object is destroyed."""
        try:
            import asyncio
            asyncio.create_task(self.close())
        except:
            pass
