from abc import ABC, abstractmethod
from models.account import Account

class Transaction(ABC):
    @abstractmethod
    def execute(self, account: Account): pass