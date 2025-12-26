"""Merge sort visualizer with step-by-step split and merge."""
import tkinter as tk
from core.base_visualizer import BaseVisualizer
from algorithms.advanced_sorts import merge_sort_visual


class MergeSortVisualizer(BaseVisualizer):
    """Visualizer showing merge sort with progressive split and center-based merge view."""
    
    def __init__(self, canvas: tk.Canvas, data: list):
        """Initialize merge sort visualizer."""
        super().__init__(canvas, data)
        self.tree_nodes = {}
        self.node_positions = {}
        self.cell_width = 38
        self.cell_height = 30
        
    def draw(self, step: dict = None):
        """Draw the current state of merge sort."""
        self.canvas.delete("all")
        self.canvas.update_idletasks()
        
        self.canvas_width = self.canvas.winfo_width() or 950
        self.canvas_height = self.canvas.winfo_height() or 600
        
        if step is None:
            self._draw_initial_array()
            return
            
        step_type = step.get('type', '')
        phase = step.get('phase', 'split')
        tree_nodes = step.get('tree_nodes', {})
        
        self.tree_nodes = tree_nodes
        
        # Draw phase indicator
        self._draw_phase_indicator(phase, step_type, step)
        
        if step_type == 'sorted':
            self._draw_sorted_result(step.get('data', self.data))
            return
            
        # For merge steps, show the center-based merge view
        if step_type in ['merge_start', 'merge_comparing', 'merge_step', 'merge_done']:
            self._draw_merge_center_view(step)
        else:
            # For split steps, show tree view
            self._draw_tree_view(step)
        
        # Draw legend
        self._draw_legend(phase, step_type)
        
        self.canvas.update()
        
    def _draw_initial_array(self):
        """Draw initial array."""
        y = 100
        total_width = len(self.data) * (self.cell_width + 2)
        start_x = (self.canvas_width - total_width) // 2
        
        self.canvas.create_text(
            self.canvas_width // 2, 30,
            text="병합 정렬 시작",
            font=('맑은 고딕', 16, 'bold'),
            fill=self.COLORS['text']
        )
        
        self.canvas.create_text(
            self.canvas_width // 2, 60,
            text="원본 배열",
            font=('맑은 고딕', 12),
            fill='#7F8C8D'
        )
        
        for i, val in enumerate(self.data):
            x = start_x + i * (self.cell_width + 2)
            self._draw_cell(x, y, val, self.COLORS['default'])
            
        self.canvas.update()
        
    def _draw_sorted_result(self, data):
        """Draw final sorted result."""
        y = self.canvas_height // 2 - 30
        total_width = len(data) * (self.cell_width + 5)
        start_x = (self.canvas_width - total_width) // 2
        
        self.canvas.create_text(
            self.canvas_width // 2, y - 60,
            text="🎉 병합 정렬 완료! 🎉",
            font=('맑은 고딕', 22, 'bold'),
            fill=self.COLORS['sorted']
        )
        
        for i, val in enumerate(data):
            x = start_x + i * (self.cell_width + 5)
            self._draw_cell(x, y, val, self.COLORS['sorted'])
            
    def _draw_phase_indicator(self, phase, step_type, step):
        """Draw phase and status indicator."""
        phase_info = {
            'ready': ("준비", '#BDC3C7'),
            'split': ("분할 단계 (Divide)", '#F39C12'),
            'merge': ("병합 단계 (Conquer)", '#27AE60'),
            'complete': ("완료!", '#F1C40F')
        }
        
        phase_text, phase_color = phase_info.get(phase, ("", '#BDC3C7'))
        
        self.canvas.create_text(
            self.canvas_width // 2, 18,
            text=phase_text,
            font=('맑은 고딕', 14, 'bold'),
            fill=phase_color
        )
        
        # Status message
        msg = self._get_status_message(step_type, step)
        if msg:
            self.canvas.create_text(
                self.canvas_width // 2, 42,
                text=msg,
                font=('맑은 고딕', 11),
                fill='#F1C40F'
            )
            
    def _get_status_message(self, step_type, step):
        """Get status message for current step."""
        current_node = step.get('current_node')
        node = self.tree_nodes.get(current_node, {}) if current_node is not None else {}
        node_range = node.get('range', (0, 0))
        
        messages = {
            'initial': "시작 - 전체 배열을 분할합니다",
            'splitting': f"[{node_range[0]}:{node_range[1]}] 분할 중...",
            'split_done': f"[{node_range[0]}:{node_range[1]}] → 두 부분으로 나눔",
            'base_case': f"[{node_range[0]}] 더 이상 나눌 수 없음 (원소 1개)",
            'merge_start': f"[{node_range[0]}:{node_range[1]}] 병합 시작 - 두 배열을 합칩니다",
            'merge_comparing': f"비교: {step.get('comparing', (0,0))[0]} vs {step.get('comparing', (0,0))[1]} → 작은 값을 선택",
            'merge_step': f"'{step.get('newest_value', '')}' 선택! → 결과 배열에 추가",
            'merge_done': f"[{node_range[0]}:{node_range[1]}] 병합 완료!",
        }
        
        return messages.get(step_type, '')
        
    def _draw_tree_view(self, step):
        """Draw the tree structure for split phase."""
        # Calculate max level
        max_level = max((node['level'] for node in self.tree_nodes.values()), default=0)
        
        # Calculate positions
        self._calculate_positions(max_level)
        
        # Draw edges
        for node_id, node in self.tree_nodes.items():
            left_child = node.get('left_child')
            right_child = node.get('right_child')
            
            if left_child is not None and left_child in self.tree_nodes:
                self._draw_edge(node_id, left_child, step)
            if right_child is not None and right_child in self.tree_nodes:
                self._draw_edge(node_id, right_child, step)
                
        # Draw nodes
        for node_id, node in self.tree_nodes.items():
            self._draw_tree_node(node_id, node, step)
            
    def _calculate_positions(self, max_level):
        """Calculate positions for tree nodes."""
        self.node_positions = {}
        
        if not self.tree_nodes:
            return
            
        level_height = min(85, (self.canvas_height - 130) // (max_level + 2))
        start_y = 75
        
        for node_id, node in self.tree_nodes.items():
            level = node['level']
            start, end = node['range']
            
            total_elements = len(self.data)
            if total_elements > 1:
                range_center = (start + end) / 2
                usable_width = self.canvas_width - 120
                x = 60 + (range_center / (total_elements - 1)) * usable_width
            else:
                x = self.canvas_width // 2
                
            y = start_y + level * level_height
            
            self.node_positions[node_id] = (x, y)
            
    def _draw_edge(self, parent_id, child_id, step):
        """Draw edge between parent and child."""
        if parent_id not in self.node_positions or child_id not in self.node_positions:
            return
            
        px, py = self.node_positions[parent_id]
        cx, cy = self.node_positions[child_id]
        
        current_node = step.get('current_node')
        step_type = step.get('type', '')
        child_node = self.tree_nodes.get(child_id, {})
        
        if step_type == 'split_done' and parent_id == current_node:
            color = '#F39C12'
            width = 3
        elif child_node.get('merged', False):
            color = self.COLORS['sorted']
            width = 2
        else:
            color = '#4A6278'
            width = 1
            
        self.canvas.create_line(
            px, py + self.cell_height + 5,
            cx, cy - 8,
            fill=color, width=width
        )
        
    def _draw_tree_node(self, node_id, node, step):
        """Draw a tree node."""
        if node_id not in self.node_positions:
            return
            
        x, y = self.node_positions[node_id]
        values = node.get('values', [])
        merged = node.get('merged', False)
        node_range = node.get('range', (0, 0))
        
        current_node = step.get('current_node')
        step_type = step.get('type', '')
        phase = step.get('phase', '')
        
        if not values:
            return
            
        is_current = (node_id == current_node)
        
        total_width = len(values) * self.cell_width
        start_x = x - total_width // 2
        
        # Background
        padding = 4
        outline_color = '#34495E'
        outline_width = 1
        
        if is_current and phase == 'split':
            outline_color = '#F39C12'
            outline_width = 3
        elif merged:
            outline_color = self.COLORS['sorted']
            outline_width = 2
            
        self.canvas.create_rectangle(
            start_x - padding, y - padding,
            start_x + total_width + padding, y + self.cell_height + padding,
            fill='#2C3E50', outline=outline_color, width=outline_width
        )
        
        # Range label
        self.canvas.create_text(
            x, y - 14,
            text=f"[{node_range[0]}:{node_range[1]}]",
            font=('맑은 고딕', 8),
            fill='#7F8C8D'
        )
        
        # Cells
        for i, val in enumerate(values):
            cell_x = start_x + i * self.cell_width
            
            if merged:
                color = self.COLORS['sorted']
            elif is_current and phase == 'split':
                color = '#F39C12'
            else:
                color = self.COLORS['default']
                
            self._draw_cell(cell_x, y, val, color)
            
    def _draw_merge_center_view(self, step):
        """Draw merge view with left, center, right arrays vertically."""
        current_node = step.get('current_node')
        left_child_id = step.get('left_child')
        right_child_id = step.get('right_child')
        step_type = step.get('type', '')
        left_idx = step.get('left_idx', 0)
        right_idx = step.get('right_idx', 0)
        left_values = step.get('left_values', [])
        right_values = step.get('right_values', [])
        merged_so_far = step.get('merged_so_far', [])
        
        node = self.tree_nodes.get(current_node, {})
        node_range = node.get('range', (0, 0))
        
        # Layout calculations
        center_x = self.canvas_width // 2
        cell_size = 45
        cell_gap = 5
        
        left_count = len(left_values)
        right_count = len(right_values)
        total_count = left_count + right_count
        
        # Vertical layout
        start_y = 90
        
        # Column positions
        left_x = center_x - 180
        result_x = center_x
        right_x = center_x + 180
        
        # Draw column headers
        self.canvas.create_text(
            left_x, start_y - 25,
            text="왼쪽 배열",
            font=('맑은 고딕', 12, 'bold'),
            fill='#74B9FF'
        )
        
        self.canvas.create_text(
            result_x, start_y - 25,
            text="결과 배열",
            font=('맑은 고딕', 12, 'bold'),
            fill='#27AE60'
        )
        
        self.canvas.create_text(
            right_x, start_y - 25,
            text="오른쪽 배열",
            font=('맑은 고딕', 12, 'bold'),
            fill='#A29BFE'
        )
        
        # Draw left array (vertical)
        for i, val in enumerate(left_values):
            y = start_y + i * (cell_size + cell_gap)
            x = left_x - cell_size // 2
            
            # Determine color
            if i < left_idx:
                color = '#7F8C8D'  # Used
            elif i == left_idx and step_type == 'merge_comparing':
                color = '#F1C40F'  # Comparing
            else:
                color = '#74B9FF'  # Waiting
                
            self._draw_vertical_cell(x, y, val, color, cell_size)
            
            # Draw index pointer
            if i == left_idx and left_idx < left_count:
                self.canvas.create_text(
                    x - 30, y + cell_size // 2,
                    text="i →",
                    font=('맑은 고딕', 11, 'bold'),
                    fill='#F1C40F'
                )
                
        # Draw right array (vertical)
        for i, val in enumerate(right_values):
            y = start_y + i * (cell_size + cell_gap)
            x = right_x - cell_size // 2
            
            # Determine color
            if i < right_idx:
                color = '#7F8C8D'  # Used
            elif i == right_idx and step_type == 'merge_comparing':
                color = '#F1C40F'  # Comparing
            else:
                color = '#A29BFE'  # Waiting
                
            self._draw_vertical_cell(x, y, val, color, cell_size)
            
            # Draw index pointer
            if i == right_idx and right_idx < right_count:
                self.canvas.create_text(
                    x + cell_size + 30, y + cell_size // 2,
                    text="← j",
                    font=('맑은 고딕', 11, 'bold'),
                    fill='#F1C40F'
                )
                
        # Draw result array (vertical) in center
        for i in range(total_count):
            y = start_y + i * (cell_size + cell_gap)
            x = result_x - cell_size // 2
            
            if i < len(merged_so_far):
                val = merged_so_far[i]
                is_newest = (i == len(merged_so_far) - 1 and step_type == 'merge_step')
                color = '#F1C40F' if is_newest else self.COLORS['sorted']
                self._draw_vertical_cell(x, y, val, color, cell_size)
            else:
                # Empty slot
                self.canvas.create_rectangle(
                    x, y, x + cell_size, y + cell_size,
                    fill='#34495E', outline='#5D6D7E', width=2, dash=(4, 2)
                )
                
        # Draw arrows showing comparison/selection
        if step_type == 'merge_comparing':
            # Draw comparison arrows
            left_y = start_y + left_idx * (cell_size + cell_gap) + cell_size // 2
            right_y = start_y + right_idx * (cell_size + cell_gap) + cell_size // 2
            
            # Arrow from left to center
            self.canvas.create_line(
                left_x + cell_size // 2 + 10, left_y,
                result_x - cell_size // 2 - 10, left_y,
                fill='#74B9FF', width=2, dash=(5, 3)
            )
            
            # Arrow from right to center
            self.canvas.create_line(
                right_x - cell_size // 2 - 10, right_y,
                result_x + cell_size // 2 + 10, right_y,
                fill='#A29BFE', width=2, dash=(5, 3)
            )
            
            # Comparison indicator
            comparing = step.get('comparing', (0, 0))
            comp_y = min(left_y, right_y) - 10
            
            winner = min(comparing)
            self.canvas.create_text(
                result_x, comp_y - 20,
                text=f"{comparing[0]} vs {comparing[1]}",
                font=('맑은 고딕', 12, 'bold'),
                fill='#F1C40F'
            )
            
        elif step_type == 'merge_step':
            # Draw arrow showing value moving to result
            newest = step.get('newest_value')
            winner_side = step.get('winner_side', 'left')
            result_idx = len(merged_so_far) - 1
            result_y = start_y + result_idx * (cell_size + cell_gap) + cell_size // 2
            
            if winner_side == 'left' and left_idx > 0:
                source_y = start_y + (left_idx - 1) * (cell_size + cell_gap) + cell_size // 2
                self.canvas.create_line(
                    left_x + cell_size // 2, source_y,
                    result_x - cell_size // 2, result_y,
                    fill='#27AE60', width=3, arrow=tk.LAST, arrowshape=(10, 12, 5)
                )
            elif winner_side == 'right' and right_idx > 0:
                source_y = start_y + (right_idx - 1) * (cell_size + cell_gap) + cell_size // 2
                self.canvas.create_line(
                    right_x - cell_size // 2, source_y,
                    result_x + cell_size // 2, result_y,
                    fill='#27AE60', width=3, arrow=tk.LAST, arrowshape=(10, 12, 5)
                )
                
        # Draw merge info box
        info_y = start_y + total_count * (cell_size + cell_gap) + 20
        self.canvas.create_text(
            center_x, info_y,
            text=f"범위 [{node_range[0]}:{node_range[1]}] 병합 중",
            font=('맑은 고딕', 10),
            fill='#7F8C8D'
        )
        
        # Show small tree view at top right to show context
        self._draw_mini_tree(step)
        
    def _draw_vertical_cell(self, x, y, value, color, size):
        """Draw a cell for vertical layout."""
        self.canvas.create_rectangle(
            x, y, x + size, y + size,
            fill=color, outline='#1A252F', width=2
        )
        
        text_color = '#1A252F' if color not in ['#7F8C8D', '#34495E'] else 'white'
        self.canvas.create_text(
            x + size // 2, y + size // 2,
            text=str(value),
            font=('맑은 고딕', 14, 'bold'),
            fill=text_color
        )
        
    def _draw_mini_tree(self, step):
        """Draw a small tree view showing current merge context."""
        current_node = step.get('current_node')
        
        if not self.tree_nodes:
            return
            
        # Draw in top-right corner
        mini_x = self.canvas_width - 120
        mini_y = 80
        mini_cell = 18
        
        self.canvas.create_text(
            mini_x, mini_y - 20,
            text="전체 구조",
            font=('맑은 고딕', 9),
            fill='#7F8C8D'
        )
        
        # Find max level
        max_level = max((n['level'] for n in self.tree_nodes.values()), default=0)
        
        # Draw mini nodes
        for node_id, node in self.tree_nodes.items():
            level = node['level']
            start, end = node['range']
            merged = node.get('merged', False)
            
            # Position based on range
            total = len(self.data)
            if total > 1:
                x_ratio = (start + end) / 2 / (total - 1)
            else:
                x_ratio = 0.5
                
            x = mini_x - 60 + x_ratio * 120
            y = mini_y + level * 25
            
            # Color
            if node_id == current_node:
                color = '#27AE60'
            elif merged:
                color = self.COLORS['sorted']
            else:
                color = '#4A6278'
                
            # Draw mini node
            self.canvas.create_rectangle(
                x - 8, y - 6, x + 8, y + 6,
                fill=color, outline='#1A252F'
            )
            
    def _draw_cell(self, x, y, value, color):
        """Draw a single cell for horizontal layout."""
        self.canvas.create_rectangle(
            x, y, x + self.cell_width - 2, y + self.cell_height,
            fill=color, outline='#1A252F', width=1
        )
        
        text_color = '#1A252F' if color not in ['#7F8C8D', '#34495E'] else 'white'
        self.canvas.create_text(
            x + self.cell_width // 2 - 1, y + self.cell_height // 2,
            text=str(value),
            font=('맑은 고딕', 10, 'bold'),
            fill=text_color
        )
        
    def _draw_legend(self, phase, step_type):
        """Draw color legend."""
        legend_y = self.canvas_height - 30
        
        if step_type in ['merge_start', 'merge_comparing', 'merge_step', 'merge_done']:
            items = [
                ('#74B9FF', "왼쪽"),
                ('#A29BFE', "오른쪽"),
                ('#7F8C8D', "사용됨"),
                ('#F1C40F', "비교/새값"),
                (self.COLORS['sorted'], "결과"),
            ]
        else:
            items = [
                (self.COLORS['default'], "대기"),
                ('#F39C12', "분할 중"),
                (self.COLORS['sorted'], "완료"),
            ]
            
        start_x = 50
        for i, (color, label) in enumerate(items):
            x = start_x + i * 100
            
            self.canvas.create_rectangle(
                x, legend_y, x + 16, legend_y + 14,
                fill=color, outline='#1A252F'
            )
            
            self.canvas.create_text(
                x + 22, legend_y + 7,
                text=label,
                font=('맑은 고딕', 9),
                fill=self.COLORS['text'],
                anchor=tk.W
            )
            
    def reset(self, new_data: list = None):
        """Reset the visualizer."""
        super().reset(new_data)
        self.tree_nodes = {}
        self.node_positions = {}
        self.draw()
        
    def sort(self, algorithm_name: str = 'merge'):
        """Start merge sort visualization."""
        self.is_running = True
        self.is_paused = False
        self._has_started = True
        self.tree_nodes = {}
        
        self._current_generator = merge_sort_visual(self.data)
        self._run_visualization(self._current_generator)
        
    def _run_visualization(self, generator):
        """Run the visualization with the given generator."""
        try:
            # Check if paused or stopped
            if self.is_paused or not self.is_running:
                return
                
            step = next(generator)
            
            if step.get('type') == 'sorted':
                self.data = step['data']
                
            self.draw(step)
            self.wait()
            
            # Check pause again after wait
            if self.is_running and not self.is_paused:
                self.canvas.after(1, lambda: self._run_visualization(generator))
                
        except StopIteration:
            self.is_running = False
            self._current_generator = None
            self._has_started = False
            self.sorted_indices = set(range(len(self.data)))
            
            if self.on_complete:
                self.on_complete()
