import random
import time


class Node:
    def __init__(self, key, value):
        self.data = (key, value)
        self.next = None
        self.prev = None


class DoublyLinkedList:
    def __init__(self):
        self.head = None
        self.tail = None

    def push(self, key, value):
        new_node = Node(key, value)
        new_node.next = self.head
        if self.head:
            self.head.prev = new_node
        else:
            self.tail = new_node
        self.head = new_node
        return new_node

    def remove(self, node):
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next
        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        node.prev = None
        node.next = None

    def move_to_front(self, node):
        if node != self.head:
            self.remove(node)
            node.next = self.head
            self.head.prev = node
            self.head = node

    def remove_last(self):
        if self.tail:
            last = self.tail
            self.remove(last)
            return last
        return None


class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.cache = {}
        self.list = DoublyLinkedList()

    def get(self, key):
        if key in self.cache:
            node = self.cache[key]
            self.list.move_to_front(node)
            return node.data[1]
        return -1

    def put(self, key, value):
        if key in self.cache:
            node = self.cache[key]
            node.data = (key, value)
            self.list.move_to_front(node)
        else:
            if len(self.cache) >= self.capacity:
                last = self.list.remove_last()
                if last:
                    del self.cache[last.data[0]]
            new_node = self.list.push(key, value)
            self.cache[key] = new_node

    def invalidate_indices(self, index):
        keys_to_remove = [key for key in self.cache if key[0] <= index <= key[1]]
        for key in keys_to_remove:
            node = self.cache.pop(key)
            self.list.remove(node)


# --- Префіксні суми ---
def build_prefix_sums(array):
    prefix = [0] * (len(array) + 1)
    for i in range(len(array)):
        prefix[i + 1] = prefix[i] + array[i]
    return prefix


def update_prefix_sums(prefix, index, diff):
    for i in range(index + 1, len(prefix)):
        prefix[i] += diff


# --- Функції без кешу ---
def range_sum_no_cache(array, left, right):
    return sum(array[left : right + 1])


def update_no_cache(array, index, value):
    array[index] = value


# --- Функції з кешем ---
cache = None
prefix_sums = []


def range_sum_with_cache(array, left, right):
    key = (left, right)
    result = cache.get(key)
    if result != -1:
        return result
    result = prefix_sums[right + 1] - prefix_sums[left]
    cache.put(key, result)
    return result


def update_with_cache(array, index, value):
    diff = value - array[index]
    array[index] = value
    update_prefix_sums(prefix_sums, index, diff)
    cache.invalidate_indices(index)


# --- Генератор запитів ---
def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [
        (random.randint(0, n // 2), random.randint(n // 2, n - 1))
        for _ in range(hot_pool)
    ]
    queries = []
    for _ in range(q):
        if random.random() < p_update:
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:
            if random.random() < p_hot:
                left, right = random.choice(hot)
            else:
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))
    return queries


# --- Основна функція ---
def main():
    n = 100_000
    q = 50_000

    array = [random.randint(1, 100) for _ in range(n)]
    queries = make_queries(n, q)

    # --- Без кешу ---
    start = time.time()
    for query in queries:
        if query[0] == "Range":
            range_sum_no_cache(array, query[1], query[2])
        else:
            update_no_cache(array, query[1], query[2])
    no_cache_time = time.time() - start

    # --- З кешем ---
    global prefix_sums, cache
    array_cache = array.copy()
    prefix_sums = build_prefix_sums(array_cache)
    cache = LRUCache(capacity=1000)

    start = time.time()
    for query in queries:
        if query[0] == "Range":
            range_sum_with_cache(array_cache, query[1], query[2])
        else:
            update_with_cache(array_cache, query[1], query[2])
    with_cache_time = time.time() - start

    # --- Виведення результатів ---
    print(f"Без кешу :  {no_cache_time:.2f} c")
    print(
        f"LRU-кеш  :  {with_cache_time:.2f} c  (прискорення ×{no_cache_time / with_cache_time:.1f})"
    )


if __name__ == "__main__":
    main()
