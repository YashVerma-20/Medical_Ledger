from dotenv import load_dotenv
load_dotenv()

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_cors import CORS
import os
import requests
import json
from web3 import Web3
import traceback

# Local imports
from utils import generate_qr
from models.database import db, MedicalDevice
from models.user import User
from config import Config


# --------------------------------------------------------
# 🏥 App Initialization
# --------------------------------------------------------
app = Flask(__name__, template_folder="templates", static_folder="static")
app.config.from_object(Config)
app.secret_key = os.environ.get("SECRET_KEY", "fallback_secret_key")

CORS(app, resources={r"/chatbot": {"origins": "*"}}, supports_credentials=True)

# Initialize extensions
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# About Page
@app.route('/about')
def about():
    return render_template('about.html')



# --------------------------------------------------------
# ⚙️ Blockchain Configuration with Auto-Verification
# --------------------------------------------------------
try:
    ganache_url = "http://127.0.0.1:7545"
    w3 = Web3(Web3.HTTPProvider(ganache_url))

    print("Connected to Ganache:", w3.is_connected())

    if not w3.is_connected():
        print("❌ Unable to connect to Ganache. Please start Ganache Desktop first.")
    else:
        print("✅ Connected to Ganache")

    contract_info_path = os.path.join("blockchain", "contract_info.json")
    with open(contract_info_path) as f:
        contract_data = json.load(f)

    contract_address = Web3.to_checksum_address(contract_data["address"])
    abi = contract_data["abi"]

    code = w3.eth.get_code(contract_address)
    if code == b"":
        print("⚠️ Contract not found on Ganache. Redeploy required!")
        contract = None
    else:
        contract = w3.eth.contract(address=contract_address, abi=abi)
        default_account = w3.eth.accounts[0]
        print(f"🔗 Loaded contract at: {contract_address}")

except Exception as e:
    print("⚠️ Blockchain setup error:", e)
    traceback.print_exc()
    contract = None



# --------------------------------------------------------
# 🏠 Landing Page
# --------------------------------------------------------
@app.route('/')
def home():
    return render_template('index.html')



# --------------------------------------------------------
# 🧾 Sign Up
# --------------------------------------------------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']

        if User.query.filter_by(email=email).first():
            flash("⚠️ Email already registered!", "warning")
            return redirect(url_for('signup'))

        new_user = User(username=username, email=email, role=role)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        login_user(new_user)
        flash("✅ Account created successfully!", "success")
        return redirect(url_for(f'{role}_dashboard'))

    return render_template('signup.html')



# --------------------------------------------------------
# 🔐 Login
# --------------------------------------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    next_page = request.args.get('next')

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)

            if next_page and user.role == next_page:
                return redirect(url_for(f"{next_page}_dashboard"))

            if user.role == "admin":
                return redirect(url_for('admin_dashboard'))
            if user.role == "doctor":
                return redirect(url_for('doctor_dashboard'))
            if user.role == "manufacturer":
                return redirect(url_for('manufacturer_dashboard'))
            if user.role == "patient":
                return redirect(url_for('patient_dashboard'))

            return redirect(url_for('home'))

        flash("❌ Invalid credentials!", "danger")

    return render_template('login.html')



# --------------------------------------------------------
# 🚪 Logout
# --------------------------------------------------------
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("👋 Logged out successfully.", "info")
    return redirect(url_for('home'))



# --------------------------------------------------------
# 🛠 Admin Dashboard
# --------------------------------------------------------
@app.route('/admin')
@login_required
def admin_dashboard():
    if current_user.role != "admin":
        flash("❌ Unauthorized access!", "danger")
        return redirect(url_for('home'))

    devices = MedicalDevice.query.all()
    return render_template('admin_dashboard.html', devices=devices)



# --------------------------------------------------------
# 🏭 Manufacturer Dashboard
# --------------------------------------------------------
@app.route('/manufacturer', methods=['GET', 'POST'])
@login_required
def manufacturer_dashboard():
    if current_user.role != "manufacturer":
        flash("❌ Unauthorized access!", "danger")
        return redirect(url_for('home'))

    if request.method == 'POST':
        name = request.form['name']
        serial = str(request.form['serial']).strip()
        manufacturer = current_user.username
        date = request.form['date']
        owner = request.form['owner']

        if MedicalDevice.query.filter_by(serial_number=serial).first():
            flash("❌ Serial already exists!", "danger")
            return redirect(url_for('manufacturer_dashboard'))

        new_device = MedicalDevice(
            device_name=name,
            serial_number=serial,
            manufacturer=manufacturer,
            manufacture_date=date,
            owner=owner
        )
        db.session.add(new_device)
        db.session.commit()

        try:
            tx = contract.functions.registerDevice(
                name, serial, manufacturer, owner, date
            ).transact({'from': default_account})
            w3.eth.wait_for_transaction_receipt(tx)
        except Exception as e:
            print("Blockchain error:", e)

        qr_path = generate_qr(serial)
        return render_template('device_confirmation.html', device=new_device, qr_path=qr_path)

    devices = MedicalDevice.query.all()
    return render_template('register_device.html', devices=devices)



# --------------------------------------------------------
# 🔍 Verify Device
# --------------------------------------------------------
@app.route('/verify', methods=['GET', 'POST'])
@login_required
def verify_device():
    blockchain_data = None
    device_not_found = False

    if request.method == 'POST':
        serial = request.form['serial']

        try:
            blockchain_data = contract.functions.getDevice(serial).call()
            if not blockchain_data or blockchain_data[1] != serial:
                device_not_found = True
        except Exception as e:
            device_not_found = True

    return render_template('verify_device.html',
                           blockchain_data=blockchain_data,
                           device_not_found=device_not_found)



# --------------------------------------------------------
# 👨‍⚕️ Doctor Dashboard
# --------------------------------------------------------
@app.route('/doctor', methods=['GET', 'POST'])
@login_required
def doctor_dashboard():
    if current_user.role != "doctor":
        flash("❌ Unauthorized!", "danger")
        return redirect(url_for('home'))

    device = None
    blockchain_data = None

    if request.method == 'POST':
        serial = request.form['serial']
        device = MedicalDevice.query.filter_by(serial_number=serial).first()

        try:
            blockchain_data = contract.functions.getDevice(serial).call()
        except:
            blockchain_data = None

    return render_template('doctor_dashboard.html', device=device, blockchain_data=blockchain_data)



# --------------------------------------------------------
# 👨‍🦽 Patient Dashboard
# --------------------------------------------------------
@app.route('/patient')
@login_required
def patient_dashboard():
    if current_user.role != "patient":
        flash("❌ Unauthorized!", "danger")
        return redirect(url_for('home'))

    return render_template('patient_dashboard.html')



# --------------------------------------------------------
# 🤖 **UPDATED CHATBOT API (FINAL WORKING VERSION)**
# --------------------------------------------------------
@app.route('/chatbot', methods=['POST'])
def chatbot():
    from ai_module import chat_with_gemini
    data = request.get_json()
    msg = data.get("message", "").strip().lower()
    print(f"🧠 Chatbot received:", msg)

    if not msg:
        return jsonify({"reply": "⚠️ Please type a message first."})

    # -------------------------------------------
    # 1️⃣ Greetings
    # -------------------------------------------
    greetings = ["hi", "hello", "hey", "hola", "namaste"]
    if any(msg.startswith(g) for g in greetings):
        return jsonify({"reply": "👋 Hello! I'm MEDiBot. How can I help you today?"})

    # -------------------------------------------
    # 2️⃣ Serial Number Detection
    # -------------------------------------------
    import re
    serial_numbers = re.findall(r"\b\d{4,6}\b", msg)

    if serial_numbers:
        serial = serial_numbers[0]
        print("🔍 Serial detected:", serial)

        # Database check
        device = MedicalDevice.query.filter_by(serial_number=serial).first()
        if device:
            
            reply = (
                f"📟 Device Details: \n"
                f"• Name           : {device.device_name} \n "
                f"• Serial Number  : {device.serial_number}\n"
                f"• Manufacturer   : {device.manufacturer} \n"
                f"• Owner          : {device.owner} \n"
                f"• Manufactured on: {device.manufacture_date} \n"
                f" ✅ Device found on blockchain."
            )
            
            return jsonify({"reply": reply})

        # Blockchain check
        try:
            bc = contract.functions.getDevice(serial).call()
            if bc and bc[1] == serial:
                reply = (
                    f"🧾 Blockchain Record:"
                    f"\n• Name: {bc[0]}"
                    f"\n• Serial: {bc[1]}"
                    f"\n• Manufacturer: {bc[2]}"
                    f"\n• Owner: {bc[3]}"
                    f"\n• Date: {bc[4]}"
                )
                return jsonify({"reply": reply})
        except:
            pass

        return jsonify({"reply": "⚠️ No device found with that serial number."})

    # ---------------------------------------------------
    # 3️⃣ Medical / Machine / Health questions → Gemini
    # ---------------------------------------------------
    medical_keywords = [
        "mri", "ct", "x-ray", "ultrasound", "ecg",
        "machine", "scanner", "monitor",
        "heart", "bp", "blood pressure",
        "device", "medical", "health",
        "symptom", "diagnosis"
    ]

    if any(k in msg for k in medical_keywords):
        try:
            reply = chat_with_gemini(msg)
            return jsonify({"reply": reply})
        except Exception as e:
            print("Gemini medical error:", e)

    # ---------------------------------------------------
    # 4️⃣ SERP Search (ONLY if user says search/google)
    # ---------------------------------------------------
    search_keywords = ["search", "google", "look up", "find"]

    if any(k in msg for k in search_keywords):
        try:
            serp_url = (
                f"https://serpapi.com/search.json?q={msg}&api_key={os.getenv('SERPAPI_KEY')}"
            )
            serp = requests.get(serp_url).json()

            answer = serp.get("answer_box", {}).get("snippet") \
                or serp.get("organic_results", [{}])[0].get("snippet", None)

            if answer:
                return jsonify({"reply": answer})
        except:
            pass

    # -------------------------------------------
    # 5️⃣ General fallback → Gemini
    # -------------------------------------------
    try:
        reply = chat_with_gemini(msg)
        return jsonify({"reply": reply})
    except:
        return jsonify({"reply": "⚠️ I'm not sure I understood that. Could you try asking differently?"})



# --------------------------------------------------------
# 🚀 Run App
# --------------------------------------------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
