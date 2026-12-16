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
