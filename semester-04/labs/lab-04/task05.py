from getpass import getpass


class CryptoManager:
    def __init__(self, algorithm: str, password: str):
        self.algorithm = algorithm.lower()
        self.password = password

        if not self.password:
            raise ValueError("Пароль не может быть пустым!")

    def encrypt(self, text: str) -> str:
        if self.algorithm == "xor":
            return self._xor_cipher(text)
        elif self.algorithm == "caesar":
            return self._caesar_cipher(text, encrypt=True)
        else:
            raise ValueError(f"Неизвестный алгоритм: {self.algorithm}")

    def decrypt(self, text: str) -> str:
        if self.algorithm == "xor":
            return self._xor_cipher(text)
        elif self.algorithm == "caesar":
            return self._caesar_cipher(text, encrypt=False)
        else:
            raise ValueError(f"Неизвестный алгоритм: {self.algorithm}")

    def _xor_cipher(self, text: str) -> str:
        result = []
        for i, char in enumerate(text):
            key_char = self.password[i % len(self.password)]
            xor_char = chr(ord(char) ^ ord(key_char))
            result.append(xor_char)
        return "".join(result)

    def _caesar_cipher(self, text: str, encrypt: bool) -> str:
        shift = sum(ord(c) for c in self.password) % 1114111

        if not encrypt:
            shift = -shift

        result = []
        for char in text:
            new_char = chr((ord(char) + shift) % 1114111)
            result.append(new_char)
        return "".join(result)


if __name__ == "__main__":
    original_text = "Привет, мир! Это секретное сообщение."
    password = getpass("Ключ: ")

    print("=== Алгоритм XOR ===")
    xor_manager = CryptoManager("xor", password)
    encrypted_xor = xor_manager.encrypt(original_text)
    decrypted_xor = xor_manager.decrypt(encrypted_xor)
    print(f"Оригинал:   {original_text}")
    print("Зашифрован:", ascii(encrypted_xor))
    print(f"Расшифрован: {decrypted_xor}")
