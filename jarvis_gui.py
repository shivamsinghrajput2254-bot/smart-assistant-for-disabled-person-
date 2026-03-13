import tkinter as tk
from tkinter import ttk
import threading
import time
import math
import random

class JarvisGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Assistant for Disabled People")
        
        # Get screen dimensions
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        
        # Set window size (slightly smaller than screen to avoid overflow)
        window_width = screen_width - 100
        window_height = screen_height - 100
        
        # Center the window
        x_position = 50
        y_position = 50
        
        self.root.geometry(f"{window_width}x{window_height}+{x_position}+{y_position}")
        self.root.configure(bg='#000000')
        
        # Make transparent-ish
        self.root.attributes('-alpha', 0.95)
        
        self.status = "Standby"
        self.animation_running = False
        self.particles = []
        
        # Store dimensions
        self.width = window_width
        self.height = window_height
        
        self.setup_ui()
        self.create_particles()
        
    def setup_ui(self):
        # Main canvas for all graphics
        self.canvas = tk.Canvas(
            self.root,
            width=self.width,
            height=self.height,
            bg='#000000',
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)
        
        # Calculate center positions
        center_x = self.width // 2
        center_y = self.height // 2
        
        # Draw grid background
        self.draw_grid()
        
        # Central circle (main avatar)
        self.draw_central_circle()
        
        # Status text
        self.status_text = self.canvas.create_text(
            center_x, 150,
            text="SMART ASSISTANT",
            font=("Courier New", 48, "bold"),
            fill="#00ffff",
            tags="status"
        )
        
        self.subtitle_text = self.canvas.create_text(
            center_x, 200,
            text="FOR DISABLED PEOPLE",
            font=("Courier New", 14),
            fill="#00ff88",
            tags="subtitle"
        )
        
        # Developer credit
        self.developer_text = self.canvas.create_text(
            self.width - 150, self.height - 30,
            text="Developed by SHIV",
            font=("Courier New", 10),
            fill="#00ffff",
            anchor="e",
            tags="developer"
        )
        
        # Stop button (top right corner)
        self.stop_button = tk.Button(
            self.root,
            text="⏸ STOP",
            font=("Courier New", 12, "bold"),
            bg="#ff3333",
            fg="#ffffff",
            activebackground="#cc0000",
            activeforeground="#ffffff",
            bd=0,
            padx=15,
            pady=8,
            cursor="hand2",
            command=self.stop_speaking
        )
        self.stop_button.place(x=self.width - 120, y=20)
        
        self.stop_callback = None
        
        # Status indicator
        self.status_indicator = self.canvas.create_text(
            center_x, 250,
            text="[ STANDBY ]",
            font=("Courier New", 16, "bold"),
            fill="#888888",
            tags="indicator"
        )
        
        # User input display (holographic style)
        box_y = self.height - 200
        box_width = self.width - 200
        
        self.user_box = self.canvas.create_rectangle(
            100, box_y, box_width + 100, box_y + 60,
            outline="#0088ff",
            width=2,
            fill="#001122",
            tags="userbox"
        )
        
        self.user_label_text = self.canvas.create_text(
            120, box_y + 15,
            text="USER INPUT:",
            font=("Courier New", 10, "bold"),
            fill="#0088ff",
            anchor="w",
            tags="userlabel"
        )
        
        self.user_text = self.canvas.create_text(
            120, box_y + 35,
            text="",
            font=("Courier New", 11),
            fill="#ffffff",
            anchor="nw",
            width=box_width - 40,
            tags="usertext"
        )
        
        # Assistant response display with scrollable text
        box_y2 = self.height - 120
        
        # Create frame for text widget
        self.response_frame = tk.Frame(self.root, bg="#002211", bd=2, relief="solid")
        self.response_frame.place(x=100, y=box_y2, width=box_width, height=80)
        
        # Label
        tk.Label(
            self.response_frame,
            text="ASSISTANT RESPONSE:",
            font=("Courier New", 10, "bold"),
            fg="#00ff88",
            bg="#002211"
        ).pack(anchor="w", padx=10, pady=5)
        
        # Scrollable text widget
        self.response_text_widget = tk.Text(
            self.response_frame,
            font=("Courier New", 11),
            fg="#ffffff",
            bg="#002211",
            wrap="word",
            height=3,
            bd=0,
            highlightthickness=0
        )
        self.response_text_widget.pack(side="left", fill="both", expand=True, padx=10, pady=(0, 5))
        
        # Scrollbar
        scrollbar = tk.Scrollbar(self.response_frame, command=self.response_text_widget.yview)
        scrollbar.pack(side="right", fill="y")
        self.response_text_widget.config(yscrollcommand=scrollbar.set)
        
        # Corner decorations
        self.draw_corners()
        
        # System info
        self.draw_system_info()
        
    def draw_grid(self):
        """Draw futuristic grid background"""
        # Vertical lines
        for x in range(0, self.width, 40):
            self.canvas.create_line(
                x, 0, x, self.height,
                fill="#001a1a",
                width=1,
                tags="grid"
            )
        
        # Horizontal lines
        for y in range(0, self.height, 40):
            self.canvas.create_line(
                0, y, self.width, y,
                fill="#001a1a",
                width=1,
                tags="grid"
            )
    
    def draw_central_circle(self):
        """Draw main avatar circle with rings"""
        center_x = self.width // 2
        center_y = self.height // 2
        
        # Outer rings
        for i in range(5, 0, -1):
            radius = 80 + i * 20
            self.canvas.create_oval(
                center_x - radius, center_y - radius,
                center_x + radius, center_y + radius,
                outline=f"#{hex(50 + i * 30)[2:]}ffff",
                width=2,
                tags=f"ring{i}"
            )
        
        # Main circle
        self.canvas.create_oval(
            center_x - 80, center_y - 80,
            center_x + 80, center_y + 80,
            outline="#00ffff",
            width=4,
            fill="#001a2e",
            tags="maincircle"
        )
        
        # Inner core
        self.canvas.create_oval(
            center_x - 30, center_y - 30,
            center_x + 30, center_y + 30,
            fill="#00ffff",
            outline="",
            tags="core"
        )
    
    def draw_corners(self):
        """Draw corner decorations"""
        corners = [
            (50, 50), (1150, 50), (50, 750), (1150, 750)
        ]
        
        for x, y in corners:
            # Corner brackets
            self.canvas.create_line(x, y, x + 30, y, fill="#00ffff", width=2)
            self.canvas.create_line(x, y, x, y + 30, fill="#00ffff", width=2)
    
    def draw_system_info(self):
        """Draw system status info"""
        info_y = 30
        self.canvas.create_text(
            1100, info_y,
            text="SYSTEM: ONLINE",
            font=("Courier New", 9),
            fill="#00ff88",
            anchor="e",
            tags="sysinfo"
        )
        
        self.canvas.create_text(
            1100, info_y + 20,
            text="AI: GEMINI 2.5",
            font=("Courier New", 9),
            fill="#00ff88",
            anchor="e",
            tags="aiinfo"
        )
        
        self.canvas.create_text(
            1100, info_y + 40,
            text="DB: CONNECTED",
            font=("Courier New", 9),
            fill="#00ff88",
            anchor="e",
            tags="dbinfo"
        )
    
    def create_particles(self):
        """Create floating particles"""
        for _ in range(30):
            x = random.randint(0, 1200)
            y = random.randint(0, 800)
            particle = self.canvas.create_oval(
                x, y, x + 2, y + 2,
                fill="#00ffff",
                outline="",
                tags="particle"
            )
            self.particles.append({
                'id': particle,
                'x': x,
                'y': y,
                'vx': random.uniform(-0.5, 0.5),
                'vy': random.uniform(-0.5, 0.5)
            })
    
    def animate_particles(self):
        """Animate floating particles"""
        for p in self.particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            
            # Wrap around
            if p['x'] < 0: p['x'] = 1200
            if p['x'] > 1200: p['x'] = 0
            if p['y'] < 0: p['y'] = 800
            if p['y'] > 800: p['y'] = 0
            
            self.canvas.coords(p['id'], p['x'], p['y'], p['x'] + 2, p['y'] + 2)
    
    def update_status(self, status, color="#888888"):
        self.status = status
        self.canvas.itemconfig(self.status_indicator, text=f"[ {status.upper()} ]", fill=color)
        
        if status in ["Listening", "Speaking", "Processing"]:
            self.start_animation()
        else:
            self.stop_animation()
    
    def update_user_text(self, text):
        self.canvas.itemconfig(self.user_text, text=text)
    
    def update_assistant_text(self, text):
        """Update the scrollable text widget with assistant response"""
        self.response_text_widget.config(state='normal')  # Enable editing
        self.response_text_widget.delete("1.0", "end")
        self.response_text_widget.insert("1.0", text)
        self.response_text_widget.see("end")
        self.response_text_widget.config(state='normal')  # Keep editable for scrolling
    
    def set_stop_callback(self, callback):
        """Set callback function for stop button"""
        self.stop_callback = callback
    
    def stop_speaking(self):
        """Stop button clicked"""
        print("Stop button pressed!")
        if self.stop_callback:
            self.stop_callback()
        self.update_status("Standby", "#888888")
    
    def start_animation(self):
        if not self.animation_running:
            self.animation_running = True
            threading.Thread(target=self._animate_loop, daemon=True).start()
    
    def stop_animation(self):
        self.animation_running = False
    
    def _animate_loop(self):
        angle = 0
        pulse = 0
        
        while self.animation_running:
            # Rotate rings
            for i in range(1, 6):
                self.canvas.delete(f"ring{i}")
            
            center_x, center_y = 600, 400
            for i in range(5, 0, -1):
                radius = 80 + i * 20 + math.sin(pulse * 0.1) * 5
                
                # Create rotating arc
                start_angle = angle + i * 30
                self.canvas.create_arc(
                    center_x - radius, center_y - radius,
                    center_x + radius, center_y + radius,
                    start=start_angle,
                    extent=270,
                    outline=f"#{hex(50 + i * 30)[2:]}ffff",
                    width=2,
                    style="arc",
                    tags=f"ring{i}"
                )
            
            # Pulse core
            core_size = 30 + math.sin(pulse * 0.2) * 10
            self.canvas.delete("core")
            self.canvas.create_oval(
                center_x - core_size, center_y - core_size,
                center_x + core_size, center_y + core_size,
                fill="#00ffff",
                outline="",
                tags="core"
            )
            
            # Animate particles
            self.animate_particles()
            
            angle = (angle + 2) % 360
            pulse += 1
            time.sleep(0.03)

def create_jarvis_gui():
    root = tk.Tk()
    gui = JarvisGUI(root)
    return root, gui

if __name__ == "__main__":
    root, gui = create_jarvis_gui()
    
    # Test
    def test():
        time.sleep(2)
        gui.update_status("Listening", "#00ffff")
        gui.update_user_text("Hello SAM, tell me about quantum computing")
        time.sleep(4)
        gui.update_status("Processing", "#ffaa00")
        time.sleep(2)
        gui.update_status("Speaking", "#00ff88")
        gui.update_assistant_text("Quantum computing uses quantum mechanics principles to process information. It leverages superposition and entanglement for parallel computation.")
        time.sleep(5)
        gui.update_status("Standby", "#888888")
    
    threading.Thread(target=test, daemon=True).start()
    root.mainloop()
