"""FastAPI server for Vimigo check-in automation."""
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
import logging

from vimigo_api import VimigoClient, VimigoAPIError
from location_spoofer import location_spoofer
from config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Vimigo Check-in API",
    description="Automated check-in system with location spoofing for Vimigo",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global client instance
vimigo_client: Optional[VimigoClient] = None


# Pydantic models for request/response
class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LocationUpdate(BaseModel):
    latitude: float
    longitude: float


class CheckInRequest(BaseModel):
    latitude: Optional[float] = None
    longitude: Optional[float] = None


# API Endpoints
@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Vimigo Check-in API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "login": "POST /api/login",
            "checkin": "POST /api/checkin",
            "checkout": "POST /api/checkout",
            "status": "GET /api/status",
            "location": "GET /api/location",
            "update_location": "PUT /api/location"
        }
    }


@app.post("/api/login")
async def login(credentials: LoginRequest):
    """
    Authenticate with Vimigo API.

    Args:
        credentials: Email and password

    Returns:
        Authentication response with token
    """
    global vimigo_client

    try:
        # Create new client instance
        vimigo_client = VimigoClient(
            email=credentials.email,
            password=credentials.password
        )

        # Attempt login
        result = await vimigo_client.login()
        logger.info(f"Login successful for {credentials.email}")

        return {
            "success": True,
            "message": "Authentication successful",
            "timestamp": datetime.now().isoformat(),
            "data": result
        }

    except VimigoAPIError as e:
        logger.error(f"Login failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error during login: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@app.post("/api/checkin")
async def checkin(request: CheckInRequest = CheckInRequest()):
    """
    Perform check-in with spoofed location.

    Args:
        request: Optional custom coordinates (uses fixed location if not provided)

    Returns:
        Check-in confirmation
    """
    global vimigo_client

    if not vimigo_client:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated. Please login first."
        )

    try:
        result = await vimigo_client.checkin(
            latitude=request.latitude,
            longitude=request.longitude
        )
        logger.info(f"Check-in successful at {result['location']}")

        return {
            "success": True,
            "message": "Check-in successful",
            "timestamp": datetime.now().isoformat(),
            "location": result["location"],
            "data": result
        }

    except VimigoAPIError as e:
        logger.error(f"Check-in failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error during check-in: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@app.post("/api/checkout")
async def checkout(request: CheckInRequest = CheckInRequest()):
    """
    Perform check-out with spoofed location.

    Args:
        request: Optional custom coordinates (uses fixed location if not provided)

    Returns:
        Check-out confirmation
    """
    global vimigo_client

    if not vimigo_client:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated. Please login first."
        )

    try:
        result = await vimigo_client.checkout(
            latitude=request.latitude,
            longitude=request.longitude
        )
        logger.info(f"Check-out successful at {result['location']}")

        return {
            "success": True,
            "message": "Check-out successful",
            "timestamp": datetime.now().isoformat(),
            "location": result["location"],
            "data": result
        }

    except VimigoAPIError as e:
        logger.error(f"Check-out failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error during check-out: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@app.get("/api/status")
async def get_status():
    """
    Get current authentication and configuration status.

    Returns:
        Status information
    """
    global vimigo_client

    if vimigo_client:
        client_status = await vimigo_client.get_status()
    else:
        client_status = {"authenticated": False}

    return {
        "api_status": "running",
        "authentication": client_status,
        "fixed_location": location_spoofer.get_spoofed_location(),
        "timestamp": datetime.now().isoformat()
    }


@app.get("/api/location")
async def get_location():
    """
    Get current fixed location coordinates.

    Returns:
        Current spoofed location
    """
    return {
        "location": location_spoofer.get_spoofed_location(),
        "message": "This is the fixed location that will be used for check-ins"
    }


@app.put("/api/location")
async def update_location(location: LocationUpdate):
    """
    Update the fixed location coordinates.

    Args:
        location: New latitude and longitude

    Returns:
        Updated location confirmation
    """
    try:
        location_spoofer.update_location(
            latitude=location.latitude,
            longitude=location.longitude
        )
        logger.info(f"Location updated to {location.latitude}, {location.longitude}")

        return {
            "success": True,
            "message": "Location updated successfully",
            "location": location_spoofer.get_spoofed_location(),
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        logger.error(f"Failed to update location: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to update location: {str(e)}"
        )


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown."""
    global vimigo_client
    if vimigo_client:
        await vimigo_client.close()
        logger.info("Vimigo client closed")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.backend_host,
        port=settings.backend_port,
        reload=True
    )
