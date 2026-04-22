from custom_ijson_parse import custom_parse

def _build_item(stream, current_sax):
    if current_sax[1] == "start_map": # looking for the next "end_map"
        tmp = {}
        # the event is either end_map or map_key
        current_sax = next(stream)
        while current_sax[1] != "end_map":
            # it is not end_map so it is the key
            key = current_sax[2]
            current_sax = next(stream)
            tmp[key] = _build_item(stream, current_sax)
            # the next one is end_map or still map_key
            current_sax = next(stream)
        return tmp
        
    elif current_sax[1] == "start_array":
        tmp = []
        # the next event is either end_array or the recursive sax
        current_sax = next(stream)
        while current_sax[1] != "end_array":
            tmp.append(_build_item(stream, current_sax))
            current_sax = next(stream)
        return tmp
    else:
        # it is a string, number, boolean or null, etc
        return current_sax[2]

def custom_item(file, prefix):
    sax_iter = custom_parse(file)
    while True:
        try:
            current_sax = next(sax_iter)
        except StopIteration:
            return
        if current_sax[0] == prefix:
            yield _build_item(sax_iter, current_sax)

    
if __name__ == "__main__":
    prefix = "earth.europe.item"
    with open("/Users/zongyuxuan/Desktop/file_load_test/test.json", "r") as f:
        for item in custom_item(f, prefix):
            print(item)