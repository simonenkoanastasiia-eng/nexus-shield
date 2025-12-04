import pandas as pd
import os
from pathlib import Path

@st.cache_data(ttl=3600)
def load_master_dataset():
    path = Path("app/data/processed/master_dataset.parquet")
    if path.exists():
        return pd.read_parquet(path)
    
    # Автоматичне створення з raw CSV
    st.warning("master_dataset.parquet not found. Building from raw...")
    from utils.merge import build_master
    df = build_master()
    df.to_parquet(path)
    return df