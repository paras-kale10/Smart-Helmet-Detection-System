violation_count = {}

def is_helmet_violation(labels):
    return "person" in labels and "helmet" not in labels

def update_violation(person_id):
    violation_count[person_id] = violation_count.get(person_id, 0) + 1
    return violation_count[person_id]
