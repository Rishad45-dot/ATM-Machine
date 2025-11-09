from transactions.transaction import Transaction

class Deposit(Transaction):
    def __init__(self, amount: float):
        self.amount = amount

    def execute(self, account):
        account.credit(self.amount)
        print(f"Deposited: {self.amount}")