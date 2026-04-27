import ijson


def _with_prefix(basic_iter):
    """Wrap ijson.basic_parse events with computed prefix, yielding (prefix, event, value)."""
    stack = []       # list of ('map', prefix) or ('array', prefix)
    pending_key = None

    def value_prefix():
        if not stack:
            return ""
        kind, prefix = stack[-1]
        if kind == 'array':
            return f"{prefix}.item" if prefix else "item"
        else:  # map: next value belongs to pending_key
            return f"{prefix}.{pending_key}" if prefix else pending_key

    for event, value in basic_iter:
        if event == 'start_map':
            vp = value_prefix()
            yield (vp, event, value)
            stack.append(('map', vp))
            pending_key = None

        elif event == 'map_key':
            map_prefix = stack[-1][1]
            yield (map_prefix, event, value)
            pending_key = value

        elif event == 'end_map':
            map_prefix = stack[-1][1]
            yield (map_prefix, event, value)
            stack.pop()
            pending_key = None

        elif event == 'start_array':
            vp = value_prefix()
            yield (vp, event, value)
            stack.append(('array', vp))
            pending_key = None

        elif event == 'end_array':
            array_prefix = stack[-1][1]
            yield (array_prefix, event, value)
            stack.pop()
            pending_key = None

        else:  # scalar: null, boolean, number, string
            vp = value_prefix()
            yield (vp, event, value)
            pending_key = None


def _build_item(stream, current_sax):
    if current_sax[1] == "start_map":
        tmp = {}
        current_sax = next(stream)
        while current_sax[1] != "end_map":
            key = current_sax[2]
            current_sax = next(stream)
            tmp[key] = _build_item(stream, current_sax)
            current_sax = next(stream)
        return tmp

    elif current_sax[1] == "start_array":
        tmp = []
        current_sax = next(stream)
        while current_sax[1] != "end_array":
            tmp.append(_build_item(stream, current_sax))
            current_sax = next(stream)
        return tmp

    else:
        return current_sax[2]


def custom_item(file, prefix):
    sax_iter = _with_prefix(ijson.basic_parse(file))
    while True:
        try:
            current_sax = next(sax_iter)
        except StopIteration:
            return
        if current_sax[0] == prefix:
            yield _build_item(sax_iter, current_sax)


if __name__ == "__main__":
    prefix = "earth.europe.item"
    with open("/Users/zongyuxuan/Desktop/custom_ijson/test.json", "rb") as f:
        for item in custom_item(f, prefix):
            print(item)
