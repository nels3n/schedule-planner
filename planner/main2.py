from planner.loader import (
    load_sections,
    load_buildings,
    time_to_minutes
)

from planner.builder import (
    group_by_crn,
    sections_by_course,
    generate_all_schedules,
    valid_schedules,
    schedule_meetings,
    schedule_features
)
import math
import random
from planner.visualization import compare_schedules, show_schedule
from planner.scoring import score_schedule, scale_features
from planner.learner import STARTING_WEIGHTS, predict, update


"""Getting input from user, specifically courses"""
def intro(available_courses):
    print("=== SCHEDULE PLANNER ASSISTANT ===")
    print()
    print("Enter the classes you would like to take this semester.")
    print("Use the format 'CSCI 1170' (type 'done' when complete).")
    print()

    courses = []

    while True:
        course = input("Course: ").strip().upper()
        if course == "DONE":
            break
        elif course not in available_courses:
            print("Course not found. Please try again.")
        elif course in courses:   
            print("You have already selected this course.")
        else:
            courses.append(course)
            print("Course added successfully.")


    return courses

def get_sleep_preferences():
    print()
    print("=== SLEEP PREFERENCES ===")
    print("Enter your preferred sleeping hours in HH:MM AM/PM format.")
    print()

    sleep_start = input("Preferred bedtime: ").strip().upper()
    sleep_end = input("Preferred wake-up time: ").strip().upper()

    sleep_start = time_to_minutes(sleep_start[:-2].strip() + " " + sleep_start[-2:])
    sleep_end = time_to_minutes(sleep_end[:-2].strip() + " " + sleep_end[-2:])

    return sleep_start, sleep_end

def extract_all_features(valid, groups, buildings, sleep_start, sleep_end):
    my_dict = {}

    for schedule in valid:
        meetings = schedule_meetings(schedule, groups)

        features = schedule_features(meetings, buildings,
                                     sleep_start, sleep_end)

        my_dict[schedule] = features

    return my_dict

def score_all_schedules(all_features, weights):
    scores = {}

    for schedule in all_features:
        features = all_features[schedule]
        score = score_schedule(features, weights)

        scores[schedule] = score

    return scores

def select_schedules(scores, all_features):
    schedules = list(scores.keys())
    probabilities = []

    # Calculate softmax selection weights
    for schedule in schedules:
        probabilities.append(math.exp(-scores[schedule]))

    # Select the first schedule
    schedule_a = random.choices(schedules, weights=probabilities)[0]

    candidates = []
    probabilities_b = []

    # Find different schedules for the second choice
    for schedule in schedules:
        if scale_features(all_features[schedule]) != scale_features(all_features[schedule_a]):
            candidates.append(schedule)
            probabilities_b.append(math.exp(-scores[schedule]))

    if not candidates:
        return schedule_a, None

    # Select the second schedule
    schedule_b = random.choices(candidates, weights=probabilities_b)[0]

    return schedule_a, schedule_b

def learning_loop(all_features, groups, weights):

    for i in range(10):
        x = i + 1
        print()
        print("=== COMPARISON", x, "OF 10 ===")

        scores = score_all_schedules(all_features, weights)

        schedule_a, schedule_b = select_schedules(scores, all_features)

        if schedule_b is None:
            break

        features_a = all_features[schedule_a]
        features_b = all_features[schedule_b]

        prediction = predict(features_a, features_b, weights)

        meetings_a = schedule_meetings(schedule_a, groups)
        meetings_b = schedule_meetings(schedule_b, groups)

        compare_schedules(meetings_a, meetings_b)

        choice = input("Which schedule do you prefer? (1=A, 2=B): ")

        while choice != "1" and choice != "2":
            choice = input("Please enter 1 or 2: ")

        if choice == "1":
            answer = "A"
        else:
            answer = "B"

        if prediction != answer:
            weights = update(features_a, features_b, weights, answer)
            print("Weights updated.")
        else:
            print("Prediction was correct.")

        print("Current weights:", weights)

    return weights

def recommend_schedule(all_features, groups, weights):
    scores = score_all_schedules(all_features, weights)

    best_schedule = min(scores, key=scores.get)

    meetings = schedule_meetings(best_schedule, groups)

    print("=== RECOMMENDED SCHEDULE ===")
    print("Schedule score:", scores[best_schedule])

    show_schedule(meetings)

if __name__ == "__main__":
    path = "data/MTSU Classes Dataset.csv"
    result = load_sections(path)

    buildings = load_buildings("data/buildings.json")

    groups = group_by_crn(result)
    available_courses = sections_by_course(groups)

    print()
    print("=== AVAILABLE CLASSES TO PICK FROM ===")
    print()

    for course in sorted(available_courses):
        print(course)
    print()

    student_courses = intro(available_courses)
    sleep_start, sleep_end = get_sleep_preferences()

    print(student_courses)
    print(sleep_start, sleep_end)

    schedules = generate_all_schedules(student_courses, available_courses)

    print("Total possible schedules:", len(schedules))

    valid = valid_schedules(schedules, groups, [])

    print("Total valid schedules:", len(valid))

    if valid:
        all_features = extract_all_features(
            valid, groups, buildings, sleep_start, sleep_end
        )

        weights = STARTING_WEIGHTS.copy()

        if len(valid) >= 2:
            weights = learning_loop(all_features, groups, weights)

        print("Final learned weights:", weights)

        recommend_schedule(all_features, groups, weights)

    else:
        print("No valid schedules found.")