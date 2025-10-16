from sqlalchemy.orm import Session
from services.fetchDataService import fetch_team_data
from ml.predictor import predict_team


def auto_create_team(match_id: int, team_id: int, opposition_id: int, db: Session):
    """
    Service function to auto-generate fantasy team for a given match.
    - Collects player IDs from both teams
    - Passes to predictor for ML-based team creation
    """
    team_a_players = fetch_team_data(team_id, db)
    team_b_players = fetch_team_data(opposition_id, db)

    # Extract only player IDs from meta
    team_a_ids = [p["player_id"] for p in team_a_players["players"]]
    team_b_ids = [p["player_id"] for p in team_b_players["players"]]

    all_player_ids = team_a_ids + team_b_ids

    # Call ML predictor (handles fetching stats, predicting points, selecting best XI)
    best_team = predict_team(all_player_ids, db)

    return best_team