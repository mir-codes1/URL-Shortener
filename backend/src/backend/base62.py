import string

int_to_base62 = string.digits + string.ascii_uppercase + string.ascii_lowercase
base62_to_int = {char: idx for idx, char in enumerate(int_to_base62)}

def encode_base_62(n: int) -> str:
    if n == 0:
        return "0"
    code = ""
    while n > 0:
        R = n % 62
        n //= 62
        code += int_to_base62[R]
    return code[::-1]

def decode_base_62(code: str) -> int:
    total = 0
    for char in code:
        total = total * 62 + base62_to_int[char]
    return total
