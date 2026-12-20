"""Banking System: one class, four levels, about 90 minutes.

The full brief is in README.md. Work one level at a time and run that
level's tests before reading the next one:

    pytest test_banking_system.py -k level1 -v

Rules for every level
- Every method takes `timestamp` first. Timestamps are integers and strictly
  increase from one call to the next (no two calls share a timestamp).
- Amounts are positive integers, and a balance never goes below 0.
- A failed operation returns None or False (as documented), never raises,
  and changes no state at all.
- From Level 3 on, scheduled payments that are due at or before `timestamp`
  run before the operation itself does.
"""

from __future__ import annotations


class BankingSystem:
    def __init__(self) -> None:
        # Your state goes here.
        pass

    # ------------------------------------------------------------------
    # Level 1: accounts, deposits and transfers
    # ------------------------------------------------------------------
    def create_account(self, timestamp: int, account_id: str) -> bool:
        """Create an account with balance 0.

        Returns True on success, or False if an account with this ID
        already exists.
        """
        raise NotImplementedError

    def deposit(self, timestamp: int, account_id: str, amount: int) -> int | None:
        """Add `amount` to the account.

        Returns the balance after the deposit, or None if the account
        doesn't exist.
        """
        raise NotImplementedError

    def transfer(self, timestamp: int, source_account_id: str,
                 target_account_id: str, amount: int) -> int | None:
        """Move `amount` from the source account to the target account.

        Returns the source account's balance after the transfer, or None if
        either account doesn't exist, the two IDs are the same, or the source
        has less than `amount`.
        """
        raise NotImplementedError

    # ------------------------------------------------------------------
    # Level 2: ranking
    # ------------------------------------------------------------------
    def top_spenders(self, timestamp: int, n: int) -> list[str]:
        """Return up to `n` accounts ranked by total outgoing money.

        Outgoing money is the sum of successful transfers out of the
        account (and, from Level 3, successful scheduled payments).
        Each entry is formatted "<account_id>(<total_outgoing>)", e.g.
        "alice(200)". Sort by total outgoing, highest first; break ties by
        account_id in ascending order. Every existing account is ranked,
        including accounts with 0 outgoing.
        """
        raise NotImplementedError

    # ------------------------------------------------------------------
    # Level 3: scheduled payments
    # ------------------------------------------------------------------
    def schedule_payment(self, timestamp: int, account_id: str,
                         amount: int, delay: int) -> str | None:
        """Schedule a payment of `amount` out of the account.

        The payment is due at `timestamp + delay` (delay >= 1). Returns a
        payment ID "payment1", "payment2", ... numbered across the whole
        system in the order of successful calls, or None if the account
        doesn't exist (a failed call doesn't use up a number).

        When a payment comes due:
        - it runs before any operation whose timestamp is at or after its
          due time, and it counts as having happened at its due time;
        - payments due at the same time run in the order they were scheduled;
        - if the account holds less than `amount`, the payment is skipped
          (not retried) and the balance is unchanged;
        - a payment that runs counts towards the account's outgoing total.
        """
        raise NotImplementedError

    def cancel_payment(self, timestamp: int, account_id: str, payment_id: str) -> bool:
        """Cancel a pending payment.

        Returns True if the payment was cancelled. Returns False if the
        account doesn't exist, the payment doesn't exist or doesn't belong to
        this account, or it has already run, been skipped or been cancelled.
        """
        raise NotImplementedError

    # ------------------------------------------------------------------
    # Level 4: merges and balance history
    # ------------------------------------------------------------------
    def merge_accounts(self, timestamp: int, account_id_1: str, account_id_2: str) -> bool:
        """Merge account 2 into account 1.

        Account 1 gains account 2's balance and outgoing total, and account
        2's pending payments now belong to account 1. Account 2 stops
        existing, and its ID can be used to create a new account later.
        Returns False if the IDs are the same or either account doesn't
        exist.
        """
        raise NotImplementedError

    def get_balance(self, timestamp: int, account_id: str, time_at: int) -> int | None:
        """Return the account's balance at `time_at` (0 <= time_at <= timestamp).

        "At time_at" means after every operation and payment at that time.
        Returns None if no account with this ID existed at `time_at`.
        """
        raise NotImplementedError
