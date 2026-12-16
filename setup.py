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

