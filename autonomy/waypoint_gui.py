import json
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk

WAYPOINT_FILE = "mission_waypoints.json"
OBSTACLE_FILE = "obstacles.json"
MAP_IMAGE = "map_background.jpg"

PIXEL_SCALE = 0.1  # 1 pixel = 0.1 meter
CANVAS_WIDTH = 800
CANVAS_HEIGHT = 600


class MissionPlannerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Mission Planner")

        # Load background image
        self.bg_image = Image.open(MAP_IMAGE).resize((CANVAS_WIDTH, CANVAS_HEIGHT))
        self.bg_photo = ImageTk.PhotoImage(self.bg_image)

        self.canvas = tk.Canvas(root, width=CANVAS_WIDTH, height=CANVAS_HEIGHT)
        self.canvas.pack()
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.bg_photo)

        self.waypoints = []
        self.obstacles = []

        self.obstacle_type = tk.StringVar(value="tree")

        # Bind mouse events
        self.canvas.bind("<Button-1>", self.add_waypoint)
        self.canvas.bind("<Button-3>", self.add_obstacle)

        # Controls
        control_frame = tk.Frame(root)
        control_frame.pack()

        tk.Button(control_frame, text="Save Mission", command=self.save_mission).pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="Save Obstacles", command=self.save_obstacles).pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="Undo Last", command=self.undo_last).pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="Clear All", command=self.clear_all).pack(side=tk.LEFT, padx=5)

        ttk.Combobox(control_frame, textvariable=self.obstacle_type,
                     values=["tree", "house", "wall"], width=10).pack(side=tk.LEFT, padx=5)

    def canvas_to_ned(self, x, y):
        north = (y - CANVAS_HEIGHT / 2) * -PIXEL_SCALE
        east = (x - CANVAS_WIDTH / 2) * PIXEL_SCALE
        return north, east

    def ned_to_canvas(self, north, east):
        x = CANVAS_WIDTH / 2 + (east / PIXEL_SCALE)
        y = CANVAS_HEIGHT / 2 - (north / PIXEL_SCALE)
        return x, y

    def add_waypoint(self, event):
        north, east = self.canvas_to_ned(event.x, event.y)
        self.waypoints.append({"north": north, "east": east, "down": 0.0})
        self.redraw()

    def add_obstacle(self, event):
        north, east = self.canvas_to_ned(event.x, event.y)
        self.obstacles.append({"type": self.obstacle_type.get(), "north": north, "east": east})
        self.redraw()

    def undo_last(self):
        if self.waypoints:
            self.waypoints.pop()
        elif self.obstacles:
            self.obstacles.pop()
        self.redraw()

    def clear_all(self):
        self.waypoints = []
        self.obstacles = []
        self.redraw()

    def redraw(self):
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.bg_photo)

        for i, wp in enumerate(self.waypoints):
            x, y = self.ned_to_canvas(wp["north"], wp["east"])
            self.canvas.create_oval(x-5, y-5, x+5, y+5, fill="red")
            self.canvas.create_text(x, y-10, text=f"W{i+1}", fill="black")

        for i, obs in enumerate(self.obstacles):
            x, y = self.ned_to_canvas(obs["north"], obs["east"])
            color = {"tree": "green", "house": "brown", "wall": "gray"}.get(obs["type"], "black")
            self.canvas.create_rectangle(x-6, y-6, x+6, y+6, fill=color)
            self.canvas.create_text(x, y+10, text=obs["type"], fill="black")

    def save_mission(self):
        data = {"frame": "local_ned", "waypoints": self.waypoints}
        with open(WAYPOINT_FILE, "w") as f:
            json.dump(data, f, indent=4)
        messagebox.showinfo("Saved", f"Waypoints saved to {WAYPOINT_FILE}")

    def save_obstacles(self):
        with open(OBSTACLE_FILE, "w") as f:
            json.dump(self.obstacles, f, indent=4)
        messagebox.showinfo("Saved", f"Obstacles saved to {OBSTACLE_FILE}")


if __name__ == "__main__":
    root = tk.Tk()
    gui = MissionPlannerGUI(root)
    root.mainloop()
