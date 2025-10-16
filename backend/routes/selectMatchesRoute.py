# routers/selectMatchesRoute.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.models import UpcomingMatches
from databases.postgresDB import get_db
from datetime import date

# needs improvement

selectMatches_router = APIRouter()

# button for today's matches
@selectMatches_router.get("/today")
def get_today_matches(db: Session = Depends(get_db)):
    today = date.today()
    matches = (
        db.query(UpcomingMatches)
        .filter(UpcomingMatches.match_date >= today)
        .order_by(UpcomingMatches.match_date)
        .all()
    )

    if not matches:
        return {"message": "No matches scheduled for today."}
    
    result = []
    for match in matches:
        result.append({
            "match_id": match.match_id,
            "match_date": match.match_date.isoformat(),
            "team_name": match.team.team_name,
            "team_id": match.team_id,
            "opposition_name": match.opposition.team_name,
            "opposition_id": match.opposition_id,
            "ground": match.ground
        })

    return result



# -------------  For playing 22 ---------------------

# @router.get("/matches/today/{match_id}/manual/players")
# def get_players_data(match_id: int, team_id: int, opposition_id: int, db: Session = Depends(get_db)):
#     # Logic to create a team manually for the specified match

#     # fetch_team_data(match_id, db)
#     # fetch_team_data(team_id, db)
#     # fetch_team_data(opposition_id, db)

#     # dummy return
#     return{
#         "match_id": match_id,
#         "team_id": team_id,
#         "opposition_id": opposition_id
#     }



