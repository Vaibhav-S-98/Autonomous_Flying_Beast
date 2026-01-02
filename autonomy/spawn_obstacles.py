import json
import omni.ext
import omni.usd
from isaacsim.core.utils.prims import create_prim

OBSTACLE_FILE = "/home/vsaini/Projects/autonomous_drone/autonomy/obstacles.json"

ASSETS = {
    "tree": "omniverse://NVIDIA/Assets/Vegetation/Trees/Pine/Pine.usd",
    "house": "omniverse://NVIDIA/Assets/Buildings/Residential/House.usd",
    "wall": "omniverse://NVIDIA/Assets/Props/Construction/ConcreteBarrier.usd",
}

def ned_to_isaac(north, east, z=0.0):
    return north, -east, z

class ObstacleSpawnerExtension(omni.ext.IExt):
    def on_startup(self, ext_id):
        print("[ObstacleSpawner] Extension started")

        stage = omni.usd.get_context().get_stage()
        if stage is None:
            print("[ObstacleSpawner] No stage loaded yet")
            return

        try:
            with open(OBSTACLE_FILE, "r") as f:
                obstacles = json.load(f)
        except:
            print("[ObstacleSpawner] No obstacles.json found")
            return

        create_prim("/World/Obstacles", "Xform")

        for i, obs in enumerate(obstacles):
            obs_type = obs.get("type", "tree")
            north = obs.get("north", 0.0)
            east = obs.get("east", 0.0)

            asset = ASSETS.get(obs_type)
            if not asset:
                print(f"[ObstacleSpawner] Unknown type: {obs_type}")
                continue

            x, y, z = ned_to_isaac(north, east)

            prim_path = f"/World/Obstacles/{obs_type}_{i}"

            print(f"[ObstacleSpawner] Spawning {obs_type} at {x}, {y}, {z}")

            create_prim(
                prim_path=prim_path,
                prim_type="Xform",
                position=[x, y, z],
                usd_path=asset
            )

    def on_shutdown(self):
        print("[ObstacleSpawner] Extension shutdown")
