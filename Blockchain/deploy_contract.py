from web3 import Web3
import json
import os

# Connect to Ganache
ganache_url = "http://127.0.0.1:7545"
w3 = Web3(Web3.HTTPProvider(ganache_url))

print("Connected to Ganache:", w3.is_connected())
if not w3.is_connected():
    raise Exception("Ganache not connected!")

# Load compiled contract JSON (ABI + Bytecode)
contract_path = os.path.join(os.path.dirname(__file__), "DeviceManagement.json")
with open(contract_path, "r") as f:
    contract_json = json.load(f)

abi = contract_json["abi"]
bytecode = contract_json["bytecode"]

# Deploy contract
account = w3.eth.accounts[0]
print("Deploying contract from:", account)

Contract = w3.eth.contract(abi=abi, bytecode=bytecode)

tx_hash = Contract.constructor().transact({
    "from": account,
    "gas": 5000000
})

tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

print("🎉 Contract deployed!")
print("📌 Address:", tx_receipt.contractAddress)

# Save to contract_info.json
save_path = os.path.join(os.path.dirname(__file__), "contract_info.json")
with open(save_path, "w") as f:
    json.dump({
        "address": tx_receipt.contractAddress,
        "abi": abi
    }, f, indent=4)

print("Saved:", save_path)
