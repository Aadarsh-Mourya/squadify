# --------ESPN---------- #

# PlayerInningStat Configuration completed
{
  "name": "playerInningStat",
  "scrapingType": "espn_scraper",
  "tablelist": [
    {
      "name": "playerInnings_batting",
      "group": "player_innings_stats",
      "params": {
          "class": 6,
          "filter": "advanced",
          "orderby": "start",
          "page": 1,
          "size": 200,
          "template": "results",
          "trophy": 117,
          "type": "batting",
          "view": "innings"
      },
      "table_index": 0,
      "transform": "batting_match_transform",
      "columns": [
          "player_id",
          #"team_name",
          "runs_batting",
          "minutes_batted",
          "balls_faced",
          "fours",
          "sixes",
          "strike_rate_batting",
          "innings_batting",
          "opposition_id",
          "ground_id",
          "match_date"
      ],
      "columns_datatypes": {
        "player_id": int,
        #"team_name": str,
        "runs_batting": int,
        "minutes_batted": int,
        "balls_faced": int,
        "fours": int,
        "sixes": int,
        "strike_rate_batting": float,
        "innings_batting": int,
        "opposition_id": int,
        "ground_id": int,
        "match_date": str,
        "match_id": int # this will be created in transform function using ground_id and match_date
      },
      "primary_key": ["match_id"], # it will be created in transform function
      "merge_keys": ["player_id", "ground_id", "opposition_id", "match_date", "match_id"]
    },
    {
      "name": "playerInnings_bowling",
      "group": "player_innings_stats",
      "params": {
        "class": 6,
          "filter": "advanced",
          "orderby": "start",
          "page": 1,
          "size": 200,
          "template": "results",
          "trophy": 117,
          "type": "bowling",
          "view": "innings"
      }, 
      "table_index": 1,
      "transform": "bowling_match_transform",
      "columns": [
          "player_id",
          #"team_name",
          "overs_bowled",
          "maidens",
          "runs_conceded",
          "wickets_taken",
          "economy_rate",
          "innings_bowling",
          "opposition_id",
          "ground_id",
          "match_date"
      ],
      "columns_datatypes": {
        "player_id": int,
        #"team_name": str,
        "overs_bowled": float,
        "maidens": int,
        "runs_conceded": int,
        "wickets_taken": int,
        "economy_rate": float,
        "innings_bowling": int,
        "opposition_id": int,
        "ground_id": int,
        "match_date": str,
        "match_id": int # this will be created in transform function using ground_id and match_date
      },
      "primary_key": ["match_id"], # it will be created in transform function
      "merge_keys": ["player_id", "ground_id", "opposition_id", "match_date", "match_id"]
    },
    {
      "name": "playerInnings_fielding",
      "group": "player_innings_stats",
      "params": {
        "class": 6,
        "filter": "advanced",
        "orderby": "start",
        "page": 1,
        "size": 200,
        "template": "results",
        "trophy": 117,
        "type": "fielding",
        "view": "innings"
      },
      "table_index": 2,
      "transform": "fielding_match_transform",
      "columns": [
            "player_id",
            #"team_name",
            "dismissals_made",
            "catches_taken",
            "stumpings_made",
            "catches_wicketkeeper",
            "catches_fielder",
            "innings_fielding",
            "opposition_id",
            "ground_id",
            "match_date"
        ],
      "columns_datatypes": {
        "player_id": int,
        "dismissals": int,
        "catches": int,
        "stumpings": int,
        "catches_wicketkeeper": int,
        "catches_fielder": int,
        "innings_fielding": int,
        "opposition_id": int,
        "ground_id": int,
        "match_date": str,
        "match_id": int # this will be created in transform function using ground_id and match_date
      },
      "primary_key": ["match_id"], # it will be created in transform function
      "merge_keys": ["player_id", "ground_id", "opposition_id", "match_date", "match_id"]
    }
  ]
}

# PlayerCareerStat Configuration
{
  "name": "playerCareerStat",
  "scrapingType": "espn_scraper",
  "tablelist": [
    {
    "name": "playerCareer_batting",
    "group": "player_career_stats",
    "params": {
        "class": 6,
        "filter": "advanced",
        "orderby": "player",
        "page": 1,
        "size": 200,
        "template": "results",
        "trophy": 117,
        "type": "batting"
    },
    "table_index": 0,
    "transform": "batting_career_transform",
    "columns": [
        "player_id",
        "player_name",
        "span",
        "matches_played",
        "innings_batting",
        "not_outs",
        "runs_batting",
        "highest_score",
        "average_batting",
        "balls_faced",
        "strike_rate_batting",
        "hundreds",
        "fifties",
        "zeroes",
        "fours",
        "sixes"
    ],
    "columns_datatypes": {
        "player_id": int,
        "player_name": str,
        "start_year": str, # span value will be changed in transform function
        "last_played_year": str, # span value will be changed in transform function
        "matches_played": int,
        "innings_batting": int,
        "not_outs": int,
        "runs_batting": int,
        "highest_score": int,
        "average_batting": float,
        "balls_faced": int,
        "strike_rate_batting": float,
        "hundreds": int,
        "fifties": int,
        "zeroes": int,
        "fours": int,
        "sixes": int
    },
    "primary_key": ["player_id"],
    "merge_keys": ["player_id", "player_name", "start_year", "last_played_year"]
    },
    {
    "name": "playerCareer_bowling",
    "group": "player_career_stats",
    "params": {
        "class": 6,
        "filter": "advanced",
        "orderby": "player",
        "page": 1,
        "size": 200,
        "template": "results",
        "trophy": 117,
        "type": "bowling"
    },
    "table_index": 1,
    "transform": "bowling_career_transform",
    "columns": [
        "player_id",
        "player_name",
        "span",
        "matches_played",
        "innings_bowling",
        "overs_bowled",
        "maidens",
        "runs_conceded",
        "wickets_taken",
        "best_bowling_inning",
        "average_bowling",
        "economy_rate",
        "strike_rate_bowling",
        "four_wickets",
        "five_wickets"
    ],
    "columns_datatypes": {
        "player_id": int,
        "player_name": str,
        "start_year": str, # span value will be changed in transform function
        "last_played_year": str, # span value will be changed in transform function
        "matches_played": int,
        "innings_bowling": int,
        "overs_bowled": float,
        "maidens": int,
        "runs_conceded": int,
        "wickets_taken": int,
        "best_bowling_inning": str, # e.g. 5/20
        "average_bowling": float,
        "economy_rate": float,
        "strike_rate_bowling": float,
        "four_wickets": int,
        "five_wickets": int
    },
    "primary_key": ["player_id"],
    "merge_keys": ["player_id", "player_name", "start_year", "last_played_year"]
    },
    {
    "name": "playerCareer_fielding",
    "group": "player_career_stats",
    "params": {
        "stat_type": "fielding",
        "trophy": 117,
        "match_class": 6,
        "view": "",
        "pages": 2
    },
    "table_index": 2,
    "transform": "fielding_career_transform",
    "columns": [
        "player_id",
        "player_name",
        "span",
        "matches_played",
        "innings_fielding",
        "dismissals",
        "catches",
        "stumpings",
        "catches_wicketkeeper",
        "catches_fielder",
        "most_dismissals",
        "dismissals_per_innings"
    ],
    "columns_datatypes": {
        "player_id": int,
        "player_name": str,
        "start_year": str, # span value will be changed in transform function
        "last_played_year": str, # span value will be changed in transform function
        "matches_played": int,
        "innings_fielding": int,
        "dismissals": int,
        "catches": int,
        "stumpings": int,
        "catches_wicketkeeper": int,
        "catches_fielder": int,
        "most_dismissals": int, # value = ( 1 (1ct 0st)	), after transform it will become int = 1
        "most_dismissals_ct": int, # value = ( 1 (1ct 0st)	), after transform it will become int = 1
        "most_dismissals_st": int, # value = ( 1 (1ct 0st)	), after transform it will become int = 0
        "dismissals_per_innings": float
    },
    "primary_key": ["player_id"],
    "merge_keys": ["player_id", "player_name", "start_year", "last_played_year"]
    }
  ]
}

# MatchesStat Configuration completed
{
    "name": "matches_Stat",
    "scrapingType": "espn_scraper",
    "tablelist": [
        {
            "name": "MatchesStat_batting",
            "group": "matches_stats",
            "params": {
                "class": 6,
                "filter": "advanced",
                "orderby": "start",
                "pages": 1,
                "size": 200,
                "template": "results",
                "trophy": 117,
                "type": "team",
                "view": "match"
            },
            "table_index": 0,
            "transform": "matches_batting_transform",
            "columns": [
                "team_id",
                "runs_match",
                "wickets_match",
                "balls_match",
                "average_run_wkt",
                "runs_per_over",
                "result",
                "opposition_id",
                "ground_id",
                "match_date"
            ],
            "columns_datatypes": {
                "team_id": int,
                "runs_match": int,
                "wickets_match": int,
                "balls_match": int,
                "average_run_wkt": float,
                "runs_per_over": float,
                "result": bool,
                "opposition_id": int,
                "ground_id": int,
                "match_date": str,
                "match_id": int  # this will be created in transform function using ground_id and match_date
            },
            "primary_key": ["match_id"],
            "merge_keys": ["match_date", "team_id", "ground_id", "opposition_id"]
        }
    ]
}

{
    "name": "venueStat",
    "scrapingType": "espn_scraper",
    "tablelist": [
        {
            "name": "venueStat_teamRecords",
            "group": "venue_stats",
            "params": {
                "class": 6,
                "filter": "advanced",
                "groupby": "ground",
                "orderby": "start",
                "page": 1,
                "size": 200,
                "template": "results",
                "trophy": 117,
                "type": "team"
            },
            "table_index": 0,
            "transform": "venue_batting_transform",
            "columns": [
                "venue_id",
                "venue_name",
                "total_teams_played",
                "span",
                "total_matches_venue",
                "matches_won_venue",
                "matches_lost_venue",
                "matches_tied_venue",
                "matches_no_result_venue",
                "win/loss_ratio_venue",
                "average_runs_venue",
                "runs_per_over_venue",
                "total_team_innings",
                "highest_score_team",
                "lowest_score_team"
            ],
            "columns_datatypes": {
                "venue_id": int,
                "venue_name": str,
                "total_teams_played": int,
                "span": str,
                "total_matches_venue": int,
                "matches_won_venue": int,
                "matches_lost_venue": int,
                "matches_tied_venue": int,
                "matches_no_result_venue": int,
                "win/loss_ratio_venue": float,
                "average_runs_venue": float,
                "runs_per_over_venue": float,
                "total_team_innings": int,
                "highest_score_team": int,
                "lowest_score_team": int
            },
            "primary_key": ["venue_id"],
            "merge_keys": ["venue_id", "venue_name", "span", "total_matches_venue"]
        },
        {
            "name": "venueStat_allRounders",
            "group": "venue_stats",
            "params": {
                "class": 6,
                "filter": "advanced",
                "groupby": "ground",
                "orderby": "start",
                "page": 1,
                "size": 200,
                "template": "results",
                "trophy": 117,
                "type": "allround"
            },
            "table_index": 1,
            "transform": "venue_allRounders_transform",
            "columns": [
                "total_Players_played",
                "span",
                "total_matches_venue",
                "total_runs_venue",
                "highest_score_venue",
                "batting_average_venue",
                "total_hundreds_venue",
                "total_wickets_venue",
                "best_bowling_innings_venue",
                "bowling_average_venue",
                "five_wicket_venue",
                "total_catches_venue",
                "total_stumpings_venue",
                "ave_Diff_venue" # Average difference between batting and bowling average
            ],
            "columns_datatypes": {
                "total_Players_played": int,
                "span": str,
                "total_matches_venue": int,
                "total_runs_venue": int,
                "highest_score_venue": int,
                "batting_average_venue": float,
                "total_hundreds_venue": int,
                "total_wickets_venue": int,
                "best_bowling_innings_venue": str, # e.g. 5/20
                "bowling_average_venue": float,
                "five_wicket_venue": int,
                "total_catches_venue": int,
                "total_stumpings_venue": int,
                "ave_diff_venue": float # Average difference between batting and bowling average
            },
            "primary_key": ["venue_id"],
            "merge_keys": ["venue_id", "venue_name", "span", "total_matches_venue"]
        }
    ]
}

# matches Configuration completed
{
    "name": "matches",
    "scrapingType": "espn_scraper",
    "tablelist": [
        {
            "name": "matches_result",
            "group": "matches",
            "params": {
                "class": 6,
                "filter": "advanced",
                "orderby": "start",
                "page": 1,
                "size": 200,
                "template": "results",
                "trophy": 117,
                "type": "team",
                "view": "results"
            },
            "table_index": 0,
            "transform": "matches_transform",
            "columns": [
                "team_id",
                "result",
                "margin",
                "balls_remaining",
                "toss_result",
                "batting_position",
                "opposition_id",
                "ground_id",
                "match_date"
            ],
            "columns_datatypes": {
                "team_id": int,
                "result": bool,
                "margin": int,
                "balls_remaining": int,
                "toss_result": str,
                "batting_position": int,
                "opposition_id": int,
                "ground_id": int,
                "match_date": str,
                "match_id": int  # this will be created in transform function using ground_id and match_date
            },
            "primary_key": ["match_id"],
            "merge_keys": ["team_id","match_id", "ground_id", "opposition_id", "team_id", "match_date"]
        },
        {
            "name": "matches_innings",
            "group": "matches",
            "params": {
                "class": 6,
                "filter": "advanced",
                "orderby": "start",
                "page": 1,
                "size": 200,
                "team_view": "bowl",
                "template": "results",
                "trophy": 117,
                "type": "team",
                "view": "innings"
            },
            "table_index": 1,
            "transform": "matches_innings_transform",
            "columns": [
                "team_id",
                "score_match",
                "overs_match",
                "runs_per_over_match",
                "innings_match",
                "result_match",
                "opposition_id",
                "ground_id",
                "match_date"
            ],
            "columns_datatypes": {
                "team_id": int,
                "score_match": int,
                "wickets_match": int,
                "overs_match": int,
                "runs_per_over_match": float,
                "innings_match": int,
                "result_match": bool,
                "opposition_id": int,
                "ground_id": int,
                "match_date": str,
                "match_id": int  # this will be created in transform function using ground_id and match_date
            },
            "primary_key": ["match_id"],
            "merge_keys": ["team_id","match_id", "ground_id", "opposition_id", "team_id", "match_date"]
        }
    ]
}
# End of recent edits