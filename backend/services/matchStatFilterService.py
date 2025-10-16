from sqlalchemy.orm import Session
from models.models import MatchStat

def filter_matches(
    db: Session,
    match_id: int | None = None,
    team_id: int | None = None,
    opposition_id: int | None = None,
    ground_id: int | None = None,
    from_date: str | None = None,
    to_date: str | None = None
):
    query = db.query(MatchStat)

    filters = []
    if match_id:
        filters.append(MatchStat.match_id == match_id)
    if team_id:
        filters.append(MatchStat.team_id == team_id)
    if opposition_id:
        filters.append(MatchStat.opposition_id == opposition_id)
    if ground_id:
        filters.append(MatchStat.ground_id == ground_id)
    if from_date:
        filters.append(MatchStat.match_date >= from_date)
    if to_date:
        filters.append(MatchStat.match_date <= to_date)

    if filters:
        query = query.filter(*filters)

    return query.all()
