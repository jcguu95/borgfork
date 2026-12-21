"""Small executable countermodels for insufficient draft premises only."""
def read_object(store, index, object_id):
    location = index.get(object_id)
    if location is None:
        return None
    pack, offset, size = location
    content = store.get(pack)
    if content is None or offset + size > len(content):
        return None
    return content[offset:offset + size]

def faithful(before, after, copies):
    return all(after.get(dst) is not None
               and dst_offset + size <= len(after[dst])
               and after[dst][dst_offset:dst_offset + size]
                   == before[src][src_offset:src_offset + size]
               for src, src_offset, dst, dst_offset, size in copies)

before = {1: b"A"}
index = {7: (1, 0, 1)}
assert read_object(before, index, 7) == b"A"
copies = [(1, 0, 2, 0, 1)]
assert faithful(before, {2: b"A"}, copies)
assert read_object({2: b"A"}, index, 7) is None
assert read_object({2: b"A"}, {7: (2, 1, 1)}, 7) is None
assert faithful(before, {}, [])
assert read_object({}, index, 7) is None
assert read_object({1: b""}, {7: (1, 0, 0)}, 7) == b""
assert read_object({}, {7: (1, 0, 0)}, 7) is None
assert faithful(before, {2: b"A"}, copies)
assert read_object({}, {7: (2, 0, 1)}, 7) is None
print("5 insufficient-premise countermodels verified")
