from enum import StrEnum


class Kind(StrEnum):
    UNIVERSE = "universe"
    AUDIENCE = "audience"
    CLIENT = "client"
    PROFILE = "profile"
    ACCESS_TOKEN = "access-token"
