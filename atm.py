from auth.strategy import AuthenticationStrategy
from transactions.transaction import Transaction
from models.account import Account
from utils.logger import Logger

class ATM:
    def __init__(self, auth_strategy: AuthenticationStrategy):
        self.auth_strategy = auth_strategy

    def perform_transaction(self, transaction: Transaction, account: Account):
        if self.auth_strategy.authenticate():
            transaction.execute(account)
            Logger.log(f"Transaction executed: {transaction.__class__.__name__}")
        else:
            Logger.log("Authentication failed")