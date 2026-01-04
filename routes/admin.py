import mysql.connector
from config import connect
from flask import Blueprint, render_template, redirect, url_for, flash, session, request
from werkzeug.security import generate_password_hash

admin_bp = Blueprint('admin', __name__)

@admin_bp.route("/admin/<path:curl>", methods=['POST','GET'])
def admin(curl):
    if not session.get('logged_in') or session.get('role') != "admin":
        return redirect(url_for('auth.login'))

    if curl == "dashboard":
        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT COUNT(*) AS total FROM tbl_siswa")
            siswa = cursor.fetchone()['total']

            cursor.execute("SELECT COUNT(*) AS total FROM tbl_user WHERE role='user'")
            user = cursor.fetchone()['total']

            cursor.execute("SELECT a.*, b.nama_jurusan, c.tahun_ajaran, d.nama_kelas FROM tbl_siswa a JOIN tbl_jurusan b ON a.id_jurusan=b.id_jurusan JOIN tbl_tahunajaran c ON a.id_tahun=c.id_tahun JOIN tbl_kelas d ON a.id_kelas=d.id_kelas ORDER BY id_siswa DESC LIMIT 5")
            data = cursor.fetchall()

        except mysql.connector.Error as e:
            flash(f'Error Menghubukan ke Mysql {e}', 'warning')
            return redirect(url_for('auth.login'))

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('auth.login'))
        
        finally :
            cursor.close()
            conn.close()

        return render_template('admin/dashboard.html', siswa=siswa, user=user, data=data)


    if curl == "siswa":
        page = request.args.get('page', 1, type=int)
        search = request.args.get('search')
        research = f"%{search}%"

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True) 

            cursor.execute("SELECT * FROM tbl_tahunajaran")
            tahun = cursor.fetchall()
            
            cursor.execute("SELECT * FROM tbl_jurusan")
            jurusan = cursor.fetchall()

            cursor.execute("SELECT * FROM tbl_kelas")
            kelas = cursor.fetchall()

            cursor.execute("SELECT COUNT(*) as total_data FROM tbl_siswa")
            total_data = cursor.fetchone()['total_data']

            per_page = 5

            offset = ( page - 1 ) * per_page

            total_page = (total_data + per_page - 1) // per_page

            cursor.execute("SELECT a.*, b.nama_jurusan, c.tahun_ajaran , d.nama_kelas FROM tbl_siswa a JOIN tbl_jurusan b ON a.id_jurusan=b.id_jurusan JOIN tbl_tahunajaran c ON a.id_tahun=c.id_tahun JOIN tbl_kelas d ON a.id_kelas=d.id_kelas LIMIT %s OFFSET %s", (per_page, offset))
            data = cursor.fetchall()

            if search:
                cursor.execute("SELECT a.*, b.nama_jurusan, c.tahun_ajaran , d.nama_kelas FROM tbl_siswa a JOIN tbl_jurusan b ON a.id_jurusan=b.id_jurusan JOIN tbl_tahunajaran c ON a.id_tahun=c.id_tahun JOIN tbl_kelas d ON a.id_kelas=d.id_kelas WHERE nama_lengkap LIKE %s LIMIT %s OFFSET %s", (research, per_page, offset))
                data = cursor.fetchall()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return render_template("admin/siswa.html", data=data, jurusan=jurusan, tahun=tahun, page=page, total_page=total_page, per_page=per_page, kelas=kelas)


    if curl == "siswa/tambah":
        if request.method == "POST":
            nik = request.form['nik']
            nisn = request.form['nisn']
            nama_lengkap = request.form['nama_lengkap'].title()
            no_hp = request.form['no_hp']
            jenis_kelamin = request.form['jenis_kelamin'].title()
            tanggal_lahir = request.form['tanggal_lahir']
            jurusan = request.form['jurusan'].title()
            kelas = request.form['kelas']
            tahun_ajaran = request.form['tahun_ajaran']

            password = str(tanggal_lahir).replace('-', '')
            password_hash = generate_password_hash(password)

            try :
                conn = connect()
                cursor = conn.cursor()

                cursor.execute("INSERT INTO tbl_siswa (nama_lengkap, no_hp, jenis_kelamin, tanggal_lahir, id_jurusan, id_kelas, id_tahun, nisn, nik) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)", (nama_lengkap, no_hp, jenis_kelamin, tanggal_lahir, jurusan, kelas, tahun_ajaran, nisn, nik))
                id_siswa = cursor.lastrowid
                cursor.execute("INSERT INTO tbl_user (id_siswa, username, nisn, password) VALUES (%s, %s, %s, %s)", (id_siswa, nama_lengkap, nisn, password_hash))
                conn.commit()

            except Exception as e:
                flash(f'Terjadi Kesalahan {e}', 'warning')
                return redirect(url_for('admin.admin', curl='dashboard'))
            
            finally :
                cursor.close()
                conn.close()

            flash('Data Berhasil di Tambahkan', 'success')
            return redirect(url_for('admin.admin', curl='siswa'))


    if curl == "siswa/edit":
        id = request.args.get('id')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_siswa WHERE id_siswa=%s", (id,))
            siswa_id = cursor.fetchone()

            if not siswa_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('admin.admin', curl='siswa'))
            else:
                if request.method == "POST":
                    nik = request.form['nik']
                    nisn = request.form['nisn']
                    nama_lengkap = request.form['nama_lengkap'].title()
                    jenis_kelamin = request.form['jenis_kelamin'].title()
                    tanggal_lahir = request.form['tanggal_lahir']
                    jurusan = request.form['jurusan'].title()
                    kelas = request.form['kelas']
                    tahun_ajaran = request.form['tahun_ajaran']

                    password = tanggal_lahir.replace('-', '')
                    password_hash = generate_password_hash(password)

                    cursor.execute("UPDATE tbl_siswa SET nik=%s, nisn=%s, nama_lengkap=%s, jenis_kelamin=%s, tanggal_lahir=%s, id_jurusan=%s, id_kelas=%s, id_tahun=%s WHERE id_siswa=%s", (nik, nisn, nama_lengkap, jenis_kelamin, tanggal_lahir, jurusan, kelas, tahun_ajaran, id))
                    cursor.execute("UPDATE tbl_user SET username=%s, nisn=%s, password=%s WHERE id_siswa=%s", (nama_lengkap, nisn, password_hash, id))
                    conn.commit()

                    flash('Data Berhasil di Edit', 'success')
                    return redirect(url_for('admin.admin', curl='siswa'))

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))
        
        finally :
            cursor.close()
            conn.close()

        return render_template("admin/siswaEdit.html", data=data, jurusan=jurusan, tahun=tahun)


    if curl == "siswa/hapus":
        id = request.args.get('id')

        try :
            conn = connect()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM tbl_siswa WHERE id_siswa=%s", (id,))
            siswa_id = cursor.fetchone()

            if not siswa_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('admin.admin', curl='siswa'))
            else:
                cursor.execute("DELETE FROM tbl_invoice WHERE id_siswa=%s", (id,))
                cursor.execute("DELETE FROM tbl_keranjang WHERE id_siswa=%s", (id,))
                cursor.execute("DELETE FROM tbl_tagihan WHERE id_siswa=%s", (id,))
                cursor.execute("DELETE FROM tbl_user WHERE id_siswa=%s", (id,))
                cursor.execute("DELETE FROM tbl_siswa WHERE id_siswa=%s", (id,))
                conn.commit()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))
        
        finally :
            cursor.close()
            conn.close()

        flash('Data Berhasil di Hapus', 'success')
        return redirect(url_for('admin.admin', curl='siswa'))


    if curl == "user":
        page = request.args.get('page', 1, type=int)
        search = request.args.get('search')
        research = f"%{search}%"

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT COUNT(*) as total_data FROM tbl_user WHERE role='user'")
            total_data = cursor.fetchone()['total_data']

            per_page = 5

            offset = (page - 1) * per_page

            total_page = ( total_data + per_page - 1) // per_page

            cursor.execute("SELECT a.*, b.tanggal_lahir FROM tbl_user a JOIN tbl_siswa b ON a.id_siswa=b.id_siswa WHERE role='user' LIMIT %s OFFSET %s", (per_page, offset))
            data = cursor.fetchall()

            if search:
                cursor.execute("SELECT a.*, b.tanggal_lahir FROM tbl_user a JOIN tbl_siswa b ON a.id_siswa=b.id_siswa WHERE username LIKE %s AND role='user' LIMIT %s OFFSET %s", (research, per_page, offset))
                data = cursor.fetchall()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))
        
        finally :
            cursor.close()
            conn.close()

        return render_template("admin/user.html", data=data, page=page, total_page=total_page, per_page=per_page)


    if curl == "user/edit":
        id = request.args.get('id') 

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_user WHERE id_siswa=%s", (id,))
            user_id = cursor.fetchone()

            if not user_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('admin.admin', curl='user'))
            else:
                if request.method == "POST":
                    username = request.form['username'].title()
                    nisn = request.form['nisn']
                    tanggal_lahir = request.form['tanggal_lahir']

                    if tanggal_lahir:
                        password = tanggal_lahir.replace('-', '')
                        password_hash = generate_password_hash(password)

                    cursor.execute("UPDATE tbl_user SET username=%s, nisn=%s, password=%s WHERE id_siswa=%s", (username, nisn, password_hash, id))
                    cursor.execute("UPDATE tbl_siswa SET nama_lengkap=%s, nisn=%s, tanggal_lahir=%s WHERE id_siswa=%s", (username, nisn, tanggal_lahir, id))
                    conn.commit()

                    flash('Data Berhasil di Edit', 'success')
                    return redirect(url_for('admin.admin', curl='user'))
            
        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))
        
        finally :
            cursor.close()
            conn.close()

        return render_template("admin/userEdit.html", data=data)


    if curl == "user/hapus":
        id = request.args.get('id')

        try :
            conn = connect()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM tbl_user WHERE id_siswa=%s", (id,))
            user_id = cursor.fetchone()

            if not user_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('admin.admin', curl='user'))
            else:
                if id:
                    cursor.execute("DELETE FROM tbl_user WHERE id_siswa=%s", (id,))
                    conn.commit()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))
        
        finally :
            cursor.close()
            conn.close()

        flash('Data Berhasil di Hapus', 'success')
        return redirect(url_for('admin.admin', curl="user"))


    if curl == "petugas":
        page = request.args.get('page', 1, type=int)
        search = request.args.get('search')
        research = f"%{search}%"

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT COUNT(*) as total_data FROM tbl_user WHERE role='petugas'")
            total_data = cursor.fetchone()['total_data']

            per_page = 5

            offset = (page - 1) * per_page

            total_page = ( total_data + per_page - 1) // per_page

            cursor.execute("SELECT * FROM tbl_user WHERE role='petugas' LIMIT %s OFFSET %s", (per_page, offset))
            data = cursor.fetchall()

            if search:
                cursor.execute("SELECT * FROM tbl_user WHERE role='petugas' AND username LIKE %s LIMIT %s OFFSET %s", (research, per_page, offset))
                data = cursor.fetchall()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))
        
        finally :
            cursor.close()
            conn.close()

        return render_template("admin/petugas.html", data=data, page=page, total_page=total_page, per_page=per_page)


    if curl == "petugas/tambah":
        try :
            conn = connect()
            cursor = conn.cursor()

            if request.method == "POST":
                username = request.form['username']
                nisn = request.form['nisn']
                password = request.form['password']

                if password:
                    password_hash = generate_password_hash(password)

            cursor.execute("INSERT INTO tbl_user (username, nisn, password, role) VALUES (%s, %s, %s, 'petugas')", (username, nisn, password_hash))
            conn.commit()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))
        
        finally :
            cursor.close()
            conn.close()

        flash('Data Berhasil di Tambahkan', 'success')
        return redirect(url_for('admin.admin', curl='petugas'))
    
    if curl == "petugas/edit":
        id = request.args.get('id')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_user WHERE id_user=%s", (id,))
            petugas_id = cursor.fetchone()

            if not petugas_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('admin.admin', curl='petugas'))
            else:
                if request.method == "POST":
                    username = request.form['username']
                    email = request.form['email']
                    password = request.form['password']

                    if password:
                        password_hash = generate_password_hash(password)

                    cursor.execute("UPDATE tbl_user SET username=%s, nisn=%s, password=%s WHERE id_user=%s", (username, email, password_hash, id))
                    conn.commit()

                    flash('Data Berhasil di Edit', 'success')
                    return redirect(url_for('admin.admin', curl='petugas'))
        
        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))
        
        finally :
            cursor.close()
            conn.close()

        return render_template("admin/petugasEdit.html", data=data)


    if curl == "petugas/hapus":
        id = request.args.get('id')

        try :
            conn = connect()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM tbl_user WHERE id_user=%s", (id,))
            petugas_id = cursor.fetchone()

            if not petugas_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('admin.admin', curl='petugas'))
            else:
                cursor.execute("DELETE FROM tbl_user WHERE id_user=%s", (id,))
                conn.commit()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))
        
        finally :
            cursor.close()
            conn.close()

        flash('Data Berhasil di Hapus', 'success')
        return redirect(url_for('admin.admin', curl='petugas'))


    if curl == "kelas":
        page = request.args.get('page', 1, type=int)

        try:
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT a.*, b.nama_jurusan as jurusan FROM tbl_kelas a JOIN tbl_jurusan b ON a.id_jurusan=b.id_jurusan")
            data = cursor.fetchall()

            cursor.execute("SElECT * FROM tbl_jurusan")
            jurusan = cursor.fetchall()

            cursor.execute("SELECT COUNT(*) as total_data FROM tbl_kelas")
            total_data = cursor.fetchone()["total_data"]

            per_page = 5

            offset = (page - 1) * per_page

            total_page = ( total_data + per_page - 1) // per_page

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))
        
        finally:
            cursor.close()
            conn.close()

        return render_template("admin/kelas.html", data=data, page=page, total_page=total_page, per_page=per_page, jurusan=jurusan)

    if curl == "kelas/tambah":
        try:
            conn = connect()
            cursor = conn.cursor()

            if request.method == "POST":
                kelas = request.form['kelas']
                jurusan = request.form['jurusan']

                cursor.execute("INSERT INTO tbl_kelas (nama_kelas, id_jurusan) VALUES (%s, %s)", (kelas, jurusan))
                conn.commit()

                    
        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))

        finally:
            cursor.close()
            conn.close()

        flash('Data Berhasil di Tambahkan', 'success')
        return redirect(url_for('admin.admin', curl='kelas'))
    
    if curl == "kelas/edit":
        id = request.args.get('id')

        try:
            conn = connect()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM tbl_kelas WHERE id_kelas=%s", (id,))
            kelas_id = cursor.fetchone()

            if not kelas_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('admin.admin', curl='kelas'))
            else :
                if request.method == "POST":
                    kelas = request.form['kelas']
                    jurusan = request.form['jurusan']

                    cursor.execute("UPDATE tbl_kelas SET nama_kelas=%s, id_jurusan=%s WHERE id_kelas=%s", (kelas, jurusan, id))
                    conn.commit()

                    flash('Data Berhasil di Edit', 'success')
                    return redirect(url_for('admin.admin', curl='kelas'))
            
        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))

        finally:
            cursor.close()
            conn.close()

    if curl == "kelas/hapus":
        id = request.args.get('id')

        try:
            conn = connect()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM tbl_kelas WHERE id_kelas=%s", (id,))
            kelas_id = cursor.fetchone()

            if not kelas_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('admin.admin', curl='kelas'))

            else :
                cursor.execute("DELETE FROM tbl_kelas WHERE id_kelas=%s", (id,))
                conn.commit()

                flash('Data Berhasil di Hapus', 'success')
                return redirect(url_for('admin.admin', curl='kelas'))
            
        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))

        finally:
            cursor.close()
            conn.close()


    if curl == "tahunajaran":
        page = request.args.get('page', 1, type=int)

        try:
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_tahunajaran")
            data = cursor.fetchall()

            cursor.execute("SELECT COUNT(*) as total_data FROM tbl_tahunajaran")
            total_data = cursor.fetchone()["total_data"]

            per_page = 5

            offset = (page - 1) * per_page

            total_page = ( total_data + per_page - 1) // per_page


        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))
        
        finally:
            cursor.close()
            conn.close()

        return render_template("admin/tahunajaran.html", data=data, page=page, total_page=total_page, per_page=per_page)
    
    if curl == "tahunajaran/tambah":
        try:
            conn = connect()
            cursor = conn.cursor()

            if request.method == "POST":
                tahun_ajaran = request.form['tahun_ajaran']

                cursor.execute("INSERT INTO tbl_tahunajaran (tahun_ajaran) VALUES (%s)", (tahun_ajaran,))
                conn.commit()

                    
        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))

        finally:
            cursor.close()
            conn.close()

        flash('Data Berhasil di Tambahkan', 'success')
        return redirect(url_for('admin.admin', curl='tahunajaran'))
    
    if curl == "tahunajaran/edit":
        id = request.args.get('id')

        try:
            conn = connect()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM tbl_tahunajaran WHERE id_tahun=%s", (id,))
            tahun_id = cursor.fetchone()

            if not tahun_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('admin.admin', curl='tahunajaran'))
            else :
                if request.method == "POST":
                    tahun_ajaran = request.form['tahun_ajaran']

                    cursor.execute("UPDATE tbl_tahunajaran SET tahun_ajaran=%s WHERE id_tahun=%s", (tahun_ajaran, id))
                    conn.commit()

                    flash('Data Berhasil di Edit', 'success')
                    return redirect(url_for('admin.admin', curl='tahunajaran'))
            
        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))

        finally:
            cursor.close()
            conn.close()

    if curl == "tahunajaran/hapus":
        id = request.args.get('id')

        try:
            conn = connect()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM tbl_tahunajaran WHERE id_tahun=%s", (id,))
            tahun_id = cursor.fetchone()

            if not tahun_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('admin.admin', curl='tahunajaran'))

            else :
                cursor.execute("DELETE FROM tbl_tahunajaran WHERE id_tahun=%s", (id,))
                conn.commit()

                flash('Data Berhasil di Hapus', 'success')
                return redirect(url_for('admin.admin', curl='tahunajaran'))
            
        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))

        finally:
            cursor.close()
            conn.close()

    if curl == "jurusan":
        page = request.args.get('page', 1, type=int)

        try:
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_jurusan")
            data = cursor.fetchall()

            cursor.execute("SELECT COUNT(*) as total_data FROM tbl_jurusan")
            total_data = cursor.fetchone()["total_data"]

            per_page = 5

            offset = (page - 1) * per_page

            total_page = ( total_data + per_page - 1) // per_page


        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))
        
        finally:
            cursor.close()
            conn.close()

        return render_template("admin/jurusan.html", data=data, page=page, total_page=total_page, per_page=per_page)
    
    if curl == "jurusan/tambah":
        try:
            conn = connect()
            cursor = conn.cursor()

            if request.method == "POST":
                jurusan = request.form['jurusan']
                kode = request.form['kode']

                cursor.execute("INSERT INTO tbl_jurusan (nama_jurusan, kode_jurusan) VALUES (%s, %s)", (jurusan, kode))
                conn.commit()

                    
        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))

        finally:
            cursor.close()
            conn.close()

        flash('Data Berhasil di Tambahkan', 'success')
        return redirect(url_for('admin.admin', curl='jurusan'))
    
    if curl == "jurusan/edit":
        id = request.args.get('id')

        try:
            conn = connect()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM tbl_jurusan WHERE id_jurusan=%s", (id,))
            jurusan_id = cursor.fetchone()

            if not jurusan_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('admin.admin', curl='jurusan'))
            else :
                if request.method == "POST":
                    jurusan = request.form['jurusan']
                    kode = request.form['kode']

                    cursor.execute("UPDATE tbl_jurusan SET nama_jurusan=%s, kode_jurusan=%s WHERE id_jurusan=%s", (jurusan, kode, id))
                    conn.commit()

                    flash('Data Berhasil di Edit', 'success')
                    return redirect(url_for('admin.admin', curl='jurusan'))
            
        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))

        finally:
            cursor.close()
            conn.close()

    if curl == "jurusan/hapus":
        id = request.args.get('id')

        try:
            conn = connect()
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM tbl_jurusan WHERE id_jurusan=%s", (id,))
            jurusan_id = cursor.fetchone()

            if not jurusan_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('admin.admin', curl='jurusan'))

            else :
                cursor.execute("DELETE FROM tbl_jurusan WHERE id_jurusan=%s", (id,))
                conn.commit()

                flash('Data Berhasil di Hapus', 'success')
                return redirect(url_for('admin.admin', curl='jurusan'))
            
        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('admin.admin', curl='dashboard'))

        finally:
            cursor.close()
            conn.close()
