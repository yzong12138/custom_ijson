from custom_ijson_parse import custom_parse
from custom_ijson_item import _build_item

def _build_kvitem_generator(stream, current_sax):
    if current_sax[1] == "start_map":
        # the event is either end_map or map_key
        current_sax = next(stream)
        while current_sax[1] != "end_map":
            # it is not end_map so it is the key
            key = current_sax[2]
            current_sax = next(stream)
            value = _build_item(stream, current_sax)
            yield key, value
            # the next one is end_map or still map_key
            current_sax = next(stream)

def custom_kvitem(file, prefix):
    sax_iter = custom_parse(file)
    while True:
        try:
            current_sax = next(sax_iter)
        except StopIteration:
            return
        if current_sax[0] == prefix:
            yield from _build_kvitem_generator(sax_iter, current_sax)

    
if __name__ == "__main__":
    prefix = "earth.europe.item"
    with open("/Users/zongyuxuan/Desktop/file_load_test/test.json", "r") as f:
        for k, v in custom_kvitem(f, prefix):
            print(k, v)