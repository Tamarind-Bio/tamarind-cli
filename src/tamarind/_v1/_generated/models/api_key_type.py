from enum import Enum


class ApiKeyType(str, Enum):
    APIKEY = "apiKey"
    CLIENTSECRET = "clientSecret"

    def __str__(self) -> str:
        return str(self.value)
