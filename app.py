from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector

app = Flask(__name__)
app.secret_key = 'exchel_key_secret'

# Fungsi Koneksi Database
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="", 
        database="exchel_agenda"
    )

@app.route('/')
def index():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    # Login sesuai tabel Exchel_Users [cite: 20]
    cursor.execute("SELECT * FROM Exchel_Users WHERE username = %s AND password = %s", (username, password))
    user = cursor.fetchone()
    cursor.close()
    conn.close()

    if user:
        session['user_id'] = user['id']
        session['nama'] = user['nama']
        session['role'] = user['role']
        return redirect(url_for('dashboard'))
    return "Login Gagal! Periksa Username/Password."

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Hak Akses: Guru melihat agendanya sendiri, Admin/Kepsek lihat semua [cite: 120, 135]
    if session['role'] == 'Guru':
        query = "SELECT * FROM Exchel_Agenda WHERE guru_id = %s"
        cursor.execute(query, (session['user_id'],))
    else:
        query = "SELECT * FROM Exchel_Agenda"
        cursor.execute(query)
        
    agendas = cursor.fetchall()

    # Ambil data master untuk pilihan dropdown (Poin Inject Data Master)
    cursor.execute("SELECT * FROM Exchel_Kelas")
    data_kelas = cursor.fetchall()
    cursor.execute("SELECT * FROM Exchel_Mapel")
    data_mapel = cursor.fetchall()
    
    cursor.close()
    conn.close()
    return render_template('dashboard.html', agendas=agendas, kelas=data_kelas, mapel=data_mapel)

@app.route('/tambah_agenda', methods=['POST'])
def tambah_agenda():
    # Hanya Guru yang bisa input agenda [cite: 93, 102]
    if session.get('role') != 'Guru':
        return "Akses Ditolak"
    
    conn = get_db_connection()
    cursor = conn.cursor()
    # Pengerjaan Transaksi [cite: 32]
    sql = """INSERT INTO Exchel_Agenda (guru_id, kelas_id, mapel_id, tanggal, jam_mulai, jam_selesai, materi) 
             VALUES (%s, %s, %s, %s, %s, %s, %s)"""
    val = (session['user_id'], request.form['kelas_id'], request.form['mapel_id'], 
           request.form['tanggal'], request.form['jam_mulai'], request.form['jam_selesai'], request.form['materi'])
    cursor.execute(sql, val)
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)