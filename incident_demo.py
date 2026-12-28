"""One fictional incident. Input events have already passed detection filters."""
import json


def observe(state, event_id, camera):
    if event_id in state["seen"]:
        return None
    state["seen"].append(event_id)
    if camera in state["sent"]:
        return None
    state["sent"].append(camera)
    return camera


def replay():
    state = {"seen": [], "sent": [], "reminders": True}
    events = [("1", "A"), ("1", "A"), ("2", "A"), ("3", "B"),
              ("4", "A"), ("5", "C")]
    alerts = []
    for index, (event, camera) in enumerate(events):
        if index == 4:
            state["reminders"] = False
            state = json.loads(json.dumps(state))  # restart with saved incident
        result = observe(state, event, camera)
        if result:
            alerts.append(result)
    return alerts


if __name__ == "__main__":
    assert replay() == ["A", "B", "C"]
    print("New camera alerts:", *replay())
