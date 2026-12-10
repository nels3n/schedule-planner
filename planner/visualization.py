import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

def draw_schedule(ax, meetings):
    days = ["Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday", "Sunday"]

    ax.set_xlim(0, 7)
    ax.set_ylim(1440, 0)

    ax.set_xticks([0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5])
    ax.set_xticklabels(["Mon", "Tue", "Wed", "Thu",
                        "Fri", "Sat", "Sun"])
    ax.xaxis.tick_top()

    ax.set_yticks(range(0, 1441, 60))
    ax.set_yticklabels(range(25))
    ax.grid(alpha=0.2)

    for meeting in meetings:
        start = meeting["start_time"]
        end = meeting["end_time"]
        duration = end - start

        course = meeting["subject"] + " " + str(meeting["course_num"])

        for day in meeting["days"]:
            x = days.index(day)

            block = Rectangle((x + 0.05, start), 0.9,
                              duration, color="lightblue")

            ax.add_patch(block)

            ax.text(x + 0.5, start + duration / 2,
                    course, ha="center", va="center",
                    fontsize=8)


def compare_schedules(meetings_a, meetings_b):
    fig, axes = plt.subplots(1, 2, figsize=(14, 8))

    draw_schedule(axes[0], meetings_a)
    draw_schedule(axes[1], meetings_b)

    axes[0].set_title("Schedule A", pad=25)
    axes[1].set_title("Schedule B", pad=25)

    plt.tight_layout()
    plt.show()

def show_schedule(meetings):
    fig, ax = plt.subplots(1, 1, figsize=(8, 8))

    draw_schedule(ax, meetings)

    ax.set_title("Recommended Schedule", pad=25)

    plt.tight_layout()
    plt.show()