"""Screenshot capture tools for desktop observation."""

import base64
import io
from typing import Union

from fastmcp import FastMCP
from mcp.types import ImageContent, ToolAnnotations
from mss import mss
from PIL import Image


def _list_screens_impl() -> dict:
    """List available monitors. Internal implementation."""
    try:
        with mss() as sct:
            # mss monitors[0] is the combined virtual screen, skip it
            monitors = sct.monitors[1:]
            return {
                "monitor_count": len(monitors),
                "monitors": [
                    {
                        "index": i + 1,
                        "left": m["left"],
                        "top": m["top"],
                        "width": m["width"],
                        "height": m["height"],
                    }
                    for i, m in enumerate(monitors)
                ],
            }
    except Exception as e:
        return {"error": f"Failed to list screens: {e}"}


def _capture_screen_impl(
    monitor: int = 1,
    max_width: int = 0,
    max_height: int = 0,
    quality: int = 80,
) -> Union[ImageContent, dict]:
    """Capture a screenshot. Internal implementation."""
    try:
        with mss() as sct:
            num_monitors = len(sct.monitors) - 1  # exclude combined virtual screen
            if monitor < 1 or monitor > num_monitors:
                return {
                    "error": f"Monitor {monitor} not found. Available: 1-{num_monitors}",
                    "available_monitors": num_monitors,
                }

            screenshot = sct.grab(sct.monitors[monitor])
            # mss .rgb returns BGRA (4 bytes/pixel) despite the name
            img = Image.frombytes("RGBX", (screenshot.width, screenshot.height), screenshot.rgb)
            img = img.convert("RGB")

            # Resize if requested, maintaining aspect ratio
            if max_width > 0 or max_height > 0:
                size = (max_width or img.width, max_height or img.height)
                img.thumbnail(size, Image.LANCZOS)

            # Encode as JPEG
            quality = max(1, min(100, quality))
            buffer = io.BytesIO()
            img.save(buffer, format="JPEG", quality=quality)
            img_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")

            return ImageContent(type="image", mimeType="image/jpeg", data=img_base64)

    except Exception as e:
        return {"error": f"Failed to capture screen: {e}"}


def register_screenshot_tools(mcp: FastMCP) -> None:
    """Register screenshot capture tools with the MCP server."""

    @mcp.tool(
        description=(
            "List all available monitors/screens with their dimensions and positions. "
            "Use this to discover which monitors are available before capturing."
        ),
        annotations=ToolAnnotations(title="List Screens", readOnlyHint=True),
    )
    def list_screens() -> dict:
        return _list_screens_impl()

    @mcp.tool(
        description=(
            "Capture a screenshot of a monitor. Returns the image as ImageContent "
            "that displays inline in the AI client. Use list_screens first to see "
            "available monitors. Default: primary monitor (index 1)."
        ),
        annotations=ToolAnnotations(title="Capture Screen", readOnlyHint=True),
    )
    def capture_screen(
        monitor: int = 1,
        max_width: int = 0,
        max_height: int = 0,
        quality: int = 80,
    ) -> Union[ImageContent, dict]:
        """Capture a screenshot.

        Args:
            monitor: Monitor index (1-based). Use list_screens to see available monitors.
            max_width: Max width to resize to (0 = no resize). Maintains aspect ratio.
            max_height: Max height to resize to (0 = no resize). Maintains aspect ratio.
            quality: JPEG quality (1-100). Lower = smaller file, less detail.
        """
        return _capture_screen_impl(monitor, max_width, max_height, quality)
