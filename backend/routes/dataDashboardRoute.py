from fastapi import APIRouter, Depends, HTTPException
import logging 


dataDashboard_router = APIRouter()

@dataDashboard_router.get("/{player_id}/performance")
def get_player_performance(player_id: int):
    # Logic to fetch player performance data
    pass

@dataDashboard_router.get("/{team}/performance")
def get_team_performance(team: str):
    # Logic to fetch team performance data
    pass


# COMPARISON ROUTES
@dataDashboard_router.get("/player-comparison/{player_name}-{player_id}/vs/{opponent_name}-{opponent_id}")
def get_player_vs_opponent(player_name: str, player_id: int, opponent_name: str, opponent_id: int):
    # Logic to fetch player vs opponent data
    pass

@dataDashboard_router.get("/team-comparison/{team_id}/vs/{opponent_id}") #canonical URL
@dataDashboard_router.get("/team-comparison/{team_name_alias}-{team_id}/vs/{opponent_name_alias}-{opponent_id}")
def get_team_vs_opponent(team_name: str, team_id: int, opponent_name: str, opponent_id: int):
    # Logic to fetch team vs opponent data
    pass

