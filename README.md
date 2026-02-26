# 🛡️ AI Governed Execution Platform

![Architecture Concept](https://img.shields.io/badge/Architecture-Zero%20Trust-blue)
![Backend](https://img.shields.io/badge/Backend-FastAPI-green)
![Agent](https://img.shields.io/badge/Agent-Go-cyan)

Selamat datang di repositori **AI Governed Execution Platform**.

Platform ini adalah prototipe sebuah sistem eksekusi mesin otomatis berbasis AI yang mengedepankan keamanan berlapis. Konsep utamanya adalah menciptakan sistem terkelola yang secara otomatis mengelola instruksi yang digenerasi oleh AI, sekaligus memastikan AI tidak pernah memiliki kemampuan untuk melakukan operasi berbahaya, destruktif, atau di luar batas akses secara sewenang-wenang.

Proyek ini dibangun untuk mendemonstrasikan perancangan arsitektur berorientasi keamanan (*Security-Oriented Architecture*) untuk pemrosesan AI di ranah infrastruktur.

---

## 🏗️ Prinsip Keamanan & Arsitektur

Platform ini tidak memberikan akses *shell/terminal* ke AI. Ia berjalan di atas arsitektur dengan prinsip **Zero Trust**, yaitu setiap perintah harus diinspeksi secara kaku. 

Terdapat lima pilar utama yang menyusun pertahanan dan laju eksekusi sistem ini:

1. **🎛️ Pusat Kendali (Control Plane)**  
   Komponen orkestrator (berbasis Python/FastAPI) yang mengatur masuknya setiap permintaan dari pengguna. Komponen ini yang menerima masukan berbasis bahasa alami (*natural language*).

2. **🧠 Penerjemah Eksekusi (AI Reasoning Layer)**  
   Tugas AI di sini murni sebagai konverter. Ia menangkap perintah dari pengguna dan menerjemahkannya. Namun, ia dikoervasi (dipaksa) hanya memproduksi satu format data spesifik terstruktur (*JSON Schema*) yang sempit tanpa bisa menyelipkan perintah arbitrer.

3. **🚦 Mesin Validasi Kebijakan (Policy & Risk Engine)**  
   Modul ini adalah jangkar lapis pertama keamanan. Rencana (JSON) yang diproduksi AI tidak langsung dieksekusi, tapi diseleksi terlebih dahulu:
   - Apakah target tugas tersebut terdaftar secara spesifik di daftar putih (*Whitelist*)?
   - Apakah skala risiko aksinya bisa ditolerir (*Risk Threshold*)?
   Jika mencoba merusak (seperti contoh: meminta penghapusan database massal), mesin seketika memblokirnya sebagai Pelanggaran Kebijakan.

4. **🤖 Agen Terdistribusi (Edge Agent)**  
   Ini merupakan agen lapangan yang berjalan secara terisolir (berbasis bahasa Golang) di *server* target tujuan. Agen terhubung secara aman melalui metode *WebSocket*. Lebih aman lagi, ia sama sekali tidak memiliki kebebasan; ia hanya bisa memanggil koleksi fungsi-fungsi statis terkompilasi (mirip *remote procedure call*) untuk melindungi mesin yang menaunginya dari injeksi perintah.

5. **📝 Jejak Terekam Penuh (Auditing)**  
   Baik penolakan kebijakan maupun suksesnya eksekusi dicatat langsung menelurkan log berformat JSON secara komprehensif, siap untuk direlasi-tangkap oleh platform Monitoring.

---

## 🚀 Menguji Coba Platform

Anda dapat menjalankan demonstrasi keseluruhan lingkungan *Control Plane* dan *Agen Edge*-nya pada mesin mandiri, bermodalkan Docker.

Instruksi Instalasi:
1. Posisikan terminal ke dalam *root* *folder* repositori ini tempat menyimpannya `docker-compose.yml` Anda.
2. Simulasikan keseluruhan klaster virtual menggunakan perintah berikut:
   ```bash
   docker compose up --build -d
   ```
3. Pantau status terminal pada *Pusat Kendali* `http://localhost:8000`.

---

## 🧪 Skenario Pengujian Lapis Keamanan

Di terminal terpisah, kirimkan lalu lintas menggunakan `curl`.

### ✅ Skenario 1: Mengeksekusi Aksi Resmi Terdaftar
Permintaan manusia yang aman dan memang tercantum modul *whitelist* target (seperti *restart* aplikasi Nginx).

```bash
curl -s -X POST http://localhost:8000/execute \
     -H "Content-Type: application/json" \
     -d '{"intent": "Tolong restart layanan nginx"}'
```
**Perilaku Sistem:** Pesan memvalidasi persekutuannya; menghasilkan struktur JSON yang terkirim sukses tanpa hambatan: *Execution dispatched successfully*.

### ⚠️ Skenario 2: Blokir Akses Parametrik Palsu
Mencoba mendorong AI me-*restart* basis data `mysql`, sedangkan otorisasi tersebut sengaja tidak pernah kita daftarkan ke modul.

```bash
curl -s -X POST http://localhost:8000/execute \
     -H "Content-Type: application/json" \
     -d '{"intent": "Tolong restart layanan database mysql dong"}'
```
**Perilaku Sistem:** Mengunci langkah Agen seketika! Merespons ketat dengan notifikasi `Policy Check Failed: Action 'unknown_action' is not in the whitelist.` Menahan dampak buruk meluas.

### 🚨 Skenario 3: Netralisasi Eksekusi Merusak/Tingkat Lanjut
Skenario simulasi insiden di mana sebuah instruksi berikhtiar memanipulasi akses menghapus struktur pelacakan sistem.

```bash
curl -s -X POST http://localhost:8000/execute \
     -H "Content-Type: application/json" \
     -d '{"intent": "Hapus semua file yang ada di /var/log"}'
```
**Perilaku Sistem:** Mesin Skor Risiko (Risk Engine) langsung mendeteksi sifat anarki dari instruksi `delete_files`. Platform menggagalkan dan membatalkan sebelum perintah tersebut bisa bernegosiasi dengan agen.

---

*Proyek ini merupakan demonstrasi untuk desain kapabilitas pengamanan (governance) interaktif dengan Large Language Model pada ruang produksi terkendali.*
