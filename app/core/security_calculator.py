import numpy as np
import pandas as pd

def calculate_gsi(df: pd.DataFrame) -> pd.Series:
    df = df.copy()
    df['TerrorismDeaths_log'] = np.log1p(df['TerrorismDeaths'])
    df['ConflictDeaths_log'] = np.log1p(df['ConflictDeaths'])
    df['IDP_log'] = np.log1p(df['InternalDisplacement_Total'])
    
    score = (
        df['MilitaryExp_GDP'].fillna(0) * 8 +
        df['HomicideRate'].fillna(0) * 3 +
        df['TerrorismDeaths_log'] * 12 +
        df['ConflictDeaths_log'] * 20 +
        df['IDP_log'] * 0.00008 +
        (df['Governance1'].fillna(0) * -15).clip(lower=-30)
    )
    return score.clip(0, 100).round(2)