from planner.loader import load_sections,load_buildings
import itertools
import math

# cut off for hwhat early means "8:00 AM"
EARLY_CUTOFF = 480
# cut off for what gap means between classes as in breaks between class for students set at 30 minutes
MIN_GAP = 30
# for haversine fomrula in walk_minutes 
EARTH_RADIUS = 6371000
WALK_BUFFER = 1.3
WALK_SPEED = 80 # meters per minute

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

def group_by_crn(meetings):
    """This function groups meetings by crn"""
    # empty dictionary
    groups = {}
    # for each meetings in crn is not in groups append 
    for meeting in meetings:
        crn = meeting["crn"]
        if crn not in groups:
            # every crn starts an empty list with meetings ready to be added
            groups[crn] = []
            # append correlating meeting
        groups[crn].append(meeting)
    return groups

def sections_by_course(groups):
    """This function will take the groups, loop over them and extract them using the course num and subject not crn"""
    # empty dictionary
    courses = {}
    # loop thorugh the crns and meetings from groups
    for crn,crn_meetings in groups.items():
        # get the first meeting
        first = crn_meetings[0]
        # the key is the subject and number so ouput looks like "CSCI 1170"
        course_key = f"{first['subject']} {first['course_num']}"
        # if not in courses add the key to a empty list and append
        if course_key not in courses:
            courses[course_key] = []
        courses[course_key].append(crn)
    return courses

def generate_all_schedules(student_courses,courses):
    """This function will make every possible combination of courses"""
    # empty list of CRN lists
    section_lists = []
    for course in student_courses:
        # courses crn list
        section_lists.append(courses[course])
        # unpack the courses
    return list(itertools.product(*section_lists))

def meetings_overlap(m1,m2):
    """This function returns true if two meetings share a day and their times overlap"""
    
    # if they share a day
    shared_day = False
    for day in m1["days"]:
        if day in m2["days"]:
            shared_day = True

    if not shared_day:
        return False
    
    # one meetings start compared to the others end and vice versa
    if (m2["start_time"] < m1["end_time"]) and  (m1["start_time"] < m2["end_time"]):
        return True
    return False
    
def schedule_meetings(schedule,groups):
    """ this functions schedules meetings """
    # empty list 
    new_schedule = []
    for crn in schedule:
        # varaible to hold tuple of the meeting crns
        crn_meeting = groups[crn]
        # crn_meeting is a tuple so extend instead of append
        new_schedule.extend(crn_meeting)
    return new_schedule

def has_conflict(meetings):
    """This function will return True if any two meetings in a schedule clash"""
    for m1, m2 in itertools.combinations(meetings,2):
        if meetings_overlap(m1,m2):
            # found a clash
            return True 
        # no clashes
    return False

def valid_schedules(schedules,groups):
    """This function will return a vlid list of schedules"""
    valid = []
    for s in schedules:
        meetings = schedule_meetings(s,groups)
        if has_conflict(meetings) == False:
            valid.append(s)
    return valid

def has_friday(meetings):
    """Returns 1 for meetings with a Friday"""
    for meeting in meetings:
        if "Friday" in meeting["days"]:
            return 1
    return 0

def has_early(meetings):
    """Returns 1 for early 8:00 AM meetings"""
    for meeting in meetings:
        if meeting["start_time"] <= EARLY_CUTOFF:
            return 1
    return 0

def total_gaps(meetings):
    """This function returns the total amount of gaps for a week given the schedule"""
    total = 0
    for day in WEEKDAYS:
        # variable for collecting meetings on specific days
        day_meetings = []
        # go through meetings every day of the week
        for meeting in meetings:
            if day in meeting["days"]:
                day_meetings.append(meeting)
        # sort by start_time
        day_meetings = sorted(day_meetings, key=lambda t:t["start_time"])
        # compare meetings from length of day meetings total -1
        for i in range(len(day_meetings) - 1):
            # gap is difference in meetings
            gap = day_meetings[i + 1]["start_time"] - day_meetings[i]["end_time"]
            # if larger than the 30 minute minimum gap
            if gap > MIN_GAP:
                # add gap
                total += gap
    # for hours
    return total / 60

def walk_minutes(code1,code2,buildings):
    """This function will get both lat and lon from 2 buildings calculate with haversine formula
    multiply by buffer for paths not straight and divide by 80 which is meters per minue walking to get minutes"""

    # if code1 and code2 for building are same then 0 like - KOM and KOM or both/either not in buildings
    if code1 == code2 or code1 not in buildings or code2 not in buildings:
        return 0
    # get both coords from buildings
    get_coords1 = buildings[code1]
    get_coords2 = buildings[code2]
    # convert to radians for all 4 
    # building 1
    lat1 = math.radians(get_coords1["lat"])
    lon1 = math.radians(get_coords1["lon"])
    # building 2
    lat2 = math.radians(get_coords2["lat"])
    lon2 = math.radians(get_coords2["lon"])
    # difference in latitudes
    dlat = lat2 - lat1
    # difference in longitudes
    dlon = lon2 - lon1
    # math for a (middle step doesnt mean anyhting yet)
    a = math.sin(dlat/2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2) ** 2
    # Earth radius = 6371000 this math comes from the haversine formula to calculate walking distance in minutes
    distance = 2 * EARTH_RADIUS * math.asin(math.sqrt(a))
    # 1.3 = buffer for buildings that are not a straight line (corners, sidewalks, etc.) / 80 = walking speed in meters per minute of avg human
    return distance * WALK_BUFFER / WALK_SPEED

def total_walk(meetings, buildings):
    """This function returns the total time it takes to walk between two classes buildings"""
    total = 0
    for day in WEEKDAYS:
        # variable for collecting meetings on specific days
        day_meetings = []
        # go through meetings every day of the week
        for meeting in meetings:
            if day in meeting["days"]:
                day_meetings.append(meeting)
        # sort by start_time
        day_meetings = sorted(day_meetings, key=lambda t:t["start_time"])
        # compare meetings from length of day meetings total -1
        for i in range(len(day_meetings) - 1):
            # gap is difference in meetings
            gap = day_meetings[i + 1]["start_time"] - day_meetings[i]["end_time"]
            # if larger than the 30 minute minimum gap
            if gap <= MIN_GAP:
                time = walk_minutes(day_meetings[i + 1]["building"],day_meetings[i]["building"],buildings)
                # add gap
                total += time
            else:
                continue
    # for minutes
    return total

def sleep_lost(meetings, sleep_start, sleep_end):
    """This function will return the hours per week that classes overlap the student's sleep window"""
    total = 0
    # loop over meetings
    for meeting in meetings:
       # ends minus starts, with the max being 0 so negative 
       overlap = max(0,min(meeting["end_time"],sleep_end) - max(meeting["start_time"],sleep_start))
       result = overlap * len(meeting["days"])
       total += result
       # for hours
    return total/60 

def schedule_features(meetings,buildings,sleep_start,sleep_end):
    features = {"gaps": total_gaps(meetings),
                "walk": total_walk(meetings,buildings),
                "early": has_early(meetings),
                "friday": has_friday(meetings),
                "sleep_lost": sleep_lost(meetings,sleep_start,sleep_end)}
    return features







        









if __name__ == "__main__":
    buildings = load_buildings("data/buildings.json")
    path = "data/MTSU Classes Dataset.csv"
    result = load_sections(path)
    groups = group_by_crn(result)
    courses = sections_by_course(groups) 
   # print(len(groups))
    #print(groups["10004"])
    print(courses["CSCI 1170"])
    print(len(courses))
    # 3 lists of CRN lists 
    student_courses = ["CSCI 1170", "MATH 1910", "ENGL 1010"]
    schedules = generate_all_schedules(student_courses,courses)
    print(len(schedules))
    print(schedules[0]) 
    # Test for generate_all_schedules and schedule_meetings
    first = schedules[0]
    print(first)
    meetings = schedule_meetings(first,groups)
    print(len(meetings))
    for m in meetings:
        print(m["subject"],m["course_num"],m["days"],m["start_time"],m["end_time"])
    print(has_conflict(schedule_meetings(schedules[0],groups)))
# test valid schedules
    valid = valid_schedules(schedules, groups)
    print(len(valid))
    print(valid[:3])
# test has_early and has_friday
m0 = schedule_meetings(schedules[0], groups)
print(has_early(m0), has_friday(m0))
test = ('13437', '12008', '10542')
mt = schedule_meetings(test, groups)
print(has_early(mt), has_friday(mt))

# print(total_gaps(mt))
# print(walk_minutes("KOM", "KOM", buildings))
# print(walk_minutes("KOM", "REMOTE", buildings))

test_walk = [
    {"days": ["Monday"], "start_time": 550, "end_time": 605, "building": "KOM"},   # 9:10–10:05
    {"days": ["Monday"], "start_time": 620, "end_time": 675, "building": "SCI"},   # 10:20–11:15
    {"days": ["Monday"], "start_time": 840, "end_time": 900, "building": "KOM"},   # 2:00–3:00
]
print(total_walk(test_walk, buildings))

test_sleep = [{"days": ["Monday", "Wednesday", "Friday"], "start_time": 420, "end_time": 480}]
print(sleep_lost(test_sleep, 0, 480))

print(schedule_features(mt,buildings, 0 , 480))
