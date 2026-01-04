import os 
import time
import random
import mysql.connector
from flask import current_app
from config import connect
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, redirect, url_for, flash, session, request

petugas_bp = Blueprint('petugas', __name__)


@petugas_bp.route("/petugas/<path:curl>", methods=["POST","GET"])
def petugas(curl):
    if not session.get('logged_in') or session.get('role') != "petugas":
        return redirect(url_for('auth.login'))


    if curl == "dashboard":
        page = request.args.get('page', 1, type=int)

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT COUNT(*) as total_tagihan FROM tbl_tagihan WHERE status='Belum Lunas'")
            total_tagihan = cursor.fetchone()['total_tagihan']

            per_page = 5

            offset = ( page - 1 ) * per_page

            total_page = (total_tagihan + per_page - 1) // per_page

            cursor.execute("SELECT a.*, REPLACE(FORMAT(a.jumlah, 0), ',', '.') as jumlahs, b.nama_lengkap FROM tbl_tagihan a JOIN tbl_siswa b ON a.id_siswa=b.id_siswa WHERE status='Belum Lunas' LIMIT %s OFFSET %s", (per_page, offset))
            data = cursor.fetchall()

            cursor.execute("SELECT REPLACE(FORMAT(SUM(jumlah), 0), ',', '.') as totals FROM tbl_tagihan WHERE status='Belum Lunas'")
            total = cursor.fetchall()

            total_jumlah = total[0]['totals']

        except mysql.connector.Error as e:
            flash(f'Error Menghubukan ke Mysql {e}', 'warning')
            return redirect(url_for('auth.login'))

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('auth.login'))
        
        finally :
            cursor.close()
            conn.close()

        return render_template("petugas/dashboard.html", data=data, total_jumlah=total_jumlah, total_tagihan=total_tagihan, page=page, per_page=per_page, total_page=total_page)


    if curl == "komponen":
        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_kopsurat WHERE id_kopsurat=1")
            data = cursor.fetchone()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return render_template("petugas/komponen.html", data=data)


    if curl == "komponen/edit/gambar":
        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_kopsurat WHERE id_kopsurat=1")
            data = cursor.fetchone()

            gambar_filename = data['gambar']

            if request.method == "POST":
                gambar = request.files['gambar']

                if gambar:
                    file_to_delete = os.path.join(current_app.config['UPLOAD_IMAGE'], gambar_filename)
                    os.remove(file_to_delete)

                    gambar_filename = secure_filename(gambar.filename)
                    gambar_path = os.path.join(current_app.config['UPLOAD_IMAGE'], gambar_filename)
                    gambar.save(gambar_path)

                    cursor.execute("UPDATE tbl_kopsurat set gambar=%s", (gambar_filename,))
                    conn.commit()

                    flash('Data Berhasil di Edit', 'success')
                    return redirect(url_for('petugas.petugas', curl='komponen'))
                
        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()


    if curl == "komponen/edit/tandatangan":
        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_kopsurat WHERE id_kopsurat=1")
            data = cursor.fetchone()

            tandaTanganFilename = data['tanda_tangan']

            if request.method == "POST":
                tanda_tangan = request.files['tanda_tangan']

                if gambar:
                    file_to_delete = os.path.join(current_app.config['UPLOAD_IMAGE'], tandaTanganFilename)
                    os.remove(file_to_delete)

                    tandaTanganFilename = secure_filename(tanda_tangan.filename)
                    tandaTanganPath = os.path.join(current_app.config['UPLOAD_IMAGE'], tandaTanganFilename)
                    gambar.save(tandaTanganPath)

                    cursor.execute("UPDATE tbl_kopsurat set tanda_tangan=%s", (tandaTanganFilename,))
                    conn.commit()

                    flash('Data Berhasil di Edit', 'success')
                    return redirect(url_for('petugas.petugas', curl='komponen'))
        
        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()


    if curl == "siswa":
        page = request.args.get('page', 1, type=int)
        search = request.args.get('search')
        research = f"%{search}%"

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT COUNT(*) as total_data FROM tbl_siswa")
            total_data = cursor.fetchone()['total_data']

            per_page = 5

            offset = ( page - 1 ) * per_page

            total_page = (total_data + per_page - 1) // per_page

            if search:
                cursor.execute("SELECT a.*, b.*,c.nama_kelas FROM tbl_siswa a JOIN tbl_jurusan b ON a.id_jurusan=b.id_jurusan JOIN tbl_kelas c ON a.id_kelas=c.id_kelas WHERE a.nama_lengkap LIKE %s", (research,))
                data = cursor.fetchall()
            else:
                cursor.execute("SELECT a.*, b.*, c.nama_kelas FROM tbl_siswa a JOIN tbl_jurusan b ON a.id_jurusan=b.id_jurusan JOIN tbl_kelas c ON a.id_kelas=c.id_kelas")
                data = cursor.fetchall()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return render_template("petugas/siswa.html", data=data, per_page=per_page, page=page, total_page=total_page)


    if curl == "laporanTunggakan":
        page = request.args.get('page', 1 , type=int)
        status = request.args.get('status', 'Belum Lunas')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            status_option= ['Belum Lunas', 'Proses', 'Lunas']

            cursor.execute("SELECT COUNT(*) as total_data FROM tbl_tagihan WHERE status=%s", (status,))
            total_data = cursor.fetchone()['total_data']

            per_page = 5

            offset = (page - 1) * per_page

            total_page = ( total_data + per_page - 1) // per_page

            if request.method == "POST":
                tanggal_mulai = request.form['tanggal_mulai']
                tanggal_selesai = request.form['tanggal_selesai']
                print(f"{tanggal_mulai} {tanggal_selesai}")

                if tanggal_mulai and tanggal_selesai:
                    cursor.execute("SELECT a.*, REPLACE(FORMAT(a.jumlah, 0), ',','.') as jumlahs, b.nama_lengkap FROM tbl_tagihan a JOIN tbl_siswa b ON a.id_siswa=b.id_siswa WHERE a.status=%s AND a.tanggal BETWEEN %s AND %s LIMIT %s OFFSET %s", (status, tanggal_mulai, tanggal_selesai, per_page, offset))
                    data = cursor.fetchall()

                    cursor.execute("SELECT REPLACE(FORMAT(SUM(jumlah), 0), ',', '.') as totals FROM tbl_tagihan WHERE status=%s AND tanggal BETWEEN %s AND %s", (status, tanggal_mulai, tanggal_selesai))
                    total = cursor.fetchall()

                    total_jumlah = total[0]['totals']

                    return render_template("petugas/laporanTunggakan.html", data=data, tanggal_mulai=tanggal_mulai, tanggal_selesai=tanggal_selesai, status=status, status_option=status_option, total_jumlah=total_jumlah, per_page=per_page, total_page=total_page)
            else:
                cursor.execute("SELECT a.*, REPLACE(FORMAT(a.jumlah, 0), ',','.') as jumlahs, b.nama_lengkap FROM tbl_tagihan a JOIN tbl_siswa b ON a.id_siswa=b.id_siswa WHERE status=%s LIMIT %s OFFSET %s", (status, per_page, offset))
                data = cursor.fetchall()

                cursor.execute("SELECT REPLACE(FORMAT(SUM(jumlah), 0), ',', '.') as totals FROM tbl_tagihan WHERE status=%s", (status,))
                total = cursor.fetchall()

                total_jumlah = total[0]['totals']

            return render_template("petugas/laporanTunggakan.html", data=data, status=status, status_option=status_option, total_jumlah=total_jumlah, page=page, per_page=per_page, total_page=total_page)

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()


    if curl == "laporanTunggakan/print":
        status = request.form.get('status', 'Belum Lunas')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT a.*, REPLACE(FORMAT(a.jumlah, 0), ',','.') as jumlahs, b.nama_lengkap FROM tbl_tagihan a JOIN tbl_siswa b ON a.id_siswa=b.id_siswa WHERE status=%s", (status,))
            data = cursor.fetchall()

            cursor.execute("SELECT REPLACE(FORMAT(SUM(jumlah), 0), ',', '.') as totals FROM tbl_tagihan WHERE status=%s", (status,))
            total = cursor.fetchall()

            cursor.execute("SELECT * FROM tbl_kopsurat WHERE id_kopsurat=1")
            kop = cursor.fetchone()

            total_jumlah = total[0]['totals']

            if request.method == "POST":
                tanggal_mulai = request.form['tanggal_mulai']
                tanggal_selesai = request.form['tanggal_selesai']
                print(f"{tanggal_mulai} {tanggal_selesai}")

                if tanggal_mulai and tanggal_selesai:
                    cursor.execute("SELECT a.*, REPLACE(FORMAT(a.jumlah, 0), ',','.') as jumlahs, b.nama_lengkap FROM tbl_tagihan a JOIN tbl_siswa b ON a.id_siswa=b.id_siswa WHERE a.status=%s AND a.tanggal BETWEEN %s AND %s", (status, tanggal_mulai, tanggal_selesai))
                    data = cursor.fetchall()

                    cursor.execute("SELECT REPLACE(FORMAT(SUM(jumlah), 0), ',', '.') as totals FROM tbl_tagihan WHERE status=%s AND tanggal BETWEEN %s AND %s", (status, tanggal_mulai, tanggal_selesai))
                    total = cursor.fetchall()

                    total_jumlah = total[0]['totals']

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return render_template("petugas/laporanTunggakanPrint.html", data=data, total_jumlah=total_jumlah, kop=kop)


    if curl == "laporanPosBiaya":
        page = request.args.get('page', 1 , type=int)
        tagihan = request.args.get('tagihan', 'SPP')
        nama_tagihan = f"%{tagihan}%"

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            tagihan_option= ['SPP', 'Gedung', 'Buku', 'Seragam']

            cursor.execute("SELECT COUNT(*) as total_data FROM tbl_tagihan WHERE nama_tagihan LIKE %s", (nama_tagihan,))
            total_data = cursor.fetchone()['total_data']

            per_page = 5

            offset = (page - 1) * per_page

            total_page = ( total_data + per_page - 1) // per_page

            if request.method == "POST":
                tanggal_mulai = request.form['tanggal_mulai']
                tanggal_selesai = request.form['tanggal_selesai']
                print(f"{tanggal_mulai} {tanggal_selesai}")

                if tanggal_mulai and tanggal_selesai:
                    cursor.execute("SELECT a.*, REPLACE(FORMAT(a.jumlah, 0), ',','.') as jumlahs, b.nama_lengkap FROM tbl_tagihan a JOIN tbl_siswa b ON a.id_siswa=b.id_siswa WHERE a.nama_tagihan LIKE %s AND a.tanggal BETWEEN %s AND %s LIMIT %s OFFSET %s", (nama_tagihan, tanggal_mulai, tanggal_selesai, per_page, offset))
                    data = cursor.fetchall()

                    cursor.execute("SELECT REPLACE(FORMAT(SUM(jumlah), 0), ',', '.') as totals FROM tbl_tagihan WHERE nama_tagihan LIKE %s AND tanggal BETWEEN %s AND %s", (nama_tagihan, tanggal_mulai, tanggal_selesai))
                    total = cursor.fetchall()

                    total_jumlah = total[0]['totals']

                    return render_template("petugas/laporanPosBiaya.html", data=data, tanggal_mulai=tanggal_mulai, tanggal_selesai=tanggal_selesai, tagihan=tagihan, tagihan_option=tagihan_option, total_jumlah=total_jumlah, page=page, per_page=per_page, total_page=total_page)
            else:
                cursor.execute("SELECT a.*, REPLACE(FORMAT(a.jumlah, 0), ',','.') as jumlahs, b.nama_lengkap FROM tbl_tagihan a JOIN tbl_siswa b ON a.id_siswa=b.id_siswa WHERE a.nama_tagihan LIKE %s LIMIT %s OFFSET %s", (nama_tagihan, per_page, offset))
                data = cursor.fetchall()

                cursor.execute("SELECT REPLACE(FORMAT(SUM(jumlah), 0), ',', '.') as totals FROM tbl_tagihan WHERE nama_tagihan LIKE %s", (nama_tagihan,))
                total = cursor.fetchall()

                total_jumlah = total[0]['totals']

                return render_template("petugas/laporanPosBiaya.html", data=data, tagihan=tagihan, tagihan_option=tagihan_option, total_jumlah=total_jumlah, page=page, per_page=per_page, total_page=total_page)

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()


    if curl == "laporanPosBiaya/print":
        tagihan = request.form.get('tagihan', 'SPP')
        nama_tagihan = f"%{tagihan}%"

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT a.*, REPLACE(FORMAT(a.jumlah, 0), ',','.') as jumlahs, b.nama_lengkap FROM tbl_tagihan a JOIN tbl_siswa b ON a.id_siswa=b.id_siswa WHERE nama_tagihan LIKE %s", (nama_tagihan,))
            data = cursor.fetchall()

            cursor.execute("SELECT REPLACE(FORMAT(SUM(jumlah), 0), ',', '.') as totals FROM tbl_tagihan WHERE nama_tagihan LIKE %s", (nama_tagihan,))
            total = cursor.fetchall()

            cursor.execute("SELECT * FROM tbl_kopsurat WHERE id_kopsurat=1")
            kop = cursor.fetchone()

            total_jumlah = total[0]['totals']

            if request.method == "POST":
                tanggal_mulai = request.form['tanggal_mulai']
                tanggal_selesai = request.form['tanggal_selesai']
                print(f"{tanggal_mulai} {tanggal_selesai}")

                if tanggal_mulai and tanggal_selesai:
                    cursor.execute("SELECT a.*, REPLACE(FORMAT(a.jumlah, 0), ',','.') as jumlahs, b.nama_lengkap FROM tbl_tagihan a JOIN tbl_siswa b ON a.id_siswa=b.id_siswa WHERE a.nama_tagihan LIKE %s AND a.tanggal BETWEEN %s AND %s", (nama_tagihan, tanggal_mulai, tanggal_selesai))
                    data = cursor.fetchall()

                    cursor.execute("SELECT REPLACE(FORMAT(SUM(jumlah), 0), ',', '.') as totals FROM tbl_tagihan WHERE nama_tagihan LIKE %s AND tanggal BETWEEN %s AND %s", (nama_tagihan, tanggal_mulai, tanggal_selesai))
                    total = cursor.fetchall()

                    total_jumlah = total[0]['totals']

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return render_template("petugas/laporanTunggakanPrint.html", data=data, total_jumlah=total_jumlah, kop=kop)


    if curl == "transaksi":
        page = request.args.get('page', 1, type=int)
        status = request.args.get('status', 'Proses')
        search = request.args.get('search')
        research = f"%{search}%"

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)
            

            transaksi_option = ['Proses', 'Lunas']

            cursor.execute("SELECT COUNT(*) as total_data FROM tbl_invoice")
            total_data = cursor.fetchone()['total_data']

            per_page = 5

            offset = (page - 1) * per_page

            total_page = ( total_data + per_page - 1) // per_page

            if search:
                cursor.execute("SELECT a.*,b.nama_tagihan, b.status, c.nama_lengkap FROM tbl_invoice a JOIN tbl_tagihan b on a.id_tagihan=b.id_tagihan JOIN tbl_siswa c ON a.id_siswa=c.id_siswa WHERE c.nama_lengkap LIKE %s AND b.status=%s LIMIT %s OFFSET %s", (research, status, per_page, offset))
                data = cursor.fetchall()
            else:
                cursor.execute("SELECT a.*,b.nama_tagihan, b.status, c.nama_lengkap FROM tbl_invoice a JOIN tbl_tagihan b on a.id_tagihan=b.id_tagihan JOIN tbl_siswa c ON a.id_siswa=c.id_siswa WHERE b.status=%s LIMIT %s OFFSET %s", (status, per_page, offset))
                data = cursor.fetchall()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return render_template("petugas/transaksi.html", data=data, status=status, transaksi_option=transaksi_option, page=page, total_page=total_page, per_page=per_page)


    if curl == "transaksi/konfirmasi":
        no_invoice = request.args.get('inv')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            status = "Lunas"

            cursor.execute("SELECT a.*, b.no_hp FROM tbl_invoice a JOIN tbl_siswa b ON a.id_siswa=b.id_siswa WHERE a.no_invoice=%s", (no_invoice,))
            data = cursor.fetchall()

            no_invoice = data[0]['no_invoice']
            no_hp = data[0]['no_hp']

            text = f"Invoice Anda Dengan No Invoice {no_invoice} sudah lunas, terimakasih. jangan balas chat ini!"

            for item in data:
                id_tagihan = item['id_tagihan']

                cursor.execute("UPDATE tbl_tagihan SET status=%s WHERE id_tagihan=%s", (status, id_tagihan))
            conn.commit()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return redirect(f'https://wa.me/{no_hp}?text={text}')


    if curl == "invoice/detail":
        invoice_code = request.args.get('inv')
        id_siswa = request.args.get('id')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT a.*, b.* FROM tbl_siswa a JOIN tbl_jurusan b ON a.id_jurusan=b.id_jurusan WHERE id_siswa=%s", (id_siswa,))
            siswa = cursor.fetchone()

            jurusan = siswa['nama_jurusan'].title()

            cursor.execute("SELECT a.*, REPLACE(FORMAT(a.total + a.kode_unik, 0), ',', '.') as totals, REPLACE(FORMAT(b.jumlah, 0), ',', '.') as jumlah, b.tahun_ajaran, b.nama_tagihan, b.status FROM tbl_invoice a JOIN tbl_tagihan b ON a.id_tagihan=b.id_tagihan WHERE a.no_invoice=%s", (invoice_code,))
            data = cursor.fetchall()

            cursor.execute("SELECT * FROM tbl_kopsurat WHERE id_kopsurat=1")
            kop = cursor.fetchone()

            if data:
                status= data[0]['status']
                kode_unik= data[0]['kode_unik']
                total = data[0]['totals']
                tanggal = data[0]['tgl']

                return render_template("petugas/invoiceDetail.html", data=data, invoice_code=invoice_code, total=total, siswa=siswa, jurusan=jurusan, tanggal=tanggal, kode_unik=kode_unik, status=status, kop=kop) 

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return redirect(url_for('petugas.petugas', curl='invoice'))



    if curl == "invoice/print":
        invoice_code = request.args.get('inv')
        id_siswa = request.args.get('id')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT a.*, b.* FROM tbl_siswa a JOIN tbl_jurusan b ON a.id_jurusan=b.id_jurusan WHERE id_siswa=%s", (id_siswa,))
            siswa = cursor.fetchone()

            jurusan = siswa['nama_jurusan'].title()

            cursor.execute("SELECT a.*, REPLACE(FORMAT(a.total + a.kode_unik, 0), ',', '.') as totals, REPLACE(FORMAT(b.jumlah, 0), ',', '.') as jumlah, b.tahun_ajaran, b.nama_tagihan, b.status FROM tbl_invoice a JOIN tbl_tagihan b ON a.id_tagihan=b.id_tagihan WHERE a.no_invoice=%s", (invoice_code,))
            data = cursor.fetchall()

            cursor.execute("SELECT * FROM tbl_kopsurat WHERE id_kopsurat=1")
            kop = cursor.fetchone()

            status= data[0]['status']
            kode_unik= data[0]['kode_unik']
            total = data[0]['totals']
            tanggal = data[0]['tgl']

            if data:
                return render_template("petugas/invoicePrint.html", data=data, invoice_code=invoice_code, total=total, siswa=siswa, jurusan=jurusan, tanggal=tanggal, kode_unik=kode_unik, status=status, kop=kop) 

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return redirect(url_for('petugas.petugas', curl='siswa'))


    if curl == "siswa/pembayaran":
        id_siswa = request.args.get('id')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_tagihan WHERE id_siswa=%s", (id_siswa,))
            siswa_id = cursor.fetchall()

            if not siswa_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('petugas.petugas', curl='siswa'))
            else :
                cursor.execute("SELECT REPLACE(FORMAT(jumlah, 0),',','.') AS total, id_tagihan, nama_tagihan, id_siswa, tahun_ajaran, status FROM tbl_tagihan WHERE id_siswa=%s AND status='Belum Lunas'", (id_siswa,))
                data = cursor.fetchall()

                cursor.execute("SELECT REPLACE(FORMAT(SUM(jumlah), 0), ',', '.') AS total_tagihan FROM tbl_tagihan WHERE id_siswa=%s AND status='Belum Lunas'", (id_siswa,))
                total = cursor.fetchall()

                if total and total[0]['total_tagihan'] is not None :
                    total_tagihan = total[0]['total_tagihan']
                else :
                    total_tagihan = "0"

                cursor.execute("SELECT a.*, REPLACE(FORMAT(b.jumlah, 0),',','.') AS totals, b.nama_tagihan FROM tbl_keranjang a JOIN tbl_tagihan b ON a.id_tagihan=b.id_tagihan WHERE a.id_siswa=%s", (id_siswa,))
                keranjang = cursor.fetchall()

                cursor.execute("SELECT REPLACE(FORMAT(total, 0), ',', '.') as keranjang FROM tbl_keranjang WHERE id_siswa=%s", (id_siswa,))
                keranjang_total = cursor.fetchall()

                total_keranjang = "0"

                if keranjang_total:
                    total_keranjang = keranjang_total[0]['keranjang']

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return render_template("petugas/siswaPembayaran.html", data=data, total_tagihan=total_tagihan, keranjang=keranjang, total_keranjang=total_keranjang, id_siswa=id_siswa)


    if curl == "keranjang/tambah":
        id_siswa = request.args.get('id')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_keranjang WHERE id_siswa=%s", (id_siswa,))
            siswa_id = cursor.fetchall()

            if not siswa_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('petugas.petugas', curl='tranksaksi'))
            else :
                if request.method == "POST":
                    id_tagihan = request.form['id_tagihan']

                    cursor.execute("SELECT a.*,b.status FROM tbl_keranjang a JOIN tbl_tagihan b ON a.id_tagihan=b.id_tagihan WHERE a.id_tagihan=%s", (id_tagihan,))
                    data = cursor.fetchone()

                    if data :
                        pass
                    else:
                        cursor.execute("INSERT INTO tbl_keranjang (id_siswa, id_tagihan) VALUES (%s, %s)", (id_siswa, id_tagihan))
                        conn.commit()

                        cursor.execute("SELECT SUM(b.jumlah) as total_keranjang FROM tbl_keranjang a JOIN tbl_tagihan b ON a.id_tagihan=b.id_tagihan WHERE a.   id_siswa=%s", (id_siswa,))
                        total = cursor.fetchall()
                        
                        keranjang_total = 0

                        if total and total[0]['total_keranjang'] is not None:
                            keranjang_total = total[0]['total_keranjang']

                        cursor.execute("UPDATE tbl_keranjang SET total=%s WHERE id_siswa=%s", (keranjang_total, id_siswa))
                        conn.commit()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        flash('Tagihan di Tambahkan', 'info')
        return redirect(url_for('petugas.petugas', curl=f'siswa/pembayaran', id=id_siswa)) 
    

    if curl == "keranjang/hapus": 
        id_siswa = request.args.get('id')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_keranjang WHERE id_siswa=%s", (id_siswa,))
            siswa_id = cursor.fetchone()

            if not siswa_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('petugas.petugas', curl='tranksaksi'))
            else :
                if request.method == "POST":
                    id_keranjang = request.form['id_keranjang']
                    
                    cursor.execute("DELETE FROM tbl_keranjang WHERE id_keranjang=%s", (id_keranjang,))
                    conn.commit()

                    cursor.execute("SELECT SUM(b.jumlah) as total_keranjang FROM tbl_keranjang a JOIN tbl_tagihan b ON a.id_tagihan=b.id_tagihan WHERE a.   id_siswa=%s", (id_siswa,))
                    total = cursor.fetchall()

                    keranjang_total = 0

                    if total and total[0]['total_keranjang'] is not None:
                        keranjang_total = total[0]['total_keranjang']

                    cursor.execute("UPDATE tbl_keranjang SET total=%s WHERE id_siswa=%s", (keranjang_total, id_siswa))
                    conn.commit()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        flash('Data Berhasil di Hapus', 'success')
        return redirect(url_for('petugas.petugas', curl=f'siswa/pembayaran', id=id_siswa))


    if curl == "invoice/tambah":
        id_siswa = request.args.get('id')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_invoice WHERE id_siswa=%s", (id_siswa,))
            siswa_id = cursor.fetchall()

            if not siswa_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('petugas.petugas', curl='tranksaksi'))
            else :
                tgl = time.strftime('%d%m%Y')
                tgl_format = time.strftime('%d-%m-%Y')
                no_invoice = f"INV/{id_siswa}/{tgl}/{int(time.time())}"

                kode_unik = random.randint(1, 300)
                
                if request.method == "POST":
                    cursor.execute("SELECT id_tagihan, total FROM tbl_keranjang WHERE id_siswa=%s", (id_siswa,))
                    data_keranjang = cursor.fetchall()

                    for item in data_keranjang:
                        id_tagihan = item['id_tagihan']
                        total = item['total']   

                        cursor.execute("UPDATE tbl_tagihan SET status='Proses' WHERE id_tagihan=%s", (id_tagihan,))
                        cursor.execute("INSERT INTO tbl_invoice (no_invoice, id_siswa, id_tagihan, total, tgl, kode_unik) VALUES (%s, %s, %s, %s, %s, %s)", (no_invoice, id_siswa, id_tagihan, total, tgl_format, kode_unik))
                    conn.commit()

                    cursor.execute("DELETE FROM tbl_keranjang WHERE id_siswa=%s", (id_siswa,))
                    conn.commit()

                    flash('Invoice Berhasil Dibuat', 'success')
                    return redirect(url_for('petugas.petugas', curl='invoice/detail', inv=no_invoice, id=id_siswa))

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return redirect(url_for('petugas.petugas', curl='siswa/pembayaran', id=id_siswa))


    if curl == "siswa/tagihan":
        page = request.args.get('page', 1, type=int)
        search = request.args.get('search')
        research = f"%{search}%"
        id_siswa = request.args.get('id')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_tagihan WHERE id_siswa=%s", (id_siswa,))
            siswa_id = cursor.fetchall()

            if not siswa_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('petugas.petugas', curl='siswa'))
            else :
                cursor.execute("SELECT COUNT(*) as total_data FROM tbl_tagihan WHERE id_siswa=%s", (id_siswa,))
                total_data = cursor.fetchone()['total_data']

                cursor.execute("SELECT * FROM tbl_siswa WHERE id_siswa=%s", (id_siswa,))
                siswa = cursor.fetchone()

                per_page = 5

                offset = ( page - 1 ) * per_page

                total_page = (total_data + per_page - 1) // per_page

                if search:
                    cursor.execute("SELECT *, REPLACE(FORMAT(jumlah, 0), ',', '.') as jumlahs FROM tbl_tagihan WHERE id_siswa=%s AND nama_tagihan LIKE %s", (id_siswa, research))
                    data = cursor.fetchall()
                else:
                    cursor.execute("SELECT *, REPLACE(FORMAT(jumlah, 0), ',', '.') as jumlahs FROM tbl_tagihan WHERE id_siswa=%s", (id_siswa,))
                    data = cursor.fetchall()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return render_template("petugas/siswaTagihan.html", data=data, id_siswa=id_siswa, page=page, per_page=per_page, total_page=total_page, siswa=siswa)


    if curl == "tagihan/tambah":
        id_siswa = request.args.get('id')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM tbl_tagihan WHERE id_siswa=%s", (id_siswa,))
            siswa_id = cursor.fetchone()

            if not siswa_id:
                flash('Data Tidak Ditemukan!', 'warning')
                return redirect(url_for('petugas.petugas', curl='tagihan'))
            else :
                if request.method == "POST":
                    nama_tagihan = request.form['nama_tagihan']
                    jumlah = request.form['jumlah']
                    tahun_ajaran = request.form['tahun_ajaran']
                    tanggal = request.form['tanggal']

                    cursor.execute("INSERT INTO tbl_tagihan (id_siswa, nama_tagihan, jumlah, tahun_ajaran, tanggal) VALUES (%s, %s, %s, %s, %s)", (id_siswa, nama_tagihan, jumlah, tahun_ajaran, tanggal))
                    conn.commit()

                    flash('Data Berhasil di Tambahkan', 'success')
                    return redirect(url_for("petugas.petugas", curl=f'siswa/tagihan', id=id_siswa))

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return redirect(url_for("petugas.petugas", curl='siswa'))


    if curl == "tagihan/edit":
        id_siswa = request.args.get('id')
        id_tagihan = request.args.get('idt')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            if request.method == "POST":
                nama_tagihan = request.form['nama_tagihan']
                jumlah = request.form['jumlah']
                tahun_ajaran = request.form['tahun_ajaran']
                tanggal = request.form['tanggal']

                cursor.execute("SELECT * FROM tbl_tagihan WHERE id_tagihan=%s", (id_tagihan,))
                data = cursor.fetchone()

                if data:
                    cursor.execute("UPDATE tbl_tagihan SET nama_tagihan=%s, jumlah=%s, tahun_ajaran=%s, tanggal=%s WHERE id_tagihan=%s", (nama_tagihan, jumlah, tahun_ajaran, tanggal, id_tagihan))
                    conn.commit()

                    flash('Data Berhasil di Edit', 'success')
                    return redirect(url_for("petugas.petugas", curl='siswa/tagihan', id=id_siswa))
                
                else:
                    pass

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return redirect(url_for("petugas.petugas", curl='siswa'))


    if curl == "tagihan/hapus":
        id_siswa = request.args.get('id')
        id_tagihan = request.args.get('idt')

        try :
            conn = connect()
            cursor = conn.cursor()

            cursor.execute("DELETE FROM tbl_tagihan WHERE id_tagihan=%s", (id_tagihan,))
            conn.commit()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        flash('Data Berhasil di Hapus', 'success')
        return redirect(url_for('petugas.petugas', curl='siswa/tagihan', id=id_siswa))
