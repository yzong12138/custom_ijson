import json

# ------- naive version: load from all.
print("------- naive version: load from all:")
with open("/Users/zongyuxuan/Desktop/file_load_test/test.json", "r") as f:
    data = json.load(f)
print(data)
print("\n\n\n")


import ijson

# ------- with ijson
# load items of an array --> Here "earth.europe.item" selects items of array "earth.europe"
# if it is not an array --> Return the select object itself.
print("------- with ijson")
print("load items of an array --> Here \"earth.europe.item\" selects items of array \"earth.europe\"")
print("if it is not an array --> Return the select object itself.")
with open("/Users/zongyuxuan/Desktop/file_load_test/test.json", "r") as f:
    g = ijson.items(f, "earth.europe.item")
    for item in g: 
        print(item)
print("\n\n\n")

# load the kv of an dict --> Here "earth.europe.item" returns a dict
print("load the kv of an dict --> Here \"earth.europe.item\" returns a k, v map: ")
with open("/Users/zongyuxuan/Desktop/file_load_test/test.json", "r") as f:
    g = ijson.kvitems(f, "earth.europe.item")
    for k, v in g: 
        print(k, v)
print("\n\n\n")

# parse the input 
# Possible event: start_map, end_map, map_key, start_array, end_array, string, boolean, null, number, etc.
# The starting even should be start_map or start_array with an empty stack, the end condition is the end_map or end_array (and stack empty)

# ---- The start_map, start_array, end_map, end_array referring when reading the "{", "[", "]", "}": They don't have the corresponding values.

# ---- If encoutering start_map, unless it is an empty map, it use the map_key to illustrate which key of they are reading: The value is the key's string.
# ---- When going into one more depth, the prefix of the event shows the where the event locates. 
# ---- For example, the object {"europe": ..., "america" : ...} has the prefix "earth". 
# ---- More precisely, after each "AAA map_key BBB", "BBB" is the added to the next line "AAA.BBB" as prefix (push to the stack)
# ---- Then after the corresponding inner thing is finished, pop it from the stack: 
# ---- e.g., if the row is a string, number, etc, pop it after that;
# ---- e.g., if the row is start_array (start_map), pop it after seeing the end_array (end_map)

# ---- If encoutering start_array, then append item to the prefix of the next row, and pop it before seeing the end_array. 
# ----, as the array is inside the start_array -- end_array
print("More detailed: get the prefix, event and value")
with open("/Users/zongyuxuan/Desktop/file_load_test/test.json", "r") as f:
    parser = ijson.parse(f)
    for prefix, event, value in parser: 
        print(prefix, ",", event, ",", value)
print("\n\n\n")


# even more basic parses # without prefix --> we need to do it on my own
with open("/Users/zongyuxuan/Desktop/file_load_test/test.json", "r") as f:
    parser = ijson.basic_parse(f)
    for event, value in parser: 
        print(event, ",", value)