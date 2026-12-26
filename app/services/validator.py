from datetime import datetime
import math


class EventValidator:

    REQUIRED_FIELDS = {
        "source",
        "event_type",
        "value"
    }

    ALLOWED_FIELDS = {
        "source",
        "event_type",
        "value",
        "category",
        "timestamp"
    }

    @classmethod
    def validate(cls, event):

        if not isinstance(event, dict):
            return {
                "valid": False,
                "errors": ["Event must be a JSON object."]
            }

        errors = []

        missing = cls.REQUIRED_FIELDS - event.keys()

        if missing:
            errors.append(
                f"Missing required fields: {sorted(missing)}"
            )

        unexpected = event.keys() - cls.ALLOWED_FIELDS

        if unexpected:
            errors.append(
                f"Unexpected fields: {sorted(unexpected)}"
            )

        source = event.get("source")
        event_type = event.get("event_type")
        value = event.get("value")

        if not isinstance(source, str) or not source.strip():
            errors.append("Source must be a non-empty string.")
        elif len(source) > 100:
            errors.append("Source cannot exceed 100 characters.")

        if not isinstance(event_type, str) or not event_type.strip():
            errors.append("Event type must be a non-empty string.")
        elif len(event_type) > 100:
            errors.append("Event type cannot exceed 100 characters.")

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            errors.append("Value must be numeric.")
        elif not math.isfinite(value):
            errors.append("Value must be finite.")

        category = event.get("category", "general")

        if not isinstance(category, str) or not category.strip():
            errors.append("Category must be a non-empty string.")
        elif len(category) > 100:
            errors.append("Category cannot exceed 100 characters.")

        timestamp = event.get("timestamp")

        if timestamp is not None:
            if not isinstance(timestamp, str):
                errors.append("Timestamp must be an ISO formatted string.")
            else:
                try:
                    datetime.fromisoformat(
                        timestamp.replace("Z", "+00:00")
                    )
                except ValueError:
                    errors.append("Invalid timestamp format.")

        return {
            "valid": len(errors) == 0,
            "errors": errors
        }
