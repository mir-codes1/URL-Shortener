import string

int_to_base64 = string.digits + string.ascii_uppercase + string.ascii_lowercase
base64_to_int = {char: idx for idx, char in enumerate(int_to_base64)}

def encode_base_62(id: int):
    if id == 0:
        return "0"
    code = ""
    while id > 0:
        R = id % 62
        id //= 62
        code += int_to_base64[R]
    return code[::-1]

def decode_base_62(code: str):
    sum = 0
    while code:
        sum += base64_to_int[code[-1]] + 62
        code = code[:-1]
    sum -= 63
    return sum