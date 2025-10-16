from pydantic import BaseModel
from typing import List, Optional

class PlayerProfile(BaseModel):
    player_id: int
    name: str
    team_id: int
    team_name: str
    role: str
    role_secondary: Optional[str] = None
    batting: Optional[str] = None
    bowling: Optional[str] = None
    player_image: Optional[str] = None

class AutoTeamPlayer(PlayerProfile):
    player_id: int
    name: str
    team_id: int
    team_name: str
    role: str
    role_secondary: Optional[str] = None
    batting: Optional[str] = None
    bowling: Optional[str] = None
    player_image: Optional[str] = None
    predicted_points: float
    is_captain: bool
    is_vice_captain: bool

class AutoTeamResponse(BaseModel):
    match_id: int
    match_date: str
    ground: str
    team_a_id: int
    team_a_name: str
    team_b_id: int
    team_b_name: str
    predicted_team: List[AutoTeamPlayer]

