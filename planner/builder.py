from planner.loader import load_sections
def group_by_crn(meetings):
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

if __name__ == "__main__":
    path = "data/MTSU Classes Dataset.csv"
    result = load_sections(path)
    groups = group_by_crn(result)
    print(len(groups))
    print(groups["10004"])

    

