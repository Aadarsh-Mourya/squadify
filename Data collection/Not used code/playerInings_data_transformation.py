import pandas as pd
import numpy as np

def merge_cricket_stats():
    """
    Merge batting, bowling, and fielding cricket statistics by player_id, team, opposition and match date
    Each row will represent a player's complete performance (batting + bowling + fielding) in a single match
    """
    
    # Load the CSV files
    print("Loading CSV files...")
    batting = pd.read_csv('all_cricinfo_batting_stats.csv')
    bowling = pd.read_csv('all_cricinfo_bowling_stats.csv')
    fielding = pd.read_csv('all_cricinfo_fielding_stats.csv')
    
    print(f"Batting records: {len(batting)}")
    print(f"Bowling records: {len(bowling)}")
    print(f"Fielding records: {len(fielding)}")
    
    # Convert Start Date to datetime for proper matching
    for df in [batting, bowling, fielding]:
        df['Start Date'] = pd.to_datetime(df['Start Date'], format='%d %b %Y')
    
    # Create unique match identifier columns
    for df in [batting, bowling, fielding]:
        df['match_key'] = df['player_id'].astype(str) + '_' + df['Team'].astype(str) + '_' + df['Opposition'].astype(str) + '_' + df['Start Date'].dt.strftime('%Y-%m-%d')
    
    # Define merge keys - these should uniquely identify a player's performance in a specific match
    merge_keys = ['player_id', 'Team', 'Opposition', 'Start Date', 'Ground', 'match_key']
    
    print("\nAnalyzing data overlap...")
    
    # Check common match keys
    batting_matches = set(batting['match_key'])
    bowling_matches = set(bowling['match_key'])
    fielding_matches = set(fielding['match_key'])
    
    print(f"Unique matches in batting: {len(batting_matches)}")
    print(f"Unique matches in bowling: {len(bowling_matches)}")
    print(f"Unique matches in fielding: {len(fielding_matches)}")
    
    all_matches = batting_matches.union(bowling_matches).union(fielding_matches)
    print(f"Total unique matches across all files: {len(all_matches)}")
    
    # Prepare dataframes for merging
    print("\nPreparing data for merge...")
    
    # Select and rename batting columns
    batting_cols = ['player_id', 'Player', 'Team_id', 'Team', 'Opposition', 'Ground_id', 'Ground', 
                   'Start Date', 'Inns', 'match_key', 'player_link', 'team_link', 'ground_link']
    batting_stats = ['Runs', 'Mins', 'Balls_Faced', '4s', '6s', 'SR']
    
    batting_merge = batting[batting_cols + batting_stats].copy()
    batting_merge = batting_merge.rename(columns={
        'Runs': 'Batting_Runs',
        'Mins': 'Batting_Mins', 
        'Balls_Faced': 'Batting_Balls_Faced',
        '4s': 'Batting_4s',
        '6s': 'Batting_6s', 
        'SR': 'Batting_SR',
        'Inns': 'Batting_Inns'
    })
    
    # Select and rename bowling columns
    bowling_stats = ['Balls', 'Overs', 'Mdns', 'Runs', 'Wkts', 'Econ', 'Inns']
    bowling_merge = bowling[merge_keys + bowling_stats].copy()
    bowling_merge = bowling_merge.rename(columns={
        'Balls': 'Bowling_Balls',
        'Overs': 'Bowling_Overs',
        'Mdns': 'Bowling_Mdns', 
        'Runs': 'Bowling_Runs',
        'Wkts': 'Bowling_Wkts',
        'Econ': 'Bowling_Econ',
        'Inns': 'Bowling_Inns'
    })
    
    # Select and rename fielding columns  
    fielding_stats = ['Dis', 'Ct', 'St', 'Ct Wk', 'Ct Fi', 'Inns']
    fielding_merge = fielding[merge_keys + fielding_stats].copy()
    fielding_merge = fielding_merge.rename(columns={
        'Dis': 'Fielding_Dis',
        'Ct': 'Fielding_Ct',
        'St': 'Fielding_St',
        'Ct Wk': 'Fielding_Ct_Wk', 
        'Ct Fi': 'Fielding_Ct_Fi',
        'Inns': 'Fielding_Inns'
    })
    
    print("\nMerging batting and bowling data...")
    # Merge batting and bowling
    merged = pd.merge(
        batting_merge, 
        bowling_merge,
        on=merge_keys,
        how='outer'
    )
    
    print(f"After batting-bowling merge: {len(merged)} records")
    
    print("Merging with fielding data...")
    # Merge with fielding
    final_merged = pd.merge(
        merged,
        fielding_merge, 
        on=merge_keys,
        how='outer'
    )
    
    print(f"Final merged records: {len(final_merged)}")
    
    # Sort by player_id and date
    final_merged = final_merged.sort_values(['player_id', 'Start Date']).reset_index(drop=True)
    
    # Reorder columns for better readability
    column_order = [
        'player_id', 'Player', 'Team_id', 'Team', 'Opposition', 
        'Ground_id', 'Ground', 'Start Date',
        'Batting_Inns', 'Batting_Runs', 'Batting_Mins', 'Batting_Balls_Faced', 
        'Batting_4s', 'Batting_6s', 'Batting_SR',
        'Bowling_Inns', 'Bowling_Balls', 'Bowling_Overs', 'Bowling_Mdns', 
        'Bowling_Runs', 'Bowling_Wkts', 'Bowling_Econ',
        'Fielding_Inns', 'Fielding_Dis', 'Fielding_Ct', 'Fielding_St', 
        'Fielding_Ct_Wk', 'Fielding_Ct_Fi',
        'match_key', 'player_link', 'team_link', 'ground_link'
    ]
    
    final_merged = final_merged[column_order]
    
    # Save the merged data
    output_filename = 'merged_player_match_stats.csv'
    final_merged.to_csv(output_filename, index=False)
    
    print(f"\nMerged data saved to: {output_filename}")
    print(f"Total columns in merged data: {len(final_merged.columns)}")
    print(f"Total records in merged data: {len(final_merged)}")
    
    # Display summary statistics
    print("\n=== MERGE SUMMARY ===")
    
    # Count different types of player performances
    has_batting = final_merged['Batting_Runs'].notna()
    has_bowling = final_merged['Bowling_Balls'].notna() 
    has_fielding = final_merged['Fielding_Dis'].notna()
    
    print(f"Matches with batting data: {has_batting.sum()}")
    print(f"Matches with bowling data: {has_bowling.sum()}")
    print(f"Matches with fielding data: {has_fielding.sum()}")
    print(f"Matches with all three types: {(has_batting & has_bowling & has_fielding).sum()}")
    print(f"Matches with batting + bowling: {(has_batting & has_bowling).sum()}")
    print(f"Matches with batting + fielding: {(has_batting & has_fielding).sum()}")
    print(f"Matches with bowling + fielding: {(has_bowling & has_fielding).sum()}")
    
    # Show sample data for specific player
    print(f"\n=== SAMPLE DATA FOR PLAYER 290629 ===")
    sample_player = final_merged[final_merged['player_id'] == 290629]
    if len(sample_player) > 0:
        print(f"Found {len(sample_player)} matches for player 290629 (P Amarnath)")
        print(sample_player[['Player', 'Team', 'Opposition', 'Start Date', 'Batting_Runs', 'Bowling_Runs', 'Fielding_Dis']].head())
    else:
        print("No data found for player 290629")
    
    # Show first few rows of final data
    print(f"\n=== FIRST 5 ROWS OF MERGED DATA ===")
    display_cols = ['player_id', 'Player', 'Team', 'Opposition', 'Start Date', 
                   'Batting_Runs', 'Bowling_Runs', 'Fielding_Dis']
    print(final_merged[display_cols].head())
    
    return final_merged

def analyze_data_quality():
    """
    Additional function to analyze the quality of the merge
    """
    print("\n=== DATA QUALITY ANALYSIS ===")
    
    # Load original files to check for duplicates
    batting = pd.read_csv('all_cricinfo_batting_stats.csv')
    bowling = pd.read_csv('all_cricinfo_bowling_stats.csv') 
    fielding = pd.read_csv('all_cricinfo_fielding_stats.csv')
    
    for name, df in [('Batting', batting), ('Bowling', bowling), ('Fielding', fielding)]:
        # Check for duplicate player-match combinations
        df['match_id'] = df['player_id'].astype(str) + '_' + df['Team'].astype(str) + '_' + df['Opposition'].astype(str) + '_' + df['Start Date'].astype(str)
        duplicates = df.duplicated(subset=['match_id']).sum()
        print(f"{name}: {duplicates} duplicate player-match combinations")
        
        if duplicates > 0:
            print(f"  Duplicate examples in {name}:")
            print(df[df.duplicated(subset=['match_id'], keep=False)][['player_id', 'Player', 'Team', 'Opposition', 'Start Date']].head(3))

if __name__ == "__main__":
    try:
        # Run the merge
        merged_data = merge_cricket_stats()
        print("\n✅ Merge completed successfully!")
        
        # Run data quality analysis
        analyze_data_quality()
        
    except Exception as e:
        print(f"❌ Error during merge: {e}")
        import traceback
        traceback.print_exc()