
from planner.builder import schedule_meetings,schedule_features
from planner.scoring import score_schedule
from planner.learner import predict,update,STARTING_WEIGHTS
from evaluation.simulation import student_pick
import random
import itertools

def student_feature_list(student, valid, groups, buildings):
    """This function will get a schedules meetings with schedule_meetings, features with schedule features,
    append features to a dictionary to the list and return """
    feature_list = []
    for schedules in valid:
        meetings = schedule_meetings(schedules,groups)
        features = schedule_features(meetings,buildings,student["sleep_start"],student["sleep_end"])
        feature_list.append(features)
    return feature_list

def make_real_pairs(feature_list, weights):
    """This function will return all the usable pairs, shuffled, and returns every non tied pair of the student's real schedules with the student's pick for each """
    possible_pairs = list(itertools.combinations(feature_list,2))
    random.shuffle(possible_pairs)
    pairs = []
    # tuple of two feature dictionaries so unpack
    for a,b in possible_pairs:
        a_score = score_schedule(a,weights)
        b_score = score_schedule(b,weights)
        # if tie skip
        if a_score == b_score:
            continue
        answer = student_pick(a,b,weights)
        pairs.append({"a": a, "b": b, "answer": answer})
    return pairs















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

    pairs = make_real_pairs(features, student["weights"])
    print(len(pairs))
    print(pairs[0])
