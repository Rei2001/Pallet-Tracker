# Pallet Tracker

Aplikasi web sederhana berbasis Flask dan SQLite untuk mencatat pergerakan palet keluar (`OUT`) dan kembali (`IN`) per customer, lengkap dengan rekap sisa palet dan riwayat transaksi.

## Fitur
- Tambah data customer
- Catat transaksi palet keluar (`OUT`) dan kembali (`IN`) dengan validasi agar jumlah kembali tidak melebihi sisa saldo palet customer
- Rekap total keluar, total kembali, dan sisa palet per customer
- Riwayat transaksi dengan filter per customer serta fitur hapus transaksi

## Cara Menjalankan di Lokal
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py