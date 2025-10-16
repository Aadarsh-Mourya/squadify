import pandas as pd
import os
import glob
from datetime import datetime

def transform_and_clean_csv(file_path):
    """
    Transform and clean a single CSV file:
    - Convert player_id to integer
    - Convert player_name to string and trim whitespace
    - Remove any duplicate entries
    
    Args:
        file_path (str): Path to the CSV file
        
    Returns:
        tuple: (success, message, cleaned_df)
    """
    
    try:
        print(f"Processing: {os.path.basename(file_path)}")
        
        # Read the CSV file
        df = pd.read_csv(file_path)
        
        # Check if required columns exist
        if 'player_id' not in df.columns or 'player_name' not in df.columns:
            return False, f"Missing required columns in {file_path}", None
        
        # Store original counts
        original_count = len(df)
        print(f"  Original records: {original_count}")
        
        # Data cleaning and transformation
        # 1. Convert player_id to integer (handle any non-numeric values)
        df['player_id'] = pd.to_numeric(df['player_id'], errors='coerce').astype('Int64')
        
        # 2. Convert player_name to string and trim whitespace
        df['player_name'] = df['player_name'].astype(str).str.strip()
        
        # 3. Remove rows with missing player_id (NaN after conversion)
        df = df.dropna(subset=['player_id'])
        
        # 4. Remove rows with empty player names
        df = df[df['player_name'].str.len() > 0]
        df = df[df['player_name'] != 'nan']
        
        # 5. Remove duplicate entries based on player_id
        df = df.drop_duplicates(subset=['player_id'], keep='first')
        
        # 6. Sort by player_id for better organization
        df = df.sort_values('player_id').reset_index(drop=True)
        
        # Final counts
        final_count = len(df)
        removed_count = original_count - final_count
        
        print(f"  Final records: {final_count}")
        if removed_count > 0:
            print(f"  Removed records: {removed_count} (duplicates/invalid data)")
        
        return True, f"Successfully processed {os.path.basename(file_path)}", df
        
    except Exception as e:
        return False, f"Error processing {file_path}: {str(e)}", None

def backup_original_files(csv_files):
    """
    Create backup copies of original CSV files
    
    Args:
        csv_files (list): List of CSV file paths
    """
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = os.path.join(os.path.dirname(csv_files[0]), f"backup_{timestamp}")
    
    try:
        os.makedirs(backup_dir, exist_ok=True)
        print(f"Creating backup in: {backup_dir}")
        
        for file_path in csv_files:
            filename = os.path.basename(file_path)
            backup_path = os.path.join(backup_dir, filename)
            
            # Copy original file to backup
            df_original = pd.read_csv(file_path)
            df_original.to_csv(backup_path, index=False)
            
        print(f"✅ Backup created for {len(csv_files)} files")
        return True, backup_dir
        
    except Exception as e:
        print(f"❌ Failed to create backup: {e}")
        return False, None

def save_cleaned_file(df, original_path):
    """
    Save the cleaned DataFrame back to the original file
    
    Args:
        df (DataFrame): Cleaned data
        original_path (str): Original file path
        
    Returns:
        bool: Success status
    """
    
    try:
        df.to_csv(original_path, index=False)
        return True
    except Exception as e:
        print(f"❌ Error saving {original_path}: {e}")
        return False

def generate_summary_report(results):
    """
    Generate a summary report of the cleaning process
    
    Args:
        results (list): List of processing results
    """
    
    print("\n" + "="*60)
    print("TRANSFORMATION AND CLEANING SUMMARY REPORT")
    print("="*60)
    
    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]
    
    print(f"Total files processed: {len(results)}")
    print(f"Successfully processed: {len(successful)}")
    print(f"Failed: {len(failed)}")
    
    if successful:
        print(f"\n✅ SUCCESSFULLY PROCESSED FILES:")
        total_original = sum(r['original_count'] for r in successful)
        total_final = sum(r['final_count'] for r in successful)
        total_removed = total_original - total_final
        
        for result in successful:
            print(f"   {result['file']: <20} | Original: {result['original_count']: >3} | Final: {result['final_count']: >3} | Removed: {result['original_count'] - result['final_count']: >2}")
        
        print(f"\n📊 OVERALL STATISTICS:")
        print(f"   Total original records: {total_original}")
        print(f"   Total final records: {total_final}")
        print(f"   Total removed records: {total_removed}")
    
    if failed:
        print(f"\n❌ FAILED FILES:")
        for result in failed:
            print(f"   {result['file']}: {result['message']}")

def main():
    """
    Main function to process all CSV files in the team_wise directory
    """
    
    print("🏏 IPL Team Player Data Transformer & Cleaner")
    print("="*50)
    
    # Get the directory path
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Find all CSV files (excluding backup files)
    csv_pattern = os.path.join(script_dir, "*_players.csv")
    csv_files = glob.glob(csv_pattern)
    
    if not csv_files:
        print("❌ No CSV files found matching pattern '*_players.csv'")
        return
    
    print(f"Found {len(csv_files)} CSV files to process:")
    for file_path in csv_files:
        print(f"  - {os.path.basename(file_path)}")
    
    # Ask for confirmation (auto-confirm for demo)
    print(f"\nThis will:")
    print(f"  1. Create backup copies of original files")
    print(f"  2. Convert player_id to integer type")
    print(f"  3. Trim whitespace from player_name")
    print(f"  4. Remove duplicates and invalid entries")
    print(f"  5. Overwrite original files with cleaned data")
    
    # Auto-confirm for demonstration
    print(f"\nProceeding with transformation automatically...")
    confirm = 'y'
    if confirm not in ['y', 'yes']:
        print("Operation cancelled.")
        return
    
    # Create backup
    backup_success, backup_dir = backup_original_files(csv_files)
    if not backup_success:
        print("❌ Failed to create backup. Aborting operation.")
        return
    
    # Process each file
    results = []
    successful_saves = 0
    
    for file_path in csv_files:
        success, message, cleaned_df = transform_and_clean_csv(file_path)
        
        result = {
            'file': os.path.basename(file_path),
            'success': success,
            'message': message,
            'original_count': 0,
            'final_count': 0
        }
        
        if success and cleaned_df is not None:
            # Get original count from backup
            try:
                original_df = pd.read_csv(file_path)
                result['original_count'] = len(original_df)
                result['final_count'] = len(cleaned_df)
            except:
                result['original_count'] = 0
                result['final_count'] = len(cleaned_df)
            
            # Save cleaned file
            if save_cleaned_file(cleaned_df, file_path):
                successful_saves += 1
                print(f"  ✅ Saved cleaned data")
            else:
                result['success'] = False
                result['message'] = "Failed to save cleaned data"
        
        results.append(result)
        print()  # Empty line for readability
    
    # Generate summary report
    generate_summary_report(results)
    
    print(f"\n🎉 Operation completed!")
    print(f"   Files successfully processed and saved: {successful_saves}/{len(csv_files)}")
    if backup_dir:
        print(f"   Original files backed up to: {os.path.basename(backup_dir)}")

if __name__ == "__main__":
    main()