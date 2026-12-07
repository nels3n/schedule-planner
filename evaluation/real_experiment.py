
from planner.builder import schedule_meetings,schedule_features

def student_feature_list(student, valid, groups, buildings):
    """This function will get a schedules meetings with schedule_meetings, features with schedule features,
    append features to a dictionary to the list and return """
    feature_list = []
    for schedules in valid:
        meetings = schedule_meetings(schedules,groups)
        features = schedule_features(meetings,buildings,student["sleep_start"],student["sleep_end"])
        feature_list.append(features)
    return feature_list



if __name__ == "__main__":
    from planner.loader import load_sections, load_buildings, load_students, load_shifts
    from planner.builder import group_by_crn, sections_by_course, generate_all_schedules, valid_schedules

    # load the data
    sections = load_sections("data/MTSU Classes Dataset.csv")
    buildings = load_buildings("data/buildings.json")
    students = load_students("data/MTSU Students Dataset.csv")
    shifts = load_shifts("data/MTSU Students Work.csv")

    # set up the builder
    groups = group_by_crn(sections)
    courses = sections_by_course(groups)

    # Student 1: valid schedules, then features for each one
    num = "1"
    student = students[num]
    schedules = generate_all_schedules(student["courses"], courses)
    valid = valid_schedules(schedules, groups, shifts.get(num, []))
    features = student_feature_list(student, valid, groups, buildings)

    print(len(features))
    print(features[0])
