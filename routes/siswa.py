import time
import random
from config import connect
from flask import Blueprint, render_template, redirect, url_for, flash, session, request

siswa_bp = Blueprint('siswa', __name__)


@siswa_bp.route("/siswa/<path:curl>", methods=["POST", "GET"])
def siswa(curl):
    if not session.get('logged_in') or session.get('role') != "user":
        return redirect(url_for('auth.login'))


    if curl == "dashboard":
        id_siswa = session.get('id_siswa')    
        siswa = session.get('user')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT REPLACE(FORMAT(SUM(jumlah), 0), ',', '.') AS total_tagihan FROM tbl_tagihan WHERE id_siswa=%s AND status='Belum Lunas'", (id_siswa,))
            total = cursor.fetchall()

            if total and total[0]['total_tagihan'] is not None :
                total_tagihan = total[0]['total_tagihan']
            else :
                total_tagihan = "0"

            cursor.execute("SELECT a.*, b.kode_jurusan, c.nama_kelas FROM tbl_siswa a JOIN tbl_jurusan b ON a.id_jurusan=b.id_jurusan JOIN tbl_kelas c ON a.id_kelas=c.id_kelas WHERE a.nama_lengkap=%s", (siswa,))
            data = cursor.fetchone()

            kode_jurusan = data['kode_jurusan'].upper()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return render_template("siswa/dashboard.html", data=data, total_tagihan=total_tagihan, kode_jurusan=kode_jurusan)


    if curl == "tagihan":
        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            id_siswa = session.get('id_siswa')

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
        
        return render_template("siswa/tagihan.html", data=data, total_tagihan=total_tagihan, keranjang=keranjang, total_keranjang=total_keranjang)


    if curl == "keranjang/tambah":
        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            id_siswa = session.get('id_siswa')
            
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
        return redirect(url_for('siswa.siswa', curl='tagihan')) 


    if curl == "keranjang/hapus": 
        id_siswa = session.get('id_siswa')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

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

        flash('Tagihan Berhasil di Hapus', 'info')
        return redirect(url_for('siswa.siswa', curl='tagihan'))
# keranjang

    if curl == "invoice":
        id_siswa = session.get('id_siswa')
        no_invoice = request.args.get('inv')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            page = request.args.get('page', 1, type=int)
            per_page = 10

            offset = (page - 1 ) * per_page
            
            cursor.execute("SELECT COUNT(*) AS total FROM tbl_invoice")
            total_data = cursor.fetchone()['total']

            total_page = (total_data + per_page - 1) // per_page

            cursor.execute("SELECT a.*,b.nama_tagihan, b.status FROM tbl_invoice a JOIN tbl_tagihan b on a.id_tagihan=b.id_tagihan WHERE a.id_siswa=%s AND b.status='Proses' LIMIT %s OFFSET %s", (id_siswa, per_page, offset))
            data = cursor.fetchall()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return render_template("siswa/invoice.html", data=data, page=page, total_page=total_page)


    if curl == "invoice/tambah":
        id_siswa = session.get('id_siswa')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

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
                return redirect(url_for('siswa.siswa', curl='invoice/detail', inv=no_invoice))

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return redirect(url_for('siswa.siswa', curl='tagihan'))


    if curl == "invoice/detail":
        invoice_code = request.args.get('inv')
        id_siswa = session.get('id_siswa')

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
                return render_template("siswa/invoiceDetail.html", data=data, invoice_code=invoice_code, total=total, siswa=siswa, jurusan=jurusan, tanggal=tanggal, kode_unik=kode_unik, status=status, kop=kop) 

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return redirect(url_for('siswa.siswa', curl='tagihan'))


    if curl == "invoice/print":
        invoice_code = request.args.get('inv')
        id_siswa = session.get('id_siswa')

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
                return render_template("siswa/invoicePrint.html", data=data, invoice_code=invoice_code, total=total, siswa=siswa, jurusan=jurusan, tanggal=tanggal, kode_unik=kode_unik, status=status, kop=kop) 

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return redirect(url_for('siswa.siswa', curl='tagihan'))


    if curl == "riwayat":
        id_siswa = session.get('id_siswa')
        no_invoice = request.args.get('inv')

        try :
            conn = connect()
            cursor = conn.cursor(dictionary=True)

            page = request.args.get('page', 1, type=int)
            per_page = 10

            offset = (page - 1 ) * per_page
            
            cursor.execute("SELECT COUNT(*) AS total FROM tbl_invoice")
            total_data = cursor.fetchone()['total']

            total_page = (total_data + per_page - 1) // per_page

            cursor.execute("SELECT a.*,b.nama_tagihan, b.status FROM tbl_invoice a JOIN tbl_tagihan b on a.id_tagihan=b.id_tagihan WHERE a.id_siswa=%s AND b.status='Lunas' LIMIT %s OFFSET %s", (id_siswa, per_page, offset))
            data = cursor.fetchall()

        except Exception as e:
            flash(f'Terjadi Kesalahan {e}', 'warning')
            return redirect(url_for('petugas.petugas', curl='dashboard'))

        finally :
            cursor.close()
            conn.close()

        return render_template("siswa/riwayat.html", data=data, page=page, total_page=total_page)