from planner.loader import load_sections, load_buildings, load_students, load_shifts, minutes_to_time
from planner.builder import group_by_crn, sections_by_course, generate_all_schedules, valid_schedules
from evaluation.real_experiment import run_all_experiments, plot_student

def print_student_profile(num,student,shifts,valid_count):
    """This fucntion will print the student, courses taken, work shifts for the week, dislikes, and all valid schedules
    after it will then show the baseline accuracy and where the plot to show learning rate vs baseline accuracy is saved"""
    print(f"========== Student {num} =========")
    print(f"Courses: {', '.join(student['courses'])}")
    print(f"Work:")
    for shift in shifts:
        days = ', '.join(shift['days'])
        start = minutes_to_time(shift['start_time'])
        end = minutes_to_time(shift['end_time'])
        print(f" {days} {start}-{end}")
    dislikes = []
    for key,value in student['weights'].items():
        dislikes.append(f"{key} {int(value)}")
    print(f"Dislikes: {', '.join(dislikes)}")
    print(f"Valid Schedules: {valid_count}")
    

def print_student_results(num,results):
    baseline = results[1.0][num]['baseline']
    print(f"Baseline Accuracy: {baseline[-1]:.1%}")
    for lr in results:
        learner = results[lr][num]['learner']
        diff = (learner[-1] - baseline[-1])*100
        print(f" LR {lr}: {learner[0]:.1%} -> {learner[-1]:.1%} ({diff:+.1f} vs baseline)")
    print(f"Plot saved: results/student_{num}.png")
    print()


if __name__ == "__main__":
    sections = load_sections("data/MTSU Classes Dataset.csv")
    buildings = load_buildings("data/buildings.json")
    students = load_students("data/MTSU Students Dataset.csv")
    shifts = load_shifts("data/MTSU Students Work.csv")

    groups = group_by_crn(sections)
    courses = sections_by_course(groups)
    results = run_all_experiments(students, shifts, groups, courses, buildings, [0.1, 0.5, 1.0], [1, 2, 3, 4, 5])

    for num, student in students.items():
        student_shifts = shifts.get(num, [])
        schedules = generate_all_schedules(student["courses"], courses)
        valid = valid_schedules(schedules, groups, student_shifts)
        print_student_profile(num, student, student_shifts, len(valid))
        plot_student(num,results)
        print_student_results(num,results)
