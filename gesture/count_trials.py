"""A guided finger-count check that records labels and never records images."""
import json
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path


FINGERS = ("thumb", "index", "middle", "ring", "pinky")
COMBINATIONS = tuple(
    extended
    for size in range(len(FINGERS) + 1)
    for extended in combinations(FINGERS, size)
)
PROMPTS = (*COMBINATIONS, None)


class CountTrials:
    def __init__(self, path):
        self.path = Path(path)
        self.started_at = datetime.now(timezone.utc).isoformat()
        self.attempts = []
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("x") as handle:
            json.dump(self.report(), handle, indent=2)
            handle.write("\n")

    @property
    def complete(self):
        return len(self.attempts) == len(PROMPTS)

    def prompt(self):
        fingers = PROMPTS[len(self.attempts)]
        if fingers is None:
            return "Empty frame: lower your hand"
        pose = "Close your fist" if not fingers else "Extend " + ", ".join(fingers)
        return f"{len(self.attempts) + 1}/{len(COMBINATIONS)}  {pose}"

    def record(self, reading):
        expected = PROMPTS[len(self.attempts)]
        expected_count = len(expected) if expected is not None else None
        no_hand = expected is None
        if reading is None:
            count_correct = fingers_correct = None
        elif no_hand:
            count_correct = fingers_correct = reading.state == "no_hand"
        else:
            count_correct = reading.state == "hand" and reading.count == expected_count
            fingers_correct = reading.state == "hand" and reading.extended == expected

        self.attempts.append({
            "expected_fingers": expected, "expected_count": expected_count,
            "expected_no_hand": no_hand, "skipped": reading is None,
            "observed": reading.as_json() if reading is not None else None,
            "count_correct": count_correct, "fingers_correct": fingers_correct,
        })
        path = self.path.with_name(self.path.name + ".tmp")
        path.write_text(json.dumps(self.report(), indent=2) + "\n")
        path.replace(self.path)

    def report(self):
        combinations = [row for row in self.attempts if not row["expected_no_hand"]]
        empty_frame = next((row for row in self.attempts if row["expected_no_hand"]), None)
        return {
            "format_version": 1, "started_at": self.started_at,
            "finished": self.complete, "planned_combinations": len(COMBINATIONS),
            "summary": {
                "attempted": sum(not row["skipped"] for row in combinations),
                "skipped": sum(row["skipped"] for row in combinations),
                "correct_count": sum(row["count_correct"] is True for row in combinations),
                "correct_fingers": sum(row["fingers_correct"] is True for row in combinations),
                "empty_frame_correct": empty_frame["count_correct"] if empty_frame is not None else None,
            },
            "trials": self.attempts,
        }
