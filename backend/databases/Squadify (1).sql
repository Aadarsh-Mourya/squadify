CREATE TABLE "players" (
  "player_id" integer PRIMARY KEY,
  "player_name" varchar NOT NULL,
  "preferenced_player_name" varchar,
  "full_name" varchar NOT NULL,
  "batting" varchar,
  "bowling" varchar,
  "role" varchar,
  "role_secondary" varchar,
  "nationality" varchar NOT NULL,
  "current_team" integer,
  "player_image" varchar
);

CREATE TABLE "player_career_stats" (
  "player_id" integer PRIMARY KEY NOT NULL,
  "matches_played" integer NOT NULL,
  "innings_batting" integer NOT NULL,
  "not_outs" integer NOT NULL,
  "runs_batting" integer,
  "highest_score" integer,
  "average_batting" float,
  "balls_faced" integer,
  "strike_rate_batting" float,
  "hundreds" integer,
  "fifties" integer,
  "zeroes" integer,
  "fours" integer,
  "sixes" integer,
  "start_year" integer,
  "last_year" integer,
  "highest_score_out" boolean,
  "innings_bowling" integer,
  "overs_bowled" float,
  "maidens" integer,
  "runs_conceded" integer,
  "wickets_taken" integer,
  "best_bowling_inning" varchar,
  "average_bowling" float,
  "economy_rate" float,
  "strike_rate_bowling" float,
  "four_wickets" integer,
  "five_wickets" integer,
  "innings_fielding" integer NOT NULL,
  "dismissals" integer,
  "catches" integer,
  "stumpings" integer,
  "catches_wicketkeeper" integer,
  "catches_fielder" integer,
  "max_dismissals" integer,
  "dismissals_per_innings" float,
  "max_dismissals_ct" integer,
  "max_dismissals_st" integer
);

CREATE TABLE "venues" (
  "ground_name" varchar,
  "ground_id_howstat" integer NOT NULL,
  "ground_id" integer PRIMARY KEY,
  "ground_name_espn" varchar NOT NULL,
  "city" varchar NOT NULL
);

CREATE TABLE "venue_stats" (
  "venue_id" integer PRIMARY KEY NOT NULL,
  "total_matches_venue" integer NOT NULL,
  "matches_won_venue" integer,
  "matches_lost_venue" integer,
  "matches_tied_venue" integer,
  "matches_no_result_venue" integer,
  "win_loss_ratio_venue" float,
  "average_runs_venue" float,
  "runs_per_over_venue" float,
  "total_team_innings" integer,
  "highest_score_venue" integer,
  "lowest_score_venue" integer,
  "start_year" integer,
  "last_year" integer,
  "total_runs_venue" integer,
  "highest_score_inning_venue" integer,
  "batting_average_venue" float,
  "total_hundreds_venue" integer,
  "total_wickets_venue" integer,
  "best_bowling_innings_venue" varchar,
  "bowling_average_venue" float,
  "five_wicket_venue" integer,
  "total_catches_venue" integer,
  "total_stumpings_venue" integer,
  "ave_Diff_venue" float,
  "highest_score_inning_venue_out" boolean
);

CREATE TABLE "match_stats" (
  "match_id" bigint,
  "team_id" integer NOT NULL,
  "result" varchar NOT NULL,
  "margin" integer,
  "balls_remaining" integer,
  "toss_result" varchar,
  "batting_position" varchar,
  "opposition_id" integer NOT NULL,
  "ground_id" integer NOT NULL,
  "match_date" date NOT NULL,
  "margin_type" varchar,
  "runs_match" integer,
  "wickets_match" integer,
  "balls_match" integer,
  "average_run_wkt" float,
  "runs_per_over" float,
  PRIMARY KEY (match_id, opposition_id)
);

CREATE TABLE "player_inning_stats" (
  "player_id" integer NOT NULL,
  "runs_batting" integer,
  "minutes_batted" integer,
  "balls_faced" integer,
  "fours" integer,
  "sixes" integer,
  "strike_rate_batting" float,
  "innings_batting" integer,
  "opposition_id" integer NOT NULL,
  "ground_id" integer NOT NULL,
  "match_date" date NOT NULL,
  "runs_batting_out" boolean,
  "match_id" bigint NOT NULL,
  "overs_bowled" float,
  "maidens" integer,
  "runs_conceded" integer,
  "wickets_taken" integer,
  "economy_rate" float,
  "innings_bowling" integer,
  "dismissals_made" integer,
  "catches_taken" integer,
  "stumpings_made" integer,
  "catches_wicketkeeper" integer,
  "catches_fielder" integer,
  "innings_fielding" integer,
  PRIMARY KEY (player_id,match_id)
);

CREATE TABLE "ipl_teams" (
  "team_id" integer PRIMARY KEY,
  "team_name" varchar NOT NULL,
  "team_name_alias" varchar,
  "team_home_ground" integer
);

CREATE TABLE "upcoming_matches" (
  "match_id" bigint PRIMARY KEY,
  "team_id" integer NOT NULL,
  "opposition_id" integer NOT NULL,
  "ground_id" integer NOT NULL,
  "match_date" date NOT NULL
);

-- Players ↔ Career Stats
ALTER TABLE player_career_stats
  ADD FOREIGN KEY (player_id)
  REFERENCES players(player_id);

-- Players ↔ Inning Stats
ALTER TABLE player_inning_stats
  ADD FOREIGN KEY (player_id)
  REFERENCES players(player_id);

-- Players ↔ Teams
ALTER TABLE players
  ADD FOREIGN KEY (current_team)
  REFERENCES ipl_teams(team_id);

-- Teams ↔ Venues
ALTER TABLE ipl_teams
  ADD FOREIGN KEY (team_home_ground)
  REFERENCES venues(ground_id);

-- Venues ↔ Venue Stats
ALTER TABLE venue_stats
  ADD FOREIGN KEY (venue_id)
  REFERENCES venues(ground_id);

-- Venues ↔ Matches
ALTER TABLE match_stats
  ADD FOREIGN KEY (ground_id)
  REFERENCES venues(ground_id);

ALTER TABLE player_inning_stats
  ADD FOREIGN KEY (ground_id)
  REFERENCES venues(ground_id);

ALTER TABLE upcoming_matches
  ADD FOREIGN KEY (ground_id)
  REFERENCES venues(ground_id);

-- Teams ↔ Matches
ALTER TABLE match_stats
  ADD FOREIGN KEY (team_id)
  REFERENCES ipl_teams(team_id);

ALTER TABLE match_stats
  ADD FOREIGN KEY (opposition_id)
  REFERENCES ipl_teams(team_id);

ALTER TABLE upcoming_matches
  ADD FOREIGN KEY (team_id)
  REFERENCES ipl_teams(team_id);

ALTER TABLE upcoming_matches
  ADD FOREIGN KEY (opposition_id)
  REFERENCES ipl_teams(team_id);

-- Player Inning Stats ↔ Match Stats (composite key!)
ALTER TABLE player_inning_stats
  ADD FOREIGN KEY (match_id, opposition_id)
  REFERENCES match_stats(match_id, opposition_id);

