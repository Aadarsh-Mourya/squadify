import pandas as pd
import os
import glob

def update_current_team():
    """
    Update the current_team column in ipl_player_profiles_2024-2025_cleaned.csv
    based on player_id found in team-specific CSV files.
    """
    
    # Path to the main player profiles CSV
    main_csv_path = 'ipl_player_profiles_2024-2025_cleaned.csv'
    
    # Read the main CSV file
    print("Reading main player profiles CSV...")
    df_main = pd.read_csv(main_csv_path)
    
    # Get all team CSV files (files with numeric names)
    team_files = glob.glob('*.csv')
    team_files = [f for f in team_files if f != main_csv_path and f.replace('.csv', '').isdigit()]
    
    print(f"Found {len(team_files)} team CSV files: {team_files}")
    
    # Dictionary to store player_id to team_id mapping
    player_to_team = {}
    
    # Process each team file
    for team_file in team_files:
        team_id = int(team_file.replace('.csv', ''))  # Convert to integer
        print(f"Processing team {team_id}...")
        
        try:
            # Read team CSV
            df_team = pd.read_csv(team_file)
            
            # Check if player_id column exists
            if 'player_id' not in df_team.columns:
                print(f"Warning: 'player_id' column not found in {team_file}")
                continue
            
            # Map each player_id to this team_id (as integer)
            for player_id in df_team['player_id']:
                player_to_team[player_id] = team_id
                
        except Exception as e:
            print(f"Error processing {team_file}: {e}")
            continue
    
    print(f"Total players mapped to teams: {len(player_to_team)}")
    
    # Update the current_team column in main dataframe
    updated_count = 0
    for index, row in df_main.iterrows():
        player_id = row['player_id']
        if player_id in player_to_team:
            # Update with integer team_id, preserving original data type
            df_main.at[index, 'current_team'] = int(player_to_team[player_id])
            updated_count += 1
    
    print(f"Updated current_team for {updated_count} players")
    
    # Save the updated dataframe
    output_file = 'ipl_player_profiles_2024-2025_updated.csv'
    df_main.to_csv(output_file, index=False)
    print(f"Updated data saved to: {output_file}")
    
    # Also update the original file
    df_main.to_csv(main_csv_path, index=False)
    print(f"Original file {main_csv_path} also updated")
    
    # Display summary
    print("\nSummary:")
    print(f"Total players in main CSV: {len(df_main)}")
    print(f"Players with updated team info: {updated_count}")
    print(f"Players without team info: {len(df_main) - updated_count}")
    
    # Show current_team distribution
    team_counts = df_main['current_team'].value_counts()
    print("\nCurrent team distribution:")
    print(team_counts)
    
    # Show some sample updated records
    updated_players = df_main[df_main['current_team'].notna()]
    if len(updated_players) > 0:
        print("\nSample updated players:")
        print(updated_players[['player_id', 'player_name', 'current_team']].head(10))
    
    return df_main

if __name__ == "__main__":
    # Run the update function
    updated_df = update_current_team()
