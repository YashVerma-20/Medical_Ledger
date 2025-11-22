from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class MedicalDevice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    device_name = db.Column(db.String(100), nullable=False)
    serial_number = db.Column(db.String(100), unique=True, nullable=False)
    manufacturer = db.Column(db.String(100), nullable=False)
    manufacture_date = db.Column(db.String(50))
    owner = db.Column(db.String(100))
    status = db.Column(db.String(50), default="Active")

    def __repr__(self):
        return f"<Device {self.device_name} - {self.serial_number}>"
