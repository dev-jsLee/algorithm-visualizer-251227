"""Control panel for sorting visualizers."""
import tkinter as tk
from tkinter import ttk
import random


class ControlPanel:
    """UI control panel with common controls for all visualizers."""
    
    def __init__(self, parent: tk.Frame, on_start, on_stop, on_reset, 
                 on_step, on_speed_change, on_generate, on_algorithm_change=None):
        """
        Initialize the control panel.
        
        Args:
            parent: Parent frame
            on_start: Callback for start button
            on_stop: Callback for stop button
            on_reset: Callback for reset button
            on_step: Callback for step button
            on_speed_change: Callback for speed slider change
            on_generate: Callback for generate random data button
            on_algorithm_change: Callback for algorithm selection change
        """
        self.parent = parent
        self.on_start = on_start
        self.on_stop = on_stop
        self.on_reset = on_reset
        self.on_step = on_step
        self.on_speed_change = on_speed_change
        self.on_generate = on_generate
        self.on_algorithm_change = on_algorithm_change
        
        self.frame = tk.Frame(parent, bg='#34495E', pady=10)
        self.frame.pack(fill=tk.X)
        
        self._create_widgets()
        
    def _create_widgets(self):
        """Create control widgets."""
        # Style configuration
        style = ttk.Style()
        style.configure('Control.TButton', font=('맑은 고딕', 10))
        
        # Algorithm selection (if callback provided)
        if self.on_algorithm_change:
            algo_frame = tk.Frame(self.frame, bg='#34495E')
            algo_frame.pack(side=tk.LEFT, padx=10)
            
            tk.Label(algo_frame, text="알고리즘:", bg='#34495E', fg='white',
                    font=('맑은 고딕', 10)).pack(side=tk.LEFT)
            
            self.algorithm_var = tk.StringVar(value="bubble")
            self.algorithm_combo = ttk.Combobox(
                algo_frame, 
                textvariable=self.algorithm_var,
                values=["bubble", "selection", "insertion"],
                state="readonly",
                width=12
            )
            self.algorithm_combo.pack(side=tk.LEFT, padx=5)
            self.algorithm_combo.bind('<<ComboboxSelected>>', 
                                      lambda e: self.on_algorithm_change(self.algorithm_var.get()))
        
        # Control buttons frame
        btn_frame = tk.Frame(self.frame, bg='#34495E')
        btn_frame.pack(side=tk.LEFT, padx=10)
        
        self.start_btn = tk.Button(
            btn_frame, text="▶ 시작", command=self.on_start,
            bg='#27AE60', fg='white', font=('맑은 고딕', 10, 'bold'),
            width=8, relief=tk.FLAT, cursor='hand2'
        )
        self.start_btn.pack(side=tk.LEFT, padx=3)
        
        self.stop_btn = tk.Button(
            btn_frame, text="⏸ 일시정지", command=self.on_stop,
            bg='#E74C3C', fg='white', font=('맑은 고딕', 10, 'bold'),
            width=8, relief=tk.FLAT, cursor='hand2'
        )
        self.stop_btn.pack(side=tk.LEFT, padx=3)
        
        self.reset_btn = tk.Button(
            btn_frame, text="↺ 리셋", command=self.on_reset,
            bg='#3498DB', fg='white', font=('맑은 고딕', 10, 'bold'),
            width=8, relief=tk.FLAT, cursor='hand2'
        )
        self.reset_btn.pack(side=tk.LEFT, padx=3)
        
        self.step_btn = tk.Button(
            btn_frame, text="→ 스텝", command=self.on_step,
            bg='#9B59B6', fg='white', font=('맑은 고딕', 10, 'bold'),
            width=8, relief=tk.FLAT, cursor='hand2'
        )
        self.step_btn.pack(side=tk.LEFT, padx=3)
        
        # Speed control frame
        speed_frame = tk.Frame(self.frame, bg='#34495E')
        speed_frame.pack(side=tk.LEFT, padx=20)
        
        tk.Label(speed_frame, text="속도:", bg='#34495E', fg='white',
                font=('맑은 고딕', 10)).pack(side=tk.LEFT)
        
        self.speed_var = tk.IntVar(value=100)
        self.speed_scale = tk.Scale(
            speed_frame, from_=10, to=1000, orient=tk.HORIZONTAL,
            variable=self.speed_var, command=lambda v: self.on_speed_change(int(v)),
            bg='#34495E', fg='white', highlightthickness=0,
            length=150, troughcolor='#2C3E50'
        )
        self.speed_scale.pack(side=tk.LEFT, padx=5)
        
        tk.Label(speed_frame, text="ms", bg='#34495E', fg='white',
                font=('맑은 고딕', 10)).pack(side=tk.LEFT)
        
        # Data generation frame
        gen_frame = tk.Frame(self.frame, bg='#34495E')
        gen_frame.pack(side=tk.LEFT, padx=20)
        
        tk.Label(gen_frame, text="데이터 크기:", bg='#34495E', fg='white',
                font=('맑은 고딕', 10)).pack(side=tk.LEFT)
        
        self.size_var = tk.IntVar(value=15)
        self.size_spinbox = tk.Spinbox(
            gen_frame, from_=5, to=50, width=5,
            textvariable=self.size_var, font=('맑은 고딕', 10)
        )
        self.size_spinbox.pack(side=tk.LEFT, padx=5)
        
        self.generate_btn = tk.Button(
            gen_frame, text="🎲 랜덤 생성", 
            command=lambda: self.on_generate(self.size_var.get()),
            bg='#F39C12', fg='white', font=('맑은 고딕', 10, 'bold'),
            relief=tk.FLAT, cursor='hand2'
        )
        self.generate_btn.pack(side=tk.LEFT, padx=5)
        
        # Step mode checkbox
        self.step_mode_var = tk.BooleanVar(value=False)
        self.step_mode_check = tk.Checkbutton(
            self.frame, text="스텝 모드", variable=self.step_mode_var,
            bg='#34495E', fg='white', selectcolor='#2C3E50',
            font=('맑은 고딕', 10), activebackground='#34495E',
            activeforeground='white'
        )
        self.step_mode_check.pack(side=tk.LEFT, padx=10)
        
    def get_step_mode(self) -> bool:
        """Get step mode state."""
        return self.step_mode_var.get()
        
    def set_running_state(self, is_running: bool):
        """Update button states based on running state."""
        if is_running:
            self.start_btn.config(state=tk.DISABLED)
            self.generate_btn.config(state=tk.DISABLED)
            if hasattr(self, 'algorithm_combo'):
                self.algorithm_combo.config(state=tk.DISABLED)
        else:
            self.start_btn.config(state=tk.NORMAL)
            self.generate_btn.config(state=tk.NORMAL)
            if hasattr(self, 'algorithm_combo'):
                self.algorithm_combo.config(state='readonly')


def generate_random_data(size: int, min_val: int = 5, max_val: int = 100) -> list:
    """Generate random data for visualization."""
    return [random.randint(min_val, max_val) for _ in range(size)]

