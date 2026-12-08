"""
MAX_VALUES: the max for each feature (gaps: 10 hours/week - scaled to 1, walk: 60 minutes/week - longest walk from our data is 8-10 mintues so twice a day 3 times a week is long, early: 1 (yes), friday: 1(yes), sleep_lost - nobody want to lose 10 hours of sleep - has to be a negative or it will raise the score and planner will judge good sleep as bad)
"""
MAX_VALUES = {"gaps": 10,"walk": 60, "early": 1, "friday": 1, "sleep_lost": 10}

def scale_features(schedule):
    """
    This function will take in a schedule and 
    convert every feature to 0-1 so they're comparable
    """
    # dictionary to hold the scaled values
    scaled_values = {}
    # loop through the keys of the schedule
    for key in schedule:
        # variable to hold schedule keys divided by their max values to scale
        scaled = min(schedule[key]/MAX_VALUES[key],1)
        # add to dictionary
        scaled_values[key] = scaled

    return scaled_values

def score_schedule(schedule, weights):
    """
    This function will loop over the scaled features from a schedule and 
    weights given by a student's dislikes, multiply features * weights and added up. Lower is better.
    """
    # call scale_features on schedule so scaling is not forgotten
    scaled_schedule = scale_features(schedule)
    # initiate a total
    total = 0
    # loop over keys in scaled_schedule
    for key in scaled_schedule:
       # multiply the features and weights and add them to the total
       total += scaled_schedule[key]*weights[key]

    return total