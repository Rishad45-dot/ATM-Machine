from atm import ATM
from auth.pin_auth import PINAuthentication
from transactions.withdraw import Withdraw
from transactions.deposit import Deposit
from models.account import Account

def main():
    account = Account(balance=1000.0)
    auth = PINAuthentication(correct_pin="1234")
    atm = ATM(auth_strategy=auth)

    print("Choose transaction: 1) Withdraw 2) Deposit")
    choice = input("Enter choice: ")

    if choice == "1":
        amount = float(input("Enter amount to withdraw: "))
        transaction = Withdraw(amount)
    elif choice == "2":
        amount = float(input("Enter amount to deposit: "))
        transaction = Deposit(amount)
    else:
        print("Invalid choice")
        return

    atm.perform_transaction(transaction, account)
    print(f"Final Balance: {account.balance}")
    print("Transaction History:", account.history)

if __name__ == "__main__":
    main()