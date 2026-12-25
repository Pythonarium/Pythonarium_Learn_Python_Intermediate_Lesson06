"""Models for the Pythonarium OOP Digital Banking Project."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class AccountType(Enum):
    CHECKING = "checking"
    SAVINGS = "savings"


class InsufficientFundsError(ValueError):
    """Raised when a withdrawal exceeds available funds."""


@dataclass(frozen=True)
class Transaction:
    kind: str
    amount: float
    note: str = ""
    timestamp: str = ""


class Account:
    def __init__(self, owner: str, balance: float = 0.0, kind: AccountType = AccountType.CHECKING):
        if balance < 0:
            raise ValueError("Opening balance cannot be negative")
        self.owner = owner
        self.kind = kind
        self._balance = balance
        self._history: list[Transaction] = []

    @property
    def balance(self) -> float:
        return self._balance

    def _record(self, kind: str, amount: float, note: str = "") -> None:
        ts = datetime.now().strftime("%H:%M:%S")
        self._history.append(Transaction(kind, amount, note, ts))

    def deposit(self, amount: float, note: str = "deposit") -> None:
        if amount <= 0:
            raise ValueError("Deposit must be positive")
        self._balance += amount
        self._record("DEPOSIT", amount, note)

    def withdraw(self, amount: float, note: str = "withdrawal") -> None:
        if amount <= 0:
            raise ValueError("Withdrawal must be positive")
        if amount > self._balance:
            raise InsufficientFundsError(f"{self.owner} needs ${amount:.2f}, has ${self._balance:.2f}")
        self._balance -= amount
        self._record("WITHDRAW", amount, note)

    def __len__(self) -> int:
        return len(self._history)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Account) and (self.owner, self.kind) == (other.owner, other.kind)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(owner={self.owner!r}, balance={self._balance:.2f})"

    def __str__(self) -> str:
        return f"{self.owner} ({self.kind.value}): ${self._balance:.2f} | {len(self)} tx"


class CheckingAccount(Account):
    def __init__(self, owner: str, balance: float = 0.0, overdraft: float = 100.0):
        super().__init__(owner, balance, AccountType.CHECKING)
        self.overdraft = overdraft

    def withdraw(self, amount: float, note: str = "withdrawal") -> None:
        if amount <= 0:
            raise ValueError("Withdrawal must be positive")
        if amount > self._balance + self.overdraft:
            raise InsufficientFundsError(f"{self.owner} exceeds overdraft limit")
        self._balance -= amount
        self._record("WITHDRAW", amount, note)


class SavingsAccount(Account):
    def __init__(self, owner: str, balance: float = 0.0, apy: float = 0.05):
        super().__init__(owner, balance, AccountType.SAVINGS)
        self.apy = apy

    def apply_interest(self) -> float:
        interest = round(self._balance * self.apy, 2)
        self.deposit(interest, note="annual interest")
        return interest
