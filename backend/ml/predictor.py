from sqlalchemy.orm import Session
from models.models import Players, UpcomingMatches, IPLTeams
from schemas.autoTeamSchema import AutoTeamResponse, AutoTeamPlayer
import random

# ------------------------------
# 1. Predict single player points
# ------------------------------
def predict_player_points(player: Players, match_context: dict) -> float:
    """
    Calls the trained ML model to predict fantasy points for a given player.
    :param player: SQLAlchemy Player object
    :param match_context: dict with info like venue, opponent, date
    :return: predicted fantasy points
    """
    # TODO: integrate trained ML model here
    # Example: model.predict(player_features)
    features = {
        "player_id": player.player_id,
        "role": player.role,
        "batting_style": player.batting,
        "bowling_style": player.bowling,
        "venue": match_context["venue"],
        "opponent_team": match_context["opponent_team"]
    }
    # predicted_points = mlmodel.predict([features])[0]  # ← actual model call
    predicted_points =  random.randint(10, 100) # Placeholder for actual model call

    return float(predicted_points)


# ------------------------------
# 2. Predict all players in match
# ------------------------------
def predict_all_players(team_a_players, team_b_players, match_context: dict):
    """
    Predict points for all players in both teams.
    Returns list of AutoTeamPlayer objects with predicted points filled.
    """
    predicted_list = []

    for player in team_a_players + team_b_players:
        predicted_points = predict_player_points(player, match_context)

        predicted_list.append(
            AutoTeamPlayer(
                player_id=player.player_id,
                name=player.preferenced_player_name,
                team_id=player.current_team,
                team_name=match_context["teams"][player.current_team],
                role=player.role,
                role_secondary=player.role_secondary,
                batting=player.batting,
                bowling=player.bowling,
                player_image=player.player_image,
                predicted_points=predicted_points,
                is_captain=False,
                is_vice_captain=False
            )
        )
    return predicted_list


# ------------------------------
# 3. Select final XI
# ------------------------------
def select_best_team(predicted_players: list) -> list:
    """
    Selects the best XI players based on roles & rules:
    - Max 7 players from one team
    - Must include WK, BAT, BOWL, AR as per fantasy rules
    - Highest predicted points prioritized
    """
    # Sort players by predicted points (highest first)
    sorted_players = sorted(predicted_players, key=lambda p: p.predicted_points, reverse=True)

    final_team = []

    role_count = {"wicket-keeper": 0, "batter": 0, "bowler": 0, "all-rounder": 0}

    team_count = {}

    for player in sorted_players:
        # Ensure team cap (max 7 per real team)
        team_count[player.team_id] = team_count.get(player.team_id, 0)
        if team_count[player.team_id] >= 7:
            continue

        # Ensure role balance (basic enforcement, can tweak later)
        if role_count[player.role] >= 5:  # arbitrary per role cap
            continue

        final_team.append(player)
        role = player.role.lower()
        role_count[role] += 1
        team_count[player.team_id] += 1

        if len(final_team) == 11:
            break

    # Assign C & VC
    if final_team:
        final_team[0].is_captain = True
    if len(final_team) > 1:
        final_team[1].is_vice_captain = True

    return final_team


# ------------------------------
# 4. Master function
# ------------------------------
def predict_team(match_id: int, team_a_id: int, team_b_id: int, db: Session) -> AutoTeamResponse:
    """
    Full pipeline:
    - Fetch match info
    - Fetch players
    - Predict points
    - Select best XI
    - Return schema
    """
    match = db.query(UpcomingMatches).filter(UpcomingMatches.match_id == match_id).first()
    if not match:
        return None

    # Fetch team names
    teams = {t.team_id: t.team_name for t in db.query(IPLTeams).all()}

    team_a_players = db.query(Players).filter(Players.current_team == team_a_id).all()
    team_b_players = db.query(Players).filter(Players.current_team == team_b_id).all()

    match_context = {
        "venue": match.ground,
        "opponent_team": team_b_id,  # adjust based on player’s side
        "teams": teams
    }

    # Predict points
    predicted_players = predict_all_players(team_a_players, team_b_players, match_context)

    # Select final XI
    best_xi = select_best_team(predicted_players)

    return AutoTeamResponse(
        match_id=match.match_id,
        match_date=match.match_date,
        ground=match.ground,
        team_a_id=team_a_id,
        team_a_name=teams.get(team_a_id, ""),
        team_b_id=team_b_id,
        team_b_name=teams.get(team_b_id, ""),
        predicted_team=best_xi
    )
