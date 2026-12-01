#!/usr/bin/env python3
"""MCP Server for nodejs-poolController."""

import os
from typing import Any
import httpx
from fastmcp import FastMCP
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize FastMCP server
mcp = FastMCP("nodejs-pool-controller")

# Configuration
POOL_CONTROLLER_URL = os.getenv("POOL_CONTROLLER_URL", "http://localhost:4200")
POOL_CONTROLLER_TIMEOUT = int(os.getenv("POOL_CONTROLLER_TIMEOUT", "30"))


async def api_request(method: str, endpoint: str, data: dict = None) -> dict[str, Any]:
    """Make an API request to the pool controller."""
    url = f"{POOL_CONTROLLER_URL}{endpoint}"
    async with httpx.AsyncClient(timeout=POOL_CONTROLLER_TIMEOUT) as client:
        if method == "GET":
            response = await client.get(url)
        elif method == "PUT":
            response = await client.put(url, json=data)
        elif method == "DELETE":
            response = await client.delete(url, json=data if data else {})
        else:
            raise ValueError(f"Unsupported HTTP method: {method}")
        
        response.raise_for_status()
        return response.json()


# ============================================================================
# STATE TOOLS - Get current state and control equipment
# ============================================================================

@mcp.tool()
async def pool_get_state(section: str = "all") -> dict[str, Any]:
    """
    Get the current state of the pool equipment.
    
    Args:
        section: Section to retrieve (all, equipment, circuits, features, pumps, 
                chlorinators, temps, bodies, chemControllers, schedules, etc.)
    """
    return await api_request("GET", f"/state/{section}/")


@mcp.tool()
async def pool_set_circuit(id: int, isOn: bool) -> dict[str, Any]:
    """
    Turn a circuit on or off.
    
    Args:
        id: Circuit ID
        isOn: True to turn on, False to turn off
    """
    return await api_request("PUT", "/state/circuit/setState/", {"id": id, "isOn": isOn})


@mcp.tool()
async def pool_toggle_circuit(id: int) -> dict[str, Any]:
    """
    Toggle a circuit on/off.
    
    Args:
        id: Circuit ID
    """
    return await api_request("PUT", "/state/circuit/toggleState/", {"id": id})


@mcp.tool()
async def pool_set_feature(id: int, isOn: bool) -> dict[str, Any]:
    """
    Turn a feature on or off.
    
    Args:
        id: Feature ID
        isOn: True to turn on, False to turn off
    """
    return await api_request("PUT", "/state/feature/setState/", {"id": id, "isOn": isOn})


@mcp.tool()
async def pool_set_temperature(body_id: int, setPoint: int) -> dict[str, Any]:
    """
    Set the temperature setpoint for a body (pool or spa).
    
    Args:
        body_id: Body ID (1 for pool, 2 for spa typically)
        setPoint: Target temperature in current units (F or C)
    """
    return await api_request("PUT", "/state/body/setPoint/", {"id": body_id, "setPoint": setPoint})


@mcp.tool()
async def pool_set_heat_mode(body_id: int, mode: str) -> dict[str, Any]:
    """
    Set the heat mode for a body.
    
    Args:
        body_id: Body ID (1 for pool, 2 for spa typically)
        mode: Heat mode (off, heater, solar, heatpump, etc.)
    """
    return await api_request("PUT", "/state/body/heatMode/", {"body": body_id, "mode": mode})


@mcp.tool()
async def pool_set_chlorinator(id: int, poolSetpoint: int = None, spaSetpoint: int = None, 
                               superChlor: bool = None) -> dict[str, Any]:
    """
    Set chlorinator settings.
    
    Args:
        id: Chlorinator ID
        poolSetpoint: Pool chlorine output percentage (0-100)
        spaSetpoint: Spa chlorine output percentage (0-100)
        superChlor: Enable super chlorination mode
    """
    data = {"id": id}
    if poolSetpoint is not None:
        data["poolSetpoint"] = poolSetpoint
    if spaSetpoint is not None:
        data["spaSetpoint"] = spaSetpoint
    if superChlor is not None:
        data["superChlor"] = superChlor
    
    return await api_request("PUT", "/state/chlorinator/", data)


@mcp.tool()
async def pool_set_light_theme(id: int, theme: int) -> dict[str, Any]:
    """
    Set the theme for a circuit with lighting capability.
    
    Args:
        id: Circuit ID
        theme: Theme ID (get from /config/options/lightGroups)
    """
    return await api_request("PUT", "/state/circuit/setTheme/", {"id": id, "theme": theme})


@mcp.tool()
async def pool_set_light_group(id: int, isOn: bool = None, theme: int = None) -> dict[str, Any]:
    """
    Control a light group.
    
    Args:
        id: Light group ID
        isOn: Turn light group on/off
        theme: Set light theme
    """
    if theme is not None:
        return await api_request("PUT", "/state/lightGroup/setTheme/", {"id": id, "theme": theme})
    elif isOn is not None:
        return await api_request("PUT", "/state/lightGroup/setState/", {"id": id, "isOn": isOn})
    else:
        raise ValueError("Must specify either isOn or theme")


@mcp.tool()
async def pool_cancel_delay() -> dict[str, Any]:
    """Cancel all delays on the pool controller."""
    return await api_request("PUT", "/state/cancelDelay/", {})


# ============================================================================
# CONFIGURATION TOOLS - Get configuration and options
# ============================================================================

@mcp.tool()
async def pool_get_config(section: str = "all") -> dict[str, Any]:
    """
    Get pool configuration.
    
    Args:
        section: Section to retrieve (all, equipment, circuits, features, pumps,
                chlorinators, schedules, bodies, valves, heaters, etc.)
    """
    return await api_request("GET", f"/config/{section}/")


@mcp.tool()
async def pool_get_config_options(option_type: str) -> dict[str, Any]:
    """
    Get available configuration options for equipment.
    
    Args:
        option_type: Type of options (circuits, features, bodies, pumps, schedules,
                    chlorinators, chemControllers, lightGroups, heaters, valves, general)
    """
    return await api_request("GET", f"/config/options/{option_type}/")


@mcp.tool()
async def pool_create_schedule(circuit_id: int, startTime: int, endTime: int, 
                               scheduleDays: int = 127, scheduleType: int = 128) -> dict[str, Any]:
    """
    Create or update a schedule.
    
    Args:
        circuit_id: Circuit ID to schedule
        startTime: Start time in minutes from midnight (e.g., 480 = 8:00 AM)
        endTime: End time in minutes from midnight (e.g., 1020 = 5:00 PM)
        scheduleDays: Bitmask for days (1=Sun, 2=Mon, 4=Tue, 8=Wed, 16=Thu, 32=Fri, 64=Sat, 127=All)
        scheduleType: 128 for repeat, 0 for run once
    """
    data = {
        "circuit": circuit_id,
        "startTime": startTime,
        "endTime": endTime,
        "scheduleDays": scheduleDays,
        "scheduleType": scheduleType,
        "isActive": True
    }
    return await api_request("PUT", "/config/schedule/", data)


@mcp.tool()
async def pool_delete_schedule(schedule_id: int) -> dict[str, Any]:
    """
    Delete a schedule.
    
    Args:
        schedule_id: Schedule ID to delete
    """
    return await api_request("DELETE", "/config/schedule/", {"id": schedule_id})


# ============================================================================
# INFO AND MONITORING TOOLS
# ============================================================================

@mcp.tool()
async def pool_list_circuits() -> dict[str, Any]:
    """List all configured circuits with their current state."""
    return await api_request("GET", "/state/circuits/")


@mcp.tool()
async def pool_list_features() -> dict[str, Any]:
    """List all configured features with their current state."""
    return await api_request("GET", "/state/features/")


@mcp.tool()
async def pool_get_temperatures() -> dict[str, Any]:
    """Get current temperature readings for all bodies and sensors."""
    return await api_request("GET", "/state/temps/")


@mcp.tool()
async def pool_get_pumps() -> dict[str, Any]:
    """Get status of all pumps."""
    return await api_request("GET", "/state/pumps/")


@mcp.tool()
async def pool_get_equipment() -> dict[str, Any]:
    """Get overall equipment status."""
    return await api_request("GET", "/state/equipment/")


def main():
    """Run the MCP server.

    Transport is selected via the MCP_TRANSPORT environment variable
    (default: stdio). When set to "sse", the server listens on MCP_HOST
    (default 0.0.0.0) and MCP_PORT (default 8004).
    """
    transport = os.getenv("MCP_TRANSPORT", "stdio")
    if transport == "sse":
        host = os.getenv("MCP_HOST", "0.0.0.0")
        port = int(os.getenv("MCP_PORT", "8004"))
        mcp.run(transport="sse", host=host, port=port)
    else:
        mcp.run()


if __name__ == "__main__":
    main()
