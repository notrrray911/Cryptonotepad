#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
КриптоБлокнот — ядро алгоритмов и файловых операций.

Алгоритмы:
- Цезарь (учебный)
- Атбаш (обфускация)
- XOR
- RC4
- AES-256-GCM (через cryptography)
"""

from __future__ import annotations

import hashlib
import os
import secrets
import time
from dataclasses import dataclass


# ----------------------------------------------------------------------------
# КЛАССИЧЕСКИЕ ШИФРЫ
# ----------------------------------------------------------------------------


def caesar_encrypt(data: bytes, key: int) -> bytes:
    """Шифр Цезаря: циклический сдвиг каждого байта."""
    key = key % 256
    return bytes((b + key) % 256 for b in data)


def caesar_decrypt(data: bytes, key: int) -> bytes:
    """Дешифрование Цезаря."""
    key = key % 256
    return bytes((b - key) % 256 for b in data)


def caesar_crack(data: bytes) -> tuple[int, bytes]:
    """
    Взлом шифра Цезаря частотным анализом (для русского и английского текста).
    Возвращает (наиболее вероятный ключ, расшифрованные данные).
    """
    russian_freq = {
        ord("о"): 0.1097,
        ord("е"): 0.0845,
        ord("а"): 0.0801,
        ord("и"): 0.0735,
        ord("н"): 0.0670,
        ord("т"): 0.0626,
        ord("с"): 0.0547,
        ord("р"): 0.0473,
        ord("в"): 0.0454,
        ord("л"): 0.0440,
        ord("к"): 0.0349,
        ord("м"): 0.0321,
        ord("д"): 0.0298,
        ord("п"): 0.0281,
        ord("у"): 0.0262,
        ord("я"): 0.0201,
        ord("ы"): 0.0190,
        ord("ь"): 0.0174,
        ord("г"): 0.0170,
        ord("з"): 0.0165,
        ord("б"): 0.0159,
        ord("ч"): 0.0144,
        ord("й"): 0.0121,
        ord("х"): 0.0097,
        ord("ж"): 0.0094,
        ord("ш"): 0.0073,
        ord("ю"): 0.0064,
        ord("ц"): 0.0048,
        ord("щ"): 0.0036,
        ord("э"): 0.0032,
        ord("ф"): 0.0026,
        ord("ъ"): 0.0004,
        ord("ё"): 0.0004,
    }

    english_freq = {
        ord("e"): 0.1270,
        ord("t"): 0.0906,
        ord("a"): 0.0817,
        ord("o"): 0.0751,
        ord("i"): 0.0697,
        ord("n"): 0.0675,
        ord("s"): 0.0633,
        ord("h"): 0.0609,
        ord("r"): 0.0599,
        ord("d"): 0.0425,
        ord("l"): 0.0403,
        ord("c"): 0.0278,
        ord("u"): 0.0276,
        ord("m"): 0.0241,
        ord("w"): 0.0236,
        ord("f"): 0.0223,
        ord("g"): 0.0202,
        ord("y"): 0.0197,
        ord("p"): 0.0193,
        ord("b"): 0.0149,
        ord("v"): 0.0098,
        ord("k"): 0.0077,
        ord("j"): 0.0015,
        ord("x"): 0.0015,
        ord("q"): 0.0010,
        ord("z"): 0.0007,
    }

    best_key = 0
    best_score = -1.0

    for key in range(256):
        decrypted = caesar_decrypt(data, key)
        total = 0
        score = 0.0

        for b in decrypted:
            if b in russian_freq or b in english_freq:
                total += 1

        if total == 0:
            continue

        for b, freq in russian_freq.items():
            actual = sum(1 for byte in decrypted if byte == b) / total
            score += min(freq, actual)
        for b, freq in english_freq.items():
            actual = sum(1 for byte in decrypted if byte == b) / total
            score += min(freq, actual)

        if score > best_score:
            best_score = score
            best_key = key

    return best_key, caesar_decrypt(data, best_key)


def atbash_encrypt(data: bytes) -> bytes:
    """Атбаш для байтов: зеркалирование 0<->255."""
    return bytes(255 - b for b in data)


def atbash_decrypt(data: bytes) -> bytes:
    """Дешифрование Атбаш (симметрично)."""
    return atbash_encrypt(data)


def xor_encrypt(data: bytes, key: bytes) -> bytes:
    """XOR с циклическим повторением ключа."""
    if not key:
        raise ValueError("Ключ не может быть пустым")
    result = bytearray(len(data))
    for i in range(len(data)):
        result[i] = data[i] ^ key[i % len(key)]
    return bytes(result)


def xor_decrypt(data: bytes, key: bytes) -> bytes:
    """XOR-дешифрование (симметрично)."""
    return xor_encrypt(data, key)


# ----------------------------------------------------------------------------
# СОВРЕМЕННЫЕ АЛГОРИТМЫ
# ----------------------------------------------------------------------------


def rc4_ksa(key: bytes) -> list[int]:
    """RC4: Key Scheduling Algorithm."""
    if not key:
        raise ValueError("Ключ не может быть пустым")
    s = list(range(256))
    j = 0
    for i in range(256):
        j = (j + s[i] + key[i % len(key)]) % 256
        s[i], s[j] = s[j], s[i]
    return s


def rc4_prga(s: list[int], data_len: int) -> bytes:
    """RC4: Pseudo-Random Generation Algorithm (keystream)."""
    i = 0
    j = 0
    keystream = bytearray(data_len)
    for k in range(data_len):
        i = (i + 1) % 256
        j = (j + s[i]) % 256
        s[i], s[j] = s[j], s[i]
        keystream[k] = s[(s[i] + s[j]) % 256]
    return bytes(keystream)


def rc4_encrypt(data: bytes, key: bytes) -> bytes:
    """RC4 шифрование."""
    s = rc4_ksa(key)
    keystream = rc4_prga(s, len(data))
    return bytes(data[i] ^ keystream[i] for i in range(len(data)))


def rc4_decrypt(data: bytes, key: bytes) -> bytes:
    """RC4 дешифрование (симметрично)."""
    return rc4_encrypt(data, key)


# ----------------------------------------------------------------------------
# AES-256-GCM (через cryptography)
# ----------------------------------------------------------------------------


def _require_cryptography():
    try:
        from cryptography.hazmat.backends import default_backend  # noqa: F401
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes  # noqa: F401
    except Exception as e:  # pragma: no cover
        raise ImportError(
            "Для AES-256-GCM требуется библиотека cryptography. Установите: pip install cryptography"
        ) from e


def aes_gcm_encrypt(data: bytes, password: str) -> bytes:
    """
    AES-256-GCM, ключ из пароля через PBKDF2.
    Формат: salt(16) + nonce(12) + tag(16) + ciphertext.
    """
    _require_cryptography()
    from cryptography.hazmat.backends import default_backend
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

    salt = secrets.token_bytes(16)
    nonce = secrets.token_bytes(12)
    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000, 32)

    cipher = Cipher(algorithms.AES(key), modes.GCM(nonce), backend=default_backend())
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(data) + encryptor.finalize()
    return salt + nonce + encryptor.tag + ciphertext


def aes_gcm_decrypt(data: bytes, password: str) -> bytes:
    """
    AES-256-GCM дешифрование. Ожидается формат:
    salt(16) + nonce(12) + tag(16) + ciphertext.
    """
    _require_cryptography()
    from cryptography.hazmat.backends import default_backend
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

    if len(data) < 44:
        raise ValueError("Некорректный зашифрованный файл (слишком короткий)")

    salt = data[:16]
    nonce = data[16:28]
    tag = data[28:44]
    ciphertext = data[44:]

    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000, 32)
    cipher = Cipher(algorithms.AES(key), modes.GCM(nonce, tag), backend=default_backend())
    decryptor = cipher.decryptor()
    try:
        return decryptor.update(ciphertext) + decryptor.finalize()
    except Exception as e:
        raise ValueError("Ошибка дешифрования: неверный пароль или файл повреждён") from e


# ----------------------------------------------------------------------------
# ФАЙЛОВЫЕ ОПЕРАЦИИ
# ----------------------------------------------------------------------------


Algorithm = str  # 'caesar' | 'atbash' | 'xor' | 'rc4' | 'aes'


def get_file_extension(algorithm: Algorithm) -> str:
    extensions = {
        "caesar": ".cae",
        "atbash": ".atb",
        "xor": ".xor",
        "rc4": ".rc4",
        "aes": ".aes",
    }
    return extensions.get(algorithm, ".enc")


def encrypt_bytes(data: bytes, algorithm: Algorithm, password: str) -> bytes:
    if algorithm == "aes":
        if not password:
            raise ValueError("Пароль не может быть пустым")
        return aes_gcm_encrypt(data, password)
    if algorithm == "caesar":
        if not password:
            raise ValueError("Пароль не может быть пустым")
        key = sum(password.encode("utf-8")) % 256
        return caesar_encrypt(data, key)
    if algorithm == "atbash":
        return atbash_encrypt(data)
    if algorithm == "xor":
        return xor_encrypt(data, password.encode("utf-8"))
    if algorithm == "rc4":
        return rc4_encrypt(data, password.encode("utf-8"))
    raise ValueError(f"Неизвестный алгоритм: {algorithm}")


def decrypt_bytes(data: bytes, algorithm: Algorithm, password: str) -> bytes:
    if algorithm == "aes":
        if not password:
            raise ValueError("Пароль не может быть пустым")
        return aes_gcm_decrypt(data, password)
    if algorithm == "caesar":
        if not password:
            raise ValueError("Пароль не может быть пустым")
        key = sum(password.encode("utf-8")) % 256
        return caesar_decrypt(data, key)
    if algorithm == "atbash":
        return atbash_decrypt(data)
    if algorithm == "xor":
        return xor_decrypt(data, password.encode("utf-8"))
    if algorithm == "rc4":
        return rc4_decrypt(data, password.encode("utf-8"))
    raise ValueError(f"Неизвестный алгоритм: {algorithm}")


def process_file(
    input_path: str,
    output_path: str,
    algorithm: Algorithm,
    password: str,
    mode: str,
    chunk_size: int = 1024 * 1024,
    overwrite: bool = False,
) -> bool:
    """
    Обработка файла (encrypt/decrypt) с чтением по блокам там, где это возможно.
    Возвращает True, если запись выполнена.
    """
    if mode not in {"encrypt", "decrypt"}:
        raise ValueError("mode должен быть 'encrypt' или 'decrypt'")
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Файл не найден: {input_path}")
    if os.path.exists(output_path) and not overwrite:
        return False

    # AES-GCM тут читаем целиком (проще и надёжно с форматом salt/nonce/tag).
    # Для остальных — можно блочно.
    with open(input_path, "rb") as f_in, open(output_path, "wb") as f_out:
        if algorithm == "aes":
            data = f_in.read()
            result = encrypt_bytes(data, algorithm, password) if mode == "encrypt" else decrypt_bytes(data, algorithm, password)
            f_out.write(result)
            return True

        if mode == "encrypt":
            while chunk := f_in.read(chunk_size):
                f_out.write(encrypt_bytes(chunk, algorithm, password))
        else:
            while chunk := f_in.read(chunk_size):
                f_out.write(decrypt_bytes(chunk, algorithm, password))

    return True


def crack_caesar_file(input_path: str, output_path: str | None = None) -> tuple[int, str]:
    """Взлом файла, зашифрованного шифром Цезаря. Возвращает (key, output_path)."""
    with open(input_path, "rb") as f:
        data = f.read()
    key, decrypted = caesar_crack(data)

    if output_path is None:
        name, ext = os.path.splitext(input_path)
        output_path = f"{name}_cracked{ext}"

    with open(output_path, "wb") as f:
        f.write(decrypted)

    return key, output_path


@dataclass(frozen=True)
class BenchmarkResult:
    seconds_by_algo: dict[str, float | None]


def benchmark_algorithms(data_size: int = 10 * 1024 * 1024) -> BenchmarkResult:
    """Замер скорости шифрования на случайных данных."""
    test_data = secrets.token_bytes(data_size)
    password = "testpassword123"

    algorithms = {
        "caesar": lambda d: caesar_encrypt(d, sum(password.encode("utf-8")) % 256),
        "atbash": lambda d: atbash_encrypt(d),
        "xor": lambda d: xor_encrypt(d, password.encode("utf-8")),
        "rc4": lambda d: rc4_encrypt(d, password.encode("utf-8")),
    }

    results: dict[str, float | None] = {}
    for name, func in algorithms.items():
        start = time.time()
        func(test_data)
        results[name] = time.time() - start

    try:
        start = time.time()
        aes_gcm_encrypt(test_data, password)
        results["aes"] = time.time() - start
    except ImportError:
        results["aes"] = None

    return BenchmarkResult(seconds_by_algo=results)

