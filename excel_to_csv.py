import pandas as pd
sheet_names = []
input_file = "data/water_column_total.xlsx"

sheet_names = pd.ExcelFile(input_file).sheet_names

for sheet in sheet_names:
    df = pd.read_excel(
    input_file,
    sheet_name=sheet,
    header=0,          # first row as header (default, but explicit is nice)
    na_values=["ERR"]  # treat 'ERR' as NaN
    )
    df.to_csv(f"data/{sheet}.csv", index=False, float_format="%.3f")