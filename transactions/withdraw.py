from transactions.transaction import Transaction

class Withdraw(Transaction):
    def __init__(self, amount: float):
        self.amount = amount

    def execute(self, account):
        if account.balance >= self.amount:
            account.debit(self.amount)
            print(f"Withdrawn: {self.amount}")
        else:
            print("Insufficient funds")