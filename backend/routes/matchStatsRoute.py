from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from databases.postgresDB import get_db

from models.models import MatchStat
from services.matchStatFilterService import filter_matches
from schemas.matchStatsSchema import MatchStatResponse, AggregateStatsResponse

router = APIRouter()

@router.get("/matches/stats", response_model=List[MatchStatResponse])
def get_match_stats(
    match_id: int | None = None,
    team_id: int | None = None,
    opposition_id: int | None = None,
    ground_id: int | None = None,
    from_date: str | None = None,
    to_date: str | None = None,
    db: Session = Depends(get_db)
):
    return filter_matches(db, match_id, team_id, opposition_id, ground_id, from_date, to_date)


@router.get("/matches/stats/aggregate", response_model=AggregateStatsResponse)
def get_aggregate_stats(
    team_id: int = None,
    opposition_id: int = None,
    ground_id: int = None,
    from_date: str = None,
    to_date: str = None,
    db: Session = Depends(get_db)
):
    query = db.query(
        MatchStat.team_id,
        MatchStat.opposition_id,
        func.count(MatchStat.match_id).label("total_matches"),
        func.sum(func.case((MatchStat.result == "Won", 1), else_=0)).label("wins"),
        func.sum(func.case((MatchStat.result == "Lost", 1), else_=0)).label("losses"),
        func.avg(MatchStat.runs).label("avg_runs"),
        func.avg(MatchStat.wickets).label("avg_wickets"),
        func.max(MatchStat.runs).label("highest_score"),
        func.min(MatchStat.runs).label("lowest_score")
    )

    if team_id:
        query = query.filter(MatchStat.team_id == team_id)
    if opposition_id:
        query = query.filter(MatchStat.opposition_id == opposition_id)
    if ground_id:
        query = query.filter(MatchStat.ground_id == ground_id)
    if from_date:
        query = query.filter(MatchStat.match_date >= from_date)
    if to_date:
        query = query.filter(MatchStat.match_date <= to_date)

    result = query.group_by(MatchStat.team_id, MatchStat.opposition_id).first()
    if not result:
        return {"error": "No data found"}

    return AggregateStatsResponse(
        team_id=result.team_id,
        opposition_id=result.opposition_id,
        total_matches=result.total_matches,
        wins=result.wins,
        losses=result.losses,
        avg_runs=result.avg_runs,
        avg_wickets=result.avg_wickets,
        highest_score=result.highest_score,
        lowest_score=result.lowest_score
    )