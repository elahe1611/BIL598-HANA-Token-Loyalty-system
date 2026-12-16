customer1 = w3.eth.accounts[1]
customer2 = w3.eth.accounts[2]

snapshot = w3.provider.ethereum_tester.take_snapshot()

def execute_transaction(function, sender):
    return w3.eth.wait_for_transaction_receipt(function.transact({"from": sender, "gas": 200000}))

r1 = execute_transaction(contract.functions.earn(customer1, 500), shop)

print("Earn:", contract.functions.balances(customer1).call())

r2 = execute_transaction(contract.functions.redeem(15), customer1)

print("Redeem:", contract.functions.balances(customer1).call())

r3 = execute_transaction(contract.functions.transfer(customer2, 10), customer1)

b1 = contract.functions.balances(customer1).call()

b2 = contract.functions.balances(customer2).call()

print("Customer 1 balance:", b1)

print("Customer 2 balance:", b2)

r4 = execute_transaction(contract.functions.redeem(1000), customer1)

r5 = execute_transaction(contract.functions.earn(customer2, 500), customer1)

assert r1.status == r2.status == r3.status == 1

assert (b1, b2) == (25, 10)

assert r4.status == r5.status == 0

print("All tests passed!")

w3.provider.ethereum_tester.revert_to_snapshot(snapshot)

import sqlite3
import unittest

db = sqlite3.connect(":memory:", isolation_level=None)

schema = """
CREATE TABLE accounts (
    address TEXT PRIMARY KEY,
    balance INTEGER NOT NULL DEFAULT 0,
    is_shop INTEGER NOT NULL
);

CREATE TABLE history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    operation TEXT,
    actor TEXT,
    receiver TEXT,
    amount INTEGER
);

CREATE TRIGGER loyalty_rules
BEFORE INSERT ON history
BEGIN

SELECT CASE WHEN NEW.amount <= 0
THEN RAISE(ABORT, 'Invalid amount') END;

SELECT CASE WHEN NEW.operation = 'earn'
AND (SELECT is_shop FROM accounts
WHERE address = NEW.actor) != 1
THEN RAISE(ABORT, 'Unauthorized') END;

SELECT CASE WHEN NEW.operation = 'earn'
AND NEW.amount < 10
THEN RAISE(ABORT, 'Invalid reward') END;

SELECT CASE WHEN NEW.operation IN ('redeem', 'transfer')
AND (SELECT balance FROM accounts
WHERE address = NEW.actor) < NEW.amount
THEN RAISE(ABORT, 'Insufficient balance') END;

UPDATE accounts SET balance = balance + NEW.amount / 10
WHERE address = NEW.receiver AND NEW.operation = 'earn';

UPDATE accounts SET balance = balance - NEW.amount
WHERE address = NEW.actor
AND NEW.operation IN ('redeem', 'transfer');

UPDATE accounts SET balance = balance + NEW.amount
WHERE address = NEW.receiver AND NEW.operation = 'transfer';

END;
"""

db.executescript(schema)

db.executemany("INSERT INTO accounts(address, is_shop) VALUES (?, ?)", [(a, int(a == shop)) for a in w3.eth.accounts])

db_tx = lambda op, actor, receiver, amount: db.execute("INSERT INTO history(operation, actor, receiver, amount) VALUES (?, ?, ?, ?)", (op, actor, receiver, amount))

db_balance = lambda a: db.execute("SELECT balance FROM accounts WHERE address = ?", (a,)).fetchone()[0]

db_tx("earn", shop, customer1, 500)

print("SQLite Earn:", db_balance(customer1))

db_tx("redeem", customer1, customer1, 15)

print("SQLite Redeem:", db_balance(customer1))

db_tx("transfer", customer1, customer2, 10)

print("Customer 1 balance:", db_balance(customer1))

print("Customer 2 balance:", db_balance(customer2))

unittest.TestCase().assertRaises(sqlite3.IntegrityError, db_tx, "redeem", customer1, customer1, 1000)

unittest.TestCase().assertRaises(sqlite3.IntegrityError, db_tx, "earn", customer1, customer2, 500)

assert db_balance(customer1) == 25

assert db_balance(customer2) == 10

print("SQLite: All tests passed!")

