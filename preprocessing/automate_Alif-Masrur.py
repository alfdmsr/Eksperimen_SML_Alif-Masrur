from pathlib import Path
import pandas as pd
from sklearn.preprocessing import StandardScaler


def load_data(raw_path: Path) -> pd.DataFrame:
    """Memuat dataset mentah dari path CSV."""
    return pd.read_csv(raw_path)


def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """Melakukan seluruh tahapan preprocessing otomatis dan mengembalikan DataFrame siap latih."""
    df_clean = df.copy()

    # 1. Hapus data duplikat
    df_clean = df_clean.drop_duplicates().reset_index(drop=True)

    # 2. Tangani missing values
    df_clean = df_clean.dropna(subset=["Machine failure"])
    for col in df_clean.columns:
        if df_clean[col].isnull().sum() > 0:
            if pd.api.types.is_numeric_dtype(df_clean[col]):
                df_clean[col] = df_clean[col].fillna(df_clean[col].median())
            else:
                df_clean[col] = df_clean[col].fillna(df_clean[col].mode()[0])

    # 3. Hapus kolom identifier & kolom data leakage
    drop_cols = ["UDI", "Product ID", "TWF", "HDF", "PWF", "OSF", "RNF"]
    df_clean = df_clean.drop(columns=[c for c in drop_cols if c in df_clean.columns])

    # 4. Rapikan nama kolom menjadi snake_case
    rename_map = {
        "Type": "type",
        "Air temperature [K]": "air_temperature",
        "Process temperature [K]": "process_temperature",
        "Rotational speed [rpm]": "rotational_speed",
        "Torque [Nm]": "torque",
        "Tool wear [min]": "tool_wear",
        "Machine failure": "machine_failure",
    }
    df_clean = df_clean.rename(columns=rename_map)

    # 5. Feature Engineering berbasis domain fisika mesin
    df_clean["temp_diff"] = df_clean["process_temperature"] - df_clean["air_temperature"]
    df_clean["power"] = df_clean["torque"] * df_clean["rotational_speed"]

    # 6. Encoding fitur kategorikal 'type' (Ordinal: L=0, M=1, H=2)
    type_mapping = {"L": 0, "M": 1, "H": 2}
    df_clean["type"] = df_clean["type"].map(type_mapping)

    # 7. Standarisasi fitur numerik kontinu
    numeric_features = [
        "air_temperature",
        "process_temperature",
        "rotational_speed",
        "torque",
        "tool_wear",
        "temp_diff",
        "power",
    ]
    scaler = StandardScaler()
    df_clean[numeric_features] = scaler.fit_transform(df_clean[numeric_features])

    # Urutkan kolom agar target berada paling akhir
    feature_order = ["type"] + numeric_features + ["machine_failure"]
    df_clean = df_clean[feature_order]

    return df_clean


def save_data(df: pd.DataFrame, output_path: Path) -> None:
    """Menyimpan dataset hasil preprocessing ke file CSV."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)


def run_preprocessing(raw_path: Path, output_path: Path) -> pd.DataFrame:
    """Menjalankan pipeline preprocessing lengkap dari load hingga simpan."""
    df_raw = load_data(raw_path)
    df_processed = preprocess_data(df_raw)
    save_data(df_processed, output_path)
    return df_processed


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent
    raw_file = base_dir.parent / "ai4i2020_raw" / "ai4i2020.csv"
    output_file = base_dir / "ai4i2020_preprocessing" / "ai4i2020_preprocessed.csv"

    result = run_preprocessing(raw_file, output_file)
    print(f"Preprocessing selesai! Shape: {result.shape}")
    print(f"Disimpan di: {output_file}")
