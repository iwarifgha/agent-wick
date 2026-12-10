
from datetime import datetime, timezone


def get_current_datetime() -> str:
    """
    Return the current date and time in UTC.
    """

    now = datetime.now(timezone.utc)

    return now.strftime(
        "%A, %B %d, %Y at %H:%M:%S UTC"
    )
