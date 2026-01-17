import pandas as pd
import glob
import os

# Folder where merging.py itself is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# CSVs are in the SAME folder
input_dir = BASE_DIR
output_file = os.path.join(BASE_DIR, "biometric_all.csv")

csv_files = glob.glob(os.path.join(input_dir, "*.csv"))

print("CSV files found:")
for f in csv_files:
    print(" -", os.path.basename(f))

if not csv_files:
    raise RuntimeError("No CSV files found in the folder")

df_list = []
for file in csv_files:
    print(f"Reading {file}")
    df = pd.read_csv(file)
    df_list.append(df)

final_df = pd.concat(df_list, ignore_index=True)
final_df.to_csv(output_file, index=False)

print("✅ All CSV files merged successfully")
print("Total rows:", len(final_df))
