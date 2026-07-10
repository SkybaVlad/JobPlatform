
class ValidUsernamePasswordCredentials:
    __credentials = {
        "username": "TestUserName",
        "password": "TestUserPassword"
    }

    @property
    def credentials(self) -> dict:
        return self.__credentials
