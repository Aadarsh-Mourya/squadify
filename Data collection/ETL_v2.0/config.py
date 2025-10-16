"""
Configuration for ESPN Cricket Data Extraction.
This configuration file defines the structure and parameters for extracting cricket data from ESPN.

structure of configuration file:

database_table_name: {
    "group": "extraction_group_merge_name",
    "scrapingType": "scraper_type",             # e.g. "espn_scraper"
    "params": {...},  # link parameters for the scraper

    "table_index": 0, # index of the table in the response
    "columns": [
        # list of columns to extract
    ],
    "transform_type": "transform_function_name", # name of the transform function to apply
    "columns_datatypes": {
        # mapping of column names to their data types
    },
    "primary_key": ["column1", "column2"], # primary key for the table
    "merge_keys": ["column1", "column2"] # keys to merge with other tables
}

"""

# --------ESPN---------- #
# PlayerInningStat Configuration completed
playerInningStat = {
    "playerInnings_batting" : {
      "group": "playerInningStat",
      "scrapingType": "espn_scraper",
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
      "columns": [
          "player_id",
          "runs_batting", # runs value will be 100* after transform it will become int = 100 with new column out = False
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
      "transform_type": "playerInningStat_transform",
      "columns_datatypes": {
        "player_id": int,
        "runs_batting": int,
        "out": bool, # True if player is out, False if not out (e.g. 100*) "*" tells that player is not out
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
    "playerInnings_bowling" : {
      "group": "playerInningStat",
      "scrapingType": "espn_scraper",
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
      "columns": [
          "player_id",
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
      "transform_type": "playerInningStat_transform",
      "columns_datatypes": {
        "player_id": int,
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
    "playerInnings_fielding" : {
      "group": "playerInningStat",
      "scrapingType": "espn_scraper",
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
      "columns": [
            "player_id",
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
        "transform_type": "playerInningStat_transform",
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
}

# PlayerCareerStat Configuration
playerCareerStat = {
    
    "playerCareer_batting" : {
        "group": "playerCareerStat",
        "scrapingType": "espn_scraper",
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
        "columns": [
            "player_id",
            "span",
            "matches_played",
            "innings_batting",
            "not_outs",
            "runs_batting",
            "highest_score", # value = 100*, after transform it will become int = 100 with new column out = False
            "average_batting",
            "balls_faced",
            "strike_rate_batting",
            "hundreds",
            "fifties",
            "zeroes",
            "fours",
            "sixes"
        ],
        "transform_type": "playerCareer_transform",
        "columns_datatypes": {
            "player_id": int,
            "start_year": str, # span value will be changed in transform function
            "last_year": str, # span value will be changed in transform function
            "matches_played": int,
            "innings_batting": int,
            "not_outs": int,
            "runs_batting": int,
            "highest_score": int,
            "out": bool, # True if player is out, False if not out (e.g. 100*) "*" tells that player is not out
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
        "merge_keys": ["player_id", "start_year", "last_year", "matches_played"]
    },
    "playerCareer_bowling" : {
        "group": "playerCareerStat",
        "scrapingType": "espn_scraper",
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
        "columns": [
            "player_id",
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
        "transform_type": "playerCareer_transform",
        "columns_datatypes": {
            "player_id": int,
            "start_year": str, # span value will be changed in transform function
            "last_year": str, # span value will be changed in transform function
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
        "merge_keys": ["player_id", "start_year", "last_year", "matches_played"]
    },
    "playerCareer_fielding" : {
        "group": "playerCareerStat",
        "scrapingType": "espn_scraper",
        "params": {
            "class": 6,
            "filter": "advanced",
            "orderby": "player",
            "page": 1,
            "size": 200,
            "template": "results",
            "trophy": 117,
            "type": "fielding"
            },
            "table_index": 2,
            "columns": [
                "player_id",
                "span",
                "matches_played",
                "innings_fielding",
                "dismissals",
                "catches",
                "stumpings",
                "catches_wicketkeeper",
                "catches_fielder",
                "max_dismissals",
                "dismissals_per_innings"
            ],
            "transform_type": "playerCareer_transform",
            "columns_datatypes": {
                "player_id": int,
                "start_year": str, # span value will be changed in transform function
                "last_year": str, # span value will be changed in transform function
                "matches_played": int,
                "innings_fielding": int,
                "dismissals": int,
                "catches": int,
                "stumpings": int,
                "catches_wicketkeeper": int,
                "catches_fielder": int,
                "max_dismissals": int, # value = ( 1 (1ct 0st)	), after transform it will become int = 1
                "max_dismissals_ct": int, # value = ( 1 (2ct 0st)	), after transform it will become int = 2
                "max_dismissals_st": int, # value = ( 1 (1ct 0st)	), after transform it will become int = 0
                "dismissals_per_innings": float
            },
            "primary_key": ["player_id"],
            "merge_keys": ["player_id", "start_year", "last_year", "matches_played"]
        }
}

# MatchesStat Configuration 
matchStat = {
    
    "matchesStat_result" : {
        "group": "matchStat",
        "scrapingType": "espn_scraper",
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
        "columns": [
            "team_id",
            "result",
            "margin", # margin value will be 140 runs or 5 wickets, after transform it will become int = 140 or 5
            "balls_remaining",
            "toss_result",
            "batting_position",
            "opposition_id",
            "ground_id",
            "match_date"
        ],
        "transform_type": "matchStat_transform",
        "columns_datatypes": {
            "team_id": int,
            "result": str,
            "margin": int, # e.g. 140 runs or 5 wickets, after transform it will become int = 140 or 5
            "margin_type": str, # e.g. "runs" or "wickets"
            "balls_remaining": int,
            "toss_result": str,
            "batting_position": int,
            "opposition_id": int,
            "ground_id": int,
            "match_date": str,
            "match_id": str  # this will be created in transform function using ground_id and match_date e.g. "ground_id": 123, "match_date": "8 apr 2008" or "match_date": "08/04/2008" or "match_date": "2008-04-08" will create match_id = 1234567890
        },
        "primary_key": ["match_id"],
        "merge_keys": ["team_id", "opposition_id", "ground_id", "match_date"]
    },
    "matchesStat_match" : {
        "group": "matchStat",
        "scrapingType": "espn_scraper",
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
        "table_index": 1,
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
        "transform_type": "matchStat_transform",
        "columns_datatypes": {
            "team_id": int,
            "runs_match": int,
            "wickets_match": int,
            "balls_match": int,
            "average_run_wkt": float,
            "runs_per_over": float,
            "result": str,
            "opposition_id": int,
            "ground_id": int,
            "match_date": str,
            "match_id": str  # this will be created in transform function using ground_id and match_date
        },
        "primary_key": ["match_id"],
        "merge_keys": ["team_id", "opposition_id", "ground_id", "match_date"]
    }
}

venueStats = {
    
    "venueStat_teamRecords" : {
        "group": "venueStats",
        "scrapingType": "espn_scraper",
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
        "columns": [
            "venue_id",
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
            "highest_score_venue",
            "lowest_score_venue"
        ],
        "transform_type": "venueStats_transform",
        "columns_datatypes": {
            "venue_id": int,
            "total_matches_venue": int,
            "matches_won_venue": int,
            "matches_lost_venue": int,
            "matches_tied_venue": int,
            "matches_no_result_venue": int,
            "win/loss_ratio_venue": float,
            "average_runs_venue": float,
            "runs_per_over_venue": float,
            "total_team_innings": int,
            "highest_score_venue": int,
            "lowest_score_venue": int
        },
        "primary_key": ["venue_id"],
        "merge_keys": ["venue_id", "total_matches_venue"]
    },
    "venueStat_allRounders" : {
        "group": "venueStats",
        "scrapingType": "espn_scraper",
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
        "columns": [
            "venue_id",
            "span",
            "total_matches_venue",
            "total_runs_venue",
            "highest_score_inning_venue", # value = 100*, after transform it will become int = 100 with new column out = False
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
        "transform_type": "venueStats_transform",
        "columns_datatypes": {
            "venue_id": int,
            "span": str,
            "total_matches_venue": int,
            "total_runs_venue": int,
            "highest_score_inning_venue": int,
            "out": bool, # True if player is out, False if not out (e.g. 100*) "*" tells that player is not out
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
        "merge_keys": ["venue_id", "span", "total_matches_venue"]
    }
}

# End of recent edits