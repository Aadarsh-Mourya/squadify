import pandas as pd

df = pd.read_csv('ipl_player_profiles_2024-2025_updated2.csv')

print(f"Original: {df['current_team'].dtype}")
df['current_team'] = df['current_team'].astype('Int64')
print(f"After conversion: {df['current_team'].dtype}")

# Save as parquet to preserve data types
df.to_csv('ipl_player_profiles_2024-2025_updated2.csv', index=False)