from abc import ABC, abstractmethod

class AuthenticationStrategy(ABC):
    @abstractmethod
    def authenticate(self) -> bool: pass