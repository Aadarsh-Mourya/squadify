from pydantic import BaseModel, field_validator, conint
from datetime import date

class MatchStatResponse(BaseModel):
    match_id: int
    team_id: int
    opposition_id: int
    ground_id: int
    match_date: date
    runs: int | None = None
    wickets: int | None = None
    result: str | None = None

    class Config:
        form_attributes = True

class MatchIdInput(BaseModel):
    match_id: int

    @field_validator("match_id")
    def validate_match_id(cls, v):
        if v <= 0:
            raise ValueError("match_id must be positive")
        return v


class AggregateStatsResponse(BaseModel):
    team_id: int
    opposition_id: int | None = None
    total_matches: int
    wins: int
    losses: int
    avg_runs: float
    avg_wickets: float
    highest_score: int
    lowest_score: int