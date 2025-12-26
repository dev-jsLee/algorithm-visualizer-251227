"""Bar chart visualizer for basic sorting algorithms."""
import tkinter as tk
from core.base_visualizer import BaseVisualizer
from algorithms.basic_sorts import bubble_sort, selection_sort, insertion_sort


class BarVisualizer(BaseVisualizer):
    """Visualizer that displays data as vertical bars."""
    
    ALGORITHM_NAMES = {
        'bubble': '버블 정렬 (Bubble Sort)',
        'selection': '선택 정렬 (Selection Sort)',
        'insertion': '삽입 정렬 (Insertion Sort)'
    }
    
    def __init__(self, canvas: tk.Canvas, data: list):
        """Initialize bar visualizer."""
        super().__init__(canvas, data)
        self.bar_width = 0
        self.max_height = 0
        self.current_algorithm = 'bubble'
        self.current_step = None
        self._calculate_dimensions()
        
    def _calculate_dimensions(self):
        """Calculate bar dimensions based on canvas size and data."""
        self.canvas.update_idletasks()
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width < 10:
            canvas_width = 800
        if canvas_height < 10:
            canvas_height = 400
            
        padding = 60  # Increased for arrows
        n = len(self.data) if self.data else 1
        
        self.bar_width = max(10, (canvas_width - 2 * padding) // n - 2)
        self.max_height = canvas_height - 2 * padding - 40  # Space for temp variable
        self.start_x = padding
        self.base_y = canvas_height - padding
        self.canvas_width = canvas_width
        self.canvas_height = canvas_height
        
    def draw(self, step: dict = None):
        """Draw bars representing the data based on current step."""
        self.canvas.delete("all")
        self._calculate_dimensions()
        
        if not self.data:
            return
            
        if step is None:
            # Initial draw without step info
            self._draw_bars_simple()
            return
            
        self.current_step = step
        
        # Route to appropriate drawing method based on algorithm
        if self.current_algorithm == 'bubble':
            self._draw_bubble_step(step)
        elif self.current_algorithm == 'selection':
            self._draw_selection_step(step)
        elif self.current_algorithm == 'insertion':
            self._draw_insertion_step(step)
        else:
            self._draw_bars_simple()
            
        self.canvas.update()
        
    def _draw_bars_simple(self):
        """Draw bars without any highlighting."""
        max_val = max(self.data) if self.data else 1
        
        for i, val in enumerate(self.data):
            x1, x2, y1, y2 = self._get_bar_coords(i, val, max_val)
            
            color = self.COLORS['sorted'] if i in self.sorted_indices else self.COLORS['default']
            
            self._draw_single_bar(x1, x2, y1, y2, val, i, color)
            
        self.canvas.update()
        
    def _get_bar_coords(self, index, value, max_val):
        """Calculate bar coordinates."""
        x1 = self.start_x + index * (self.bar_width + 2)
        x2 = x1 + self.bar_width
        bar_height = int((value / max_val) * self.max_height * 0.85)
        y1 = self.base_y - bar_height
        y2 = self.base_y
        return x1, x2, y1, y2
        
    def _draw_single_bar(self, x1, x2, y1, y2, value, index, color, outline_color='#1A252F', outline_width=1):
        """Draw a single bar with value and index."""
        # Draw bar
        self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=color, outline=outline_color, width=outline_width
        )
        
        # Draw value on top of bar
        self.canvas.create_text(
            (x1 + x2) // 2, y1 - 10,
            text=str(value), fill=self.COLORS['text'],
            font=('맑은 고딕', 9, 'bold')
        )
        
        # Draw index below bar
        self.canvas.create_text(
            (x1 + x2) // 2, self.base_y + 15,
            text=str(index), fill='#7F8C8D',
            font=('맑은 고딕', 8)
        )
        
    def _draw_arrow_above(self, x, y, label, color, offset=0):
        """Draw a downward arrow above a bar with label."""
        arrow_y = y - 35 - offset
        
        # Arrow line
        self.canvas.create_line(
            x, arrow_y, x, y - 15,
            arrow=tk.LAST, fill=color, width=2
        )
        
        # Label above arrow
        self.canvas.create_text(
            x, arrow_y - 12,
            text=label, fill=color,
            font=('맑은 고딕', 9, 'bold')
        )
        
    def _draw_arrow_below(self, x, label, color):
        """Draw an upward arrow below a bar with label."""
        arrow_y = self.base_y + 35
        
        # Arrow line
        self.canvas.create_line(
            x, arrow_y + 20, x, self.base_y + 20,
            arrow=tk.LAST, fill=color, width=2
        )
        
        # Label below arrow
        self.canvas.create_text(
            x, arrow_y + 32,
            text=label, fill=color,
            font=('맑은 고딕', 9, 'bold')
        )
        
    # ============ Bubble Sort Drawing ============
    
    def _draw_bubble_step(self, step):
        """Draw bubble sort step."""
        data = step.get('data', self.data)
        comparing = step.get('comparing', [])
        swapping = step.get('swapping', [])
        sorted_indices = step.get('sorted_indices', set())
        
        max_val = max(data) if data else 1
        
        for i, val in enumerate(data):
            x1, x2, y1, y2 = self._get_bar_coords(i, val, max_val)
            
            # Determine color
            if i in swapping:
                color = self.COLORS['swapping']
            elif i in comparing:
                color = self.COLORS['comparing']
            elif i in sorted_indices:
                color = self.COLORS['sorted']
            else:
                color = self.COLORS['default']
                
            self._draw_single_bar(x1, x2, y1, y2, val, i, color)
            
    # ============ Selection Sort Drawing ============
    
    def _draw_selection_step(self, step):
        """Draw selection sort step with arrows for current position and minimum."""
        data = step.get('data', self.data)
        step_type = step.get('type', '')
        current_pos = step.get('current_pos')
        min_idx = step.get('min_idx')
        comparing_idx = step.get('comparing_idx')
        swapping = step.get('swapping', [])
        sorted_indices = step.get('sorted_indices', set())
        
        max_val = max(data) if data else 1
        
        # Draw title/status
        self._draw_selection_status(step)
        
        for i, val in enumerate(data):
            x1, x2, y1, y2 = self._get_bar_coords(i, val, max_val)
            bar_center_x = (x1 + x2) // 2
            
            # Determine color
            if i in swapping:
                color = self.COLORS['swapping']
                outline_color = '#E74C3C'
                outline_width = 3
            elif i == comparing_idx:
                color = '#F39C12'  # Orange for comparing
                outline_color = '#F39C12'
                outline_width = 2
            elif i == min_idx and i not in sorted_indices:
                color = self.COLORS['comparing']  # Red for current minimum
                outline_color = '#E74C3C'
                outline_width = 2
            elif i == current_pos and i not in sorted_indices:
                color = '#9B59B6'  # Purple for target position
                outline_color = '#9B59B6'
                outline_width = 2
            elif i in sorted_indices:
                color = self.COLORS['sorted']
                outline_color = '#1A252F'
                outline_width = 1
            else:
                color = self.COLORS['default']
                outline_color = '#1A252F'
                outline_width = 1
                
            self._draw_single_bar(x1, x2, y1, y2, val, i, color, outline_color, outline_width)
            
            # Draw arrows for current position and minimum
            if current_pos is not None and i == current_pos and i not in sorted_indices:
                self._draw_arrow_below(bar_center_x, "i (삽입 위치)", '#9B59B6')
                
            if min_idx is not None and i == min_idx and i not in sorted_indices and step_type != 'swapping':
                # Draw min arrow above
                offset = 25 if i == current_pos else 0
                self._draw_arrow_above(bar_center_x, y1, f"최솟값 [{val}]", '#E74C3C', offset)
                
            # Draw comparing arrow
            if comparing_idx is not None and i == comparing_idx:
                self._draw_arrow_above(bar_center_x, y1, "비교 중", '#F39C12')
                
    def _draw_selection_status(self, step):
        """Draw status message for selection sort."""
        step_type = step.get('type', '')
        current_pos = step.get('current_pos')
        min_idx = step.get('min_idx')
        data = step.get('data', self.data)
        
        messages = {
            'find_min_start': f"위치 {current_pos}에 넣을 최솟값 찾기 시작",
            'comparing': f"인덱스 {step.get('comparing_idx')} 값과 현재 최솟값 비교",
            'new_min': f"새로운 최솟값 발견! 인덱스 {min_idx}, 값 {data[min_idx] if min_idx is not None else '?'}",
            'before_swap': f"최솟값을 위치 {current_pos}로 이동 준비",
            'swapping': f"위치 {current_pos}와 최솟값 위치 {min_idx} 교환!",
            'pass_complete': f"위치 {current_pos} 정렬 완료"
        }
        
        msg = messages.get(step_type, '')
        if msg:
            self.canvas.create_text(
                self.canvas_width // 2, 25,
                text=msg, fill='#F1C40F',
                font=('맑은 고딕', 11, 'bold')
            )
            
    # ============ Insertion Sort Drawing ============
    
    def _draw_insertion_step(self, step):
        """Draw insertion sort step with temp variable and shift visualization."""
        data = step.get('data', self.data)
        step_type = step.get('type', '')
        key_value = step.get('key_value')
        key_original_idx = step.get('key_original_idx')
        sorted_boundary = step.get('sorted_boundary', 0)
        comparing_idx = step.get('comparing_idx')
        shift_from = step.get('shift_from')
        shift_to = step.get('shift_to')
        insert_pos = step.get('insert_pos')
        sorted_indices = step.get('sorted_indices', set())
        
        max_val = max(data) if data else 1
        
        # Draw status message
        self._draw_insertion_status(step)
        
        # Draw temporary variable box if key is extracted
        if key_value is not None:
            self._draw_temp_variable(key_value, step_type)
            
        # Draw sorted/unsorted boundary indicator
        if sorted_boundary > 0 and sorted_boundary < len(data):
            self._draw_boundary_line(sorted_boundary, max_val)
            
        # Draw bars
        for i, val in enumerate(data):
            x1, x2, y1, y2 = self._get_bar_coords(i, val, max_val)
            bar_center_x = (x1 + x2) // 2
            
            # Determine color and style
            is_sorted_region = i < sorted_boundary
            
            if step_type == 'shifting' and i == shift_to:
                # Just shifted here
                color = self.COLORS['swapping']
                outline_color = '#F39C12'
                outline_width = 3
            elif step_type == 'insert' and i == insert_pos:
                # Insertion position
                color = '#27AE60'  # Green for inserted
                outline_color = '#27AE60'
                outline_width = 3
            elif comparing_idx is not None and i == comparing_idx:
                # Being compared
                color = self.COLORS['comparing']
                outline_color = '#E74C3C'
                outline_width = 2
            elif i == key_original_idx and step_type == 'extract_key':
                # Key being extracted
                color = '#F39C12'  # Orange
                outline_color = '#F39C12'
                outline_width = 3
            elif i in sorted_indices:
                color = self.COLORS['sorted']
                outline_color = '#1A252F'
                outline_width = 1
            elif is_sorted_region:
                # Sorted region but not yet marked
                color = '#5DADE2'  # Lighter blue for sorted region
                outline_color = '#3498DB'
                outline_width = 1
            else:
                # Unsorted region
                color = '#85929E'  # Gray for unsorted
                outline_color = '#566573'
                outline_width = 1
                
            self._draw_single_bar(x1, x2, y1, y2, val, i, color, outline_color, outline_width)
            
            # Draw shift arrow
            if step_type == 'shifting' and shift_from is not None and shift_to is not None:
                if i == shift_from:
                    # Draw arrow from shift_from to shift_to
                    from_x = bar_center_x
                    to_x = self.start_x + shift_to * (self.bar_width + 2) + self.bar_width // 2
                    self._draw_shift_arrow(from_x, to_x, y1 - 50)
                    
            # Draw comparison indicator
            if comparing_idx is not None and i == comparing_idx:
                compare_result = step.get('comparing_result', '')
                if compare_result == 'shift':
                    self._draw_arrow_above(bar_center_x, y1, f"{val} > {key_value} → 이동", '#E74C3C')
                elif compare_result == 'stop':
                    self._draw_arrow_above(bar_center_x, y1, f"{val} ≤ {key_value} → 정지", '#27AE60')
                else:
                    self._draw_arrow_above(bar_center_x, y1, "비교 중", '#F39C12')
                    
            # Draw insert position indicator
            if step_type == 'insert' and i == insert_pos:
                self._draw_arrow_above(bar_center_x, y1, f"삽입!", '#27AE60')
                
        # Draw region labels
        self._draw_region_labels(sorted_boundary, len(data))
        
    def _draw_temp_variable(self, key_value, step_type):
        """Draw temporary variable box at the top."""
        box_x = self.canvas_width - 120
        box_y = 20
        box_width = 80
        box_height = 50
        
        # Background box
        color = '#F39C12' if step_type in ['extract_key', 'comparing', 'shifting'] else '#27AE60'
        
        self.canvas.create_rectangle(
            box_x, box_y,
            box_x + box_width, box_y + box_height,
            fill=color, outline='#1A252F', width=2
        )
        
        # Label
        self.canvas.create_text(
            box_x + box_width // 2, box_y - 10,
            text="key (임시변수)",
            fill=self.COLORS['text'],
            font=('맑은 고딕', 9, 'bold')
        )
        
        # Value
        self.canvas.create_text(
            box_x + box_width // 2, box_y + box_height // 2,
            text=str(key_value),
            fill='#1A252F',
            font=('맑은 고딕', 16, 'bold')
        )
        
    def _draw_boundary_line(self, boundary_idx, max_val):
        """Draw vertical dashed line between sorted and unsorted regions."""
        x = self.start_x + boundary_idx * (self.bar_width + 2) - 5
        
        self.canvas.create_line(
            x, self.base_y - self.max_height - 20,
            x, self.base_y + 10,
            fill='#E74C3C', width=2, dash=(5, 3)
        )
        
    def _draw_region_labels(self, sorted_boundary, total_len):
        """Draw labels for sorted and unsorted regions."""
        if sorted_boundary <= 0 or sorted_boundary >= total_len:
            return
            
        # Sorted region label
        sorted_center_x = self.start_x + (sorted_boundary * (self.bar_width + 2)) // 2
        self.canvas.create_text(
            sorted_center_x, self.base_y + 50,
            text="← 정렬됨 →",
            fill='#4ECDC4',
            font=('맑은 고딕', 9, 'bold')
        )
        
        # Unsorted region label
        unsorted_start_x = self.start_x + sorted_boundary * (self.bar_width + 2)
        unsorted_end_x = self.start_x + total_len * (self.bar_width + 2)
        unsorted_center_x = (unsorted_start_x + unsorted_end_x) // 2
        
        self.canvas.create_text(
            unsorted_center_x, self.base_y + 50,
            text="← 미정렬 →",
            fill='#85929E',
            font=('맑은 고딕', 9, 'bold')
        )
        
    def _draw_shift_arrow(self, from_x, to_x, y):
        """Draw horizontal shift arrow."""
        self.canvas.create_line(
            from_x, y,
            to_x, y,
            arrow=tk.LAST, fill='#F39C12', width=3
        )
        
        # Label
        mid_x = (from_x + to_x) // 2
        self.canvas.create_text(
            mid_x, y - 12,
            text="복사 →",
            fill='#F39C12',
            font=('맑은 고딕', 8, 'bold')
        )
        
    def _draw_insertion_status(self, step):
        """Draw status message for insertion sort."""
        step_type = step.get('type', '')
        key_value = step.get('key_value')
        key_original_idx = step.get('key_original_idx')
        comparing_idx = step.get('comparing_idx')
        shift_from = step.get('shift_from')
        insert_pos = step.get('insert_pos')
        
        messages = {
            'initial': "삽입 정렬 시작 - 첫 번째 요소는 정렬된 것으로 간주",
            'extract_key': f"key = {key_value} 를 임시 변수에 저장 (인덱스 {key_original_idx})",
            'comparing': f"key({key_value})와 인덱스 {comparing_idx} 비교",
            'shifting': f"인덱스 {shift_from}의 값을 오른쪽으로 복사",
            'insert': f"key({key_value})를 인덱스 {insert_pos}에 삽입!",
            'pass_complete': "현재 패스 완료",
            'sorted': "정렬 완료!"
        }
        
        msg = messages.get(step_type, '')
        if msg:
            self.canvas.create_text(
                self.canvas_width // 2 - 60, 35,
                text=msg, fill='#F1C40F',
                font=('맑은 고딕', 11, 'bold')
            )
            
    def reset(self, new_data: list = None):
        """Reset the visualizer."""
        super().reset(new_data)
        self.current_step = None
        self._calculate_dimensions()
        self.draw()
        
    def sort(self, algorithm_name: str = 'bubble'):
        """Start sorting visualization."""
        self.current_algorithm = algorithm_name
        self.is_running = True
        self.is_paused = False
        self._has_started = True
        self.sorted_indices = set()
        self.current_step = None
        
        # Select algorithm generator
        if algorithm_name == 'bubble':
            self._current_generator = bubble_sort(self.data)
        elif algorithm_name == 'selection':
            self._current_generator = selection_sort(self.data)
        elif algorithm_name == 'insertion':
            self._current_generator = insertion_sort(self.data)
        else:
            self._current_generator = bubble_sort(self.data)
            
        self._run_visualization(self._current_generator)
        
    def _run_visualization(self, generator):
        """Run the visualization with the given generator."""
        try:
            # Check if paused or stopped
            if self.is_paused or not self.is_running:
                return
                
            # Get next step from generator
            step = next(generator)
            self.data = step.get('data', self.data)
            self.sorted_indices = step.get('sorted_indices', set())
            
            # Draw current state
            self.draw(step)
            
            # Wait for delay or step
            self.wait()
            
            # Schedule next step (check pause again after wait)
            if self.is_running and not self.is_paused:
                self.canvas.after(1, lambda: self._run_visualization(generator))
                
        except StopIteration:
            # Sorting complete
            self.is_running = False
            self._current_generator = None
            self._has_started = False
            self.sorted_indices = set(range(len(self.data)))
            self.draw()
            
            if self.on_complete:
                self.on_complete()
