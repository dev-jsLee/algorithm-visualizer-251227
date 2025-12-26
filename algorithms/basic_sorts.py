"""Basic sorting algorithms with visualization support."""
from typing import Generator, Dict, Any


def bubble_sort(data: list) -> Generator[Dict[str, Any], None, None]:
    """
    Bubble sort with visualization steps.
    
    Yields dictionaries with:
    - 'type': 'comparing', 'swapping', 'pass_complete', 'sorted'
    - 'data': current data state
    - 'comparing': indices being compared
    - 'swapping': indices being swapped
    - 'sorted_indices': set of sorted indices
    """
    n = len(data)
    sorted_indices = set()
    
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            # Yield comparing state
            yield {
                'type': 'comparing',
                'data': data.copy(),
                'comparing': [j, j + 1],
                'swapping': [],
                'sorted_indices': sorted_indices.copy()
            }
            
            if data[j] > data[j + 1]:
                # Swap
                data[j], data[j + 1] = data[j + 1], data[j]
                swapped = True
                # Yield swapping state
                yield {
                    'type': 'swapping',
                    'data': data.copy(),
                    'comparing': [],
                    'swapping': [j, j + 1],
                    'sorted_indices': sorted_indices.copy()
                }
                
        # Mark last element as sorted
        sorted_indices.add(n - 1 - i)
        yield {
            'type': 'pass_complete',
            'data': data.copy(),
            'comparing': [],
            'swapping': [],
            'sorted_indices': sorted_indices.copy()
        }
        
        if not swapped:
            # Array is sorted, mark remaining as sorted
            for k in range(n - i - 1):
                sorted_indices.add(k)
            yield {
                'type': 'sorted',
                'data': data.copy(),
                'comparing': [],
                'swapping': [],
                'sorted_indices': sorted_indices.copy()
            }
            break


def selection_sort(data: list) -> Generator[Dict[str, Any], None, None]:
    """
    Selection sort with visualization steps.
    
    Yields dictionaries with:
    - 'type': 'find_min_start', 'comparing', 'new_min', 'swapping', 'pass_complete'
    - 'data': current data state
    - 'current_pos': position to place minimum (i)
    - 'min_idx': current minimum index
    - 'comparing_idx': index being compared
    - 'sorted_indices': set of sorted indices
    """
    n = len(data)
    sorted_indices = set()
    
    for i in range(n):
        min_idx = i
        
        # Show start of finding minimum
        yield {
            'type': 'find_min_start',
            'data': data.copy(),
            'current_pos': i,
            'min_idx': min_idx,
            'comparing_idx': None,
            'sorted_indices': sorted_indices.copy()
        }
        
        for j in range(i + 1, n):
            # Yield comparing state
            yield {
                'type': 'comparing',
                'data': data.copy(),
                'current_pos': i,
                'min_idx': min_idx,
                'comparing_idx': j,
                'sorted_indices': sorted_indices.copy()
            }
            
            if data[j] < data[min_idx]:
                old_min_idx = min_idx
                min_idx = j
                # Show new minimum found
                yield {
                    'type': 'new_min',
                    'data': data.copy(),
                    'current_pos': i,
                    'min_idx': min_idx,
                    'old_min_idx': old_min_idx,
                    'comparing_idx': j,
                    'sorted_indices': sorted_indices.copy()
                }
                
        if min_idx != i:
            # Show before swap
            yield {
                'type': 'before_swap',
                'data': data.copy(),
                'current_pos': i,
                'min_idx': min_idx,
                'sorted_indices': sorted_indices.copy()
            }
            
            # Swap
            data[i], data[min_idx] = data[min_idx], data[i]
            
            # Yield swapping state
            yield {
                'type': 'swapping',
                'data': data.copy(),
                'current_pos': i,
                'min_idx': min_idx,
                'swapping': [i, min_idx],
                'sorted_indices': sorted_indices.copy()
            }
            
        # Mark position as sorted
        sorted_indices.add(i)
        yield {
            'type': 'pass_complete',
            'data': data.copy(),
            'current_pos': i,
            'min_idx': i,
            'sorted_indices': sorted_indices.copy()
        }


def insertion_sort(data: list) -> Generator[Dict[str, Any], None, None]:
    """
    Insertion sort with visualization steps.
    
    Yields dictionaries with:
    - 'type': 'extract_key', 'comparing', 'shifting', 'insert', 'pass_complete'
    - 'data': current data state
    - 'key_value': value being inserted
    - 'key_original_idx': original index of key
    - 'sorted_boundary': boundary between sorted/unsorted (exclusive)
    - 'comparing_idx': index being compared with key
    - 'shift_from': index being shifted from
    - 'shift_to': index being shifted to
    - 'insert_pos': position where key will be inserted
    - 'sorted_indices': set of sorted indices
    """
    n = len(data)
    sorted_indices = {0}  # First element is considered sorted
    
    # Initial state
    yield {
        'type': 'initial',
        'data': data.copy(),
        'key_value': None,
        'key_original_idx': None,
        'sorted_boundary': 1,
        'sorted_indices': sorted_indices.copy()
    }
    
    for i in range(1, n):
        key = data[i]
        key_original_idx = i
        j = i - 1
        
        # Show extracting key to temporary variable
        yield {
            'type': 'extract_key',
            'data': data.copy(),
            'key_value': key,
            'key_original_idx': key_original_idx,
            'sorted_boundary': i,
            'sorted_indices': sorted_indices.copy()
        }
        
        # Compare and shift
        insert_pos = i
        while j >= 0 and data[j] > key:
            # Show comparison
            yield {
                'type': 'comparing',
                'data': data.copy(),
                'key_value': key,
                'key_original_idx': key_original_idx,
                'sorted_boundary': i,
                'comparing_idx': j,
                'comparing_result': 'shift',  # data[j] > key, need to shift
                'sorted_indices': sorted_indices.copy()
            }
            
            # Shift element to the right
            data[j + 1] = data[j]
            insert_pos = j
            
            # Show shifting (copy to right)
            yield {
                'type': 'shifting',
                'data': data.copy(),
                'key_value': key,
                'key_original_idx': key_original_idx,
                'sorted_boundary': i,
                'shift_from': j,
                'shift_to': j + 1,
                'shifted_value': data[j + 1],
                'sorted_indices': sorted_indices.copy()
            }
            
            j -= 1
            
        # If we did comparisons but found the right spot
        if j >= 0 and j < i - 1:
            yield {
                'type': 'comparing',
                'data': data.copy(),
                'key_value': key,
                'key_original_idx': key_original_idx,
                'sorted_boundary': i,
                'comparing_idx': j,
                'comparing_result': 'stop',  # data[j] <= key, stop here
                'sorted_indices': sorted_indices.copy()
            }
        
        # Insert key at correct position
        data[j + 1] = key
        insert_pos = j + 1
        
        # Show insertion
        yield {
            'type': 'insert',
            'data': data.copy(),
            'key_value': key,
            'key_original_idx': key_original_idx,
            'sorted_boundary': i,
            'insert_pos': insert_pos,
            'sorted_indices': sorted_indices.copy()
        }
        
        # Mark all elements up to i as sorted
        for k in range(i + 1):
            sorted_indices.add(k)
            
        yield {
            'type': 'pass_complete',
            'data': data.copy(),
            'key_value': None,
            'sorted_boundary': i + 1,
            'sorted_indices': sorted_indices.copy()
        }
    
    # Final state - all sorted
    sorted_indices = set(range(n))
    yield {
        'type': 'sorted',
        'data': data.copy(),
        'sorted_indices': sorted_indices
    }
