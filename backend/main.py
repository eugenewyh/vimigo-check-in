"""FastAPI server for Vimigo check-in automation using browser automation."""
from fastapi import FastAPI, HTTPException, status, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
import logging
from pathlib import Path

from browser_automation import VimigoBrowserAutomation
from location_spoofer import location_spoofer
from config import settings
from history_logger import HistoryLogger, create_history_entry

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Vimigo Check-in API (Browser Automation)",
    description="Automated check-in system with location spoofing for Vimigo using headless Chrome",
    version="2.0.0"
)

# Add CORS middleware
# Configure allowed origins based on environment
import os
allowed_origins = os.getenv("ALLOWED_ORIGINS", "*").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins if allowed_origins != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global browser automation instance
browser_client: Optional[VimigoBrowserAutomation] = None
history_logger = HistoryLogger(Path(settings.history_file).expanduser())


def record_history(action: str, success: bool, message: str, details: dict):
    """Safely append events to the history log."""
    try:
        entry = create_history_entry(action, success, message, details)
        history_logger.append(entry)
    except Exception as e:
        logger.warning(f"Failed to record history entry: {e}")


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


def require_api_key(x_api_key: Optional[str] = Header(default=None, alias="x-api-key")) -> bool:
    """
    Basic API key verification for automation endpoints.
    """
    expected_key = settings.automation_api_key

    if not expected_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Automation API key not configured on the server."
        )

    if x_api_key != expected_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key."
        )

    return True


# API Endpoints
@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Vimigo Check-in API (Browser Automation)",
        "version": "2.0.0",
        "method": "Headless Chrome with Playwright",
        "status": "running",
        "endpoints": {
            "login": "POST /api/login",
            "checkin": "POST /api/checkin",
            "checkout": "POST /api/checkout",
            "status": "GET /api/status",
            "location": "GET /api/location",
            "update_location": "PUT /api/location",
            "screenshot": "GET /api/screenshot",
            "quick_checkin": "POST /api/quick-checkin"
        }
    }


@app.post("/api/login")
async def login(credentials: LoginRequest):
    """
    Authenticate with Vimigo using browser automation.

    Args:
        credentials: Email and password

    Returns:
        Authentication response
    """
    global browser_client

    try:
        # Create new browser automation instance
        browser_client = VimigoBrowserAutomation(
            email=credentials.email,
            password=credentials.password,
            headless=True  # Run in headless mode
        )

        # Attempt login using browser automation
        result = await browser_client.login()

        if result.get("success"):
            logger.info(f"Login successful for {credentials.email}")
            record_history(
                action="login",
                success=True,
                message="Authentication successful",
                details={"email": credentials.email},
            )
            return {
                "success": True,
                "message": "Authentication successful using browser automation",
                "timestamp": datetime.now().isoformat(),
                "method": "headless_chrome"
            }
        else:
            logger.error(f"Login failed: {result.get('message')}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=result.get('message', 'Login failed')
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error during login: {str(e)}")
        # Cleanup browser on error
        if browser_client:
            try:
                await browser_client.close()
            except:
                pass
            browser_client = None

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Login failed: {str(e)}"
        )


@app.post("/api/checkin")
async def checkin(request: CheckInRequest = CheckInRequest()):
    """
    Perform check-in with spoofed location using browser automation.

    Args:
        request: Optional custom coordinates (uses fixed location if not provided)

    Returns:
        Check-in confirmation
    """
    global browser_client

    if not browser_client or not browser_client.is_logged_in:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated. Please login first."
        )

    try:
        result = await browser_client.check_in(
            latitude=request.latitude,
            longitude=request.longitude
        )

        if result.get("success"):
            logger.info(f"Check-in successful at {result['location']}")
            record_history(
                action="checkin",
                success=True,
                message="Check-in successful",
                details={"location": result["location"], "method": "manual"},
            )
            return {
                "success": True,
                "message": "Check-in successful",
                "timestamp": datetime.now().isoformat(),
                "location": result["location"],
                "method": "browser_automation"
            }
        else:
            logger.warning(f"Check-in uncertain: {result.get('message')}")
            record_history(
                action="checkin",
                success=False,
                message=result.get("message", "Check-in status uncertain"),
                details={"location": result.get("location"), "method": "manual"},
            )
            return {
                "success": False,
                "message": result.get("message", "Check-in status uncertain"),
                "timestamp": datetime.now().isoformat(),
                "location": result.get("location"),
                "method": "browser_automation"
            }

    except Exception as e:
        logger.error(f"Check-in failed: {str(e)}")
        record_history(
            action="checkin",
            success=False,
            message=str(e),
            details={"method": "manual"},
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.post("/api/checkout")
async def checkout(request: CheckInRequest = CheckInRequest()):
    """
    Perform check-out with spoofed location using browser automation.

    Args:
        request: Optional custom coordinates (uses fixed location if not provided)

    Returns:
        Check-out confirmation
    """
    global browser_client

    if not browser_client or not browser_client.is_logged_in:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated. Please login first."
        )

    try:
        result = await browser_client.check_out(
            latitude=request.latitude,
            longitude=request.longitude
        )

        if result.get("success"):
            logger.info(f"Check-out successful at {result['location']}")
            record_history(
                action="checkout",
                success=True,
                message="Check-out successful",
                details={"location": result["location"], "method": "manual"},
            )
            return {
                "success": True,
                "message": "Check-out successful",
                "timestamp": datetime.now().isoformat(),
                "location": result["location"],
                "method": "browser_automation"
            }
        else:
            logger.warning(f"Check-out uncertain: {result.get('message')}")
            record_history(
                action="checkout",
                success=False,
                message=result.get("message", "Check-out status uncertain"),
                details={"location": result.get("location"), "method": "manual"},
            )
            return {
                "success": False,
                "message": result.get("message", "Check-out status uncertain"),
                "timestamp": datetime.now().isoformat(),
                "location": result.get("location"),
                "method": "browser_automation"
            }

    except Exception as e:
        logger.error(f"Check-out failed: {str(e)}")
        record_history(
            action="checkout",
            success=False,
            message=str(e),
            details={"method": "manual"},
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@app.get("/api/status")
async def get_status():
    """
    Get current authentication and configuration status.

    Returns:
        Status information
    """
    global browser_client

    if browser_client:
        client_status = await browser_client.get_status()
        client_status["authenticated"] = client_status.get("logged_in", False)
    else:
        client_status = {
            "logged_in": False,
            "browser_running": False,
            "authenticated": False
        }

    return {
        "api_status": "running",
        "method": "browser_automation",
        "authentication": client_status,
        "fixed_location": location_spoofer.get_spoofed_location(),
        "timestamp": datetime.now().isoformat(),
        "api_key_enabled": bool(settings.automation_api_key)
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

        # If browser is running, update its geolocation too
        if browser_client and browser_client.browser:
            await browser_client._update_geolocation(
                latitude=location.latitude,
                longitude=location.longitude
            )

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


@app.get("/api/history")
async def get_history(limit: int = 20):
    """
    Return the latest check-in/check-out events.
    """
    limit = max(1, min(limit, 100))
    entries = history_logger.read_last(limit)
    return {
        "count": len(entries),
        "limit": limit,
        "entries": entries,
    }


@app.delete("/api/history")
async def clear_history(_: bool = Depends(require_api_key)):
    """
    Clear all stored history entries (protected by API key).
    """
    history_logger.clear()
    return {
        "success": True,
        "message": "History cleared",
        "timestamp": datetime.now().isoformat(),
    }


@app.post("/api/quick-checkin")
async def quick_checkin(
    request: CheckInRequest = CheckInRequest(),
    _: bool = Depends(require_api_key)
):
    """
    Perform a full login + check-in using the stored Vimigo credentials.

    This is optimized for mobile/automation clients that only send an HTTP
    request with the shared API key.
    """
    if not settings.vimigo_email or not settings.vimigo_password:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Server credentials are not configured. Set VIMIGO_EMAIL and VIMIGO_PASSWORD."
        )

    automation: Optional[VimigoBrowserAutomation] = None

    try:
        automation = VimigoBrowserAutomation(
            email=settings.vimigo_email,
            password=settings.vimigo_password,
            headless=True
        )

        login_result = await automation.login()
        if not login_result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=login_result.get("message", "Headless login failed")
            )

        checkin_result = await automation.check_in(
            latitude=request.latitude,
            longitude=request.longitude
        )

        if not checkin_result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=checkin_result.get("message", "Check-in failed")
            )

        logger.info("Quick check-in completed successfully")
        record_history(
            action="quick-checkin",
            success=True,
            message="Quick check-in completed",
            details={
                "location": checkin_result.get("location"),
                "method": "quick",
            },
        )

        return {
            "success": True,
            "message": "Quick check-in completed",
            "timestamp": datetime.now().isoformat(),
            "location": checkin_result.get("location"),
            "method": "quick_checkin"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Quick check-in failed: {str(e)}")
        record_history(
            action="quick-checkin",
            success=False,
            message=str(e),
            details={"method": "quick"},
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Quick check-in failed: {str(e)}"
        )
    finally:
        if automation:
            try:
                await automation.close()
            except Exception as close_error:
                logger.warning(f"Failed to close automation after quick check-in: {close_error}")


@app.get("/api/screenshot")
async def take_screenshot():
    """
    Take a screenshot of the current browser page (for debugging).

    Returns:
        Screenshot filename
    """
    global browser_client

    if not browser_client or not browser_client.browser:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Browser not running. Please login first."
        )

    try:
        filename = f"debug_screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        await browser_client.take_screenshot(filename)

        return {
            "success": True,
            "message": "Screenshot captured",
            "filename": filename,
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        logger.error(f"Failed to take screenshot: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Screenshot failed: {str(e)}"
        )


@app.post("/api/logout")
async def logout():
    """
    Close the browser and logout.

    Returns:
        Logout confirmation
    """
    global browser_client

    if browser_client:
        try:
            await browser_client.close()
            browser_client = None
            logger.info("Browser closed and logged out")

            return {
                "success": True,
                "message": "Logged out successfully",
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error during logout: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Logout failed: {str(e)}"
            )
    else:
        return {
            "success": True,
            "message": "Already logged out",
            "timestamp": datetime.now().isoformat()
        }


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown."""
    global browser_client
    if browser_client:
        await browser_client.close()
        logger.info("Browser closed on shutdown")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.backend_host,
        port=settings.backend_port,
        reload=False
    )
