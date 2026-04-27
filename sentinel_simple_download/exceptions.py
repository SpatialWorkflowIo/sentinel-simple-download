class SentinelDownloadError(Exception):
    """Base exception for this package."""


class SentinelApiError(SentinelDownloadError):
    """Raised when the Sentinel API call fails."""


class DownloadError(SentinelDownloadError):
    """Raised when downloading an asset fails."""


class ClipToolMissingError(SentinelDownloadError):
    """Raised when gdalwarp is not installed or unavailable."""


class ClipFailedError(SentinelDownloadError):
    """Raised when clipping fails."""

