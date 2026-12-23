# Predictive Maintenance — Eksplorasi Data & Pipeline Preprocessing Otomatis

Repositori ini berisi proses *Exploratory Data Analysis (EDA)*, rekayasa fitur berbasis fisika, serta pipeline *data preprocessing* otomatis menggunakan Python dan GitHub Actions untuk dataset telemetri sensor **AI4I 2020 Predictive Maintenance**.

---

## Latar Belakang & Permasalahan

Data sensor mesin industri mentah mengandung kolom identifier yang tidak relevan, indikator label turunan yang berpotensi menimbulkan *target leakage*, skala fitur yang sangat berbeda antar sensor (suhu dalam Kelvin, kecepatan rotasi dalam rpm, torsi dalam Nm), serta ketimpangan kelas ekstrem (`96,61%` Normal vs `3,39%` Gagal).

Pipeline di repositori ini memastikan setiap pembaruan data mentah dibersihkan, direkayasa, dan distandarisasi secara konsisten serta otomatis agar selalu siap digunakan untuk pelatihan model *machine learning*.

---

## Ringkasan Pipeline Preprocessing

Tahapan yang dijalankan pada notebook eksperimen (`Eksperimen_Alif-Masrur.ipynb`) dan dikonversi 1-ke-1 ke modul otomatis (`automate_Alif-Masrur.py`):

1. **Pembersihan Dasar:** Menghapus baris duplikat dan menangani *missing values* (drop baris tanpa target; imputasi median untuk numerik dan modus untuk kategorikal).
2. **Pencegahan *Data Leakage*:** Menghapus kolom `UDI`, `Product ID`, serta 5 indikator sub-kegagalan (`TWF`, `HDF`, `PWF`, `OSF`, `RNF`).
3. **Standardisasi Nama Kolom:** Merapikan seluruh nama kolom ke format `snake_case` tanpa karakter kurung siku (`[` `]`).
4. **Rekayasa Fitur Domain:**
   - `temp_diff = process_temperature - air_temperature`
   - `power = torque * rotational_speed`
5. **Encoding Kategorikal:** *Ordinal encoding* pada kolom kualitas produk `type` (`L → 0`, `M → 1`, `H → 2`).
6. **Standarisasi Fitur:** Menerapkan `StandardScaler` pada 7 fitur numerik kontinu (`air_temperature`, `process_temperature`, `rotational_speed`, `torque`, `tool_wear`, `temp_diff`, `power`).
7. **Output:** Menyimpan dataset siap latih (`10.000 x 9`) ke `preprocessing/ai4i2020_preprocessing/ai4i2020_preprocessed.csv`.

---

## Struktur Repositori

```text
Eksperimen_SML_Alif-Masrur/
├── .github/
│   └── workflows/
│       └── preprocessing.yml                        # Workflow CI preprocessing otomatis
├── ai4i2020_raw/
│   └── ai4i2020.csv                                 # Dataset sensor mentah (10.000 x 14)
└── preprocessing/
    ├── Eksperimen_Alif-Masrur.ipynb                 # Notebook EDA & eksperimen preprocessing
    ├── automate_Alif-Masrur.py                      # Script modular preprocessing otomatis
    └── ai4i2020_preprocessing/
        └── ai4i2020_preprocessed.csv                # Output dataset siap latih (10.000 x 9)
```

---

## Otomatisasi CI (GitHub Actions)

Workflow [`.github/workflows/preprocessing.yml`](.github/workflows/preprocessing.yml) berjalan otomatis pada runner `ubuntu-24.04` (Python `3.12.7`) setiap kali ada `push` ke branch `main` atau pemicu manual (`workflow_dispatch`):
1. Checkout repositori & setup Python `3.12.7`.
2. Instalasi dependensi (`pandas`, `numpy`, `scikit-learn`).
3. Eksekusi `python preprocessing/automate_Alif-Masrur.py`.
4. Mengunggah hasil dataset sebagai GitHub Actions Artifact (`ai4i2020_preprocessed-dataset`) dan melakukan *auto-commit* jika terdapat pembaruan dataset.

---

## Cara Menjalankan Secara Lokal (Linux & Windows)

### Prasyarat
- Python `3.12.7` (disarankan via [`uv`](https://docs.astral.sh/uv/) atau virtual environment bawaan)
- Git

### 1. Clone Repositori
```bash
git clone https://github.com/alfdmsr/Eksperimen_SML_Alif-Masrur.git
cd Eksperimen_SML_Alif-Masrur
```

### 2. Setup Environment & Install Dependensi

#### Linux (Bash / Zsh)
```bash
uv venv --python 3.12.7 .venv
source .venv/bin/activate
uv pip install pandas numpy scikit-learn matplotlib seaborn jupyter
```

#### Windows (PowerShell)
```powershell
uv venv --python 3.12.7 .venv
.venv\Scripts\Activate.ps1
uv pip install pandas numpy scikit-learn matplotlib seaborn jupyter
```
*(Jika PowerShell memblokir aktivasi script, jalankan sekali: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`.)*

### 3. Jalankan Script Preprocessing Otomatis
Berlaku sama di **Linux & Windows**:
```bash
python preprocessing/automate_Alif-Masrur.py
```
Output yang diharapkan:
```text
Preprocessing selesai! Shape: (10000, 9)
Disimpan di: .../preprocessing/ai4i2020_preprocessing/ai4i2020_preprocessed.csv
```

### 4. (Opsional) Membuka Notebook Eksperimen & EDA
```bash
jupyter notebook preprocessing/Eksperimen_Alif-Masrur.ipynb
```

---

## Repositori Terkait
- **Pipeline CI/CD Training & Docker Hub:** https://github.com/alfdmsr/Workflow-CI_Alif-Masrur
- **Docker Hub Model Image:** https://hub.docker.com/r/alfdmsr/predictive-maintenance
