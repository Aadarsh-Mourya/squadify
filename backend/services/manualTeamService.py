from fastapi import HTTPException
from sqlalchemy.orm import Session
from models.models import UpcomingMatches
from services.fetchDataService import fetch_team_data
from ml.predictor import predict_player_points
from schemas.manualTeamSchema import ManualTeamResponse
import random

def process_manual_team(match_id: int, selection, db: Session) -> ManualTeamResponse:
    """
    Handles all logic for manual team creation.
    """

    # Fetch match
    match = db.query(UpcomingMatches).filter(UpcomingMatches.match_id == match_id).first()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    # Get all 22 players
    team_a_players = fetch_team_data(match.team_id, db)["players"]
    team_b_players = fetch_team_data(match.opposition_id, db)["players"]
    all_players = team_a_players + team_b_players
   
    player_ids = selection.WK + selection.BAT + selection.AR + selection.BOWL
    # Validate team size
    if len(player_ids) != 11:
        raise HTTPException(status_code=400, detail="Exactly 11 players required")
    # Predict fantasy points
    selected_predictions = placeholder_function(player_ids) # replace with actual ML call

    # Map player_id to prediction for easy access, add name, team, role
    pred_dict = {p["player_id"]: p for p in selected_predictions}
    if not all(pid in pred_dict for pid in player_ids):
        raise HTTPException(status_code=400, detail="Invalid player IDs")
    

    # Build selected players
    selected = []
    total_score = 0
    for pid in player_ids:
        pdata = pred_dict[pid]
        score = pdata["predicted_points"]

        if pid == selection.captain_id:
            score *= 2
        elif pid == selection.vice_captain_id:
            score *= 1.5
        # Add predicted points and name, team, role of player.
        pdata.update({
            "player_name": all_players["name"],
            "team": all_players[pid]["team"],
            "role": all_players[pid]["role"],
            "predicted_points": score,
            "is_captain": pid == selection.captain_id,
            "is_vice_captain": pid == selection.vice_captain_id
        })
        selected.append(pdata)
        total_score += score

    
    alternate_ids = [p["player_id"] for p in all_players if p["player_id"] not in player_ids]
    alternate_predictions = placeholder_function(alternate_ids) # replace with actual ML call
    for alt in alternate_predictions:
        alt.update({
            "player_name": all_players[alt["player_id"]]["name"],
            "team": all_players[alt["player_id"]]["team"],
            "role": all_players[alt["player_id"]]["role"],
            "is_captain": False,
            "is_vice_captain": False
        })
    # Return structured response
    return ManualTeamResponse(
        match_id=match_id,
        selected_players=selected,
        available_alternates=alternate_predictions,
        total_predicted_score=total_score
    )

def placeholder_function(players: list):
    """
    Placeholder function for predicting player points.
    """
    predictions = [ 
        {
            "player_id": player,
            "predicted_points": random.randint(30, 70)  # Dummy value
        } for player in players
    ]

    return predictions