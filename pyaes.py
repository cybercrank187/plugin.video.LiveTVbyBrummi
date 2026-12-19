"""Kompatibilitaetsschicht (ECB) auf Basis von ricmoo/pyaes (MIT)."""
from aescore import AES

MODE_ECB = 1


class _ECB:
    def __init__(self, key):
        self.aes = AES(key.encode('latin-1') if isinstance(key, str) else key)

    def _run(self, data, fn):
        if isinstance(data, str):
            data = data.encode('utf-8')
        data = bytes(data)
        data += b'\0' * (-len(data) % 16)
        return b''.join(bytes(fn(data[i:i + 16])) for i in range(0, len(data), 16))

    def encrypt(self, data):
        return self._run(data, self.aes.encrypt)

    def decrypt(self, data):
        return self._run(data, self.aes.decrypt)


def new(key, mode=MODE_ECB, IV=None):
    return _ECB(key)
