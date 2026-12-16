from web3 import Web3, EthereumTesterProvider
from solcx import install_solc, set_solc_version

install_solc("0.8.24")
set_solc_version("0.8.24")

w3 = Web3(EthereumTesterProvider())

print("Blockchain connected:", w3.is_connected())
print("Number of accounts:", len(w3.eth.accounts))

from solcx import compile_source

source_code = """
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

contract HanaLoyalty {


address public owner;
mapping(address => uint256) public balances;

event Earned(address indexed customer, uint256 tokens);
event Redeemed(address indexed customer, uint256 tokens);
event Transferred(address indexed sender,
                  address indexed receiver,
                  uint256 tokens);

constructor() {
    owner = msg.sender;
}

function earn(address customer, uint256 purchase)
    public {
    require(msg.sender == owner, "Unauthorized");
    require(customer != address(0), "Invalid customer");

    uint256 tokens = purchase / 10;
    require(tokens > 0, "Invalid reward");

    balances[customer] += tokens;
    emit Earned(customer, tokens);
}

function redeem(uint256 tokens) public {
    require(tokens > 0, "Invalid amount");
    require(balances[msg.sender] >= tokens,
            "Insufficient balance");

    balances[msg.sender] -= tokens;
    emit Redeemed(msg.sender, tokens);
}

function transfer(address receiver, uint256 tokens)
    public {
    require(receiver != address(0), "Invalid receiver");
    require(tokens > 0, "Invalid amount");
    require(balances[msg.sender] >= tokens,
            "Insufficient balance");

    balances[msg.sender] -= tokens;
    balances[receiver] += tokens;

    emit Transferred(msg.sender, receiver, tokens);
}
}
"""

compiled = compile_source(
source_code,
output_values=["abi", "bin"]
)

interface = compiled["<stdin>:HanaLoyalty"]

shop = w3.eth.accounts[0]

HanaLoyalty = w3.eth.contract(
abi=interface["abi"],
bytecode=interface["bin"]
)

tx_hash = HanaLoyalty.constructor().transact(
{"from": shop}
)

receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

assert receipt.status == 1

contract = w3.eth.contract(
address=receipt.contractAddress,
abi=interface["abi"]
)

print("Smart Contract deployed successfully!")
print("Contract address:", contract.address)
print("Deployment gas:", receipt.gasUsed)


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


import time
import pandas as pd
from itertools import product

results = []

tester = w3.provider.ethereum_tester

cycle = [
    ("earn", shop, customer1, 500),
    ("transfer", customer1, customer2, 10),
    ("redeem", customer1, customer1, 15),
    ("earn", shop, customer2, 200),
    ("redeem", customer2, customer2, 5)
]

chain_tx = lambda op, a, b, n: execute_transaction(contract.functions.earn(b, n) if op == "earn" else contract.functions.redeem(n) if op == "redeem" else contract.functions.transfer(b, n), a)

for n, repeat in product([10, 100, 500, 1000], range(1, 6)):
    workload = cycle * (n // 5)
    db.execute("DELETE FROM history")
    db.execute("UPDATE accounts SET balance = 0")
    snap = tester.take_snapshot()


    start = time.perf_counter()
    sql_results = [db_tx(*tx) for tx in workload]
    sql_time = time.perf_counter() - start

    start = time.perf_counter()
    receipts = [chain_tx(*tx) for tx in workload]
    chain_time = time.perf_counter() - start

    success = sum(r.status for r in receipts)
    gas = sum(r.gasUsed for r in receipts)

    assert success == n
    assert db_balance(customer1) == contract.functions.balances(customer1).call()
    assert db_balance(customer2) == contract.functions.balances(customer2).call()

    results.append(["SQLite", n, repeat, sql_time, sql_time * 1000 / n, n / sql_time, 100, None])
    results.append(["Blockchain", n, repeat, chain_time, chain_time * 1000 / n, n / chain_time, success * 100 / n, gas / n])

    tester.revert_to_snapshot(snap)
    print("Completed:", n, "transactions, repeat", repeat)
df = pd.DataFrame(results, columns=[
    "System", "Transactions", "Repeat",
    "Execution_Time_s", "Latency_ms",
    "TPS", "Success_Rate", "Average_Gas"
])

summary = df.groupby(["System", "Transactions"]).mean(numeric_only=True).drop(columns="Repeat").reset_index()

display(summary.round(4))


import matplotlib.pyplot as plt

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

summary.pivot(index="Transactions", columns="System", values="Execution_Time_s").plot(ax=axes[0,0], marker="o", logy=True, color=["#D97706", "#15803D"])

axes[0,0].set_title("Toplam Islem Suresi")
axes[0,0].set_xlabel("Islem Sayisi")
axes[0,0].set_ylabel("Sure (s)")

summary.pivot(index="Transactions", columns="System", values="Latency_ms").plot(ax=axes[0,1], marker="o", logy=True, color=["#D97706", "#15803D"])

axes[0,1].set_title("Ortalama Gecikme")
axes[0,1].set_xlabel("Islem Sayisi")
axes[0,1].set_ylabel("Gecikme (ms)")

summary.pivot(index="Transactions", columns="System", values="TPS").plot(ax=axes[1,0], marker="o", logy=True, color=["#D97706", "#15803D"])

axes[1,0].set_title("Islem Hizi")
axes[1,0].set_xlabel("Islem Sayisi")
axes[1,0].set_ylabel("TPS")

gas_data = summary[summary["System"] == "Blockchain"]

axes[1,1].bar(gas_data["Transactions"].astype(str), gas_data["Average_Gas"], color="#D97706")
axes[1,1].set_title("Ortalama Gas Tuketimi")
axes[1,1].set_xlabel("Islem Sayisi")
axes[1,1].set_ylabel("Gas / Islem")

fig.suptitle("HANA SELECT - Performans Analizi", fontsize=18)

plt.tight_layout()

plt.savefig("HANA_Performance_Analysis.png", dpi=300, bbox_inches="tight")

plt.show()

df.to_csv("HANA_Raw_Results.csv", index=False)

summary.to_csv("HANA_Summary_Results.csv", index=False)

print(summary.to_string(index=False))

