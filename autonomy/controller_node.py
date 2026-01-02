import asyncio
from mavsdk import System
from mavsdk.offboard import OffboardError, VelocityNedYaw


class ControllerNode:
    def __init__(self, drone: System):
        self.drone = drone

    async def arm_and_takeoff(self, takeoff_wait: float = 8.0):
        print("[ControllerNode] Arming...")
        await self.drone.action.arm()

        print("[ControllerNode] Taking off...")
        await self.drone.action.takeoff()
        await asyncio.sleep(takeoff_wait)
        print("[ControllerNode] Takeoff complete.")

    async def start_offboard(self) -> bool:
        print("[ControllerNode] Starting offboard...")
        await self.drone.offboard.set_velocity_ned(
            VelocityNedYaw(0.0, 0.0, 0.0, 0.0)
        )
        try:
            await self.drone.offboard.start()
            print("[ControllerNode] Offboard started.")
            return True
        except OffboardError as error:
            print(f"[ControllerNode] Offboard start failed: {error._result}")
            await self.drone.action.disarm()
            return False

    async def stop_offboard(self):
        print("[ControllerNode] Stopping offboard...")
        try:
            await self.drone.offboard.stop()
        except OffboardError as error:
            print(f"[ControllerNode] Offboard stop failed: {error._result}")

    async def set_velocity_ned(self, north, east, down, yaw_deg=0.0):
        await self.drone.offboard.set_velocity_ned(
            VelocityNedYaw(
                north_m_s=north,
                east_m_s=east,
                down_m_s=down,
                yaw_deg=yaw_deg,
            )
        )

    async def land(self):
        print("[ControllerNode] Landing...")
        await self.drone.action.land()
        # optional: await wait to disarm


async def _test():
    from state_node import StateNode

    state = StateNode()
    await state.connect()

    ctrl = ControllerNode(state.drone)
    await ctrl.arm_and_takeoff()
    if await ctrl.start_offboard():
        for _ in range(50):
            await ctrl.set_velocity_ned(1.0, 0.0, 0.0, 0.0)
            await asyncio.sleep(0.1)
        await ctrl.stop_offboard()
    await ctrl.land()


if __name__ == "__main__":
    asyncio.run(_test())
