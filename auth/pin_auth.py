from auth.strategy import AuthenticationStrategy

class PINAuthentication(AuthenticationStrategy):
    def __init__(self, correct_pin: str):
        self.correct_pin = correct_pin
        self.entered_pin = ""

    def set_entered_pin(self, pin: str):
        self.entered_pin = pin

    def authenticate(self) -> bool:
        return self.entered_pin == self.correct_pin