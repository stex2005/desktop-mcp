"""Tests for screenshot capture tools."""

import base64
import io
from unittest.mock import MagicMock, patch

from fastmcp import FastMCP
from mcp.types import ImageContent
from PIL import Image


class TestListScreens:
    def test_returns_monitor_info(self):
        """list_screens returns available monitors with dimensions."""
        from desktop_mcp.tools.screenshot import _list_screens_impl

        fake_monitors = [
            {"left": 0, "top": 0, "width": 3840, "height": 2160},  # combined
            {"left": 0, "top": 0, "width": 1920, "height": 1080},  # monitor 1
            {"left": 1920, "top": 0, "width": 1920, "height": 1080},  # monitor 2
        ]
        with patch("desktop_mcp.tools.screenshot.mss") as mock_mss:
            instance = MagicMock()
            instance.monitors = fake_monitors
            mock_mss.return_value.__enter__ = MagicMock(return_value=instance)
            mock_mss.return_value.__exit__ = MagicMock(return_value=False)
            result = _list_screens_impl()

        assert result["monitor_count"] == 2
        assert len(result["monitors"]) == 2
        assert result["monitors"][0]["width"] == 1920

    def test_handles_no_display(self):
        """list_screens returns error when no display is available."""
        from desktop_mcp.tools.screenshot import _list_screens_impl

        with patch("desktop_mcp.tools.screenshot.mss", side_effect=Exception("No display")):
            result = _list_screens_impl()

        assert "error" in result


class TestRegisterTools:
    def test_registers_both_tools(self):
        """register_screenshot_tools registers without errors."""
        mcp = FastMCP("test")
        from desktop_mcp.tools.screenshot import register_screenshot_tools

        register_screenshot_tools(mcp)


class TestCaptureScreen:
    def _make_fake_screenshot(self, width=100, height=100):
        """Create a fake mss screenshot object matching real mss BGRA format."""
        screenshot = MagicMock()
        screenshot.width = width
        screenshot.height = height
        # mss .rgb returns 4 bytes per pixel (BGRA), not 3
        screenshot.rgb = bytes([255, 0, 0, 255] * width * height)
        return screenshot

    def test_captures_primary_monitor(self):
        """capture_screen returns ImageContent for the primary monitor."""
        from desktop_mcp.tools.screenshot import _capture_screen_impl

        fake_monitors = [
            {"left": 0, "top": 0, "width": 3840, "height": 2160},
            {"left": 0, "top": 0, "width": 100, "height": 100},
        ]
        fake_shot = self._make_fake_screenshot()

        with patch("desktop_mcp.tools.screenshot.mss") as mock_mss:
            instance = MagicMock()
            instance.monitors = fake_monitors
            instance.grab.return_value = fake_shot
            mock_mss.return_value.__enter__ = MagicMock(return_value=instance)
            mock_mss.return_value.__exit__ = MagicMock(return_value=False)
            result = _capture_screen_impl()

        assert isinstance(result, ImageContent)
        assert result.mimeType == "image/jpeg"
        decoded = base64.b64decode(result.data)
        assert len(decoded) > 0

    def test_captures_specific_monitor(self):
        """capture_screen with monitor index captures that monitor."""
        from desktop_mcp.tools.screenshot import _capture_screen_impl

        fake_monitors = [
            {"left": 0, "top": 0, "width": 3840, "height": 2160},
            {"left": 0, "top": 0, "width": 100, "height": 100},
            {"left": 100, "top": 0, "width": 200, "height": 200},
        ]
        fake_shot = self._make_fake_screenshot(200, 200)

        with patch("desktop_mcp.tools.screenshot.mss") as mock_mss:
            instance = MagicMock()
            instance.monitors = fake_monitors
            instance.grab.return_value = fake_shot
            mock_mss.return_value.__enter__ = MagicMock(return_value=instance)
            mock_mss.return_value.__exit__ = MagicMock(return_value=False)
            result = _capture_screen_impl(monitor=2)

        assert isinstance(result, ImageContent)
        instance.grab.assert_called_once_with(fake_monitors[2])

    def test_captures_with_resize(self):
        """capture_screen resizes output when max dimensions specified."""
        from desktop_mcp.tools.screenshot import _capture_screen_impl

        fake_monitors = [
            {"left": 0, "top": 0, "width": 3840, "height": 2160},
            {"left": 0, "top": 0, "width": 100, "height": 100},
        ]
        fake_shot = self._make_fake_screenshot()

        with patch("desktop_mcp.tools.screenshot.mss") as mock_mss:
            instance = MagicMock()
            instance.monitors = fake_monitors
            instance.grab.return_value = fake_shot
            mock_mss.return_value.__enter__ = MagicMock(return_value=instance)
            mock_mss.return_value.__exit__ = MagicMock(return_value=False)
            result = _capture_screen_impl(max_width=50, max_height=50)

        assert isinstance(result, ImageContent)
        decoded = base64.b64decode(result.data)
        img = Image.open(io.BytesIO(decoded))
        assert img.width <= 50
        assert img.height <= 50

    def test_invalid_monitor_index(self):
        """capture_screen returns error for invalid monitor index."""
        from desktop_mcp.tools.screenshot import _capture_screen_impl

        fake_monitors = [
            {"left": 0, "top": 0, "width": 3840, "height": 2160},
            {"left": 0, "top": 0, "width": 100, "height": 100},
        ]

        with patch("desktop_mcp.tools.screenshot.mss") as mock_mss:
            instance = MagicMock()
            instance.monitors = fake_monitors
            mock_mss.return_value.__enter__ = MagicMock(return_value=instance)
            mock_mss.return_value.__exit__ = MagicMock(return_value=False)
            result = _capture_screen_impl(monitor=5)

        assert isinstance(result, dict)
        assert "error" in result

    def test_handles_capture_failure(self):
        """capture_screen returns error when screenshot fails."""
        from desktop_mcp.tools.screenshot import _capture_screen_impl

        with patch("desktop_mcp.tools.screenshot.mss", side_effect=Exception("No display")):
            result = _capture_screen_impl()

        assert isinstance(result, dict)
        assert "error" in result
