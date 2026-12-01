"""Workout tracking tests: completion persistence, camera
logging, progress, and the spoken-summary text. The log
file is redirected to a temp path."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app.workout as workout

workout._LOG = Path(tempfile.mkdtemp()) / "workout_log.json"

WS = [{"name": "Quad sets", "detail": "2 x 10"},
      {"name": "Push-ups", "detail": "3 x 8"},
      {"name": "Glute bridges", "detail": "2 x 12"}]


def main():
    assert workout.completed_today() == set()
    assert "not started" in workout.summary_text(WS)

    workout.complete("Quad sets")
    assert workout.completed_today() == {"Quad sets"}
    assert workout.progress(WS) == {"done": 1, "total": 3}

    workout.log_camera("Push-ups", 8)
    workout.log_camera("Push-ups", 8)
    assert "Push-ups" in workout.completed_today()
    cam = workout.camera_today()
    assert len(cam) == 2 and sum(c["reps"] for c in cam) == 16

    text = workout.summary_text(WS)
    assert "2 of 3" in text and "16 camera-counted reps" in text, text
    assert "Glute bridges" in text  # still-to-go is named

    workout.complete("Quad sets", done=False)
    assert "Quad sets" not in workout.completed_today()

    workout.complete("Glute bridges")
    workout.complete("Quad sets")
    text = workout.summary_text(WS)
    assert "full list" in text, text

    print("WORKOUT TRACKING PASS: complete/camera/progress/summary")


if __name__ == "__main__":
    main()
