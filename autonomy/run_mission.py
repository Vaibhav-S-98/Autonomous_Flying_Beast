import asyncio
from pathlib import Path
from spawn_obstacles import spawn_all_obstacles

from state_node import StateNode
from controller_node import ControllerNode
from planner_node import PlannerNode
from mavsdk.offboard import VelocityNedYaw


async def goto_relative_ned(drone, state_node: StateNode, ctrl_node: ControllerNode,
                            north, east, down, speed=1.0):
    """
    Move to a point (relative offset) using a simple P-like controller in NED.
    """
    print(f"[Mission] Going to relative NED: N={north}, E={east}, D={down}")

    # Get starting reference
    start_n, start_e, start_d = await state_node.get_position_ned()
    target_n = start_n + north
    target_e = start_e + east
    target_d = start_d + down

    def compute_cmd(curr, target, k=0.5, max_speed=speed):
        err = target - curr
        v = k * err
        if v > max_speed:
            v = max_speed
        if v < -max_speed:
            v = -max_speed
        return v, abs(err)

    while True:
        curr_n, curr_e, curr_d = await state_node.get_position_ned()

        vn, err_n = compute_cmd(curr_n, target_n)
        ve, err_e = compute_cmd(curr_e, target_e)
        vd, err_d = compute_cmd(curr_d, target_d)

        await ctrl_node.set_velocity_ned(vn, ve, vd, yaw_deg=0.0)

        if err_n < 0.2 and err_e < 0.2 and err_d < 0.3:
            print("[Mission] Reached waypoint (within tolerance).")
            break

        await asyncio.sleep(0.1)


async def main():
    # 1. Setup state + planner + controller
    state = StateNode()
    await state.connect()

    planner = PlannerNode("mission_waypoints.json")
    planner.load_mission()

    ctrl = ControllerNode(state.drone)

    world = World.instance()
    spawn_all_obstacles(world)

    # 2. Arm and takeoff
    await ctrl.arm_and_takeoff()

    # 3. Start offboard
    if not await ctrl.start_offboard():
        return

    # 4. Execute mission waypoints
    for i, wp in enumerate(planner.get_waypoints()):
        print(f"[Mission] Executing waypoint {i}: {wp}")
        await goto_relative_ned(
            state.drone,
            state,
            ctrl,
            north=wp["north"],
            east=wp["east"],
            down=wp["down"],
            speed=1.5,
        )

    # 5. Stop offboard, land
    await spawn_all_obstacles()
    await ctrl.stop_offboard()
    await ctrl.land()
    print("[Mission] Mission complete.")


if __name__ == "__main__":
    asyncio.run(main())
