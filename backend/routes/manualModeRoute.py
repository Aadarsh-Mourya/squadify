import logging 
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from databases.postgresDB import get_db
from datetime import date

from schemas.manualTeamSchema import RoleBasedTeamSelection, ManualTeamResponse
from schemas.matchStatsSchema import MatchIdInput
from services.fetchDataService import fetch_team_data
from services.manualTeamService import process_manual_team

from models.models import UpcomingMatches, Players

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename='app.log',
    filemode='a'
)

manualMode_router = APIRouter()


# button for Create Team Manually
@manualMode_router.get("/{match_id}/create_team")
def get_manual_mode_data(match_id: int, db: Session = Depends(get_db)):
    '''
        Fetch data for manual mode team creation.
        User will get match details and player information.
    '''
    # Validate match_id
    if not isinstance(match_id, int) and match_id > 0:
        raise HTTPException(status_code=400, detail="Invalid match_id format")

    match = db.query(UpcomingMatches).filter(
        UpcomingMatches.match_id == match_id, 
        UpcomingMatches.match_date >= date.today()
    ).first()

    if not match:
        raise HTTPException(status_code=404, detail="Match not found")
    
    team_a_player = fetch_team_data(match.team_id, db)          # list of players for team A
    team_b_player = fetch_team_data(match.opposition_id, db)    # list of players for team B

    return {
        "match_id": match.match_id,
        "match_date": match.match_date.isoformat(),
        "team_name": match.team.team_name,
        "team_id": match.team_id,
        "opposition_name": match.opposition.team_name,
        "opposition_id": match.opposition_id,
        "ground": match.ground,
        "team_a_players": team_a_player,
        "team_b_players": team_b_player
    }

# button for creating team manually - "Create My Team"

@manualMode_router.post("/{match_id}/create_team", response_model=ManualTeamResponse)
def check_team_creation(match_id: int, selection: RoleBasedTeamSelection, db: Session = Depends(get_db)):
    """
        User submits a team → service validates & predicts score.
        If valid, team is created.
    """
    logging.info(f"Creating team for match_id: {match_id}")
    # Validate match_id
    if not isinstance(match_id, int) and match_id > 0:
        raise HTTPException(status_code=400, detail="Invalid match_id format")

    match = db.query(UpcomingMatches).filter(
        UpcomingMatches.match_id == match_id, 
        UpcomingMatches.match_date >= date.today()
    ).first()

    logging.info(f"Match fetched: {match}")
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    try:
        logging.info(f"Processing team selection for match_id: {match_id}")
        result = process_manual_team(match_id, selection, db)
        logging.info(f"Team selection result: {result}")
        return result # returning schema object, FastAPI auto-converts to JSON
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # generic fail-safe
        raise HTTPException(status_code=500, detail="Something went wrong while creating team")