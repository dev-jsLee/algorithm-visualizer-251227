"""Quick sort visualizer with tree-based partition view and wall removal."""
import tkinter as tk
from core.base_visualizer import BaseVisualizer
from algorithms.advanced_sorts import quick_sort_visual


class QuickSortVisualizer(BaseVisualizer):
    """Visualizer showing quick sort with partition tree and wall removal for merge."""
    
    def __init__(self, canvas: tk.Canvas, data: list):
        """Initialize quick sort visualizer."""
        super().__init__(canvas, data)
        self.partition_tree = {}
        self.current_step = None
        self.cell_width = 45
        self.cell_height = 35
        # Track which indices have pivots fixed at which level
        self.pivot_positions = {}  # {index: level}
        
    def draw(self, step: dict = None):
        """Draw the current state of quick sort."""
        self.canvas.delete("all")
        self.canvas.update_idletasks()
        
        self.canvas_width = self.canvas.winfo_width() or 900
        self.canvas_height = self.canvas.winfo_height() or 550
        
        if step is None:
            # Draw initial state
            self._draw_initial_array()
            return
            
        self.current_step = step
        step_type = step.get('type', '')
        phase = step.get('phase', 'divide')
        partition_tree = step.get('partition_tree', {})
        data = step.get('data', self.data)
        
        # Update pivot positions tracking
        self._update_pivot_positions(partition_tree)
        
        # Draw phase indicator
        self._draw_phase_indicator(phase, step_type)
        
        # Draw status message
        self._draw_status_message(step)
        
        if step_type == 'sorted':
            self._draw_sorted_result(data)
            return
            
        # Calculate layout
        max_level = max(partition_tree.keys()) if partition_tree else 0
        level_height = min(80, (self.canvas_height - 150) // (max_level + 2))
        start_y = 80
        
        # Draw partition tree with single value per column
        self._draw_partition_tree_single_values(
            data, partition_tree, step,
            start_y, level_height, max_level
        )
        
        self.canvas.update()
        
    def _update_pivot_positions(self, partition_tree):
        """Track which indices have pivots and at which level."""
        self.pivot_positions = {}
        for level, partitions in partition_tree.items():
            for p in partitions:
                pivot_idx = p.get('pivot_idx')
                if pivot_idx is not None and p['start'] <= pivot_idx <= p['end']:
                    self.pivot_positions[pivot_idx] = level
                    
    def _draw_initial_array(self):
        """Draw the initial unsorted array."""
        self._draw_phase_indicator('ready', 'initial')
        
        y = 80
        total_width = len(self.data) * self.cell_width
        start_x = (self.canvas_width - total_width) // 2
        
        # Title
        self.canvas.create_text(
            self.canvas_width // 2, y - 30,
            text="원본 배열",
            font=('맑은 고딕', 14, 'bold'),
            fill=self.COLORS['text']
        )
        
        for i, val in enumerate(self.data):
            x = start_x + i * self.cell_width
            self._draw_cell(x, y, val, i, self.COLORS['default'])
            
        self.canvas.update()
        
    def _draw_sorted_result(self, data):
        """Draw the final sorted result."""
        y = self.canvas_height // 2 - 50
        total_width = len(data) * self.cell_width
        start_x = (self.canvas_width - total_width) // 2
        
        # Celebration text
        self.canvas.create_text(
            self.canvas_width // 2, y - 50,
            text="🎉 정렬 완료! 🎉",
            font=('맑은 고딕', 20, 'bold'),
            fill=self.COLORS['sorted']
        )
        
        for i, val in enumerate(data):
            x = start_x + i * self.cell_width
            self._draw_cell(x, y, val, i, self.COLORS['sorted'])
            
    def _draw_phase_indicator(self, phase, step_type):
        """Draw current phase indicator."""
        phase_text = {
            'ready': "준비",
            'divide': "분할 단계 (Divide)",
            'merge': "병합 단계 (Conquer)",
            'complete': "완료!"
        }.get(phase, phase)
        
        phase_color = {
            'ready': '#BDC3C7',
            'divide': '#E74C3C',
            'merge': '#27AE60',
            'complete': '#F1C40F'
        }.get(phase, '#BDC3C7')
        
        self.canvas.create_text(
            self.canvas_width // 2, 20,
            text=phase_text,
            font=('맑은 고딕', 14, 'bold'),
            fill=phase_color
        )
        
    def _draw_status_message(self, step):
        """Draw status message based on step type."""
        step_type = step.get('type', '')
        pivot_val = step.get('pivot_val')
        pivot_idx = step.get('pivot_idx')
        current_range = step.get('current_range', (0, 0))
        level = step.get('level', 0)
        merging_level = step.get('merging_level')
        
        messages = {
            'initial': "퀵 정렬 시작",
            'select_pivot': f"범위 [{current_range[0]}:{current_range[1]}]에서 Pivot 선택: {pivot_val}",
            'partition_done': f"분할 완료! Pivot {pivot_val}이 위치 {pivot_idx}에 고정됨",
            'base_case': f"원소 1개 - 더 이상 분할 불가",
            'merge_level': f"레벨 {merging_level}의 값들이 위로 올라갑니다...",
            'walls_removed': f"레벨 {step.get('merged_level')} 병합 완료! 값들이 올라왔습니다.",
            'sorted': "정렬 완료!"
        }
        
        msg = messages.get(step_type, '')
        if msg:
            self.canvas.create_text(
                self.canvas_width // 2, 45,
                text=msg,
                font=('맑은 고딕', 11),
                fill='#F1C40F'
            )
            
    def _draw_partition_tree_single_values(self, data, partition_tree, step, start_y, level_height, max_level):
        """Draw partition tree with single value per column."""
        step_type = step.get('type', '')
        phase = step.get('phase', 'divide')
        current_range = step.get('current_range')
        pivot_idx = step.get('pivot_idx')
        current_level = step.get('level', 0)
        merging_level = step.get('merging_level')
        merged_level = step.get('merged_level')
        
        # Calculate total array width
        n = len(data)
        total_width = n * self.cell_width
        start_x = (self.canvas_width - total_width) // 2
        
        # Determine which level each index should show its value
        index_display = {}
        
        if phase == 'divide':
            # During divide phase
            for idx in range(n):
                if idx in self.pivot_positions:
                    # Pivot stays at its level
                    pivot_level = self.pivot_positions[idx]
                    index_display[idx] = {
                        'level': pivot_level,
                        'is_pivot': True,
                        'is_current': False
                    }
                else:
                    # Find deepest level for this index
                    display_level = 0
                    is_current = False
                    for level in range(max_level + 1):
                        partitions = partition_tree.get(level, [])
                        for p in partitions:
                            if p['start'] <= idx <= p['end']:
                                # Check if this is current working partition
                                if (current_range is not None and
                                    p['start'] == current_range[0] and
                                    p['end'] == current_range[1] and
                                    level == current_level):
                                    display_level = level
                                    is_current = True
                                elif level > display_level and not is_current:
                                    display_level = level
                                    
                    index_display[idx] = {
                        'level': display_level,
                        'is_pivot': False,
                        'is_current': (
                            current_range is not None and
                            current_range[0] <= idx <= current_range[1]
                        )
                    }
        else:
            # During merge phase - values move up as levels are merged
            for idx in range(n):
                # Find the original deepest level for this index
                original_level = 0
                if idx in self.pivot_positions:
                    original_level = self.pivot_positions[idx]
                else:
                    for level in range(max_level + 1):
                        partitions = partition_tree.get(level, [])
                        for p in partitions:
                            if p['start'] <= idx <= p['end']:
                                original_level = max(original_level, level)
                
                # Calculate display level based on merge progress
                if merged_level is not None:
                    # After merge: values from merged_level and below go to merged_level - 1
                    if original_level >= merged_level:
                        display_level = max(0, merged_level - 1)
                    else:
                        display_level = original_level
                elif merging_level is not None:
                    # During merge: values at merging_level are moving up
                    if original_level >= merging_level:
                        # Animate: show at target level (one up)
                        display_level = max(0, merging_level - 1)
                    else:
                        display_level = original_level
                else:
                    display_level = original_level
                    
                index_display[idx] = {
                    'level': display_level,
                    'is_pivot': idx in self.pivot_positions,
                    'is_current': False
                }
        
        # Draw level lines and labels
        for level in range(max_level + 1):
            y = start_y + level * level_height
            
            # Level label
            label_color = '#7F8C8D'
            if phase == 'merge':
                if merging_level is not None and level == merging_level:
                    label_color = '#F39C12'  # Highlight merging level
                elif merged_level is not None and level >= merged_level:
                    label_color = '#27AE60'  # Merged levels
                    
            self.canvas.create_text(
                30, y + self.cell_height // 2,
                text=f"L{level}",
                font=('맑은 고딕', 9, 'bold' if label_color != '#7F8C8D' else ''),
                fill=label_color
            )
            
            # Draw light grid line
            self.canvas.create_line(
                start_x, y + self.cell_height + 3,
                start_x + total_width, y + self.cell_height + 3,
                fill='#34495E', width=1, dash=(2, 4)
            )
        
        # Draw cells - only one value per column
        for idx in range(n):
            display_info = index_display[idx]
            level = display_info['level']
            is_pivot = display_info['is_pivot']
            is_current = display_info.get('is_current', False)
            
            x = start_x + idx * self.cell_width
            y = start_y + level * level_height
            val = data[idx]
            
            # Determine color
            if phase == 'merge':
                if merging_level is not None and index_display[idx].get('original_level', level) >= merging_level:
                    color = '#F39C12'  # Moving up (orange)
                else:
                    color = self.COLORS['sorted']  # Already merged (green)
            elif is_pivot:
                color = self.COLORS['pivot']
            elif is_current and step_type in ['select_pivot', 'partition_done']:
                color = self.COLORS['comparing']
            else:
                color = self.COLORS['default']
                
            # Highlight if this is the pivot being selected
            if step_type == 'select_pivot' and idx == step.get('pivot_idx'):
                color = self.COLORS['pivot']
            elif step_type == 'partition_done' and idx == pivot_idx:
                color = self.COLORS['pivot']
                
            self._draw_cell(x, y, val, idx, color)
            
            # Draw vertical connection line from cell to base (L0)
            if level > 0:
                self._draw_vertical_line(x, start_y, y)
        
        # Draw walls between partitions
        self._draw_all_walls(partition_tree, start_x, start_y, level_height, max_level, data, phase, merged_level, merging_level)
        
        # Draw range arrows for current partition
        if current_range is not None and step_type in ['select_pivot', 'partition_done'] and phase == 'divide':
            y = start_y + current_level * level_height
            self._draw_range_arrows(start_x, y, current_range[0], current_range[1])
            
        # Draw upward arrows during merge to show values moving up
        if phase == 'merge' and merging_level is not None and merging_level > 0:
            self._draw_merge_arrows(start_x, start_y, level_height, merging_level, n, index_display)
        
        # Draw legend at bottom
        self._draw_legend(phase)
        
    def _draw_merge_arrows(self, start_x, start_y, level_height, merging_level, n, index_display):
        """Draw upward arrows showing values moving up during merge."""
        target_y = start_y + (merging_level - 1) * level_height + self.cell_height + 10
        source_y = start_y + merging_level * level_height - 10
        
        # Draw a few representative arrows
        arrow_positions = []
        for idx in range(n):
            if index_display[idx]['level'] == merging_level - 1:
                arrow_positions.append(idx)
                
        for idx in arrow_positions[::max(1, len(arrow_positions)//3)]:  # Show every 3rd arrow
            x = start_x + idx * self.cell_width + self.cell_width // 2
            
            self.canvas.create_line(
                x, source_y,
                x, target_y,
                fill='#27AE60', width=2, arrow=tk.FIRST, arrowshape=(8, 10, 4)
            )
        
    def _draw_vertical_line(self, x, start_y, end_y):
        """Draw a faint vertical line showing the column."""
        center_x = x + self.cell_width // 2 - 1
        self.canvas.create_line(
            center_x, start_y + self.cell_height,
            center_x, end_y,
            fill='#3D566E', width=1, dash=(3, 3)
        )
        
    def _draw_all_walls(self, partition_tree, start_x, start_y, level_height, max_level, data, phase, merged_level, merging_level):
        """Draw walls at partition boundaries for each level."""
        for level in range(max_level + 1):
            partitions = partition_tree.get(level, [])
            y = start_y + level * level_height
            
            # Determine if walls should be shown at this level
            show_walls = True
            if phase == 'merge':
                if merged_level is not None and level >= merged_level:
                    show_walls = False
                elif merging_level is not None and level >= merging_level:
                    show_walls = False
                    
            if show_walls and len(partitions) > 1:
                for i in range(len(partitions) - 1):
                    p1 = partitions[i]
                    
                    if p1['end'] < len(data) - 1:
                        wall_x = start_x + (p1['end'] + 1) * self.cell_width - 1
                        
                        # Draw wall extending from this level down
                        wall_bottom = start_y + (max_level + 1) * level_height
                        
                        self.canvas.create_line(
                            wall_x, y - 5,
                            wall_x, wall_bottom,
                            fill='#E74C3C', width=2
                        )
                        
                        # Small triangle at top
                        self.canvas.create_polygon(
                            wall_x - 4, y - 5,
                            wall_x + 4, y - 5,
                            wall_x, y - 10,
                            fill='#E74C3C'
                        )
        
    def _draw_range_arrows(self, start_x, y, range_start, range_end):
        """Draw left and right arrows pointing inward to show current range."""
        arrow_y = y + self.cell_height // 2
        
        # Left arrow (pointing right, toward center)
        left_arrow_x = start_x + range_start * self.cell_width - 25
        
        self.canvas.create_line(
            left_arrow_x - 15, arrow_y,
            left_arrow_x, arrow_y,
            fill='#F39C12', width=3, arrow=tk.LAST, arrowshape=(10, 12, 5)
        )
        
        self.canvas.create_text(
            left_arrow_x - 30, arrow_y,
            text="▶",
            font=('맑은 고딕', 12, 'bold'),
            fill='#F39C12'
        )
        
        # Right arrow (pointing left, toward center)
        right_arrow_x = start_x + (range_end + 1) * self.cell_width + 20
        
        self.canvas.create_line(
            right_arrow_x + 15, arrow_y,
            right_arrow_x, arrow_y,
            fill='#F39C12', width=3, arrow=tk.LAST, arrowshape=(10, 12, 5)
        )
        
        self.canvas.create_text(
            right_arrow_x + 30, arrow_y,
            text="◀",
            font=('맑은 고딕', 12, 'bold'),
            fill='#F39C12'
        )
        
        # Draw bracket on top
        bracket_y = y - 8
        left_x = start_x + range_start * self.cell_width
        right_x = start_x + (range_end + 1) * self.cell_width - 2
        
        self.canvas.create_line(
            left_x, bracket_y, right_x, bracket_y,
            fill='#F39C12', width=2
        )
        self.canvas.create_line(
            left_x, bracket_y, left_x, bracket_y + 6,
            fill='#F39C12', width=2
        )
        self.canvas.create_line(
            right_x, bracket_y, right_x, bracket_y + 6,
            fill='#F39C12', width=2
        )
        
    def _draw_cell(self, x, y, value, index, color):
        """Draw a single cell."""
        self.canvas.create_rectangle(
            x, y, x + self.cell_width - 2, y + self.cell_height,
            fill=color, outline='#1A252F', width=2
        )
        
        text_color = 'white' if color in [self.COLORS['pivot'], '#F39C12'] else '#1A252F'
        self.canvas.create_text(
            x + self.cell_width // 2 - 1, y + self.cell_height // 2,
            text=str(value),
            font=('맑은 고딕', 11, 'bold'),
            fill=text_color
        )
                
    def _draw_legend(self, phase='divide'):
        """Draw color legend."""
        legend_y = self.canvas_height - 35
        
        if phase == 'divide':
            legend_items = [
                (self.COLORS['default'], "미정렬"),
                (self.COLORS['pivot'], "Pivot"),
                (self.COLORS['comparing'], "현재 범위"),
                ('#E74C3C', "파티션 벽")
            ]
        else:
            legend_items = [
                (self.COLORS['sorted'], "정렬됨"),
                ('#F39C12', "올라가는 중"),
                ('#27AE60', "병합 완료")
            ]
        
        start_x = 50
        for i, (color, label) in enumerate(legend_items):
            x = start_x + i * 140
            
            if label == "파티션 벽":
                self.canvas.create_line(
                    x, legend_y + 5, x + 20, legend_y + 5,
                    fill=color, width=3
                )
            else:
                self.canvas.create_rectangle(
                    x, legend_y, x + 20, legend_y + 15,
                    fill=color, outline='#1A252F'
                )
                
            self.canvas.create_text(
                x + 25, legend_y + 7,
                text=label,
                font=('맑은 고딕', 9),
                fill=self.COLORS['text'],
                anchor=tk.W
            )
            
    def reset(self, new_data: list = None):
        """Reset the visualizer."""
        super().reset(new_data)
        self.partition_tree = {}
        self.pivot_positions = {}
        self.current_step = None
        self.draw()
        
    def sort(self, algorithm_name: str = 'quick'):
        """Start quick sort visualization."""
        self.is_running = True
        self.is_paused = False
        self._has_started = True
        self.partition_tree = {}
        self.pivot_positions = {}
        
        self._current_generator = quick_sort_visual(self.data)
        self._run_visualization(self._current_generator)
        
    def _run_visualization(self, generator):
        """Run the visualization with the given generator."""
        try:
            # Check if paused or stopped
            if self.is_paused or not self.is_running:
                return
                
            step = next(generator)
            self.current_step = step
            
            if step.get('type') == 'sorted':
                self.data = step['data']
                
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
            
            if self.on_complete:
                self.on_complete()
