"""Tests for the Banking System problem.

Run one level at a time:
    pytest test_banking_system.py -k level1 -v
These tests define the behaviour; a few more edge cases are kept back for
the review.
"""

import pytest

from banking_system import BankingSystem


@pytest.fixture
def bank():
    return BankingSystem()


# ----------------------------------------------------------------------
# Level 1: accounts, deposits and transfers
# ----------------------------------------------------------------------
def test_level1_create_account(bank):
    assert bank.create_account(1, "alice") is True
    assert bank.create_account(2, "alice") is False
    assert bank.create_account(3, "bob") is True


def test_level1_deposit(bank):
    bank.create_account(1, "alice")
    assert bank.deposit(2, "alice", 500) == 500
    assert bank.deposit(3, "alice", 25) == 525
    assert bank.deposit(4, "carol", 100) is None


def test_level1_worked_example(bank):
    assert bank.create_account(1, "alice") is True
    assert bank.create_account(2, "alice") is False
    assert bank.create_account(3, "bob") is True
    assert bank.deposit(4, "alice", 500) == 500
    assert bank.deposit(5, "carol", 100) is None
    assert bank.transfer(6, "alice", "bob", 200) == 300
    assert bank.transfer(7, "bob", "alice", 1000) is None
    assert bank.transfer(8, "alice", "alice", 10) is None
    assert bank.deposit(9, "bob", 1) == 201


def test_level1_transfer_to_missing_account(bank):
    bank.create_account(1, "alice")
    bank.deposit(2, "alice", 100)
    assert bank.transfer(3, "alice", "ghost", 10) is None
    assert bank.transfer(4, "ghost", "alice", 10) is None


# ----------------------------------------------------------------------
# Level 2: ranking
# ----------------------------------------------------------------------
def test_level2_worked_example(bank):
    bank.create_account(1, "alice")
    bank.create_account(2, "bob")
    bank.create_account(3, "carol")
    bank.deposit(4, "alice", 500)
    bank.deposit(5, "carol", 1000)
    assert bank.transfer(6, "alice", "bob", 200) == 300
    assert bank.transfer(7, "carol", "bob", 400) == 600
    assert bank.transfer(8, "bob", "alice", 50) == 550
    assert bank.top_spenders(9, 2) == ["carol(400)", "alice(200)"]
    assert bank.top_spenders(10, 3) == ["carol(400)", "alice(200)", "bob(50)"]


def test_level2_ties_broken_by_account_id(bank):
    bank.create_account(1, "bob")
    bank.create_account(2, "alice")
    bank.deposit(3, "alice", 100)
    bank.deposit(4, "bob", 100)
    bank.transfer(5, "bob", "alice", 30)
    bank.transfer(6, "alice", "bob", 30)
    assert bank.top_spenders(7, 2) == ["alice(30)", "bob(30)"]


# ----------------------------------------------------------------------
# Level 3: scheduled payments
# ----------------------------------------------------------------------
def test_level3_worked_example(bank):
    assert bank.create_account(1, "alice") is True
    assert bank.deposit(2, "alice", 100) == 100
    assert bank.schedule_payment(3, "alice", 60, 10) == "payment1"  # due at 13
    assert bank.schedule_payment(4, "alice", 60, 5) == "payment2"   # due at 9
    assert bank.schedule_payment(5, "bob", 10, 1) is None
    # payment2 ran at 9 (100 -> 40), then the deposit
    assert bank.deposit(10, "alice", 10) == 50
    assert bank.cancel_payment(11, "alice", "payment2") is False
    # payment1 came due at 13 but 50 < 60, so it was skipped
    assert bank.deposit(14, "alice", 5) == 55
    assert bank.top_spenders(15, 1) == ["alice(60)"]


def test_level3_cancel(bank):
    bank.create_account(1, "alice")
    bank.deposit(2, "alice", 100)
    assert bank.schedule_payment(3, "alice", 5, 10) == "payment1"
    assert bank.cancel_payment(4, "alice", "payment1") is True
    assert bank.cancel_payment(5, "alice", "payment1") is False
    # the cancelled payment never runs
    assert bank.deposit(20, "alice", 1) == 101


def test_level3_payment_counts_as_outgoing(bank):
    bank.create_account(1, "alice")
    bank.create_account(2, "bob")
    bank.deposit(3, "alice", 100)
    bank.deposit(4, "bob", 100)
    bank.transfer(5, "bob", "alice", 20)
    bank.schedule_payment(6, "alice", 30, 2)  # due at 8
    assert bank.top_spenders(7, 2) == ["bob(20)", "alice(0)"]
    assert bank.top_spenders(8, 2) == ["alice(30)", "bob(20)"]


# ----------------------------------------------------------------------
# Level 4: merges and balance history
# ----------------------------------------------------------------------
def test_level4_worked_example(bank):
    bank.create_account(1, "alice")
    bank.create_account(2, "bob")
    assert bank.deposit(3, "alice", 100) == 100
    assert bank.deposit(4, "bob", 50) == 50
    assert bank.schedule_payment(5, "bob", 30, 10) == "payment1"  # due at 15
    assert bank.transfer(6, "bob", "alice", 10) == 40
    assert bank.merge_accounts(7, "alice", "bob") is True
    assert bank.deposit(8, "bob", 1) is None
    assert bank.top_spenders(9, 5) == ["alice(10)"]
    assert bank.cancel_payment(10, "bob", "payment1") is False
    # payment1 now belongs to alice and runs from her account at 15
    assert bank.get_balance(16, "alice", 15) == 120
    assert bank.get_balance(17, "alice", 6) == 110
    assert bank.get_balance(18, "bob", 6) == 40
    assert bank.get_balance(19, "bob", 7) is None
    assert bank.get_balance(20, "alice", 0) is None


def test_level4_merge_invalid(bank):
    bank.create_account(1, "alice")
    assert bank.merge_accounts(2, "alice", "alice") is False
    assert bank.merge_accounts(3, "alice", "ghost") is False
    assert bank.merge_accounts(4, "ghost", "alice") is False


def test_level4_balance_between_events(bank):
    bank.create_account(1, "alice")
    bank.deposit(5, "alice", 70)
    bank.deposit(10, "alice", 30)
    assert bank.get_balance(11, "alice", 1) == 0
    assert bank.get_balance(12, "alice", 7) == 70
    assert bank.get_balance(13, "alice", 10) == 100
