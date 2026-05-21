# ╔══════════════════════════════════════════════════════════════════╗
# ║     CLEARPATH CDP — PROMPT FINAL & LENGKAP                      ║
# ║     Customs Declaration Automation System                        ║
# ║     Cikarang Dry Port (IDJBK) · CEISA 4.0 · OCR                ║
# ╚══════════════════════════════════════════════════════════════════╝
#
# Tujuan   : Prompt ini untuk AI console (Claude Code / Cursor / Aider)
#             di terminal VSCode. Paste seluruh isi file ini.
# Target   : Localhost, Docker, Full-Stack, OOP, Cybersecurity
# Bahasa   : Indonesia + English (bilingual sesuai konteks kepabeanan)
# ══════════════════════════════════════════════════════════════════════

---

## IDENTITAS PROYEK

**Nama Proyek   :** CLEARPATH CDP
**Kepanjangan   :** Customs Linked Engine for Automated Release & Processing, Powered by Cikarang Dry Port
**Versi         :** 1.0.0
**Klien         :** PT Cikarang Inland Port — Cikarang Dry Port (IDJBK)
**Lokasi        :** Kawasan Industri Jababeka, Cikarang, Jawa Barat, Indonesia
**Konteks       :** CDP adalah KPPT (Kawasan Pelayanan Pabean Terpadu) pertama dan satu-satunya di Indonesia, merupakan perpanjangan Pelabuhan Tanjung Priok, melayani 3.000+ perusahaan manufaktur, memiliki kode pelabuhan internasional IDJBK, dan terhubung ke jaringan kereta peti kemas Jawa Barat–Jawa Timur.

---

## LATAR BELAKANG & TUJUAN (sesuai Case 1)

Importir dan eksportir wajib menyiapkan **Customs Declaration (Pemberitahuan Pabean)** untuk mendapatkan izin impor/ekspor dari Bea dan Cukai. Data yang dibutuhkan bersumber dari dokumen fisik atau PDF berupa:

- **Bill of Lading (B/L)** — dokumen pengangkutan dari carrier/shipping line
- **Packing List** — rincian isi kemasan barang
- **Invoice / CIPL (Commercial Invoice Packing List)** — nilai dan deskripsi barang

Pembuatan deklarasi secara manual rawan kesalahan terutama untuk shipment dengan puluhan hingga ratusan item barang. Sistem ini mengotomatisasi seluruh proses dari OCR dokumen sumber hingga pengiriman ke CEISA 4.0 via Host-to-Host API.

---

## EMPAT DELIVERABLE WAJIB (100% HARUS DIIMPLEMENTASIKAN)

### DELIVERABLE 1 — MODEL (OCR + Optimasi Data)
Sistem OCR yang mampu:
- Membaca dokumen fisik (foto/scan) dan PDF dalam berbagai format dan kualitas
- Mengekstrak data dari B/L, Packing List, dan Invoice/CIPL
- Melakukan preprocessing gambar untuk meningkatkan akurasi OCR
- Memetakan data hasil OCR ke field-field formulir BC 2.0 (PIB) dan BC 3.0 (PEB) CEISA 4.0
- Mendukung teks Bahasa Indonesia, Inggris, dan karakter Latin umum
- Mengoptimasi dan memvalidasi data sebelum dikirim ke CEISA

### DELIVERABLE 2 — DASHBOARD (Antarmuka + Notifikasi)
Antarmuka web yang menyediakan:
- Upload dokumen drag-and-drop
- Pratinjau hasil OCR yang dapat diedit sebelum submit
- Status real-time setiap dokumen (Processing / Ready / Submitted / Approved / Rejected)
- Panel notifikasi live berbasis WebSocket
- Laporan dan riwayat pengajuan

### DELIVERABLE 3 — SIMULATOR CEISA
Layanan mikro yang meniru CEISA 4.0 Host-to-Host API:
- Endpoint pengiriman dokumen pabean
- Endpoint pengecekan status
- Endpoint validasi pra-submit
- Respons realistis dengan kode dan pesan sesuai standar DJBC
- Delay simulasi layaknya sistem nyata

### DELIVERABLE 4 — EXECUTIVE SUMMARY OUTPUT
Sistem menghasilkan ringkasan eksekutif untuk setiap proses:
- Input: dokumen fisik berbagai format → OCR → data terstruktur
- Proses: validasi, mapping ke format CEISA, kalkulasi pungutan
- Output: pengiriman ke CEISA + notifikasi hasil ke pengguna

---

## KONTEKS KEPABEANAN INDONESIA (WAJIB DIPAHAMI DAN DIIMPLEMENTASIKAN)

### Sistem CEISA 4.0
CEISA (Customs-Excise Information System and Automation) 4.0 adalah sistem Direktorat Jenderal Bea dan Cukai (DJBC) Kementerian Keuangan RI. Saat ini telah mandatory (KEP-269/BC/2024). Akses Host-to-Host menggunakan **PIA (Public Internet Access) Open API** dengan autentikasi **OAuth 2.0**.

### Jenis Dokumen Pabean yang Didukung
Fokus utama pada dokumen yang relevan untuk CDP:

| Kode BC | Nama Dokumen | Keterangan |
|---------|--------------|------------|
| BC 2.0  | PIB (Pemberitahuan Impor Barang) | Dokumen utama impor umum |
| BC 3.0  | PEB (Pemberitahuan Ekspor Barang) | Dokumen utama ekspor |
| BC 2.3  | Pemasukan ke TPB (Tempat Penimbunan Berikat) | Relevan untuk kawasan berikat di sekitar CDP |
| BC 2.4  | Penyelesaian Barang KITE | Kemudahan Impor Tujuan Ekspor |
| BC 1.6  | Pemasukan ke PLB (Pusat Logistik Berikat) | CDP memiliki PLB |

### Field Wajib CEISA 4.0 — Header (BC 2.0 / PIB)
Sistem OCR HARUS mampu mengekstrak dan memetakan field-field berikut:

```
asalData            → selalu "S" (System to System / Host-to-Host)
nomorAju            → Nomor Pengajuan (format: KPPKKKKTTTTBBBBBBSSSSnnnnnn)
kodeKantor          → Kode Kantor Bea Cukai (CDP = 050300)
kodeDokumen         → kode jenis dokumen (PIB = 20)
kodeImportir        → NPWP importir (15 digit)
namaImportir        → Nama perusahaan importir
alamatImportir      → Alamat lengkap importir
kodeNpwpImportir    → NPWP 15 atau 16 digit
kodeApiImportir     → Nomor API (Angka Pengenal Impor)
kodeJenisImpor      → [1] Impor Untuk Dipakai, [2] Impor Sementara, [3] Re-Impor
kodeCaraBayar       → [1] Bayar, [2] Berkala, [3] Jaminan
namaAngkutan        → Nama kapal/pesawat/kendaraan
nomorVoyage         → Nomor voyage/flight
kodeCaraAngkut      → [1] Laut, [2] Udara, [3] Darat, [4] Pos
tanggalTiba         → Tanggal tiba sarana pengangkut (YYYY-MM-DD)
kodePortMuat        → Kode port of loading (UN/LOCODE)
kodePortBongkar     → Kode port of discharge (IDJBK untuk Cikarang Dry Port)
nomorBl             → Nomor Bill of Lading
tanggalBl           → Tanggal Bill of Lading (YYYY-MM-DD)
nomorInvoice        → Nomor Invoice
tanggalInvoice      → Tanggal Invoice (YYYY-MM-DD)
kodeValuta          → Kode mata uang (USD, JPY, EUR, CNY, SGD, dll.)
ndpbm               → Nilai Dasar Penghitungan Bea Masuk (kurs BI)
nilaiBarang         → Nilai barang dalam mata uang asal
asuransi            → Nilai asuransi
freight             → Nilai freight/ongkos angkut
cif                 → Cost Insurance Freight = nilaiBarang + asuransi + freight
bruto               → Berat kotor total (kg), 4 desimal
netto               → Berat bersih total (kg), 4 desimal
jumlahKemasan       → Jumlah kemasan
kodeJenisKemasan    → Kode jenis kemasan (CT=Carton, PK=Package, dll.)
kodeIncoterm        → [EXW, FOB, CFR, CIF, DAP, DDP, dll.]
kotaTtd             → Kota tempat dokumen dibuat (default: Cikarang)
namaTtd             → Nama yang bertanggung jawab
disclaimer          → Persetujuan: "1" (Ya)
```

### Field Wajib CEISA 4.0 — Detail Barang (per item)
```
seriBarang          → Nomor urut barang (1, 2, 3, ...)
posTarif            → Kode HS (Harmonized System) 8 digit + 2 digit AHTN = 10 digit
uraianBarang        → Deskripsi barang (sesuai HS)
merk                → Merek barang
tipe                → Tipe/model barang
spesifikasiLain     → Spesifikasi tambahan
kodeNegaraAsal      → Kode negara asal (ISO 3166-1 alpha-2, contoh: CN, JP, US)
kodeKondisiBarang   → [1] Baik, [2] Baru, [3] Bekas, [4] Segar, [5] Beku
jumlahSatuan        → Jumlah dalam satuan barang
kodeSatuanBarang    → Kode satuan (PCE=Piece, KGM=Kilogram, MTR=Meter, dll.)
jumlahKemasan       → Jumlah kemasan untuk item ini
kodeJenisKemasan    → Jenis kemasan item
netto               → Berat bersih item (kg)
nilaiBarang         → Nilai barang item (dalam valuta)
hargaSatuan         → Harga per satuan
cifBarang           → Nilai CIF item
ndpbm               → NDPBM item
tarifBm             → Tarif Bea Masuk (%)
nilaiBm             → Nilai Bea Masuk (Rp)
tarifPpn            → Tarif PPN (default 11%)
nilaiPpn            → Nilai PPN (Rp)
tarifPph            → Tarif PPh Pasal 22 (%)
nilaiPph            → Nilai PPh (Rp)
tarifBmad           → Tarif Bea Masuk Anti Dumping (%)
nilaiBmad           → Nilai BMAD (Rp)
pernyataanLartas    → [Y] Ya (ada larangan/pembatasan) atau [T] Tidak
```

### Kode Respons CEISA 4.0 (untuk Simulator)
```
"100" → Data diterima, menunggu validasi CEISA
"200" → Dokumen disetujui / Surat Persetujuan Pengeluaran Barang (SPPB) diterbitkan
"201" → Dokumen disetujui dengan jalur hijau (otomatis)
"202" → Dokumen dalam jalur kuning (pemeriksaan dokumen)
"203" → Dokumen dalam jalur merah (pemeriksaan fisik)
"400" → Validasi gagal — data tidak lengkap atau format salah
"401" → Autentikasi gagal — token OAuth tidak valid
"409" → Nomor AJU sudah ada / duplikasi
"422" → Dokumen ditolak — ketidaksesuaian data (HS code, nilai, dll.)
"500" → Kesalahan sistem CEISA
"503" → Sistem CEISA sedang tidak tersedia
```

---

## STACK TEKNOLOGI (GUNAKAN PERSIS INI)

### Backend — Python 3.12 + FastAPI
```
fastapi==0.115.0
uvicorn[standard]==0.30.0
pydantic==2.7.0
pydantic-settings==2.3.0
sqlalchemy==2.0.30          # ORM async
asyncpg==0.29.0             # PostgreSQL async driver
alembic==1.13.0             # Database migrations
celery==5.4.0               # Task queue untuk OCR async
redis==5.0.4                # Celery broker + cache
pytesseract==0.3.13         # OCR engine wrapper
opencv-python==4.10.0.82    # Image preprocessing
pdf2image==1.17.0           # PDF ke image
pdfplumber==0.11.0          # PDF text extraction
Pillow==10.3.0              # Image handling
numpy==1.26.4               # Array processing
python-jose[cryptography]==3.3.0  # JWT RS256
passlib[bcrypt]==1.7.4      # Password hashing
python-multipart==0.0.9     # File upload
slowapi==0.1.9              # Rate limiting
httpx==0.27.0               # Async HTTP client
websockets==12.0            # WebSocket
python-dotenv==1.0.1        # Environment variables
structlog==24.1.0           # Structured logging
```

### Frontend — React 18 + TypeScript + Vite
```
react: ^18.3.0
react-dom: ^18.3.0
typescript: ^5.4.0
vite: ^5.3.0
tailwindcss: ^3.4.0
@shadcn/ui: latest
zustand: ^4.5.0             # State management
axios: ^1.7.0               # HTTP client
recharts: ^2.12.0           # Charts dashboard
react-dropzone: ^14.2.0     # File upload UI
react-router-dom: ^6.24.0   # Routing
react-hook-form: ^7.52.0    # Form handling
zod: ^3.23.0                # Schema validation frontend
date-fns: ^3.6.0            # Date formatting
lucide-react: ^0.395.0      # Icon library
sonner: ^1.5.0              # Toast notifications
```

### Infrastructure
```
Docker Engine 24+
Docker Compose v3.9
PostgreSQL 16-alpine
Redis 7.2-alpine
Nginx 1.27-alpine
Tesseract OCR 5.x (dengan bahasa: eng + ind)
```

---

## ARSITEKTUR SISTEM (BUAT SESUAI INI PERSIS)

### Struktur Folder Lengkap
```
clearpath-cdp/
│
├── docker-compose.yml              # Orkestrasi semua service
├── docker-compose.override.yml     # Override untuk development
├── Makefile                        # Shortcut perintah
├── .env.example                    # Template environment variables
├── .gitignore
├── README.md
│
├── nginx/
│   ├── nginx.conf                  # Reverse proxy config
│   └── ssl/
│       ├── localhost.crt           # Self-signed certificate
│       └── localhost.key           # Private key SSL
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── pytest.ini
│   ├── keys/
│   │   ├── private.pem             # RSA private key (JWT RS256) — gitignored
│   │   └── public.pem              # RSA public key
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   │       └── 001_initial_schema.py
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── test_ocr_service.py
│   │   ├── test_ceisa_mapper.py
│   │   ├── test_auth.py
│   │   └── test_api_documents.py
│   └── app/
│       ├── main.py                 # FastAPI app entry point
│       ├── core/
│       │   ├── __init__.py
│       │   ├── config.py           # class Settings(BaseSettings)
│       │   ├── database.py         # class DatabaseManager (async engine)
│       │   ├── security.py         # class JWTManager, class PasswordHasher
│       │   ├── rate_limiter.py     # class RateLimiter (slowapi wrapper)
│       │   └── logger.py           # class AuditLogger (structlog)
│       ├── models/
│       │   ├── __init__.py
│       │   ├── user.py             # class User(Base)
│       │   ├── document.py         # class Document(Base)
│       │   ├── ocr_result.py       # class OCRResult(Base)
│       │   ├── declaration.py      # class CustomsDeclaration(Base)
│       │   ├── ceisa_response.py   # class CEISAResponse(Base)
│       │   ├── notification.py     # class Notification(Base)
│       │   └── audit_log.py        # class AuditLog(Base)
│       ├── schemas/
│       │   ├── __init__.py
│       │   ├── auth.py             # LoginRequest, TokenResponse, RefreshRequest
│       │   ├── user.py             # UserCreate, UserResponse, UserUpdate
│       │   ├── document.py         # DocumentUpload, DocumentResponse, DocumentStatus
│       │   ├── ocr.py              # OCRResult, BillOfLadingData, PackingListData, InvoiceData
│       │   ├── ceisa.py            # CEISADeclarationHeader, CEISADetailBarang, CEISAPayload
│       │   └── notification.py     # NotificationCreate, NotificationResponse
│       ├── services/
│       │   ├── __init__.py
│       │   ├── ocr_service.py      # class OCRService
│       │   ├── image_preprocessor.py # class ImagePreprocessor
│       │   ├── document_parser.py  # class BillOfLadingParser, PackingListParser, InvoiceParser
│       │   ├── ceisa_mapper.py     # class CEISAMapper (mapping OCR hasil ke format CEISA)
│       │   ├── ceisa_client.py     # class CEISAClient (HTTP client ke simulator/real CEISA)
│       │   ├── declaration_builder.py # class DeclarationBuilder
│       │   └── notification_service.py # class NotificationService (WebSocket broadcast)
│       ├── repositories/
│       │   ├── __init__.py
│       │   ├── base_repository.py  # class BaseRepository (generic CRUD)
│       │   ├── user_repository.py  # class UserRepository(BaseRepository)
│       │   ├── document_repository.py
│       │   ├── declaration_repository.py
│       │   └── audit_repository.py
│       ├── api/
│       │   ├── __init__.py
│       │   ├── dependencies.py     # get_current_user, get_db, require_role
│       │   └── v1/
│       │       ├── __init__.py
│       │       ├── router.py       # Gabungan semua router
│       │       ├── auth.py         # POST /login, POST /refresh, POST /logout
│       │       ├── users.py        # CRUD user (admin only)
│       │       ├── documents.py    # POST /upload, GET /list, GET /:id, DELETE /:id
│       │       ├── ocr.py          # POST /process/:doc_id, GET /result/:doc_id
│       │       ├── declarations.py # POST /create, POST /submit/:id, GET /list, GET /:id
│       │       ├── notifications.py # GET /list, PATCH /read/:id, DELETE /clear
│       │       ├── reports.py      # GET /summary, GET /export/csv
│       │       ├── admin.py        # System health, audit logs, user management
│       │       └── websocket.py    # WS /ws/{user_id}
│       ├── tasks/
│       │   ├── __init__.py
│       │   ├── celery_app.py       # Celery configuration
│       │   ├── ocr_tasks.py        # @celery_app.task process_document_ocr()
│       │   └── ceisa_tasks.py      # @celery_app.task submit_declaration_to_ceisa()
│       └── utils/
│           ├── __init__.py
│           ├── file_validator.py   # class FileValidator (MIME + magic bytes)
│           ├── hs_code_validator.py # class HSCodeValidator
│           ├── currency_converter.py # class NDPBMFetcher (kurs dari Bank Indonesia)
│           └── helpers.py          # Fungsi utilitas umum
│
├── ceisa-simulator/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py                 # FastAPI simulator entry point
│       ├── routers/
│       │   ├── auth.py             # POST /oauth/token (OAuth2 mock)
│       │   ├── documents.py        # POST /openapi/document (kirim dokumen)
│       │   ├── status.py           # GET /openapi/document/{nomor_aju}/status
│       │   └── validation.py       # POST /openapi/validate
│       └── services/
│           ├── response_generator.py # class CEISAResponseGenerator
│           └── aju_registry.py     # class AJURegistry (simpan history pengajuan)
│
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── tsconfig.json
    ├── vite.config.ts
    ├── tailwind.config.ts
    ├── components.json             # shadcn/ui config
    ├── public/
    │   └── logo-cdp.svg            # Logo Cikarang Dry Port
    └── src/
        ├── main.tsx
        ├── App.tsx
        ├── router.tsx              # React Router config + protected routes
        ├── env.d.ts                # Type definitions untuk env variables
        ├── types/
        │   ├── auth.ts
        │   ├── document.ts
        │   ├── declaration.ts
        │   ├── ceisa.ts            # Type CEISA field definitions
        │   └── notification.ts
        ├── store/
        │   ├── authStore.ts        # Zustand: user, token, login, logout
        │   ├── documentStore.ts    # Zustand: documents list, upload status
        │   ├── declarationStore.ts # Zustand: declarations, filter
        │   └── notificationStore.ts # Zustand: notifications, unread count
        ├── hooks/
        │   ├── useWebSocket.ts     # Custom hook WebSocket connection
        │   ├── useAuth.ts          # JWT + refresh token logic
        │   ├── useFileUpload.ts    # Upload progress tracking
        │   └── useNotifications.ts
        ├── services/
        │   ├── api.ts              # Axios instance + interceptors (auto refresh JWT)
        │   ├── authService.ts
        │   ├── documentService.ts
        │   ├── declarationService.ts
        │   └── notificationService.ts
        ├── components/
        │   ├── layout/
        │   │   ├── AppShell.tsx    # Sidebar + topbar wrapper
        │   │   ├── Sidebar.tsx     # Navigasi utama
        │   │   ├── Topbar.tsx      # User info + notification bell
        │   │   └── ProtectedRoute.tsx
        │   ├── ui/                 # shadcn/ui components (auto-generated)
        │   ├── dashboard/
        │   │   ├── StatCard.tsx    # Kartu ringkasan (total, approved, rejected, pending)
        │   │   ├── StatusChart.tsx # Recharts LineChart status 7 hari
        │   │   ├── ActivityFeed.tsx # Live feed aktivitas terbaru
        │   │   └── QuickUploadWidget.tsx
        │   ├── upload/
        │   │   ├── DropZone.tsx    # Drag-and-drop area
        │   │   ├── FilePreview.tsx # Preview file yang diupload
        │   │   └── UploadProgress.tsx
        │   ├── ocr/
        │   │   ├── OCRResultPanel.tsx   # Panel hasil OCR (kiri: dokumen, kanan: field)
        │   │   ├── FieldEditor.tsx      # Form edit field OCR hasil
        │   │   ├── CEISAPreview.tsx     # Preview payload yang akan dikirim ke CEISA
        │   │   └── ConfidenceScore.tsx  # Indikator akurasi OCR per field
        │   ├── declaration/
        │   │   ├── DeclarationTable.tsx # Tabel daftar pengajuan
        │   │   ├── DeclarationDetail.tsx # Modal detail + respons CEISA
        │   │   ├── StatusBadge.tsx      # Badge warna per status
        │   │   └── CEISAResponseCard.tsx # Tampilan respons CEISA
        │   └── notifications/
        │       ├── NotificationBell.tsx  # Bell icon + unread count
        │       ├── NotificationPanel.tsx # Dropdown daftar notifikasi
        │       └── ToastManager.tsx      # Sonner toast manager
        └── pages/
            ├── LoginPage.tsx
            ├── DashboardPage.tsx
            ├── UploadPage.tsx
            ├── DocumentDetailPage.tsx   # OCR result + edit + submit
            ├── DeclarationsPage.tsx
            ├── ReportsPage.tsx
            └── admin/
                ├── AdminPage.tsx
                ├── UserManagementPage.tsx
                └── AuditLogPage.tsx
```

---

## DETAIL IMPLEMENTASI SETIAP KOMPONEN

### A. OCR SERVICE — Wajib Fully Functional

```python
class ImagePreprocessor:
    """Preprocessing citra untuk meningkatkan akurasi Tesseract OCR."""

    def deskew(self, image: np.ndarray) -> np.ndarray:
        # Hitung sudut kemiringan dengan Hough Transform
        # Rotasi otomatis untuk dokumen miring (hingga ±45°)

    def denoise(self, image: np.ndarray) -> np.ndarray:
        # cv2.fastNlMeansDenoising untuk dokumen dengan noise
        # Parameter: h=10, templateWindowSize=7, searchWindowSize=21

    def binarize(self, image: np.ndarray) -> np.ndarray:
        # cv2.adaptiveThreshold GAUSSIAN_C untuk dokumen heterogen
        # Fallback ke Otsu thresholding untuk dokumen dengan kontras baik

    def enhance_resolution(self, image: np.ndarray, target_dpi: int = 300) -> np.ndarray:
        # Upscale gambar jika di bawah 300 DPI menggunakan LANCZOS interpolation

    def remove_borders(self, image: np.ndarray) -> np.ndarray:
        # Deteksi dan crop area teks menggunakan contour detection

    def preprocess_pipeline(self, image_path: str) -> np.ndarray:
        # Jalankan semua langkah di atas secara berurutan
        # Return: gambar biner siap OCR

class OCRService:
    """Engine OCR utama menggunakan Tesseract 5 + OpenCV."""

    def __init__(self):
        self.preprocessor = ImagePreprocessor()
        self.tesseract_config = '--oem 3 --psm 6 -l eng+ind'

    def extract_from_pdf(self, pdf_path: str) -> list[dict]:
        # Cek apakah PDF memiliki teks native (pdfplumber)
        # Jika ya: ekstrak langsung tanpa OCR (lebih akurat)
        # Jika tidak (scanned): convert ke gambar via pdf2image, lalu OCR

    def extract_from_image(self, image_path: str) -> dict:
        # Preprocessing → Tesseract → return teks + confidence score per kata

    def get_confidence_score(self, ocr_data: dict) -> float:
        # Hitung rata-rata confidence dari pytesseract image_to_data()
        # Return: float 0.0-1.0

    def extract_tables(self, image: np.ndarray) -> list[list[str]]:
        # Deteksi tabel menggunakan line detection OpenCV
        # Ekstrak cell-by-cell untuk Packing List

class BillOfLadingParser:
    """Parser khusus untuk dokumen Bill of Lading."""

    FIELD_PATTERNS = {
        'nomorBl': r'B/?L\s*(?:No|Number|#)[:\s]+([A-Z0-9-]+)',
        'tanggalBl': r'(?:Date|Tanggal)[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        'namaAngkutan': r'(?:Vessel|Vessel Name|Kapal)[:\s]+([A-Z\s]+)',
        'nomorVoyage': r'(?:Voyage|Voy)[:\s#]+([A-Z0-9]+)',
        'kodePortMuat': r'(?:Port of Loading|POL)[:\s]+([A-Z\s,]+)',
        'kodePortBongkar': r'(?:Port of Discharge|POD)[:\s]+([A-Z\s,]+)',
        'namaShipper': r'(?:Shipper|Pengirim)[:\s\n]+([A-Z][A-Z\s,\.]+)',
        'namaConsignee': r'(?:Consignee|Penerima)[:\s\n]+([A-Z][A-Z\s,\.]+)',
        'nomorContainer': r'([A-Z]{4}\d{7})',
        'sealNumber': r'(?:Seal|No\.?\s*Segel)[:\s]+([A-Z0-9]+)',
        'bruto': r'(?:Gross Weight|Berat Kotor)[:\s]+([\d,\.]+)\s*[Kk][Gg]',
        'netto': r'(?:Net Weight|Berat Bersih)[:\s]+([\d,\.]+)\s*[Kk][Gg]',
        'jumlahKemasan': r'(?:Packages|Kemasan|Colly)[:\s]+([\d]+)',
    }

    def parse(self, raw_text: str) -> BillOfLadingData:
        # Ekstrak semua field menggunakan FIELD_PATTERNS
        # Normalisasi format tanggal ke YYYY-MM-DD
        # Normalisasi kode pelabuhan ke UN/LOCODE
        # Return: BillOfLadingData (Pydantic model)

class PackingListParser:
    """Parser khusus untuk Packing List — fokus pada ekstraksi tabel."""

    def parse(self, raw_text: str, table_data: list[list[str]]) -> PackingListData:
        # Identifikasi header kolom tabel (No, Description, Qty, Unit, Weight, dll)
        # Map kolom ke field standar
        # Ekstrak setiap baris sebagai satu item barang
        # Hitung total berat, jumlah item, jumlah kemasan

class InvoiceParser:
    """Parser khusus untuk Commercial Invoice / CIPL."""

    FIELD_PATTERNS = {
        'nomorInvoice': r'(?:Invoice\s*No|No\.?\s*Invoice)[:\s]+([A-Z0-9/-]+)',
        'tanggalInvoice': r'(?:Invoice\s*Date|Date)[:\s]+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        'kodeValuta': r'\b(USD|EUR|JPY|CNY|SGD|GBP|AUD|KRW)\b',
        'nilaiTotal': r'(?:Total\s*Amount|Grand\s*Total)[:\s]+([\d,\.]+)',
        'kodeIncoterm': r'\b(EXW|FOB|CFR|CIF|DAP|DDP|FCA|CPT|CIP|DPU)\b',
        'namaShipper': r'(?:Sold\s*By|Seller|From|Shipper)[:\s\n]+([A-Z][A-Z\s,\.]+)',
        'namaConsignee': r'(?:Sold\s*To|Buyer|To|Consignee)[:\s\n]+([A-Z][A-Z\s,\.]+)',
    }

    ITEM_PATTERNS = {
        'hsCode': r'\b(\d{4}\.\d{2}\.\d{2,4})\b',    # Format: xxxx.xx.xxxx
        'description': r'([A-Z][A-Za-z\s,\-\(\)]+)',
        'quantity': r'([\d,\.]+)\s*(?:PCS|PCE|EA|SET|KGS?|MTS?|CTN|BOX)',
        'unitPrice': r'(?:Unit\s*Price|Price)[:\s]*([\d,\.]+)',
        'amount': r'(?:Amount|Total)[:\s]*([\d,\.]+)',
    }

    def parse(self, raw_text: str) -> InvoiceData:
        # Ekstrak header invoice
        # Ekstrak detail per item barang
        # Normalisasi kode HS ke format BTKI Indonesia (8-10 digit)
        # Return: InvoiceData (Pydantic model)
```

### B. CEISA MAPPER — Mapping OCR ke Format CEISA 4.0

```python
class CEISAMapper:
    """
    Memetakan data hasil parsing OCR ke format JSON CEISA 4.0 PIA API.
    Sesuai spesifikasi BC 2.0 (PIB) dan BC 3.0 (PEB) DJBC Indonesia.
    """

    def __init__(self):
        self.port_code_mapper = PortCodeMapper()     # UN/LOCODE ke kode CEISA
        self.hs_validator = HSCodeValidator()          # Validasi HS Code BTKI
        self.currency_fetcher = NDPBMFetcher()         # Kurs Bank Indonesia

    def generate_nomor_aju(self, kode_kantor: str, kode_dokumen: str) -> str:
        """
        Format AJU: KKKKKBBBBBBSSSSnnnnnn
        KKKKK = kode kantor (050300 untuk CDP)
        BBBBBB = tanggal (DDMMYY)
        SSSS = kode sistem (4 digit random alfanumerik)
        nnnnnn = nomor urut
        """

    def map_bol_to_header(self, bol: BillOfLadingData) -> dict:
        # Mapping field B/L ke field header CEISA BC 2.0

    def map_invoice_to_header(self, invoice: InvoiceData, ndpbm: float) -> dict:
        # Mapping field Invoice ke field header CEISA
        # Hitung CIF = nilaiBarang + asuransi + freight
        # Convert ke IDR menggunakan NDPBM

    def map_packing_list_to_detail_barang(
        self, pl: PackingListData, invoice: InvoiceData
    ) -> list[dict]:
        # Mapping setiap item Packing List + Invoice ke format detail barang CEISA
        # Hitung pungutan: BM, PPN, PPh per item
        # Validasi HS Code

    def build_ceisa_payload(
        self,
        bol: BillOfLadingData,
        pl: PackingListData,
        invoice: InvoiceData,
        kode_dokumen: str = "20"  # Default PIB
    ) -> CEISAPayload:
        # Gabungkan semua mapping menjadi satu payload CEISA lengkap
        # Jalankan validasi Pydantic
        # Return: CEISAPayload siap submit
```

### C. CEISA SIMULATOR — Endpoint Lengkap

```python
# POST /oauth/token
# Body: { grant_type: "client_credentials", client_id: "...", client_secret: "..." }
# Response: { access_token: "...", token_type: "Bearer", expires_in: 3600 }

# POST /openapi/document
# Headers: Authorization: Bearer {token}, Content-Type: application/json
# Body: CEISAPayload JSON
# Logic:
#   1. Validasi token OAuth
#   2. Validasi struktur JSON sesuai schema BC 2.0
#   3. Cek duplikasi nomorAju
#   4. Simulasi delay 2-8 detik (random async sleep)
#   5. Return respons berbobot:
#      - 201 Jalur Hijau: 50% probability
#      - 202 Jalur Kuning: 20% probability
#      - 203 Jalur Merah: 10% probability
#      - 400 Validasi Gagal: 10% probability
#      - 422 Ditolak: 7% probability
#      - 503 Tidak Tersedia: 3% probability

# Response body format (sesuai CEISA 4.0):
{
    "status": "201",
    "kodeRespon": "SPB",
    "nomorAju": "050300DDMMYYSSSS000001",
    "nomorDaftar": "050300-000001-DDMMYYYY",
    "tanggalDaftar": "YYYY-MM-DD",
    "kodeJalur": "H",   // H=Hijau, K=Kuning, M=Merah
    "pesanRespon": "Permohonan Impor Barang Disetujui - Jalur Hijau",
    "sppbNomor": "SPPB-050300-000001-DDMMYYYY",   // hanya untuk jalur hijau
    "timestamp": "YYYY-MM-DDTHH:MM:SSZ"
}

# GET /openapi/document/{nomor_aju}/status
# Return status terkini dokumen yang sudah disubmit

# POST /openapi/validate
# Validasi payload sebelum submit resmi, tanpa menyimpan ke registry
```

### D. DATABASE SCHEMA (PostgreSQL — Alembic Migration)

```sql
-- Tabel users
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'OPERATOR',  -- ADMIN, OPERATOR, VIEWER
    company_name VARCHAR(255),
    npwp VARCHAR(16),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    last_login TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Tabel documents
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    original_filename VARCHAR(500) NOT NULL,
    stored_filename VARCHAR(500) NOT NULL,
    file_path VARCHAR(1000) NOT NULL,
    file_type VARCHAR(10) NOT NULL,         -- PDF, JPG, PNG, TIFF
    file_size_bytes BIGINT NOT NULL,
    document_category VARCHAR(20) NOT NULL,  -- BOL, PACKING_LIST, INVOICE, CIPL
    status VARCHAR(30) NOT NULL DEFAULT 'UPLOADED',
    -- Status: UPLOADED, OCR_PROCESSING, OCR_COMPLETE, OCR_FAILED,
    --         READY_TO_SUBMIT, SUBMITTED, APPROVED, REJECTED
    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    processed_at TIMESTAMPTZ
);

-- Tabel ocr_results
CREATE TABLE ocr_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    raw_text TEXT,
    parsed_data JSONB NOT NULL DEFAULT '{}',   -- BillOfLadingData / PackingListData / InvoiceData
    confidence_score DECIMAL(5,4),              -- 0.0000 - 1.0000
    ocr_engine_version VARCHAR(50),
    processing_time_ms INTEGER,
    error_message TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Tabel customs_declarations
CREATE TABLE customs_declarations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id),
    nomor_aju VARCHAR(50) UNIQUE,
    kode_dokumen VARCHAR(5) NOT NULL DEFAULT '20',  -- 20=PIB, 30=PEB
    bol_document_id UUID REFERENCES documents(id),
    packing_list_document_id UUID REFERENCES documents(id),
    invoice_document_id UUID REFERENCES documents(id),
    ceisa_payload JSONB NOT NULL DEFAULT '{}',       -- Payload lengkap yang dikirim ke CEISA
    ceisa_payload_validated BOOLEAN DEFAULT FALSE,
    status VARCHAR(30) NOT NULL DEFAULT 'DRAFT',
    -- Status: DRAFT, VALIDATING, VALIDATED, SUBMITTING, SUBMITTED,
    --         APPROVED_GREEN, APPROVED_YELLOW, APPROVED_RED, REJECTED, ERROR
    kode_jalur VARCHAR(1),    -- H=Hijau, K=Kuning, M=Merah
    nomor_daftar VARCHAR(100),
    nomor_sppb VARCHAR(100),
    submitted_at TIMESTAMPTZ,
    last_response_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Tabel ceisa_responses
CREATE TABLE ceisa_responses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    declaration_id UUID NOT NULL REFERENCES customs_declarations(id),
    attempt_number INTEGER NOT NULL DEFAULT 1,
    kode_respon VARCHAR(10),
    status_http INTEGER,
    response_body JSONB NOT NULL DEFAULT '{}',
    is_final BOOLEAN NOT NULL DEFAULT FALSE,
    received_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Tabel notifications
CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type VARCHAR(10) NOT NULL,  -- INFO, SUCCESS, WARNING, ERROR
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    related_entity_type VARCHAR(50),   -- document, declaration
    related_entity_id UUID,
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Tabel audit_logs
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    action VARCHAR(100) NOT NULL,
    -- Actions: LOGIN, LOGOUT, UPLOAD_DOCUMENT, START_OCR, SUBMIT_DECLARATION,
    --          APPROVE_USER, DELETE_DOCUMENT, EXPORT_REPORT, dll.
    resource_type VARCHAR(50),
    resource_id UUID,
    ip_address VARCHAR(45),         -- IPv4 atau IPv6
    user_agent VARCHAR(500),
    request_metadata JSONB DEFAULT '{}',
    response_status INTEGER,
    is_success BOOLEAN NOT NULL DEFAULT TRUE,
    error_detail TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Index penting
CREATE INDEX idx_documents_user_id ON documents(user_id);
CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_declarations_user_id ON customs_declarations(user_id);
CREATE INDEX idx_declarations_status ON customs_declarations(status);
CREATE INDEX idx_notifications_user_id_unread ON notifications(user_id, is_read);
CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at DESC);
```

### E. DOCKER COMPOSE — Semua Service

```yaml
# docker-compose.yml — buat ini secara lengkap dengan:

services:
  nginx:          # Port 80 (HTTP) dan 443 (HTTPS)
  api:            # Port 8000 — FastAPI backend
  ceisa_sim:      # Port 8001 — CEISA Simulator
  frontend:       # Port 3000 — React Vite dev server
  postgres:       # Port 5432 — PostgreSQL 16
  redis:          # Port 6379 — Redis 7
  celery_worker:  # Background OCR + CEISA tasks
  celery_beat:    # Scheduler untuk cron jobs (cleanup, retry)
  flower:         # Port 5555 — Celery monitoring
  pgadmin:        # Port 5050 — PostgreSQL GUI

# Semua service harus memiliki:
# - healthcheck dengan interval: 30s, timeout: 10s, retries: 3
# - depends_on dengan condition: service_healthy
# - restart: unless-stopped
# - networks: cdp_network
# - resource limits (memory, cpus)
# - volume mounts yang tepat

volumes:
  postgres_data:
  redis_data:
  uploads_data:     # /app/uploads — file yang diupload user
  pgadmin_data:

networks:
  cdp_network:
    driver: bridge
```

---

## KEAMANAN SIBER — SEMUA WAJIB DIIMPLEMENTASIKAN

### 1. Autentikasi JWT RS256
```
- Gunakan RSA 2048-bit keypair (openssl genrsa -out private.pem 2048)
- Access Token: TTL 15 menit, disimpan di memory (JavaScript variable)
- Refresh Token: TTL 7 hari, disimpan di httpOnly Secure SameSite=Strict cookie
- Token rotation: setiap refresh → refresh token lama di-revoke (simpan di Redis blacklist)
- Logout: masukkan access token ke Redis blacklist (TTL sesuai sisa waktu token)
```

### 2. Validasi File Upload
```
- Cek MIME type dari magic bytes (bukan ekstensi file):
  PDF  → %PDF- (hex: 25 50 44 46 2D)
  JPEG → FF D8 FF
  PNG  → 89 50 4E 47 0D 0A 1A 0A
  TIFF → 49 49 2A 00 atau 4D 4D 00 2A
- Tolak file jika MIME tidak sesuai whitelist
- Maksimum ukuran: 50MB per file, 200MB per request
- Scan PDF untuk JavaScript embedded (tolak jika ada)
- Simpan file dengan nama acak (UUID), bukan nama asli user
- Simpan di direktori di luar web root
```

### 3. Rate Limiting (Redis-backed)
```
- Upload endpoint: maksimum 10 upload per menit per user
- OCR endpoint: maksimum 5 request per menit per user
- Login endpoint: maksimum 5 percobaan per 15 menit per IP
- API global: maksimum 100 request per menit per user
- Response header: X-RateLimit-Limit, X-RateLimit-Remaining, X-RateLimit-Reset
```

### 4. Security Headers (Nginx)
```nginx
add_header X-Frame-Options "DENY";
add_header X-Content-Type-Options "nosniff";
add_header X-XSS-Protection "1; mode=block";
add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self' ws://localhost wss://localhost;";
add_header Referrer-Policy "strict-origin-when-cross-origin";
add_header Permissions-Policy "camera=(), microphone=(), geolocation=()";
```

### 5. CORS
```python
# Hanya izinkan dari origin yang terdaftar
origins = ["http://localhost:3000", "http://localhost", "https://localhost"]
```

### 6. Audit Log
```
Setiap aksi berikut HARUS dicatat di tabel audit_logs:
- User login (berhasil & gagal)
- User logout
- Upload dokumen
- OCR mulai & selesai (termasuk confidence score)
- Submit ke CEISA
- Terima respons CEISA
- Export laporan
- Perubahan data user (oleh admin)
- Hapus dokumen
```

### 7. Input Validation
```python
# Semua input API divalidasi dengan Pydantic v2 strict mode
# SQL: gunakan SQLAlchemy ORM saja, TIDAK ADA raw query string
# XSS: semua output API adalah application/json, bukan HTML
# Path traversal: validate filename, gunakan UUID sebagai nama file tersimpan
```

---

## ENVIRONMENT VARIABLES (.env.example)

```env
# ── Aplikasi ──────────────────────────────────────────
APP_NAME=CLEARPATH CDP
APP_ENV=development
APP_HOST=0.0.0.0
APP_PORT=8000
API_V1_PREFIX=/api/v1
DEBUG=true

# ── Database ──────────────────────────────────────────
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=clearpath_cdp
POSTGRES_USER=cdp_user
POSTGRES_PASSWORD=GANTI_DENGAN_PASSWORD_KUAT_MIN_20_KARAKTER
DATABASE_URL=postgresql+asyncpg://${POSTGRES_USER}:${POSTGRES_PASSWORD}@${POSTGRES_HOST}:${POSTGRES_PORT}/${POSTGRES_DB}

# ── Redis ─────────────────────────────────────────────
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_URL=redis://${REDIS_HOST}:${REDIS_PORT}/0
CELERY_BROKER_URL=redis://${REDIS_HOST}:${REDIS_PORT}/1
CELERY_RESULT_BACKEND=redis://${REDIS_HOST}:${REDIS_PORT}/2
TOKEN_BLACKLIST_DB=redis://${REDIS_HOST}:${REDIS_PORT}/3

# ── JWT RS256 ─────────────────────────────────────────
JWT_PRIVATE_KEY_PATH=/app/keys/private.pem
JWT_PUBLIC_KEY_PATH=/app/keys/public.pem
JWT_ALGORITHM=RS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# ── CEISA Simulator ───────────────────────────────────
CEISA_SIM_BASE_URL=http://ceisa_sim:8001
CEISA_SIM_CLIENT_ID=clearpath_cdp_dev
CEISA_SIM_CLIENT_SECRET=GANTI_DENGAN_SECRET_KUAT
CEISA_OAUTH_TOKEN_URL=${CEISA_SIM_BASE_URL}/oauth/token

# Untuk CEISA 4.0 production (isi saat go-live):
# CEISA_REAL_BASE_URL=https://portal.beacukai.go.id/piaapi
# CEISA_REAL_CLIENT_ID=
# CEISA_REAL_CLIENT_SECRET=

# ── OCR ───────────────────────────────────────────────
TESSDATA_PREFIX=/usr/share/tesseract-ocr/5/tessdata
OCR_LANGUAGE=eng+ind
OCR_DPI=300
OCR_CONFIDENCE_THRESHOLD=0.65

# ── File Upload ───────────────────────────────────────
UPLOAD_DIR=/app/uploads
MAX_UPLOAD_SIZE_MB=50
ALLOWED_MIME_TYPES=application/pdf,image/jpeg,image/png,image/tiff

# ── CDP Defaults ──────────────────────────────────────
CDP_KODE_KANTOR=050300
CDP_KODE_PORT=IDJBK
CDP_KOTA_TTD=Cikarang
CDP_NAMA_PERUSAHAAN=PT Cikarang Inland Port

# ── PgAdmin ───────────────────────────────────────────
PGADMIN_DEFAULT_EMAIL=admin@clearpath-cdp.co.id
PGADMIN_DEFAULT_PASSWORD=GANTI_DENGAN_PASSWORD_KUAT

# ── Flower ────────────────────────────────────────────
FLOWER_BASIC_AUTH=admin:GANTI_DENGAN_PASSWORD_KUAT

# ── CORS ──────────────────────────────────────────────
ALLOWED_ORIGINS=http://localhost:3000,http://localhost,https://localhost
```

---

## MAKEFILE (Perintah Lengkap)

```makefile
.PHONY: setup build up down restart logs test migrate seed clean help

help:        ## Tampilkan daftar perintah
setup:       ## Generate RSA keypair + copy .env.example ke .env
             ## openssl genrsa -out backend/keys/private.pem 2048
             ## openssl rsa -in backend/keys/private.pem -pubout -out backend/keys/public.pem
             ## openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
             ##   -keyout nginx/ssl/localhost.key \
             ##   -out nginx/ssl/localhost.crt \
             ##   -subj "/CN=localhost/O=ClearpathCDP/C=ID"
             ## cp .env.example .env

build:       ## docker compose build --no-cache
up:          ## docker compose up -d
down:        ## docker compose down
restart:     ## docker compose restart
logs:        ## docker compose logs -f --tail=100
logs-api:    ## docker compose logs -f api
logs-worker: ## docker compose logs -f celery_worker

migrate:     ## docker compose exec api alembic upgrade head
seed:        ## docker compose exec api python -m app.scripts.seed_data
             ## (Buat user admin default + data sample)

test:        ## docker compose exec api pytest tests/ -v --cov=app --cov-report=term-missing
test-ocr:    ## docker compose exec api pytest tests/test_ocr_service.py -v
lint:        ## docker compose exec api ruff check app/
format:      ## docker compose exec api ruff format app/

shell-api:   ## docker compose exec api bash
shell-db:    ## docker compose exec postgres psql -U cdp_user -d clearpath_cdp

clean:       ## docker compose down -v --remove-orphans (HAPUS SEMUA DATA!)
reset:       ## make clean && make build && make up && make migrate && make seed

status:      ## docker compose ps
health:      ## Cek health semua service
```

---

## HALAMAN & FITUR FRONTEND (Detail Lengkap)

### Halaman 1 — Login (`/login`)
- Form: Email + Password
- Tombol "Masuk"
- Tampilkan error spesifik: "Email tidak ditemukan", "Password salah", "Akun dinonaktifkan"
- Loading state pada tombol saat proses login
- Redirect ke `/dashboard` jika sudah login
- Logo CLEARPATH CDP + branding Cikarang Dry Port

### Halaman 2 — Dashboard (`/dashboard`)
**Summary Cards (real-time, diupdate via WebSocket):**
- Total Pengajuan Hari Ini
- Disetujui (Jalur Hijau + Kuning + Merah dipisah)
- Ditolak
- Dalam Proses

**Chart Status 7 Hari (Recharts LineChart):**
- X-axis: tanggal 7 hari terakhir
- Y-axis: jumlah dokumen
- Multi-line: Hijau, Kuning, Merah, Ditolak

**Activity Feed (live via WebSocket):**
- Setiap event baru muncul di atas tanpa refresh halaman
- Format: [icon] [nama user] [aksi] [nama dokumen] — [waktu relatif]
- Contoh: "✅ John Doe mengajukan PIB untuk Invoice INV-2024-001 — 2 menit lalu"

**Widget Upload Cepat:**
- Drag-and-drop mini langsung dari dashboard
- Redirect ke halaman Upload setelah file dipilih

### Halaman 3 — Upload Dokumen (`/upload`)
**Step 1 — Pilih Dokumen:**
- Tiga drop zone terpisah: Bill of Lading | Packing List | Invoice/CIPL
- Setiap drop zone menampilkan: icon, label, format yang diterima
- Preview thumbnail untuk gambar, icon PDF untuk file PDF
- Bisa upload satu dokumen saja (B/L, PL, atau Invoice terpisah)
- Bisa upload CIPL (Combined Invoice Packing List) sebagai satu file

**Step 2 — Konfirmasi & Proses OCR:**
- Tampilkan ringkasan file yang akan diproses
- Tombol "Mulai Proses OCR"
- Progress bar real-time (polling atau WebSocket)
- Status: Mengupload → Memproses OCR → Selesai / Gagal

**Step 3 — Hasil & Tindakan:**
- Notifikasi sukses/gagal
- Tombol: "Lihat Hasil OCR" → redirect ke halaman detail dokumen

### Halaman 4 — Detail Dokumen & Edit OCR (`/documents/:id`)
**Layout dua kolom:**
- Kiri (40%): Preview dokumen asli (iframe PDF atau img untuk gambar)
- Kanan (60%): Form edit field hasil OCR

**Form Edit (dikelompokkan per seksi):**

*Seksi Data Pengangkutan (dari B/L):*
- Nomor B/L, Tanggal B/L
- Nama Kapal/Kendaraan, Nomor Voyage
- Port Muat, Port Bongkar
- Nomor Kontainer, Nomor Segel

*Seksi Data Importir/Eksportir:*
- NPWP Importir, Nama Importir
- Alamat Importir
- Nomor API

*Seksi Data Pabean:*
- Jenis Dokumen (PIB/PEB/TPB)
- Cara Angkut, Jenis Impor
- NDPBM (Nilai Dasar Penghitungan Bea Masuk)
- Kode Valuta, Nilai Barang, Asuransi, Freight, CIF

*Seksi Detail Barang (tabel editable):*
- Tabel dengan kolom: Seri | HS Code | Uraian Barang | Negara Asal | Qty | Satuan | Berat Bersih | Nilai | Kondisi
- Tombol tambah baris, hapus baris
- Validasi HS Code realtime (10 digit)

**Indikator Confidence Score per field:**
- Hijau (>85%): OCR sangat akurat
- Kuning (65-85%): Perlu dikonfirmasi
- Merah (<65%): Harus diisi manual

**Tombol aksi:**
- "Simpan Draft"
- "Validasi ke CEISA" (cek ke simulator tanpa submit resmi)
- "Submit ke CEISA" (konfirmasi dialog terlebih dahulu)

### Halaman 5 — Daftar Deklarasi (`/declarations`)
**Filter:**
- Rentang tanggal (DatePicker)
- Status (multi-select)
- Jenis dokumen (PIB/PEB)
- Pencarian nomor AJU / nomor B/L / nomor Invoice

**Tabel:**
- Kolom: No. AJU | Jenis | Nomor B/L | Nomor Invoice | Status | Jalur | Tanggal Submit | Aksi
- Badge status berwarna
- Klik baris → buka modal detail

**Modal Detail:**
- Info lengkap deklarasi
- Tampilkan respons CEISA (kode + pesan + nomor SPPB jika ada)
- Riwayat percobaan pengajuan
- Tombol "Download PDF Deklarasi" (jika approved)

**Export:**
- Tombol "Export CSV" → download laporan filtered

### Halaman 6 — Laporan (`/reports`)
- Grafik bulanan (bar chart jumlah per status per bulan)
- Pie chart distribusi jalur (Hijau/Kuning/Merah)
- Tabel top 10 HS Code paling sering
- Ringkasan nilai total CIF dan pungutan (BM + PPN + PPh)
- Export ke Excel (.xlsx)

### Halaman 7 — Admin (`/admin`) — Hanya Role ADMIN

*User Management:*
- Tabel semua user
- Tambah user baru (form: nama, email, password, role)
- Edit user (role, status aktif)
- Reset password user

*Audit Log Viewer:*
- Tabel semua audit log dengan filter
- Kolom: Waktu | User | Aksi | Resource | IP | Status

*System Health:*
- Status tiap service: API ✅, Database ✅, Redis ✅, Celery Worker ✅, CEISA Simulator ✅
- Queue depth Celery (jumlah task pending)
- Uptime masing-masing service
- Penggunaan storage (total file upload)

---

## WEBSOCKET EVENTS (Definisi Lengkap)

```typescript
// Server → Client events:

type WSEvent =
  | { type: 'OCR_STARTED';      payload: { document_id: string; filename: string } }
  | { type: 'OCR_PROGRESS';     payload: { document_id: string; progress: number; stage: string } }
  | { type: 'OCR_COMPLETE';     payload: { document_id: string; confidence: number } }
  | { type: 'OCR_FAILED';       payload: { document_id: string; error: string } }
  | { type: 'CEISA_SUBMITTING'; payload: { declaration_id: string; nomor_aju: string } }
  | { type: 'CEISA_RESPONSE';   payload: { declaration_id: string; kode_respon: string; kode_jalur: string; pesan: string } }
  | { type: 'NOTIFICATION';     payload: { id: string; type: 'INFO'|'SUCCESS'|'WARNING'|'ERROR'; title: string; message: string } }
  | { type: 'PING';             payload: { timestamp: number } }

// Client → Server:
  | { type: 'PONG';             payload: { timestamp: number } }
  | { type: 'SUBSCRIBE';        payload: { document_id?: string; declaration_id?: string } }
```

---

## API ENDPOINTS (Daftar Lengkap)

```
AUTH
POST   /api/v1/auth/login              # Login → access token + refresh token cookie
POST   /api/v1/auth/refresh            # Refresh access token menggunakan cookie
POST   /api/v1/auth/logout             # Logout → revoke token
GET    /api/v1/auth/me                 # Info user yang sedang login

DOCUMENTS
POST   /api/v1/documents/upload        # Upload dokumen (multipart form)
GET    /api/v1/documents               # List semua dokumen user (paginated)
GET    /api/v1/documents/{id}          # Detail satu dokumen
DELETE /api/v1/documents/{id}          # Hapus dokumen
GET    /api/v1/documents/{id}/download # Download file asli

OCR
POST   /api/v1/ocr/process/{doc_id}    # Mulai proses OCR (task Celery)
GET    /api/v1/ocr/result/{doc_id}     # Ambil hasil OCR + confidence score
PATCH  /api/v1/ocr/result/{doc_id}     # Update/koreksi field OCR secara manual

DECLARATIONS
POST   /api/v1/declarations/create     # Buat deklarasi baru dari dokumen yang sudah di-OCR
POST   /api/v1/declarations/{id}/validate  # Validasi ke CEISA (pre-submit)
POST   /api/v1/declarations/{id}/submit    # Submit resmi ke CEISA
GET    /api/v1/declarations            # List deklarasi (filter: status, tanggal, jenis)
GET    /api/v1/declarations/{id}       # Detail deklarasi + respons CEISA
GET    /api/v1/declarations/{id}/status # Cek status terbaru dari CEISA

NOTIFICATIONS
GET    /api/v1/notifications           # List notifikasi user (paginated)
PATCH  /api/v1/notifications/{id}/read # Tandai sudah dibaca
POST   /api/v1/notifications/read-all  # Tandai semua sudah dibaca
DELETE /api/v1/notifications/clear     # Hapus semua notifikasi

REPORTS
GET    /api/v1/reports/summary         # Ringkasan statistik (hari ini, minggu, bulan)
GET    /api/v1/reports/trend           # Data trend per hari (untuk chart)
GET    /api/v1/reports/export/csv      # Export laporan CSV

ADMIN (role: ADMIN only)
GET    /api/v1/admin/users             # List semua user
POST   /api/v1/admin/users             # Buat user baru
PATCH  /api/v1/admin/users/{id}        # Update user
DELETE /api/v1/admin/users/{id}        # Nonaktifkan user
GET    /api/v1/admin/audit-logs        # List audit log (filter: user, aksi, tanggal)
GET    /api/v1/admin/system-health     # Status semua service

WEBSOCKET
WS     /ws/{user_id}                   # WebSocket connection per user

CEISA SIMULATOR (port 8001)
POST   /oauth/token                    # OAuth 2.0 client credentials
POST   /openapi/document               # Submit dokumen pabean
POST   /openapi/validate               # Validasi dokumen
GET    /openapi/document/{nomor_aju}/status  # Cek status
GET    /docs                           # Swagger UI simulator
```

---

## SEED DATA (Data Awal Saat Setup)

```python
# Jalankan dengan: make seed
# Script: backend/app/scripts/seed_data.py

Buat user-user berikut:
1. Admin:
   - Email: admin@clearpath-cdp.co.id
   - Password: Admin@CDP2024!
   - Role: ADMIN
   - Nama: Administrator CDP

2. Operator:
   - Email: operator@clearpath-cdp.co.id
   - Password: Operator@CDP2024!
   - Role: OPERATOR
   - Nama: Operator Bea Cukai

3. Viewer:
   - Email: viewer@clearpath-cdp.co.id
   - Password: Viewer@CDP2024!
   - Role: VIEWER
   - Nama: Manajer Logistik

Buat sample documents + OCR results (gunakan file PDF dummy) untuk demo dashboard.
```

---

## README.md (Wajib Berisi)

```markdown
# CLEARPATH CDP
## Customs Linked Engine for Automated Release & Processing
### Cikarang Dry Port (IDJBK) — Automated Customs Declaration via OCR + CEISA 4.0

### Arsitektur (ASCII Diagram)
[Browser] → [Nginx :80/:443]
                ├── /api/* → [FastAPI :8000]
                │               ├── [PostgreSQL :5432]
                │               ├── [Redis :6379]
                │               ├── [Celery Worker] → [OCR Engine]
                │               └── [CEISA Simulator :8001]
                └── /*    → [React Vite :3000]

[Celery Flower :5555] — monitoring task queue
[PgAdmin :5050]       — database management

### Quickstart (3 Perintah)
git clone ... && cd clearpath-cdp
make setup
make build
make up

### Akses Setelah Running
- Dashboard: http://localhost
- API Docs:  http://localhost/api/docs
- Simulator: http://localhost:8001/docs
- PgAdmin:   http://localhost:5050
- Flower:    http://localhost:5555

### Default Login
| Role     | Email                          | Password         |
|----------|--------------------------------|------------------|
| Admin    | admin@clearpath-cdp.co.id      | Admin@CDP2024!   |
| Operator | operator@clearpath-cdp.co.id   | Operator@CDP2024!|
| Viewer   | viewer@clearpath-cdp.co.id     | Viewer@CDP2024!  |
```

---

## INSTRUKSI FINAL UNTUK AI

1. Buat SEMUA file yang disebutkan di struktur folder — tidak boleh ada yang dilewati
2. Setiap class Python WAJIB: docstring lengkap + type hints di semua method
3. Setiap komponen React WAJIB: TypeScript interface untuk semua props dan state
4. TIDAK BOLEH ada komentar placeholder seperti `# TODO` atau `# implement here`
5. OCR pipeline HARUS benar-benar fungsional menggunakan pytesseract + opencv
6. WebSocket HARUS live dan bisa ditest via browser DevTools
7. JWT RS256 HARUS bekerja end-to-end termasuk auto-refresh di frontend
8. CEISA Simulator HARUS mengembalikan respons realistis sesuai format DJBC
9. Semua Docker service HARUS lulus healthcheck sebelum service dependen start
10. Makefile `make setup && make build && make up && make migrate && make seed`
    HARUS bisa dijalankan berurutan tanpa error
11. Field CEISA yang diimplementasikan HARUS sesuai dengan spesifikasi BC 2.0 di atas
12. Kode respons CEISA di simulator HARUS menggunakan kode resmi DJBC (100, 200, 201, 202, 203, 400, 422, 503)

MULAI IMPLEMENTASI SEKARANG. Urutan file yang dibuat:
1. docker-compose.yml
2. Makefile + .env.example + .gitignore
3. nginx/nginx.conf + SSL generation script
4. backend/Dockerfile + requirements.txt
5. backend/app/core/ (semua file)
6. backend/app/models/ (semua file)
7. backend/app/schemas/ (semua file)
8. backend/app/services/ (semua file — prioritas: ocr_service.py, document_parser.py, ceisa_mapper.py)
9. backend/app/repositories/ (semua file)
10. backend/app/api/ (semua file)
11. backend/app/tasks/ (semua file)
12. backend/alembic/ + migration files
13. backend/app/scripts/seed_data.py
14. ceisa-simulator/ (semua file)
15. frontend/ (semua file — prioritas: types, store, services, components, pages)
16. README.md
```
