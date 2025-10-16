import pandas as pd
import json

# Load your config
with open("fantasy_points_config.json") as f:
    config = json.load(f)

# Load your CSV
df = pd.read_csv("playerInningStat_merged.csv")
# Clean column names
df.columns = df.columns.str.strip()

# Convert numeric columns
int_cols = [
    "runs_batting", "balls_faced", "fours", "sixes",
    "maidens", "wickets_taken", "catches_taken",
    "stumpings_made", "runs_conceded"
]

float_cols = [
    "strike_rate_batting",
    "overs_bowled",
    "economy_rate"
]

for col in int_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='raise').fillna(0).astype('int64')

for col in float_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='raise').fillna(0).astype('float64')

# Convert 'out' to bool 
if 'out' in df.columns:
    df['out'] = df['out'].astype(bool) # corrections

print(df.dtypes)

# === Helper ===
def safe_get(row, col):
    return row[col] if col in row else 0

# === Calculate fantasy points for each row ===
def calculate_fantasy_points(row, config):
    total_points = 0

    ### Batting: direct points ###
    for rule in config["batting"]["direct"]:
        col = rule["column"]
        if col in row:
            total_points += safe_get(row, col) * rule["points_per_unit"]

    ### Batting: milestones ###
    milestones = config["batting"]["milestones"]
    runs = safe_get(row, milestones[0]["column"])
    milestone_points = 0

    for milestone in milestones:
        min_ = milestone["min"]
        max_ = milestone["max"]
        if max_ is None:
            if runs >= min_:
                milestone_points = milestone["points"]
                break  # stop at highest milestone
        else:
            if min_ <= runs <= max_:
                milestone_points = milestone["points"]
                break

    if config["batting"]["special_rules"]["century_overrides_lower_bonuses"]:
        total_points += milestone_points
    else:
        total_points += milestone_points

    ### Batting: strike rate ###
    sr_config = config["batting"]["strike_rate"]
    if safe_get(row, sr_config["column_balls"]) >= sr_config["min_balls"]:
        sr = safe_get(row, sr_config["column_sr"])
        for r in sr_config["ranges"]:
            min_sr = r["min"] if r["min"] is not None else float("-inf")
            max_sr = r["max"] if r["max"] is not None else float("inf")
            if min_sr <= sr <= max_sr:
                total_points += r["points"]
                break

    ### Batting: duck ###
    duck_cfg = config["batting"]["duck"]
    runs = safe_get(row, duck_cfg["column_runs"])
    out = safe_get(row, duck_cfg["column_out"])
    if runs == duck_cfg["condition_runs"] and out == True:
        total_points += duck_cfg["points"]

    ### Bowling: direct points ###
    for rule in config["bowling"]["direct"]:
        col = rule["column"]
        if col in row:
            total_points += safe_get(row, col) * rule["points_per_unit"]

    ### Bowling: wicket bonuses ###
    w_col = config["bowling"]["wicket_bonuses"][0]["column"]
    wickets = safe_get(row, w_col)
    wicket_bonus_points = []
    for bonus in config["bowling"]["wicket_bonuses"]:
        min_ = bonus["min"]
        max_ = bonus["max"]
        if max_ is None:
            if wickets >= min_:
                wicket_bonus_points.append(bonus["points"])
        else:
            if min_ <= wickets <= max_:
                wicket_bonus_points.append(bonus["points"])

    if config["bowling"]["special_rules"]["wicket_bonus_highest_only"]:
        if wicket_bonus_points:
            total_points += max(wicket_bonus_points)
    else:
        total_points += sum(wicket_bonus_points)

    ### Bowling: economy rate ###
    econ_cfg = config["bowling"]["economy_rate"]
    overs = safe_get(row, econ_cfg["columns"]["overs_bowled"])
    econ = safe_get(row, econ_cfg["columns"]["economy_rate"])
    if overs >= econ_cfg["min_overs"]:
        for r in econ_cfg["ranges"]:
            min_ = r["min"] if r["min"] is not None else float("-inf")
            max_ = r["max"] if r["max"] is not None else float("inf")
            if min_ <= econ <= max_:
                total_points += r["points"]
                break

    ### Fielding: direct ###
    for rule in config["fielding"]["direct"]:
        col = rule["column"]
        if col in row:
            total_points += safe_get(row, col) * rule["points_per_unit"]

    ### Fielding: catch bonus ###
    catch_cfg = config["fielding"]["catch_bonus"]
    catches = safe_get(row, catch_cfg["column"])
    if catches >= catch_cfg["min_catches"]:
        total_points += catch_cfg["points"]

    return total_points

# === Apply for each row ===
df["fantasy_points"] = df.apply(lambda row: calculate_fantasy_points(row, config), axis=1)

# === Save to new CSV ===
df.to_csv("playerInningStat_with_fantasy.csv", index=False)

print("✅ Fantasy points calculated and saved in 'playerInningStat_with_fantasy.csv'")
