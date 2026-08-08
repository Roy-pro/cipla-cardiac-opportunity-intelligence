import pandas as pd
import os
import glob

# ---------------------------------------------------------
# 1. FIND THE EXCEL FILE
# ---------------------------------------------------------

files = glob.glob("data/*.xlsx") + glob.glob("data/*.xls")

print("\nExcel files found:")

for f in files:
    print(" -", f)

if not files:
    raise FileNotFoundError(
        "No Excel file found inside the data folder."
    )

file_path = files[0]

print("\nUsing file:")
print(file_path)


# ---------------------------------------------------------
# 2. LOAD EXCEL
# ---------------------------------------------------------

excel_file = pd.ExcelFile(file_path)

print("\nSheets available:")

for sheet in excel_file.sheet_names:
    print(" -", sheet)


# ---------------------------------------------------------
# 3. LOAD FIRST SHEET
# ---------------------------------------------------------

df = pd.read_excel(
    file_path,
    sheet_name="Cardiac"
)

print("\nDataset shape:")
print(df.shape)


# ---------------------------------------------------------
# 4. COLUMN NAMES
# ---------------------------------------------------------

print("\nColumn names:")

for i, col in enumerate(df.columns):
    print(i, ":", col)


# ---------------------------------------------------------
# 5. FIRST 5 ROWS
# ---------------------------------------------------------

print("\nFirst 5 rows:")
print(df.head())


# ---------------------------------------------------------
# 6. MISSING VALUES
# ---------------------------------------------------------

print("\nMissing values:")

print(
    df.isnull()
      .sum()
      .sort_values(ascending=False)
      .head(20)
)


# ---------------------------------------------------------
# 7. SAVE AUDIT
# ---------------------------------------------------------

os.makedirs("outputs", exist_ok=True)

with open(
    "outputs/data_audit.txt",
    "w",
    encoding="utf-8"
) as f:

    f.write("DATASET AUDIT\n")
    f.write("=" * 60 + "\n\n")

    f.write(f"File: {file_path}\n")
    f.write(f"Rows: {df.shape[0]}\n")
    f.write(f"Columns: {df.shape[1]}\n\n")

    f.write("SHEETS\n")
    f.write("-" * 60 + "\n")

    for sheet in excel_file.sheet_names:
        f.write(str(sheet) + "\n")

    f.write("\nCOLUMNS\n")
    f.write("-" * 60 + "\n")

    for i, col in enumerate(df.columns):
        f.write(f"{i}: {col}\n")

    f.write("\nMISSING VALUES\n")
    f.write("-" * 60 + "\n")

    f.write(
        df.isnull()
          .sum()
          .sort_values(ascending=False)
          .to_string()
    )


print("\n--------------------------------")
print("AUDIT COMPLETE")
print("--------------------------------")
print("Saved to outputs/data_audit.txt")