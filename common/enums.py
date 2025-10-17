from enum import Enum


class BaseEnum(str, Enum):
    @classmethod
    def has_value(cls, value):
        """Check if value exists in the enum."""
        return any(value == item.value for item in cls)

    @classmethod
    def choices(cls):
        return [(key.value, key.name) for key in cls]


class GenderEnum(BaseEnum):
    MALE = "Male"
    FEMALE = "Female"
    OTHER = "Other"
