def _tokenize(file):
    """
    a generator that yield the positional tokens like "["
    or yielding the string, bool, numbers, etc
    """
    def read():
        return file.read(1)

    def read_string():
        chars = []
        c = read()
        while c != '"':
            chars.append(c)
            c = read()
        return ('string', ''.join(chars))

    def read_number(first_char):
        digits = [first_char]
        c = read()
        while c and (c.isdigit() or c == '.'):
            digits.append(c)
            c = read()
        s = ''.join(digits)
        return ('number', float(s) if '.' in s else int(s)), c  # also return the leftover char

    c = read()
    while c:
        if c in ' \t\n\r':
            pass

        elif c in '{}[]:,':
            yield c

        elif c == '"':
            yield read_string()

        elif c == '-' or c.isdigit():
            tok, c = read_number(c)
            yield tok
            continue  # c already holds the next char, skip the read() at the bottom

        elif c == 't':
            file.read(3)  # consume 'rue'
            yield ('boolean', True)

        elif c == 'f':
            file.read(4)  # consume 'alse'
            yield ('boolean', False)

        elif c == 'n':
            file.read(3)  # consume 'ull'
            yield ('null', None)

        else:
            raise ValueError(f"Unexpected character {c!r}")

        c = read()


def _parse_value(tokens, prefix, current_token):
    """Recursive generator: yield (prefix, event, value) for the next JSON value."""

    if current_token == '{':
        # provide the start of the map.
        yield (prefix, 'start_map', None)
        # get the next tokens: it should be } or a string (corresponding to the key)
        current_token = next(tokens)
        while current_token != "}":
            # if it not the end, we check if the first one is a string for the key
            if not (isinstance(current_token, tuple) and current_token[0] == 'string'):
                raise ValueError(f"Expected object key, got {current_token!r}")
            key = current_token[1]
            # provide the key of map
            yield (prefix, 'map_key', key)

            # consume the : which seperate the key and value
            current_token = next(tokens)
            assert current_token == ":", "should use : to seperate k and v"
            child_prefix = f"{prefix}.{key}" if prefix else key

            # recursively parse the subpart.
            yield from _parse_value(tokens, child_prefix, next(tokens))

            # deal with the end: either it is , or it is }
            # if it is , consume it.
            current_token = next(tokens)
            if current_token == ",":
                current_token = next(tokens)
        # when end of the loop, we read the }, so provide the end of map
        yield (prefix, 'end_map', None)

    elif current_token == '[':
        # provide the start of the array.
        yield (prefix, 'start_array', None)
        item_prefix = f"{prefix}.item" if prefix else "item"
        # get the next tokens: it should be ] or an recursive parsed result
        current_token = next(tokens)
        while current_token != "]":
            yield from _parse_value(tokens, item_prefix, current_token)
            # similar to map, process the , or ] the end.
            current_token = next(tokens)
            if current_token == ",":
                current_token = next(tokens)
        # when end of the loop, we read the ], so provide the end of map
        yield (prefix, 'end_array', None)

    else:
        if not isinstance(current_token, tuple):
            raise ValueError(f"Expected scalar, got {current_token!r}")
        event, value = current_token
        yield (prefix, event, value)


def custom_parse(f):
    """Yield (prefix, event, value) triples from a JSON file object.

    Events and prefix semantics match those of ijson.parse().
    Numbers: integers or simple decimals, positive or negative, no scientific notation.
    """
    tokens = _tokenize(f)
    yield from _parse_value(tokens, "", next(tokens))


if __name__ == "__main__":
    with open("/Users/zongyuxuan/Desktop/file_load_test/test.json", "r") as f:
        for prefix, event, value in custom_parse(f):
            print(prefix, ",", event, ",", value)