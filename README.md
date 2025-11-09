## 🏧 ATM Machine Project (Day 2)

A modular, GUI-based ATM simulation built in Python using object-oriented design principles and Tkinter. This project is focused on clean architecture, design patterns, and practical implementation.

---

### 📦 Project Structure (It will be updated continuously)

```
atm_machine/
├── main.py                     # Entry point (optional if GUI is standalone)
├── gui.py                      # Touchscreen-friendly GUI with virtual PIN keypad
├── atm.py                      # Core ATM logic using strategy pattern
│
├── models/
│   ├── account.py              # Account class with balance and history
│   ├── card.py                 # Card class with PIN and account linkage
│
├── transactions/
│   ├── transaction.py          # Abstract base class
│   ├── withdraw.py             # Withdraw logic
│   ├── deposit.py              # Deposit logic
│
├── auth/
│   ├── strategy.py             # AuthenticationStrategy interface
│   ├── pin_auth.py             # PINAuthentication with GUI integration
│
├── tests/
│   ├── test_transactions.py    # Unit tests for Withdraw and Deposit
│
├── utils/
│   ├── logger.py               # Logging helper (optional)
└── README.md                   # Project overview and setup instructions
```

---

### 🧠 Design Principles Used

- **Single Responsibility Principle (SRP)**: Each class handles one concern (e.g., GUI, transaction, authentication).
- **Open/Closed Principle (OCP)**: Easily extendable with new transaction types.
- **Dependency Inversion Principle (DIP)**: ATM depends on `AuthenticationStrategy`, not concrete implementations.
- **Strategy Pattern**: Authentication is pluggable (PIN, biometric, etc.).
- **Encapsulation & Composition**: Clean separation between UI, logic, and models.

---

### 🖥️ Features

- Virtual keypad for PIN entry (touchscreen-friendly)
- Two-screen flow: PIN authentication → transaction options
- Withdraw and Deposit functionality
- Visual feedback for selected transaction type
- Logout button to exit the GUI
- Unit tests for transaction logic

---

### 🚀 Getting Started

#### Requirements
- Python 3.12+
- Tkinter (included with standard Python)
- Run GUI with:

```bash
python gui.py
```

#### Run Tests

```bash
python -m unittest tests/test_transactions.py
```

---

### 📌 Notes

- PIN is hardcoded as `"1234"` for demo purposes.
- No persistent storage — all data is in-memory.
- Easily extendable with new transaction types or authentication methods.

---


