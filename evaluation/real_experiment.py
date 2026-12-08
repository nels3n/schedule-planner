
from planner.builder import schedule_meetings,schedule_features
from planner.scoring import score_schedule
from planner.learner import predict,update,STARTING_WEIGHTS
from evaluation.simulation import student_pick
from evaluation.experiment import accuracy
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

def run_real_experiment(pairs,learning_rate):
    # first 20 pairs
    train_pairs = pairs[:20]
    # next 200
    test_pairs = pairs[20:220]
    # set to starting weights because update() never changes dictionary given
    # baseline is untouched because it does not learn
    learner_weights = STARTING_WEIGHTS
    # lists for accuracies of learner and baseline
    learner_acc = []
    baseline_acc = []
    # starting point is 0 for both
    learner_acc.append(accuracy(test_pairs,learner_weights))
    baseline_acc.append(accuracy(test_pairs,STARTING_WEIGHTS))
    # looping over training pairs
    for pair in train_pairs:
        # predict with pair's scheudle and learner's current weights
        learn_predict = predict(pair["a"],pair["b"],learner_weights)
        # if wrong answer
        if learn_predict != pair["answer"]:
            # update leaner_weights
            learner_weights = update(pair["a"],pair["b"],learner_weights,pair["answer"],learning_rate)
        learner_acc.append(accuracy(test_pairs,learner_weights))
        baseline_acc.append(accuracy(test_pairs,STARTING_WEIGHTS))
    return learner_acc, baseline_acc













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

 
for lr in [0.1, 0.5, 1.0]:
    print(f"--- Learning rate {lr} ---")
    random.seed(42)
    for num, student in students.items():
        schedules = generate_all_schedules(student["courses"], courses)
        valid = valid_schedules(schedules, groups, shifts.get(num, []))
        features = student_feature_list(student, valid, groups, buildings)
        pairs = make_real_pairs(features, student["weights"])
        learner, baseline = run_real_experiment(pairs, lr)
        print(f"Student {num}")
        print(f"Learner: {learner[0]:.1%} -> {learner[-1]:.1%}")
        print(f"Baseline: {baseline[0]:.1%} -> {baseline[-1]:.1%}")
    # output 
# --- Learning rate 0.1 ---
# Student 1
# Learner: 100.0% -> 100.0%
# Baseline: 100.0% -> 100.0%
# Student 2
# Learner: 53.5% -> 53.5%
# Baseline: 53.5% -> 53.5%
# Student 3
# Learner: 95.5% -> 95.5%
# Baseline: 95.5% -> 95.5%
# Student 4
# Learner: 77.5% -> 77.5%
# Baseline: 77.5% -> 77.5%
# Student 5
# Learner: 100.0% -> 100.0%
# Baseline: 100.0% -> 100.0%
# --- Learning rate 0.5 ---
# Student 1
# Learner: 100.0% -> 100.0%
# Baseline: 100.0% -> 100.0%
# Student 2
# Learner: 53.5% -> 59.5%
# Baseline: 53.5% -> 53.5%
# Student 3
# Learner: 95.5% -> 95.5%
# Baseline: 95.5% -> 95.5%
# Student 4
# Learner: 77.5% -> 77.5%
# Baseline: 77.5% -> 77.5%
# Student 5
# Learner: 100.0% -> 100.0%
# Baseline: 100.0% -> 100.0%
# --- Learning rate 1.0 ---
# Student 1
# Learner: 100.0% -> 100.0%
# Baseline: 100.0% -> 100.0%
# Student 2
# Learner: 53.5% -> 76.5%
# Baseline: 53.5% -> 53.5%
# Student 3
# Learner: 95.5% -> 95.5%
# Baseline: 95.5% -> 95.5%
# Student 4
# Learner: 77.5% -> 78.0%
# Baseline: 77.5% -> 77.5%
# Student 5
# Learner: 100.0% -> 100.0%
# Baseline: 100.0% -> 100.0%
