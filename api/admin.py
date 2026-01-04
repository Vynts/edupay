from config import connect
from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash

api_bp = Blueprint('api', __name__)

@api_bp.route("/api/<path:curl>", methods=['POST','GET'])
def api(curl):
    if curl == "siswa":
        
        conn = connect()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT a.*, b.nama_jurusan, c.tahun_ajaran , d.nama_kelas FROM tbl_siswa a JOIN tbl_jurusan b ON a.id_jurusan=b.id_jurusan JOIN tbl_tahunajaran c ON a.id_tahun=c.id_tahun JOIN tbl_kelas d ON a.id_kelas=d.id_kelas ")
        siswa = cursor.fetchall()

        data_response = {
            "status": "success",
            "data": siswa
        }

        return jsonify(data_response)
    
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
                
                data_response = {
                    "status": "success",
                    "data": "Data Berhasil di Tambahkan"
                }

                return jsonify(data_response)

            except Exception as e:
                data_response = {
                    "status": "danger",
                    "data": f"Data Gagal di Tambahkan {e}"
                }
            
            finally :
                cursor.close()
                conn.close()


            return jsonify(data_response)
        
    if curl == "siswa/edit":
        id = request.args.get('id')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_siswa WHERE id_siswa=%s", (id,))
            siswa_id = cursor.fetchone()

            if not siswa_id:
                data_response = {
                    "status": "danger",
                    "data": "Data Tidak Ditemukan"
                }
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

                    data_response = {
                    "status": "success",
                    "data": "Data Berhasil di Edit"
                    }

        except Exception as e:
            data_response = {
                    "status": "danger",
                    "data": f"Data Gagal di Edit {e}"
            }
            
        
        finally :
            cursor.close()
            conn.close()

        return jsonify(data_response)
