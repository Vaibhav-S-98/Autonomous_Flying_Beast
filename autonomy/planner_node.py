import json
from pathlib import Path


class PlannerNode:
    def __init__(self, mission_file: str):
        self.mission_file = Path(mission_file)
        self.waypoints = []

    def load_mission(self):
        with self.mission_file.open("r") as f:
            data = json.load(f)

        if data.get("frame") != "local_ned":
            raise ValueError("Only 'local_ned' frame is supported for now")

        self.waypoints = data["waypoints"]
        print(f"[PlannerNode] Loaded {len(self.waypoints)} waypoints.")

    def get_waypoints(self):
        return self.waypoints
