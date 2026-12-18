import datetime


def utcnow() -> datetime.datetime:
    """Return current naive UTC datetime without deprecated utcnow()."""
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
