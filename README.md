# desktop-mcp

Cross-platform screenshot capture MCP server. Enables AI to see your desktop, monitors, and application windows.

Works on Linux, macOS, and Windows.

## Tools

| Tool | Description |
|------|-------------|
| `list_screens` | List available monitors with dimensions |
| `capture_screen` | Capture a screenshot of any monitor |

## Installation

### Standalone

```bash
# Using uv (recommended)
uv run --from desktop-mcp desktop-mcp

# Using pip
pip install desktop-mcp
desktop-mcp
```

### Claude Code / Cursor

Add to your MCP config:

```json
{
  "desktop-mcp": {
    "command": "uvx",
    "args": ["desktop-mcp"]
  }
}
```

### As robotmcp_server module

```bash
cd robotmcp_server
robotmcp-server add https://github.com/stex2005/desktop-mcp
```

## Usage

```
capture_screen()                          # Primary monitor
capture_screen(monitor=2)                 # Second monitor
capture_screen(max_width=640, quality=60) # Smaller, compressed
list_screens()                            # See available monitors
```

## License

Apache-2.0
