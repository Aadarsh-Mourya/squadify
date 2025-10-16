from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.models import UpcomingMatches
from databases.postgresDB import get_db
from datetime import date # use it to check the user input match_id data == date of match


from ml.predictor import predict_team
from services.fetchDataService import fetch_team_data
from schemas.autoTeamSchema import AutoTeamResponse   # suppose you saved it in schemas


autoMode_router = APIRouter()

# button for create team automatically
''' 
    use fetch data to get match details and
    then use that data to get the players stats.
    afterwards use the player stats to create a team by sending those players to the ML model.
'''
@autoMode_router.post("/{match_id}/create_team", response_model=AutoTeamResponse)
def create_team_automatically(match_id: int, db: Session = Depends(get_db)):
    """
    Automatically create a team for the specified match using ML model.
    Fetches match details + players, sends them to prediction service,
    and returns selected team.
    """

    # 0. Validate match_id
    if not isinstance(match_id, int) and match_id > 0:
        raise HTTPException(status_code=400, detail="Invalid match_id format")

    # 1. Fetch match info
    match = db.query(UpcomingMatches).filter(
        UpcomingMatches.match_id == match_id,
        UpcomingMatches.match_date >= date.today()
    ).first()
    
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    # 2. Fetch both team players
    team_a_players = fetch_team_data(match.team_id, db)
    team_b_players = fetch_team_data(match.opposition_id, db)

    # 3. Call prediction service (convert players → features inside the service)
    predicted_team = predict_team(match_id, match.team_id, match.opposition_id, db)

    if not predicted_team:
        return {"error": "Could not generate team"}
    
    return {
        "message": "Team created successfully",
        "match_id": match.match_id,
        "ground": match.ground,
        "predicted_team": predicted_team
    }
