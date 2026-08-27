import sys
# Увеличиваем лимит рекурсии для Quick Sort и Merge Sort
sys.setrecursionlimit(2000000)

def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break
    return arr

def selection_sort(arr):
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr

def insertion_sort(arr):
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and key < arr[j]:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key
    return arr

def quick_sort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quick_sort(left) + middle + quick_sort(right)

def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return _merge(left, right)

def _merge(left, right):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] < right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result

def _heapify(arr, n, i):
    largest = i
    left = 2 * i + 1
    right = 2 * i + 2
    if left < n and arr[left] > arr[largest]:
        largest = left
    if right < n and arr[right] > arr[largest]:
        largest = right
    if largest != i:
        arr[i], arr[largest] = arr[largest], arr[i]
        _heapify(arr, n, largest)

def heap_sort(arr):
    n = len(arr)
    for i in range(n // 2 - 1, -1, -1):
        _heapify(arr, n, i)
    for i in range(n - 1, 0, -1):
        arr[i], arr[0] = arr[0], arr[i]
        _heapify(arr, i, 0)
    return arr

def counting_sort(arr):
    if not arr:
        return arr
    min_val, max_val = min(arr), max(arr)
    counts = [0] * (max_val - min_val + 1)
    for num in arr:
        counts[num - min_val] += 1
    result = []
    for index, count in enumerate(counts):
        result.extend([index + min_val] * count)
    return result

def radix_sort(arr):
    if not arr:
        return arr
    min_val = min(arr)
    if min_val < 0:
        arr = [x - min_val for x in arr]
        
    max_num = max(arr)
    place = 1
    while max_num // place > 0:
        buckets = [[] for _ in range(10)]
        for num in arr:
            digit = (num // place) % 10
            buckets[digit].append(num)
        arr = []
        for bucket in buckets:
            arr.extend(bucket)
        place *= 10
        
    if min_val < 0:
        arr = [x + min_val for x in arr]
    return arr

def bucket_sort(spis: list):
    if len(spis) <= 1:
        return spis  
    max_val = max(spis)
    min_val = min(spis)
    if min_val == max_val:
        return spis
    range_val = max_val - min_val
    buckets = [[] for _ in range(len(spis))]
    for num in spis:
        index = int((num-min_val) / range_val * (len(buckets) - 1))
        if index >= len(spis):
            index -= 1
        buckets[index].append(num)
    res = []
    for i in range(len(buckets)):
        buckets[i].sort()
        res.extend(buckets[i])
    return res
