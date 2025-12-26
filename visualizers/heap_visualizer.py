"""Heap sort visualizer with binary tree and array dual representation."""
import tkinter as tk
import math
from core.base_visualizer import BaseVisualizer
from algorithms.advanced_sorts import heap_sort_visual


class HeapSortVisualizer(BaseVisualizer):
    """Visualizer that shows heap sort with tree and array views."""
    
    def __init__(self, canvas: tk.Canvas, data: list):
        """Initialize heap sort visualizer."""
        super().__init__(canvas, data)
        self.node_radius = 25
        self.tree_start_y = 100
        self.array_y = 0  # Will be calculated
        
    def draw(self, step: dict = None):
        """Draw the current state of heap sort."""
        self.canvas.delete("all")
        self.canvas.update_idletasks()
        
        canvas_width = self.canvas.winfo_width() or 800
        canvas_height = self.canvas.winfo_height() or 500
        
        self.array_y = canvas_height - 120
        
        if step is None:
            # Draw initial state
            self._draw_header("힙 정렬", "초기 상태", canvas_width)
            self._draw_tree(self.data, canvas_width, len(self.data))
            self._draw_array(self.data, canvas_width, set())
            return
            
        step_type = step.get('type', '')
        data = step.get('data', self.data)
        heap_size = step.get('heap_size', len(data))
        sorted_indices = step.get('sorted_indices', set())
        message = step.get('message', '')
        phase = step.get('phase', 'build')
        
        # Determine phase title
        phase_title = "최대 힙 구성" if phase == 'build' else "정렬 (추출)"
        
        # Draw based on step type
        if step_type == 'initial':
            self._draw_header("힙 정렬", message, canvas_width)
            self._draw_tree(data, canvas_width, heap_size)
            self._draw_array(data, canvas_width, sorted_indices)
            
        elif step_type == 'build_heap_start':
            self._draw_header("1단계: 최대 힙 구성", message, canvas_width, '#3498DB')
            self._draw_tree(data, canvas_width, heap_size)
            self._draw_array(data, canvas_width, sorted_indices)
            
        elif step_type == 'heapify_node':
            target = step.get('target_node', 0)
            self._draw_header("최대 힙 구성", message, canvas_width, '#3498DB')
            self._draw_tree(
                data, canvas_width, heap_size,
                highlight_nodes={target: '#E67E22'}
            )
            self._draw_array(data, canvas_width, sorted_indices, highlight=[target])
            
        elif step_type == 'heapify_start':
            current = step.get('current')
            left = step.get('left')
            right = step.get('right')
            self._draw_header(phase_title, message, canvas_width)
            
            child_nodes = {}
            if left is not None:
                child_nodes['left'] = left
            if right is not None:
                child_nodes['right'] = right
                
            self._draw_tree(
                data, canvas_width, heap_size,
                highlight_nodes={current: '#E67E22'},
                child_nodes=child_nodes,
                sorted_indices=sorted_indices
            )
            self._draw_array(data, canvas_width, sorted_indices, highlight=[current])
            
        elif step_type in ['compare_left', 'compare_right']:
            comparing = step.get('comparing', [])
            current_val = step.get('current_val', 0)
            compare_val = step.get('compare_val', 0)
            self._draw_header(phase_title, message, canvas_width)
            self._draw_tree(
                data, canvas_width, heap_size,
                comparing_nodes=comparing,
                sorted_indices=sorted_indices
            )
            self._draw_array(data, canvas_width, sorted_indices, comparing=comparing)
            # Draw comparison detail
            self._draw_comparison_info(comparing, current_val, compare_val, canvas_width)
            
        elif step_type in ['left_larger', 'right_larger']:
            largest = step.get('largest', 0)
            current = step.get('current', 0)
            self._draw_header(phase_title, message, canvas_width, '#27AE60')
            self._draw_tree(
                data, canvas_width, heap_size,
                highlight_nodes={largest: '#27AE60', current: '#F39C12'},
                sorted_indices=sorted_indices
            )
            self._draw_array(data, canvas_width, sorted_indices, 
                           highlight=[largest], comparing=[current])
            
        elif step_type == 'need_swap':
            swapping = step.get('swapping', [])
            swap_values = step.get('swap_values', (0, 0))
            self._draw_header(phase_title, message, canvas_width, '#E74C3C')
            self._draw_tree(
                data, canvas_width, heap_size,
                swapping_nodes=swapping,
                sorted_indices=sorted_indices
            )
            self._draw_array(data, canvas_width, sorted_indices, swapping=swapping)
            # Draw swap arrow
            self._draw_swap_arrow(swapping, swap_values, data, canvas_width)
            
        elif step_type == 'swapped':
            swapped = step.get('swapped', [])
            self._draw_header(phase_title, message, canvas_width, '#27AE60')
            self._draw_tree(
                data, canvas_width, heap_size,
                highlight_nodes={i: '#27AE60' for i in swapped},
                sorted_indices=sorted_indices
            )
            self._draw_array(data, canvas_width, sorted_indices, highlight=swapped)
            
        elif step_type == 'heap_ok':
            current = step.get('current', 0)
            self._draw_header(phase_title, message, canvas_width, '#27AE60')
            self._draw_tree(
                data, canvas_width, heap_size,
                highlight_nodes={current: '#27AE60'},
                sorted_indices=sorted_indices
            )
            self._draw_array(data, canvas_width, sorted_indices, highlight=[current])
            
        elif step_type == 'build_heap_done':
            self._draw_header("최대 힙 구성 완료!", message, canvas_width, '#27AE60')
            self._draw_tree(data, canvas_width, heap_size, all_heap=True)
            self._draw_array(data, canvas_width, sorted_indices)
            
        elif step_type == 'extract_phase_start':
            self._draw_header("2단계: 최대값 추출", message, canvas_width, '#9B59B6')
            self._draw_tree(data, canvas_width, heap_size)
            self._draw_array(data, canvas_width, sorted_indices)
            
        elif step_type == 'extract_max':
            extracting = step.get('extracting', 0)
            target = step.get('target', 0)
            max_value = step.get('max_value', 0)
            self._draw_header("최대값 추출", message, canvas_width, '#E74C3C')
            self._draw_tree(
                data, canvas_width, heap_size,
                highlight_nodes={extracting: '#E74C3C', target: '#27AE60'},
                sorted_indices=sorted_indices
            )
            self._draw_array(data, canvas_width, sorted_indices, 
                           highlight=[extracting], target_idx=target)
            # Draw extraction arrow
            self._draw_extract_arrow(extracting, target, max_value, data, canvas_width)
            
        elif step_type == 'extracted':
            sorted_val = step.get('sorted_value', 0)
            self._draw_header("추출 완료", message, canvas_width, '#27AE60')
            self._draw_tree(data, canvas_width, heap_size, sorted_indices=sorted_indices)
            self._draw_array(data, canvas_width, sorted_indices)
            
        elif step_type == 'reheapify_start':
            self._draw_header("힙 재정렬", message, canvas_width, '#F39C12')
            self._draw_tree(
                data, canvas_width, heap_size,
                highlight_nodes={0: '#F39C12'},
                sorted_indices=sorted_indices
            )
            self._draw_array(data, canvas_width, sorted_indices, highlight=[0])
            
        elif step_type == 'sorted':
            self._draw_header("🎉 정렬 완료!", message, canvas_width, '#27AE60')
            self._draw_tree(data, canvas_width, 0, all_sorted=True)
            self._draw_array(data, canvas_width, sorted_indices)
            
        else:
            # Default drawing
            self._draw_header(phase_title, message, canvas_width)
            self._draw_tree(data, canvas_width, heap_size, sorted_indices=sorted_indices)
            self._draw_array(data, canvas_width, sorted_indices)
        
        self.canvas.update()
        
    def _draw_header(self, title, message, canvas_width, title_color='#F1C40F'):
        """Draw the header with title and message."""
        # Title
        self.canvas.create_text(
            canvas_width // 2, 25,
            text=title,
            font=('맑은 고딕', 16, 'bold'),
            fill=title_color
        )
        # Message
        if message:
            self.canvas.create_text(
                canvas_width // 2, 50,
                text=message,
                font=('맑은 고딕', 11),
                fill='#ECF0F1'
            )
        
    def _draw_comparison_info(self, comparing, val1, val2, canvas_width):
        """Draw comparison information box."""
        box_y = 70
        box_width = 200
        box_height = 30
        
        self.canvas.create_rectangle(
            canvas_width // 2 - box_width // 2, box_y,
            canvas_width // 2 + box_width // 2, box_y + box_height,
            fill='#2C3E50', outline='#3498DB', width=2
        )
        
        result = ">" if val1 > val2 else ("<" if val1 < val2 else "=")
        self.canvas.create_text(
            canvas_width // 2, box_y + box_height // 2,
            text=f"{val1} {result} {val2}",
            font=('맑은 고딕', 12, 'bold'),
            fill='#3498DB'
        )
        
    def _draw_swap_arrow(self, swapping, swap_values, data, canvas_width):
        """Draw swap arrow between two nodes."""
        if len(swapping) != 2:
            return
            
        n = len(data)
        positions = self._get_node_positions(n, canvas_width)
        
        if swapping[0] in positions and swapping[1] in positions:
            x1, y1 = positions[swapping[0]]
            x2, y2 = positions[swapping[1]]
            
            # Draw curved arrow
            mid_x = (x1 + x2) // 2
            mid_y = (y1 + y2) // 2 - 20
            
            self.canvas.create_line(
                x1 + self.node_radius, y1,
                mid_x, mid_y,
                x2, y2 - self.node_radius,
                smooth=True, fill='#E74C3C', width=3, arrow=tk.LAST
            )
            
    def _draw_extract_arrow(self, extracting, target, max_value, data, canvas_width):
        """Draw extraction arrow from root to target position."""
        n = len(data)
        cell_width = min(50, (canvas_width - 100) // n)
        total_width = n * cell_width
        start_x = (canvas_width - total_width) // 2
        
        # Root position in tree
        tree_x = canvas_width // 2
        tree_y = self.tree_start_y
        
        # Target position in array
        array_x = start_x + target * cell_width + cell_width // 2
        
        self.canvas.create_line(
            tree_x, tree_y + self.node_radius + 5,
            array_x, self.array_y - 10,
            fill='#E74C3C', width=3, arrow=tk.LAST, dash=(5, 3)
        )
        
        # Label
        self.canvas.create_text(
            (tree_x + array_x) // 2 + 30, (tree_y + self.array_y) // 2,
            text=f"최대값 {max_value}\n이동",
            font=('맑은 고딕', 9),
            fill='#E74C3C'
        )
        
    def _get_node_positions(self, n, canvas_width):
        """Calculate positions for all nodes."""
        positions = {}
        
        for i in range(n):
            level = math.floor(math.log2(i + 1)) if i > 0 else 0
            
            # Calculate x position
            level_width = canvas_width - 100
            
            if i == 0:
                x = canvas_width // 2
            else:
                parent_idx = (i - 1) // 2
                parent_x = positions[parent_idx][0]
                offset = level_width / (2 ** (level + 1))
                if i % 2 == 1:  # Left child
                    x = parent_x - offset
                else:  # Right child
                    x = parent_x + offset
                    
            y = self.tree_start_y + level * 65
            positions[i] = (x, y)
            
        return positions
        
    def _draw_tree(self, data, canvas_width, heap_size, 
                   highlight_nodes=None, comparing_nodes=None, 
                   swapping_nodes=None, child_nodes=None,
                   sorted_indices=None, all_sorted=False, all_heap=False):
        """Draw the binary tree representation of the heap."""
        if not data:
            return
            
        highlight_nodes = highlight_nodes or {}
        comparing_nodes = comparing_nodes or []
        swapping_nodes = swapping_nodes or []
        child_nodes = child_nodes or {}
        sorted_indices = sorted_indices or set()
        
        n = len(data)
        positions = self._get_node_positions(n, canvas_width)
                
        # Draw edges first
        for i in range(n):
            if i >= heap_size and not all_sorted:
                continue
            left_child = 2 * i + 1
            right_child = 2 * i + 2
            
            if left_child < n and (left_child < heap_size or all_sorted):
                edge_color = '#7F8C8D'
                if left_child in comparing_nodes or left_child in swapping_nodes:
                    edge_color = '#3498DB'
                self._draw_edge(positions[i], positions[left_child], edge_color)
            if right_child < n and (right_child < heap_size or all_sorted):
                edge_color = '#7F8C8D'
                if right_child in comparing_nodes or right_child in swapping_nodes:
                    edge_color = '#3498DB'
                self._draw_edge(positions[i], positions[right_child], edge_color)
                
        # Draw nodes
        for i in range(n):
            x, y = positions[i]
            
            # Determine node color
            if all_sorted:
                color = self.COLORS['sorted']
            elif all_heap and i < heap_size:
                color = '#27AE60'  # Green for complete heap
            elif i in highlight_nodes:
                color = highlight_nodes[i]
            elif i in comparing_nodes:
                color = self.COLORS['comparing']
            elif i in swapping_nodes:
                color = self.COLORS['swapping']
            elif i in sorted_indices:
                color = self.COLORS['sorted']
            elif i >= heap_size:
                color = '#7F8C8D'  # Gray for sorted/removed nodes
            else:
                color = self.COLORS['default']
                
            # Draw node
            self._draw_node(x, y, data[i], color, i, i >= heap_size and not all_sorted)
            
            # Draw child indicators
            if child_nodes.get('left') == i:
                self.canvas.create_text(
                    x - 15, y + self.node_radius + 15,
                    text="L",
                    font=('맑은 고딕', 10, 'bold'),
                    fill='#3498DB'
                )
            if child_nodes.get('right') == i:
                self.canvas.create_text(
                    x + 15, y + self.node_radius + 15,
                    text="R",
                    font=('맑은 고딕', 10, 'bold'),
                    fill='#9B59B6'
                )
                
        # Draw legend
        self._draw_tree_legend(canvas_width, heap_size, n)
        
    def _draw_edge(self, pos1, pos2, color):
        """Draw an edge between two nodes."""
        self.canvas.create_line(
            pos1[0], pos1[1] + self.node_radius,
            pos2[0], pos2[1] - self.node_radius,
            fill=color, width=2
        )
        
    def _draw_node(self, x, y, value, color, index, is_outside_heap=False):
        """Draw a single tree node."""
        r = self.node_radius
        
        # Draw circle with outline
        outline_color = '#1A252F'
        outline_width = 2
        
        if is_outside_heap:
            outline_color = '#27AE60'
            outline_width = 3
            
        self.canvas.create_oval(
            x - r, y - r, x + r, y + r,
            fill=color, outline=outline_color, width=outline_width
        )
        
        # Draw value
        text_color = 'white' if color in ['#7F8C8D', '#E74C3C', '#FF6B6B', '#27AE60', '#2ECC71'] else '#1A252F'
        self.canvas.create_text(
            x, y,
            text=str(value),
            font=('맑은 고딕', 12, 'bold'),
            fill=text_color
        )
        
        # Draw index (small, above node)
        self.canvas.create_text(
            x, y - r - 10,
            text=f"[{index}]",
            font=('맑은 고딕', 9),
            fill='#BDC3C7'
        )
        
    def _draw_tree_legend(self, canvas_width, heap_size, total_size):
        """Draw legend for tree view."""
        legend_x = canvas_width - 120
        legend_y = self.tree_start_y - 20
        
        self.canvas.create_text(
            legend_x, legend_y,
            text=f"힙 크기: {heap_size}/{total_size}",
            font=('맑은 고딕', 10),
            fill='#BDC3C7'
        )
        
    def _draw_array(self, data, canvas_width, sorted_indices,
                    highlight=None, comparing=None, swapping=None, target_idx=None):
        """Draw the array representation of the heap."""
        if not data:
            return
            
        highlight = highlight or []
        comparing = comparing or []
        swapping = swapping or []
        
        n = len(data)
        cell_width = min(50, (canvas_width - 100) // n)
        cell_height = 45
        total_width = n * cell_width
        start_x = (canvas_width - total_width) // 2
        
        # Title
        self.canvas.create_text(
            canvas_width // 2, self.array_y - 35,
            text="배열 표현",
            font=('맑은 고딕', 11, 'bold'),
            fill=self.COLORS['text']
        )
        
        # Draw cells
        for i, val in enumerate(data):
            cell_x = start_x + i * cell_width
            
            # Determine color
            if i == target_idx:
                color = '#27AE60'
            elif i in swapping:
                color = self.COLORS['swapping']
            elif i in comparing:
                color = self.COLORS['comparing']
            elif i in highlight:
                color = '#F39C12'
            elif i in sorted_indices:
                color = self.COLORS['sorted']
            else:
                color = self.COLORS['default']
                
            # Draw cell
            self.canvas.create_rectangle(
                cell_x, self.array_y,
                cell_x + cell_width - 2, self.array_y + cell_height,
                fill=color, outline='#1A252F', width=2
            )
            
            # Draw value
            text_color = 'white' if color in ['#27AE60', '#E74C3C', '#7F8C8D'] else '#1A252F'
            self.canvas.create_text(
                cell_x + cell_width // 2 - 1, self.array_y + cell_height // 2,
                text=str(val),
                font=('맑은 고딕', 11, 'bold'),
                fill=text_color
            )
            
            # Draw index
            self.canvas.create_text(
                cell_x + cell_width // 2 - 1, self.array_y + cell_height + 15,
                text=str(i),
                font=('맑은 고딕', 9),
                fill='#7F8C8D'
            )
            
        # Draw parent-child relationship formula
        self.canvas.create_text(
            canvas_width // 2, self.array_y + cell_height + 40,
            text="부모: (i-1)÷2  |  왼쪽 자식: 2×i+1  |  오른쪽 자식: 2×i+2",
            font=('맑은 고딕', 9),
            fill='#7F8C8D'
        )
        
    def reset(self, new_data: list = None):
        """Reset the visualizer."""
        super().reset(new_data)
        self.draw()
        
    def sort(self, algorithm_name: str = 'heap'):
        """Start heap sort visualization."""
        self.is_running = True
        self.is_paused = False
        self._has_started = True
        
        # Create and store generator for pause/resume
        self._current_generator = heap_sort_visual(self.data)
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
