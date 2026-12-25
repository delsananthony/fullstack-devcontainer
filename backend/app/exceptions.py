class TodoNotFoundError(Exception):
    """The todo doesn't exist, or is hidden (soft deleted)."""
