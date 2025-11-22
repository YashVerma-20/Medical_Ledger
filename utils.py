# utils.py
import qrcode
from web3 import Web3
import json, os
import os

# Connect to Ganache
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))
print("Connected to Ganache:", w3.is_connected())

# Load contract info
with open("blockchain/contract_info.json") as f:
    info = json.load(f)

contract = w3.eth.contract(address=info["address"], abi=info["abi"])
account = w3.eth.accounts[0]

def add_device_to_blockchain(name, serial, manufacturer, owner, date):
    tx_hash = contract.functions.registerDevice(name, serial, manufacturer, owner, date).transact({
        "from": account
    })
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    print("✅ Device stored on blockchain:", serial)
    return receipt

def get_device_from_blockchain(serial):
    try:
        return contract.functions.getDevice(serial).call()
    except Exception as e:
        print("⚠️ Device not found:", e)
        return None

def generate_qr(serial_number):
    """
    Generates a QR code image for the given device serial number
    and saves it under static/qrcodes/.
    """
    qr_data = f"http://127.0.0.1:5000/verify?serial={serial_number}"
    img = qrcode.make(qr_data)

    # Ensure the directory exists
    os.makedirs("static/qrcodes", exist_ok=True)

    qr_path = f"static/qrcodes/{serial_number}.png"
    img.save(qr_path)
    return qr_path
