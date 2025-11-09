class Account:
    def __init__(self, balance: float = 0.0):
        self.balance = balance
        self.history = []

    def debit(self, amount: float):
        self.balance -= amount
        self.history.append(f"Debited {amount}")

    def credit(self, amount: float):
        self.balance += amount
        self.history.append(f"Credited {amount}")