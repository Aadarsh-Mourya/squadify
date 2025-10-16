import pandas as pd

# Load CSVs and normalize column names
old_df = pd.read_csv("ipl_player_profiles_2024-2025.csv")
old_df.columns = old_df.columns.str.strip()

new_df = pd.read_csv("ESPN_player_name_id.csv")
new_df.columns = new_df.columns.str.strip()

# Find new players (ids not already in old file) and make a copy
new_players = new_df[~new_df["player_id"].isin(old_df["player_id"])].copy()

# Start fresh: build a DataFrame with all old_df columns
merged_new_players = pd.DataFrame(columns=old_df.columns)

# Copy over player_id and player_name
merged_new_players["player_id"] = new_players["player_id"].values
merged_new_players["player_name"] = new_players["player_name"].values

# Append new players to old dataframe
updated_df = pd.concat([old_df, merged_new_players], ignore_index=True)

# Save updated CSV
updated_df.to_csv("ipl_player_profiles_2024-2025.csv", index=False)

print(f"✅ Added {len(merged_new_players)} new players successfully.")
