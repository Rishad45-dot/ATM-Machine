import tkinter as tk
from atm import ATM
from auth.pin_auth import PINAuthentication
from transactions.withdraw import Withdraw
from transactions.deposit import Deposit
from models.account import Account

class ATMGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ATM Machine")
        self.root.geometry("400x600")

        self.account = Account(balance=1000.0)
        self.auth = PINAuthentication(correct_pin="1234")
        self.atm = ATM(auth_strategy=self.auth)

        self.entered_pin = ""
        self.transaction_type = None

        self.pin_frame = tk.Frame(self.root)
        self.transaction_frame = tk.Frame(self.root)

        self.withdraw_btn = None
        self.deposit_btn = None

        self.build_pin_screen()

    def build_pin_screen(self):
        self.pin_frame.pack(fill="both", expand=True)

        tk.Label(self.pin_frame, text="Enter PIN:", font=("Arial", 14)).pack(pady=10)
        self.pin_display = tk.Label(self.pin_frame, text="", font=("Arial", 18), bg="white", width=20,
                                    anchor="e", relief="sunken")
        self.pin_display.pack(pady=5)

        keypad_frame = tk.Frame(self.pin_frame)
        keypad_frame.pack()

        buttons = [
            ('1', 0, 0), ('2', 0, 1), ('3', 0, 2),
            ('4', 1, 0), ('5', 1, 1), ('6', 1, 2),
            ('7', 2, 0), ('8', 2, 1), ('9', 2, 2),
            ('Clear', 3, 0), ('0', 3, 1), ('Del', 3, 2)
        ]
        for (text, row, col) in buttons:
            btn = tk.Button(keypad_frame, text=text, font=("Arial", 16), width=5, height=2,
                            command=lambda t=text: self.handle_keypad_input(t))
            btn.grid(row=row, column=col, padx=5, pady=5)

        tk.Button(self.pin_frame, text="Enter", font=("Arial", 16), command=self.check_pin).pack(pady=20)

    def build_transaction_screen(self):
        self.transaction_frame.pack(fill="both", expand=True)

        self.withdraw_btn = tk.Button(self.transaction_frame, text="Withdraw", font=("Arial", 16), width=15,
                                      bg="lightgray", command=self.select_withdraw)
        self.withdraw_btn.pack(pady=10)

        self.deposit_btn = tk.Button(self.transaction_frame, text="Deposit", font=("Arial", 16), width=15,
                                     bg="lightgray", command=self.select_deposit)
        self.deposit_btn.pack(pady=10)

        tk.Label(self.transaction_frame, text="Enter Amount:", font=("Arial", 14)).pack(pady=10)
        self.amount_entry = tk.Entry(self.transaction_frame, font=("Arial", 14))
        self.amount_entry.pack(pady=5)

        tk.Button(self.transaction_frame, text="Execute Transaction", font=("Arial", 16), width=20,
                  command=self.execute_transaction).pack(pady=20)

        self.balance_label = tk.Label(self.transaction_frame, text="Balance: $1000.00", font=("Arial", 14))
        self.balance_label.pack(pady=10)

        self.history_text = tk.Text(self.transaction_frame, height=6, font=("Arial", 12))
        self.history_text.pack(pady=10)

        tk.Button(self.transaction_frame, text="Logout", font=("Arial", 14), width=10,
                  command=self.logout).pack(pady=10)

    def handle_keypad_input(self, key):
        if key == "Clear":
            self.entered_pin = ""
        elif key == "Del":
            self.entered_pin = self.entered_pin[:-1]
        else:
            self.entered_pin += key
        self.pin_display.config(text="*" * len(self.entered_pin))

    def check_pin(self):
        self.auth.set_entered_pin(self.entered_pin)
        if self.auth.authenticate():
            self.pin_frame.pack_forget()
            self.build_transaction_screen()
        else:
            self.pin_display.config(text="Invalid PIN")
            self.entered_pin = ""

    def select_withdraw(self):
        self.transaction_type = "Withdraw"
        self.withdraw_btn.config(bg="green")
        self.deposit_btn.config(bg="lightgray")

    def select_deposit(self):
        self.transaction_type = "Deposit"
        self.deposit_btn.config(bg="green")
        self.withdraw_btn.config(bg="lightgray")

    def execute_transaction(self):
        try:
            amount = float(self.amount_entry.get())
        except ValueError:
            self.history_text.insert(tk.END, "Invalid amount\n")
            return

        if self.transaction_type == "Withdraw":
            transaction = Withdraw(amount)
        elif self.transaction_type == "Deposit":
            transaction = Deposit(amount)
        else:
            self.history_text.insert(tk.END, "Select a transaction type\n")
            return

        self.atm.perform_transaction(transaction, self.account)
        self.update_ui()

    def update_ui(self):
        self.balance_label.config(text=f"Balance: ${self.account.balance:.2f}")
        self.history_text.delete(1.0, tk.END)
        for entry in self.account.history:
            self.history_text.insert(tk.END, entry + "\n")

    def logout(self):
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ATMGUI(root)
    root.mainloop()