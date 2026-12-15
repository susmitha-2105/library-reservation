from .errors import ValidationError


def clean_text(value):
    """Return a stripped string, or "" if the value is not a string."""
    return value.strip() if isinstance(value, str) else ""


def as_int(value, field, minimum=None):
    """Convert a JSON value to a whole number or raise a 400 error."""
    if isinstance(value, bool):
        raise ValidationError(f"{field} must be a whole number")
    if isinstance(value, str) and value.strip().lstrip("-").isdigit():
        value = int(value)
    if not isinstance(value, int):
        raise ValidationError(f"{field} must be a whole number")
    if minimum is not None and value < minimum:
        raise ValidationError(f"{field} must be at least {minimum}")
    return value
