# Schedule Planner Assistant - Independent Idea

## Team
- Anand Raju: Evaluator and Output
- John Galeas-Zhuang: Data and Organizer
- Nel Quintanilla: Planner and Learning

## Overview
This project is a class schedule planner for MTSU students. It builds every valid schedule from real Spring 2027 class sections, removing any that have conflicts or overlap a student's work schedule. Each schedule is scored on five features: gaps between classes (hours), walk (walking time between classes that are back to back in minutes), early (classes before or at 8am), friday (having class on Fridays), and sleep_lost (hours per week of class that fall inside the student's preferred sleep window). The planner then learns what the student prefers from choices between two schedules, updating its feature weights each time it is wrong.

## How it works
1. The student enters their classes, work shifts, and sleep schedule.
2. The planner builds every valid schedule and filters out conflicting classes/courses and overlaps work shifts.
3. Each schedule is scored on five features: gaps, walk, early, fridays, sleep_lost
4. The planner predicts which of two schedules the student will prefer.
5. The student picks one. In our simulation, a fake student picks using hidden weights the planner cannot see.
6. If the planner guesses wrong, it updates its feature weights.

## Installation
Tested on Python 3.13.2.

```
git clone https://github.com/nels3n/schedule-planner.git
cd schedule-planner
pip3 install -r requirements.txt
```

## How to run
Run all commands from the top `schedule-planner` folder.

**Full simulation (start here):**
```
python3 main.py
```
Simulates 5 students. For each student it prints their courses, work shifts,  valid schedules, and dislikes then the learner's accuracy before and after training at each learning rate, compared with the baseline. It saves one plot per student to `results/`. Takes roughly 5-10 seconds.

**Experiment only:**
```
python3 -m evaluation.real_experiment
```
Runs the same experiment without profiles. Prints a short summary for each student grouped by learning rate and saves the same plots to `results/`.

**Interactive planner:**
```
python3 -m planner.main2
```
Runs the interactive planner located in planner/main2.py. The student enters their courses and preferred sleep schedule, compares two schedules displayed side by side, and enters their choice after closing the plot. The planner recommends a personalized schedule after up to 10 comparisons.

## How we measure improvement
We compare the planner against a baseline that does not learn, using the prediction accuracy as our number to be tracked over test pairs. For each student we make pairs from their valid schedules. The first 20 pairs are used for training and the next 200 are test pairs that are never used for learning, so the planner cannot memorize. After each training pick, we measure prediction accuracy on the test pairs. We test learning rates 0.1, 0.5, and 1.0, and average every result over 5 random seeds.

## Results
The plots are saved in the `results/` folder, one per student:
`student_1.png` through `student_5.png`.

Each plot shows prediction accuracy on 200 held-out test pairs (y-axis) after each of the 20 training picks (x-axis). There are 4 lines: the baseline (a planner that does not learn), and the learner at learning rates 0.1, 0.5, and 1.0. All results averaged over 5 random seeds.

**Main finding:** Learning rate 1.0 worked best. For Student 2 it raised accuracy from 58.0% to 76.4%, and for Student 4 from 75.0% to 91.8%. Learning rate 0.1 was too small to help, and slightly hurt Student 4.

**Flat lines:** Students 1, 3, and 5 show all lines stacked on top of each other because the learner never got a pair wrong for those students. The learner needs a wrong pair to update its weights. Student 5 is a control. Equal dislikes rank schedules the same way as the planner's equal starting weights, so it is already correct.

## Data sources
- Class sections: Spring 2027 sections from PipelineMT class search, collected November 19. Includes CSCI plus courses in ENGL, MATH, COMM, CHEM, ect. so classes span multiple buildings.
- Buildings 71 campus buildings; with coordinates from the MTSU campus map and Google Maps (`data/buildings.json`).
- Students and work shifts: 5 students from MTSU
(`data/MTSU Students Dataset.csv`, `data/MTSU Students Work.csv`)

*Unofficial student project for CSCI 4350.*
