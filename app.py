import os
from dotenv import load_dotenv
from flask import Flask, redirect, url_for
from routes import auth_bp, siswa_bp, admin_bp, petugas_bp
from api import api_bp

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY')

upload_folder = "/home/erza/belajar_python/edupay/static/images/upload/"
app.config['UPLOAD_IMAGE'] = upload_folder

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(petugas_bp)
app.register_blueprint(siswa_bp)
app.register_blueprint(api_bp)

@app.route("/")
def home():
    return redirect(url_for('login.login'))

if __name__ == "__main__":
    app.run(debug=True)
    # app.run(host='0.0.0.0', port='5000',debug=True)