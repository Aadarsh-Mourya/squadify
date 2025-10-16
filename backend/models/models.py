# models.py

from sqlalchemy import (
    Column,
    Integer,
    BigInteger,
    String,
    Date,
    ForeignKey,
    Float,
    Boolean,
    PrimaryKeyConstraint,
)
from sqlalchemy.orm import relationship
from databases.postgresDB import Base


class IPLTeams(Base):
    __tablename__ = "ipl_teams"

    team_id = Column(Integer, primary_key=True, index=True)
    team_name = Column(String, nullable=False)
    team_name_alias = Column(String)
    team_home_ground = Column(Integer, ForeignKey("venues.ground_id"), nullable=True)

    # Relationships
    players = relationship(
        "Players",
        back_populates="team",
        primaryjoin="IPLTeams.team_id==Players.current_team",
    )
    matches = relationship("MatchStat", back_populates="team", foreign_keys="MatchStat.team_id")
    matches_as_opposition = relationship("MatchStat", back_populates="opposition", foreign_keys="MatchStat.opposition_id")
    upcoming_matches = relationship("UpcomingMatches", back_populates="team", foreign_keys="UpcomingMatches.team_id")
    upcoming_matches_as_opposition = relationship(
        "UpcomingMatches",
        back_populates="opposition",
        foreign_keys="UpcomingMatches.opposition_id",
    )


class Players(Base):
    __tablename__ = "players"

    player_id = Column(Integer, primary_key=True, index=True)
    player_name = Column(String, nullable=False)
    preferenced_player_name = Column(String)
    full_name = Column(String, nullable=False)
    batting = Column(String)
    bowling = Column(String)
    role = Column(String)
    role_secondary = Column(String)
    nationality = Column(String)
    current_team = Column(Integer, ForeignKey("ipl_teams.team_id"), nullable=True)
    player_image = Column(String)

    # Relationships
    team = relationship("IPLTeams", back_populates="players", foreign_keys=[current_team])
    career_stats = relationship("PlayerCareerStats", back_populates="player", uselist=False)
    innings = relationship("PlayerInningStats", back_populates="player")


class PlayerCareerStats(Base):
    __tablename__ = "player_career_stats"

    player_id = Column(Integer, ForeignKey("players.player_id"), primary_key=True, nullable=False)
    matches_played = Column(Integer, nullable=False)
    innings_batting = Column(Integer, nullable=False)
    not_outs = Column(Integer, nullable=False)
    runs_batting = Column(Integer)
    highest_score = Column(Integer)
    average_batting = Column(Float)
    balls_faced = Column(Integer)
    strike_rate_batting = Column(Float)
    hundreds = Column(Integer)
    fifties = Column(Integer)
    zeroes = Column(Integer)
    fours = Column(Integer)
    sixes = Column(Integer)
    start_year = Column(Integer)
    last_year = Column(Integer)
    highest_score_out = Column(Boolean)
    innings_bowling = Column(Integer)
    overs_bowled = Column(Float)
    maidens = Column(Integer)
    runs_conceded = Column(Integer)
    wickets_taken = Column(Integer)
    best_bowling_inning = Column(String)
    average_bowling = Column(Float)
    economy_rate = Column(Float)
    strike_rate_bowling = Column(Float)
    four_wickets = Column(Integer)
    five_wickets = Column(Integer)
    innings_fielding = Column(Integer, nullable=False)
    dismissals = Column(Integer)
    catches = Column(Integer)
    stumpings = Column(Integer)
    catches_wicketkeeper = Column(Integer)
    catches_fielder = Column(Integer)
    max_dismissals = Column(Integer)
    dismissals_per_innings = Column(Float)
    max_dismissals_ct = Column(Integer)
    max_dismissals_st = Column(Integer)

    # Relationships
    player = relationship("Players", back_populates="career_stats")


class Venues(Base):
    __tablename__ = "venues"

    ground_id = Column(Integer, primary_key=True, index=True)
    ground_name = Column(String)
    ground_id_howstat = Column(Integer, nullable=False)
    ground_name_espn = Column(String, nullable=False)
    city = Column(String, nullable=False)

    # Relationships
    venue_stats = relationship(
        "VenueStats",
        back_populates="venue",
        uselist=False,
        primaryjoin="Venues.ground_id==VenueStats.venue_id",
    )
    matches = relationship("MatchStat", back_populates="ground", foreign_keys="MatchStat.ground_id")
    upcoming_matches = relationship("UpcomingMatches", back_populates="ground", foreign_keys="UpcomingMatches.ground_id")
    player_innings = relationship("PlayerInningStats", back_populates="ground", foreign_keys="PlayerInningStats.ground_id")


class VenueStats(Base):
    __tablename__ = "venue_stats"

    venue_id = Column(Integer, ForeignKey("venues.ground_id"), primary_key=True, nullable=False)
    total_matches_venue = Column(Integer, nullable=False)
    matches_won_venue = Column(Integer)
    matches_lost_venue = Column(Integer)
    matches_tied_venue = Column(Integer)
    matches_no_result_venue = Column(Integer)
    win_loss_ratio_venue = Column(Float)
    average_runs_venue = Column(Float)
    runs_per_over_venue = Column(Float)
    total_team_innings = Column(Integer)
    highest_score_venue = Column(Integer)
    lowest_score_venue = Column(Integer)
    start_year = Column(Integer)
    last_year = Column(Integer)
    total_runs_venue = Column(Integer)
    highest_score_inning_venue = Column(Integer)
    batting_average_venue = Column(Float)
    total_hundreds_venue = Column(Integer)
    total_wickets_venue = Column(Integer)
    best_bowling_innings_venue = Column(String)
    bowling_average_venue = Column(Float)
    five_wicket_venue = Column(Integer)
    total_catches_venue = Column(Integer)
    total_stumpings_venue = Column(Integer)
    ave_Diff_venue = Column(Float)
    highest_score_inning_venue_out = Column(Boolean)

    # Relationships
    venue = relationship("Venues", back_populates="venue_stats")


class MatchStat(Base):
    __tablename__ = "match_stat"

    match_id = Column(BigInteger, primary_key=True)
    team_id = Column(Integer, ForeignKey("ipl_teams.team_id"), nullable=False, index=True)
    result = Column(String, nullable=False)
    margin = Column(Integer)
    balls_remaining = Column(Integer)
    toss_result = Column(String)
    batting_position = Column(String)
    opposition_id = Column(Integer, ForeignKey("ipl_teams.team_id"), nullable=False, index=True)
    ground_id = Column(Integer, ForeignKey("venues.ground_id"), nullable=False, index=True)
    match_date = Column(Date, nullable=False, index=True)
    margin_type = Column(String)
    runs_match = Column(Integer)
    wickets_match = Column(Integer)
    balls_match = Column(Integer)
    average_run_wkt = Column(Float)
    runs_per_over = Column(Float)

    # Relationships
    team = relationship("IPLTeams", foreign_keys=[team_id], back_populates="matches")
    opposition = relationship("IPLTeams", foreign_keys=[opposition_id], back_populates="matches_as_opposition")
    ground = relationship("Venues", foreign_keys=[ground_id], back_populates="matches")
    player_innings = relationship("PlayerInningStats", back_populates="match")


class PlayerInningStats(Base):
    __tablename__ = "player_inning_stats"

    player_id = Column(Integer, ForeignKey("players.player_id"), nullable=False)
    match_id = Column(BigInteger, ForeignKey("match_stat.match_id"), nullable=False)
    runs_batting = Column(Integer)
    minutes_batted = Column(Integer)
    balls_faced = Column(Integer)
    fours = Column(Integer)
    sixes = Column(Integer)
    strike_rate_batting = Column(Float)
    innings_batting = Column(Integer)
    opposition_id = Column(Integer, ForeignKey("ipl_teams.team_id"), nullable=False)
    ground_id = Column(Integer, ForeignKey("venues.ground_id"), nullable=False)
    match_date = Column(Date, nullable=False)
    runs_batting_out = Column(Boolean)
    overs_bowled = Column(Float)
    maidens = Column(Integer)
    runs_conceded = Column(Integer)
    wickets_taken = Column(Integer)
    economy_rate = Column(Float)
    innings_bowling = Column(Integer)
    dismissals_made = Column(Integer)
    catches_taken = Column(Integer)
    stumpings_made = Column(Integer)
    catches_wicketkeeper = Column(Integer)
    catches_fielder = Column(Integer)
    innings_fielding = Column(Integer)

    __table_args__ = (PrimaryKeyConstraint("player_id", "match_id", name="pk_playerinningstats"),)

    # Relationships
    player = relationship("Players", back_populates="innings")
    match = relationship("MatchStat", back_populates="player_innings")
    ground = relationship("Venues", foreign_keys=[ground_id], back_populates="player_innings")
    opposition_team = relationship("IPLTeams", foreign_keys=[opposition_id])


# no csv for this
class UpcomingMatches(Base):
    __tablename__ = "upcoming_matches"

    match_id = Column(BigInteger, primary_key=True)
    team_id = Column(Integer, ForeignKey("ipl_teams.team_id"), nullable=False, index=True)
    opposition_id = Column(Integer, ForeignKey("ipl_teams.team_id"), nullable=False, index=True)
    ground_id = Column(Integer, ForeignKey("venues.ground_id"), nullable=False, index=True)
    match_date = Column(Date, nullable=False, index=True)

    # Relationships
    team = relationship("IPLTeams", foreign_keys=[team_id], back_populates="upcoming_matches")
    opposition = relationship("IPLTeams", foreign_keys=[opposition_id], back_populates="upcoming_matches_as_opposition")
    ground = relationship("Venues", foreign_keys=[ground_id], back_populates="upcoming_matches")