from planner.loader import load_sections
import itertools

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

    












if __name__ == "__main__":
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

