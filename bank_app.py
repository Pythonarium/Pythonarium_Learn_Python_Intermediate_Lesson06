"""DigitalBank runner for Intermediate Lesson 6."""
from bank_models import Account, CheckingAccount, InsufficientFundsError, SavingsAccount


class DigitalBank:
    def __init__(self, name: str):
        self.name = name
        self.accounts: dict[str, Account] = {}

    def add_account(self, acct_id: str, account: Account) -> None:
        self.accounts[acct_id] = account

    def transfer(self, src_id: str, dst_id: str, amount: float) -> None:
        if src_id == dst_id:
            raise ValueError("Cannot transfer to the same account")
        src, dst = self.accounts[src_id], self.accounts[dst_id]
        # Validate & withdraw first so dst is never credited on failure
        src.withdraw(amount, note=f"to {dst_id}")
        dst.deposit(amount, note=f"from {src_id}")

    def show_summary(self) -> None:
        print(f"=== {self.name} ===")
        for acct_id, acct in self.accounts.items():
            print(f"  [{acct_id}] {acct}")


if __name__ == "__main__":
    bank = DigitalBank("Pythonarium Bank")
    bank.add_account("CHK-1", CheckingAccount("Ada", balance=300.0, overdraft=100.0))
    bank.add_account("SAV-1", SavingsAccount("Grace", balance=500.0, apy=0.05))
    bank.transfer("CHK-1", "SAV-1", 150.0)
    bank.accounts["SAV-1"].apply_interest()
    try:
        bank.transfer("CHK-1", "SAV-1", 400.0)
    except InsufficientFundsError as err:
        print(f"Blocked: {err}")
    bank.show_summary()
    print(f"Debug repr: {repr(bank.accounts['CHK-1'])}")
