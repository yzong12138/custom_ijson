res = ""
with open("/Users/zongyuxuan/Desktop/file_load_test/test.json", "r") as f:
    while True:
        data = f.read(1)
        if not data:
            break
        res += data
print(res)        