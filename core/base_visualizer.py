"""Base visualizer class for sorting algorithms."""
import tkinter as tk
from abc import ABC, abstractmethod


class BaseVisualizer(ABC):
    """Abstract base class for all sorting visualizers."""
    
    # Color scheme
    COLORS = {
        'default': '#87CEEB',      # 하늘색 - 일반 막대
        'comparing': '#FF6B6B',    # 빨간색 - 비교 중
        'swapping': '#FFE66D',     # 노란색 - 교환됨
        'sorted': '#4ECDC4',       # 초록색 - 정렬 완료
        'pivot': '#FF6B6B',        # 빨간색 - 피벗
        'left_partition': '#74B9FF',  # 파란색 - 왼쪽 파티션
        'right_partition': '#A29BFE', # 보라색 - 오른쪽 파티션
        'background': '#2C3E50',   # 배경색
        'text': '#ECF0F1',         # 텍스트 색상
        'empty_slot': '#34495E',   # 빈 슬롯
    }
    
    def __init__(self, canvas: tk.Canvas, data: list):
        """
        Initialize the visualizer.
        
        Args:
            canvas: tkinter Canvas widget
            data: List of numbers to sort
        """
        self.canvas = canvas
        self.data = data.copy()
        self.original_data = data.copy()
        self.delay = 100  # milliseconds
        self.is_running = False
        self.is_paused = False
        self.step_mode = False
        self.waiting_for_step = False
        self.sorted_indices = set()
        
        # Generator for pause/resume
        self._current_generator = None
        self._has_started = False
        
        # Callbacks
        self.on_complete = None
        self.step_callback = None
        
    def set_delay(self, delay: int):
        """Set animation delay in milliseconds."""
        self.delay = delay
        
    def reset(self, new_data: list = None):
        """Reset the visualizer with optional new data."""
        if new_data:
            self.data = new_data.copy()
            self.original_data = new_data.copy()
        else:
            self.data = self.original_data.copy()
        self.sorted_indices = set()
        self.is_running = False
        self.is_paused = False
        self.waiting_for_step = False
        self._current_generator = None
        self._has_started = False
        self.draw()
        
    def stop(self):
        """Stop/pause the visualization (can be resumed)."""
        self.is_paused = True
        self.is_running = False
        
    def force_stop(self):
        """Force stop and reset generator (cannot be resumed)."""
        self.is_running = False
        self.is_paused = False
        self.waiting_for_step = False
        self._current_generator = None
        self._has_started = False
        
    def pause(self):
        """Pause the visualization."""
        self.is_paused = True
        
    def resume(self):
        """Resume the visualization."""
        self.is_paused = False
        
    def can_resume(self) -> bool:
        """Check if visualization can be resumed."""
        return self._has_started and self._current_generator is not None and self.is_paused
        
    def step(self):
        """Proceed one step in step mode."""
        if self.step_mode and self.waiting_for_step:
            self.waiting_for_step = False
            
    def set_step_mode(self, enabled: bool):
        """Enable or disable step-by-step mode."""
        self.step_mode = enabled
        
    @abstractmethod
    def draw(self, comparing: list = None, swapping: list = None):
        """Draw the current state of the data."""
        pass
        
    @abstractmethod
    def sort(self, algorithm_name: str):
        """Start the sorting visualization."""
        pass
        
    def wait(self):
        """Wait for delay or step button in step mode."""
        if self.step_mode:
            self.waiting_for_step = True
            while self.waiting_for_step and self.is_running and not self.is_paused:
                self.canvas.update()
                self.canvas.after(10)
        else:
            while self.is_paused and self.is_running:
                self.canvas.update()
                self.canvas.after(50)
            if self.is_running and not self.is_paused:
                self.canvas.after(self.delay)
                self.canvas.update()

