from sqlalchemy.orm import Session
from models.models import Players, PlayerCareerStats
from databases.postgresDB import get_db
from datetime import date

# fetch_team_data = lambda team_id, db: db.query(Players).filter(Players.team_id == team_id).all()

def fetch_team_data(team_id, db, include_stats: bool = False):
    team_players = db.query(Players).filter(Players.current_team == team_id).all()

    player_data = []
    for p in team_players:
        player_dict = {
            "player_id": p.player_id,
            "name": p.preferenced_player_name,
            "team": p.current_team,
            "role": p.role,
            "batting": p.batting,
            "bowling": p.bowling,
            "player_image": p.player_image
        }

        # If stats are requested, join with stats table(s)
        if include_stats:
            stats = db.query(PlayerCareerStats).filter(PlayerCareerStats.player_id == p.player_id).first()
            if stats:
                player_dict.update({
                    "total_runs": stats.total_runs,
                    "batting_average": stats.batting_average,
                    "strike_rate": stats.strike_rate,
                    "total_wickets": stats.total_wickets,
                    "bowling_average": stats.bowling_average,
                    "economy": stats.bowling_economy,

                })

        player_data.append(player_dict)

    return {"players": player_data}
