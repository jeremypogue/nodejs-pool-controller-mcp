# nodejs-poolController MCP Server

MCP server for controlling pool equipment via [nodejs-poolController](https://github.com/tagyoureit/nodejs-poolController).

## Features

This MCP server provides 20+ tools to control and monitor pool equipment:

### Control Tools
- `pool_set_circuit` - Turn circuits on/off (pumps, lights, features)
- `pool_toggle_circuit` - Toggle circuit state
- `pool_set_feature` - Control pool features
- `pool_set_temperature` - Set pool/spa temperature setpoints
- `pool_set_heat_mode` - Set heating mode (off, heater, solar, heatpump)
- `pool_set_chlorinator` - Control chlorinator settings
- `pool_set_light_theme` - Set light themes
- `pool_set_light_group` - Control light groups
- `pool_cancel_delay` - Cancel system delays

### Monitoring Tools
- `pool_get_state` - Get current state of all equipment
- `pool_list_circuits` - List all circuits with status
- `pool_list_features` - List all features with status
- `pool_get_temperatures` - Get temperature readings
- `pool_get_pumps` - Get pump status
- `pool_get_equipment` - Get overall equipment status

### Configuration Tools
- `pool_get_config` - Get pool configuration
- `pool_get_config_options` - Get available options
- `pool_create_schedule` - Create/update schedules
- `pool_delete_schedule` - Delete schedules

## Installation

Already installed! Dependencies are in `.venv/`

## Configuration

Edit `.env` to configure your pool controller URL:

```bash
# Pool Controller URL
POOL_CONTROLLER_URL=http://localhost:4200

# Timeout in seconds
POOL_CONTROLLER_TIMEOUT=30
```

## Usage

The server is automatically started by your MCP client. You can:

- **Turn on spa**: "Turn on the spa"
- **Set temperature**: "Set the pool temperature to 82 degrees"
- **Control lights**: "Turn on pool lights with blue theme"
- **Check status**: "What's the current pool temperature?"
- **Create schedules**: "Create a schedule to run the pool pump from 8am to 5pm every day"

## API Endpoints Used

This server wraps the nodejs-poolController REST API:
- `/state/*` - Current state and control
- `/config/*` - Configuration and options

## Troubleshooting

**Connection errors**: Verify `POOL_CONTROLLER_URL` is correct and the controller is running.

**Command not working**: Check that your pool equipment supports the command (e.g., not all systems support light themes).
