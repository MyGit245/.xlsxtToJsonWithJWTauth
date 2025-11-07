import pandas as pd
import io

def clean_excel(file_bytes: bytes):
    """Auto-detect header row and clean Excel data"""
    excel_data = pd.ExcelFile(io.BytesIO(file_bytes))
    df = excel_data.parse(excel_data.sheet_names[0])

    header_row = None
    for i, row in df.iterrows():
        if any(str(cell).strip().lower() == "sl no" for cell in row.values):
            header_row = i
            break

    if header_row is not None:
        df.columns = df.iloc[header_row]
        df = df.drop(index=list(range(header_row + 1))).reset_index(drop=True)
    else:
        raise ValueError("Could not detect header row automatically.")

    df = df.dropna(axis=1, how='all')
    return df
