from config import connect
from flask import Blueprint, request, session, render_template, redirect, url_for, flash
from werkzeug.security import check_password_hash, generate_password_hash

auth_bp = Blueprint('auth', __name__)

@auth_bp.route("/", methods=['POST','GET'])
def login():
    if request.method == 'POST':
        nisn = request.form['nisn']
        password = request.form['password']
        session['logged_in'] = False

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_user WHERE nisn=%s", (nisn,))
            user = cursor.fetchone()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('auth.login'))
        
        finally :
            cursor.close()
            conn.close()

        if user and check_password_hash(user['password'], password):
            session['logged_in'] = True
            session['user'] = user['username'].title()
            session['id_siswa'] = user['id_siswa']
            session['role'] = user['role']

            return redirect(url_for('auth.direct'))
        else :
            flash('NISN atau Password Salah!', 'error')
            return redirect(url_for('auth.login'))

    return render_template("login.html")

@auth_bp.route("/direct")
def direct():
    if not session.get('logged_in'):
        flash('NISN atau Password Salah!', 'error')
        return redirect(url_for('auth.login'))
    
    elif session.get('role') == "user":
        flash('Login Berhasil!', 'success')
        return redirect(url_for('siswa.siswa', curl='dashboard'))
    
    elif session.get('role') == "petugas":
        flash('Login Berhasil!', 'success')
        return redirect(url_for('petugas.petugas', curl='dashboard'))
    
    elif session.get('role') == "admin":
        flash('Login Berhasil!', 'success')
        return redirect(url_for('admin.admin', curl='dashboard'))
    

@auth_bp.route("/register", methods=['POST','GET'])
def register():
    conn = connect()
    cursor = conn.cursor()

    if request.method == "POST":
        username = request.form['username']
        nisn = request.form['nisn']
        password = request.form['password']

        if password:
            password_hash = generate_password_hash(password)

            cursor.execute("INSERT INTO tbl_user (username, nisn, password) VALUES (%s, %s, %s)", (username, nisn, password_hash))
            conn.commit()

            return redirect(url_for('login'))

    cursor.close()
    conn.close()

    return render_template("register.html")


@auth_bp.route("/logout")
def logout(): 
    session.clear()
    flash('Anda telah Logout', 'success')
    return redirect(url_for('auth.login'))