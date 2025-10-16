import pandas as pd
import os
import numpy as np

def strip_csv_whitespace(input_file, output_file=None):
    """
    Strip whitespace from all columns in a CSV file and save to a new file.
    
    Args:
        input_file (str): Path to the input CSV file
        output_file (str, optional): Path to the output CSV file. If not provided,
                                    will append '_cleaned' to the input filename.
    """
    # Create default output filename if not specified
    if output_file is None:
        base_name = os.path.splitext(input_file)[0]
        output_file = f"{base_name}_cleaned.csv"
    
    # Read the CSV file
    print(f"Reading {input_file}...")
    df = pd.read_csv(input_file)
    
    # Get initial shape
    initial_rows, initial_cols = df.shape
    print(f"Initial dataframe shape: {initial_rows} rows, {initial_cols} columns")
    
    # strip the columns names
    df.columns = df.columns.str.strip()

#     # change the format of date to yyyy-mm-dd
#     df['match_date'] = pd.to_datetime(df['match_date'], dayfirst=True, errors='raise').dt.strftime('%Y-%m-%d')

#    # change name of out column to runs_batting_out
#     df.rename(columns={'out': 'runs_batting_out'}, inplace=True)

    # Strip whitespace from string columns
    for col in df.columns:
        if df[col].dtype == 'object':  # Only process string/object columns
            df[col] = df[col].str.strip() if pd.notna(df[col]).all() else df[col].apply(
                lambda x: x.strip() if isinstance(x, str) else x
            )
    
    # set nan to null
    df.replace(["nan", " ", "", "TDNB", "TDNF", "sub", "absent", "  ", "   "], np.nan, inplace=True)

    # # change every empty string to null or space in minutes batted column to null
    # df['minutes_batted'] = df['minutes_batted'].replace(["", " ", "  ", "   "], np.nan)

    # # change match id column datatype to int64
    # df['match_id'] = pd.to_numeric(df['match_id'], errors='raise').astype('Int64')

    # # Check and remove duplicate rows
    # duplicate_count = df.duplicated().sum()
    # if duplicate_count > 0:
    #     print(f"Found {duplicate_count} duplicate rows. Removing them...")
    #     df = df.drop_duplicates()
    #     print(f"After removing duplicates: {df.shape[0]} rows")

    # there are two match_lost

    # Save to new file
    df.to_csv(output_file, index=False)
    print(f"Cleaned data saved to {output_file}")
    
    return output_file

def main():
    csv_file = "ipl_player_profiles_2024-2025.csv"
    strip_csv_whitespace(csv_file)

if __name__ == "__main__":
    main()