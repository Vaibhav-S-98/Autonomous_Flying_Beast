import asyncio
from mavsdk import System


class StateNode:
    def __init__(self, system_address: str = "udp://:14540"):
        self._system_address = system_address
        self.drone: System | None = None

    async def connect(self):
        self.drone = System()
        await self.drone.connect(system_address=self._system_address)

        print("[StateNode] Waiting for drone connection...")
        async for state in self.drone.core.connection_state():
            if state.is_connected:
                print("[StateNode] Connected to drone.")
                break

        print("[StateNode] Waiting for global/home position...")
        async for health in self.drone.telemetry.health():
            if health.is_global_position_ok and health.is_home_position_ok:
                print("[StateNode] Global and home position OK.")
                break

    async def get_position_ned(self):
        """
        Returns (north, east, down) in meters from PX4's local frame.
        """
        if self.drone is None:
            raise RuntimeError("Drone not connected in StateNode")

        async for pos in self.drone.telemetry.position_velocity_ned():
            return (
                pos.position.north_m,
                pos.position.east_m,
                pos.position.down_m,
            )

    async def get_in_air(self) -> bool:
        if self.drone is None:
            raise RuntimeError("Drone not connected in StateNode")

        async for in_air in self.drone.telemetry.in_air():
            return in_air

    # You can add more getters: attitude, velocity, battery, etc.


async def _test():
    node = StateNode()
    await node.connect()
    pos = await node.get_position_ned()
    print(f"[StateNode] Position NED: {pos}")


if __name__ == "__main__":
    asyncio.run(_test())
