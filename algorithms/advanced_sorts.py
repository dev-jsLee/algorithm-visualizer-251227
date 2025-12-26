"""Advanced sorting algorithms with visualization support."""
from typing import Generator, Tuple, List, Dict, Any


# ============ Quick Sort ============

def quick_sort_visual(data: list) -> Generator[Dict[str, Any], None, None]:
    """Quick sort with tree-based visualization."""
    data = data.copy()
    n = len(data)
    
    partition_tree = {
        0: [{'start': 0, 'end': n - 1, 'pivot_idx': None, 'sorted': False}]
    }
    
    yield {
        'type': 'initial',
        'data': data.copy(),
        'partition_tree': _copy_tree(partition_tree),
        'phase': 'divide'
    }
    
    def partition(arr, low, high):
        pivot = arr[high]
        i = low - 1
        for j in range(low, high):
            if arr[j] <= pivot:
                i += 1
                arr[i], arr[j] = arr[j], arr[i]
        arr[i + 1], arr[high] = arr[high], arr[i + 1]
        return i + 1
    
    def quicksort_divide(arr, low, high, level, partition_tree):
        if low >= high:
            if low == high:
                for p in partition_tree.get(level, []):
                    if p['start'] == low and p['end'] == high:
                        p['sorted'] = True
                        p['pivot_idx'] = low
                yield {
                    'type': 'base_case',
                    'data': arr.copy(),
                    'partition_tree': _copy_tree(partition_tree),
                    'current_range': (low, high),
                    'level': level,
                    'phase': 'divide'
                }
            return
            
        pivot_val = arr[high]
        yield {
            'type': 'select_pivot',
            'data': arr.copy(),
            'partition_tree': _copy_tree(partition_tree),
            'current_range': (low, high),
            'pivot_idx': high,
            'pivot_val': pivot_val,
            'level': level,
            'phase': 'divide'
        }
        
        pi = partition(arr, low, high)
        
        for p in partition_tree.get(level, []):
            if p['start'] == low and p['end'] == high:
                p['pivot_idx'] = pi
                break
                
        next_level = level + 1
        if next_level not in partition_tree:
            partition_tree[next_level] = []
            
        if pi - 1 >= low:
            partition_tree[next_level].append({
                'start': low, 'end': pi - 1, 'pivot_idx': None, 'sorted': False
            })
        else:
            partition_tree[next_level].append({
                'start': low, 'end': low - 1, 'pivot_idx': None, 'sorted': True
            })
            
        if pi + 1 <= high:
            partition_tree[next_level].append({
                'start': pi + 1, 'end': high, 'pivot_idx': None, 'sorted': False
            })
        else:
            partition_tree[next_level].append({
                'start': high + 1, 'end': high, 'pivot_idx': None, 'sorted': True
            })
            
        partition_tree[next_level].sort(key=lambda x: x['start'])
        
        yield {
            'type': 'partition_done',
            'data': arr.copy(),
            'partition_tree': _copy_tree(partition_tree),
            'current_range': (low, high),
            'pivot_idx': pi,
            'pivot_val': pivot_val,
            'left_range': (low, pi - 1),
            'right_range': (pi + 1, high),
            'level': level,
            'phase': 'divide'
        }
        
        yield from quicksort_divide(arr, low, pi - 1, next_level, partition_tree)
        yield from quicksort_divide(arr, pi + 1, high, next_level, partition_tree)
        
    yield from quicksort_divide(data, 0, n - 1, 0, partition_tree)
    
    max_level = max(partition_tree.keys()) if partition_tree else 0
    
    for level in range(max_level, -1, -1):
        yield {
            'type': 'merge_level',
            'data': data.copy(),
            'partition_tree': _copy_tree(partition_tree),
            'merging_level': level,
            'phase': 'merge'
        }
        
        for p in partition_tree.get(level, []):
            p['sorted'] = True
            
        yield {
            'type': 'walls_removed',
            'data': data.copy(),
            'partition_tree': _copy_tree(partition_tree),
            'merged_level': level,
            'phase': 'merge'
        }
    
    yield {
        'type': 'sorted',
        'data': data.copy(),
        'partition_tree': {0: [{'start': 0, 'end': n - 1, 'pivot_idx': None, 'sorted': True}]},
        'phase': 'complete'
    }


def _copy_tree(tree):
    """Deep copy partition tree."""
    return {
        level: [p.copy() for p in partitions]
        for level, partitions in tree.items()
    }


# ============ Merge Sort ============

def merge_sort_visual(data: list) -> Generator[Dict[str, Any], None, None]:
    """
    Merge sort with step-by-step split and merge visualization.
    Shows splitting progressively, then merging bottom-up.
    """
    data = data.copy()
    n = len(data)
    
    # Track visible nodes - starts with only root
    # node structure: {id: {range, level, values, merged, visible, left_child, right_child, parent_id}}
    tree_nodes = {}
    node_id_counter = [0]
    
    def create_node(start, end, level, parent_id=None):
        """Create a new node."""
        node_id = node_id_counter[0]
        node_id_counter[0] += 1
        tree_nodes[node_id] = {
            'id': node_id,
            'range': (start, end),
            'level': level,
            'values': data[start:end + 1].copy(),
            'merged': False,
            'visible': True,
            'left_child': None,
            'right_child': None,
            'parent_id': parent_id
        }
        return node_id
    
    # Create root node
    root_id = create_node(0, n - 1, 0)
    
    # Initial state - only root visible
    yield {
        'type': 'initial',
        'data': data.copy(),
        'tree_nodes': _copy_nodes(tree_nodes),
        'current_node': root_id,
        'phase': 'ready'
    }
    
    # Recursive split with visualization
    def split_node(node_id):
        """Split a node and show the process."""
        node = tree_nodes[node_id]
        start, end = node['range']
        level = node['level']
        
        if start >= end:
            # Base case - single element
            node['merged'] = True  # Single elements are already "sorted"
            yield {
                'type': 'base_case',
                'data': data.copy(),
                'tree_nodes': _copy_nodes(tree_nodes),
                'current_node': node_id,
                'phase': 'split'
            }
            return
            
        mid = (start + end) // 2
        
        # Show we're about to split this node
        yield {
            'type': 'splitting',
            'data': data.copy(),
            'tree_nodes': _copy_nodes(tree_nodes),
            'current_node': node_id,
            'split_point': mid,
            'phase': 'split'
        }
        
        # Create child nodes
        left_id = create_node(start, mid, level + 1, node_id)
        right_id = create_node(mid + 1, end, level + 1, node_id)
        
        node['left_child'] = left_id
        node['right_child'] = right_id
        
        # Show the split result
        yield {
            'type': 'split_done',
            'data': data.copy(),
            'tree_nodes': _copy_nodes(tree_nodes),
            'current_node': node_id,
            'left_child': left_id,
            'right_child': right_id,
            'phase': 'split'
        }
        
        # Recursively split children
        yield from split_node(left_id)
        yield from split_node(right_id)
    
    yield from split_node(root_id)
    
    # Now merge bottom-up
    def merge_node(node_id):
        """Merge children into this node."""
        node = tree_nodes[node_id]
        start, end = node['range']
        
        if start >= end:
            # Base case already handled
            return
            
        left_child_id = node['left_child']
        right_child_id = node['right_child']
        
        # First merge children recursively
        if left_child_id is not None:
            yield from merge_node(left_child_id)
        if right_child_id is not None:
            yield from merge_node(right_child_id)
            
        # Now merge this node
        left_node = tree_nodes[left_child_id]
        right_node = tree_nodes[right_child_id]
        
        left_vals = left_node['values'].copy()
        right_vals = right_node['values'].copy()
        
        # Start merge
        yield {
            'type': 'merge_start',
            'data': data.copy(),
            'tree_nodes': _copy_nodes(tree_nodes),
            'current_node': node_id,
            'left_child': left_child_id,
            'right_child': right_child_id,
            'left_values': left_vals,
            'right_values': right_vals,
            'merged_so_far': [],
            'left_idx': 0,
            'right_idx': 0,
            'phase': 'merge'
        }
        
        merged = []
        i = j = 0
        k = start
        
        while i < len(left_vals) and j < len(right_vals):
            # Compare
            yield {
                'type': 'merge_comparing',
                'data': data.copy(),
                'tree_nodes': _copy_nodes(tree_nodes),
                'current_node': node_id,
                'left_child': left_child_id,
                'right_child': right_child_id,
                'left_values': left_vals,
                'right_values': right_vals,
                'left_idx': i,
                'right_idx': j,
                'merged_so_far': merged.copy(),
                'comparing': (left_vals[i], right_vals[j]),
                'phase': 'merge'
            }
            
            if left_vals[i] <= right_vals[j]:
                merged.append(left_vals[i])
                data[k] = left_vals[i]
                winner = 'left'
                winner_val = left_vals[i]
                i += 1
            else:
                merged.append(right_vals[j])
                data[k] = right_vals[j]
                winner = 'right'
                winner_val = right_vals[j]
                j += 1
            k += 1
            
            # Update node values
            node['values'] = merged.copy()
            
            yield {
                'type': 'merge_step',
                'data': data.copy(),
                'tree_nodes': _copy_nodes(tree_nodes),
                'current_node': node_id,
                'left_child': left_child_id,
                'right_child': right_child_id,
                'left_values': left_vals,
                'right_values': right_vals,
                'left_idx': i,
                'right_idx': j,
                'merged_so_far': merged.copy(),
                'newest_value': winner_val,
                'winner_side': winner,
                'phase': 'merge'
            }
            
        # Copy remaining
        while i < len(left_vals):
            merged.append(left_vals[i])
            data[k] = left_vals[i]
            i += 1
            k += 1
            node['values'] = merged.copy()
            
            yield {
                'type': 'merge_step',
                'data': data.copy(),
                'tree_nodes': _copy_nodes(tree_nodes),
                'current_node': node_id,
                'left_child': left_child_id,
                'right_child': right_child_id,
                'left_values': left_vals,
                'right_values': right_vals,
                'left_idx': i,
                'right_idx': j,
                'merged_so_far': merged.copy(),
                'newest_value': merged[-1],
                'winner_side': 'left',
                'phase': 'merge'
            }
            
        while j < len(right_vals):
            merged.append(right_vals[j])
            data[k] = right_vals[j]
            j += 1
            k += 1
            node['values'] = merged.copy()
            
            yield {
                'type': 'merge_step',
                'data': data.copy(),
                'tree_nodes': _copy_nodes(tree_nodes),
                'current_node': node_id,
                'left_child': left_child_id,
                'right_child': right_child_id,
                'left_values': left_vals,
                'right_values': right_vals,
                'left_idx': i,
                'right_idx': j,
                'merged_so_far': merged.copy(),
                'newest_value': merged[-1],
                'winner_side': 'right',
                'phase': 'merge'
            }
            
        node['merged'] = True
        node['values'] = merged
        
        yield {
            'type': 'merge_done',
            'data': data.copy(),
            'tree_nodes': _copy_nodes(tree_nodes),
            'current_node': node_id,
            'merged_values': merged,
            'phase': 'merge'
        }
    
    yield from merge_node(root_id)
    
    # Final
    yield {
        'type': 'sorted',
        'data': data.copy(),
        'tree_nodes': _copy_nodes(tree_nodes),
        'phase': 'complete'
    }


def _copy_nodes(nodes):
    """Deep copy tree nodes."""
    return {
        node_id: {
            **node,
            'values': node['values'].copy()
        }
        for node_id, node in nodes.items()
    }


# ============ Heap Sort ============

def heap_sort_visual(data: list) -> Generator[Dict[str, Any], None, None]:
    """
    Heap sort with detailed visualization steps.
    Shows each comparison and swap clearly.
    """
    data = data.copy()
    n = len(data)
    sorted_indices = set()
    
    # Initial state
    yield {
        'type': 'initial',
        'data': data.copy(),
        'heap_size': n,
        'sorted_indices': set(),
        'message': '힙 정렬을 시작합니다'
    }
    
    def heapify_visual(arr, heap_size, root_idx, phase='build'):
        """Heapify with detailed steps."""
        current = root_idx
        
        while True:
            largest = current
            left = 2 * current + 1
            right = 2 * current + 2
            
            # Show current node being checked
            yield {
                'type': 'heapify_start',
                'data': arr.copy(),
                'heap_size': heap_size,
                'current': current,
                'left': left if left < heap_size else None,
                'right': right if right < heap_size else None,
                'sorted_indices': sorted_indices.copy(),
                'phase': phase,
                'message': f'노드 {current} (값: {arr[current]}) 검사 시작'
            }
            
            # Compare with left child
            if left < heap_size:
                yield {
                    'type': 'compare_left',
                    'data': arr.copy(),
                    'heap_size': heap_size,
                    'current': current,
                    'comparing': [largest, left],
                    'current_val': arr[largest],
                    'compare_val': arr[left],
                    'sorted_indices': sorted_indices.copy(),
                    'phase': phase,
                    'message': f'왼쪽 자식 비교: {arr[largest]} vs {arr[left]}'
                }
                
                if arr[left] > arr[largest]:
                    largest = left
                    yield {
                        'type': 'left_larger',
                        'data': arr.copy(),
                        'heap_size': heap_size,
                        'current': current,
                        'largest': largest,
                        'sorted_indices': sorted_indices.copy(),
                        'phase': phase,
                        'message': f'왼쪽 자식 {arr[left]}이 더 큼!'
                    }
                    
            # Compare with right child
            if right < heap_size:
                yield {
                    'type': 'compare_right',
                    'data': arr.copy(),
                    'heap_size': heap_size,
                    'current': current,
                    'comparing': [largest, right],
                    'current_val': arr[largest],
                    'compare_val': arr[right],
                    'sorted_indices': sorted_indices.copy(),
                    'phase': phase,
                    'message': f'오른쪽 자식 비교: {arr[largest]} vs {arr[right]}'
                }
                
                if arr[right] > arr[largest]:
                    largest = right
                    yield {
                        'type': 'right_larger',
                        'data': arr.copy(),
                        'heap_size': heap_size,
                        'current': current,
                        'largest': largest,
                        'sorted_indices': sorted_indices.copy(),
                        'phase': phase,
                        'message': f'오른쪽 자식 {arr[right]}이 더 큼!'
                    }
                    
            # Swap if needed
            if largest != current:
                yield {
                    'type': 'need_swap',
                    'data': arr.copy(),
                    'heap_size': heap_size,
                    'swapping': [current, largest],
                    'swap_values': (arr[current], arr[largest]),
                    'sorted_indices': sorted_indices.copy(),
                    'phase': phase,
                    'message': f'교환 필요: {arr[current]} ↔ {arr[largest]}'
                }
                
                arr[current], arr[largest] = arr[largest], arr[current]
                
                yield {
                    'type': 'swapped',
                    'data': arr.copy(),
                    'heap_size': heap_size,
                    'swapped': [current, largest],
                    'sorted_indices': sorted_indices.copy(),
                    'phase': phase,
                    'message': f'교환 완료! 자식 노드 {largest}로 이동하여 계속 검사'
                }
                
                # Continue down the tree
                current = largest
            else:
                # No swap needed, heap property satisfied
                yield {
                    'type': 'heap_ok',
                    'data': arr.copy(),
                    'heap_size': heap_size,
                    'current': current,
                    'sorted_indices': sorted_indices.copy(),
                    'phase': phase,
                    'message': f'노드 {current}는 힙 속성 만족!'
                }
                break
    
    # Phase 1: Build max heap
    yield {
        'type': 'build_heap_start',
        'data': data.copy(),
        'heap_size': n,
        'sorted_indices': set(),
        'message': '1단계: 최대 힙 구성 시작 (아래에서 위로)'
    }
    
    # Start from last non-leaf node
    start_idx = n // 2 - 1
    
    for i in range(start_idx, -1, -1):
        yield {
            'type': 'heapify_node',
            'data': data.copy(),
            'heap_size': n,
            'target_node': i,
            'sorted_indices': set(),
            'message': f'노드 {i}부터 heapify 시작 ({start_idx - i + 1}/{start_idx + 1})'
        }
        yield from heapify_visual(data, n, i, 'build')
        
    yield {
        'type': 'build_heap_done',
        'data': data.copy(),
        'heap_size': n,
        'sorted_indices': set(),
        'message': '최대 힙 구성 완료! 루트에 최대값이 있습니다'
    }
    
    # Phase 2: Extract elements
    yield {
        'type': 'extract_phase_start',
        'data': data.copy(),
        'heap_size': n,
        'sorted_indices': set(),
        'message': '2단계: 최대값 추출 시작'
    }
    
    for i in range(n - 1, 0, -1):
        # Show extraction
        yield {
            'type': 'extract_max',
            'data': data.copy(),
            'heap_size': i + 1,
            'extracting': 0,
            'target': i,
            'max_value': data[0],
            'sorted_indices': sorted_indices.copy(),
            'message': f'최대값 {data[0]}을 위치 {i}로 이동'
        }
        
        # Swap root with last element
        data[0], data[i] = data[i], data[0]
        sorted_indices.add(i)
        
        yield {
            'type': 'extracted',
            'data': data.copy(),
            'heap_size': i,
            'sorted_value': data[i],
            'sorted_indices': sorted_indices.copy(),
            'message': f'{data[i]} 정렬 완료! 남은 힙 크기: {i}'
        }
        
        # Heapify the reduced heap
        if i > 1:
            yield {
                'type': 'reheapify_start',
                'data': data.copy(),
                'heap_size': i,
                'sorted_indices': sorted_indices.copy(),
                'message': f'새 루트 {data[0]}에 대해 heapify 수행'
            }
            yield from heapify_visual(data, i, 0, 'extract')
        
    # Final element is sorted
    sorted_indices.add(0)
    
    yield {
        'type': 'sorted',
        'data': data.copy(),
        'heap_size': 0,
        'sorted_indices': sorted_indices,
        'message': '🎉 힙 정렬 완료!'
    }
