
from pydantic import BaseModel, Field, model_validator
from typing import Annotated, List, Optional


# ----------- Pydantic --------------
class RoleBasedTeamSelection(BaseModel):
    WK: Annotated[List[int], Field(min_length=1, max_length=4)]
    BAT: Annotated[List[int], Field(min_length=3, max_length=5)]
    AR: Annotated[List[int], Field(min_length=1, max_length=3)]
    BOWL: Annotated[List[int], Field(min_length=3, max_length=5)]

    captain_id: int
    vice_captain_id: int

    @model_validator(mode="after")
    def validate_team(self):
        all_players = self.WK + self.BAT + self.AR + self.BOWL

        if len(all_players) != 11:
            raise ValueError("Exactly 11 players must be selected")

        if self.captain_id not in all_players:
            raise ValueError("Captain must be one of the selected players")

        if self.vice_captain_id not in all_players:
            raise ValueError("Vice-Captain must be one of the selected players")

        return self
    

class PlayerPrediction(BaseModel):
    player_id: int
    name: str
    role: str
    team: str
    predicted_points: float
    is_captain: Optional[bool] = False
    is_vice_captain: Optional[bool] = False

class ManualTeamResponse(BaseModel):
    match_id: int
    selected_players: List[PlayerPrediction]
    available_alternates: List[PlayerPrediction]
    total_predicted_score: float