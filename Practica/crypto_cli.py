#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
КриптоБлокнот — консольная версия.

Поддерживает:
- интерактивное меню
- режим командной строки (argparse)
"""

from __future__ import annotations

import argparse
import getpass
import os
import sys

from crypto_core import (
    Algorithm,
    benchmark_algorithms,
    crack_caesar_file,
    get_file_extension,
    process_file,
)


def print_banner() -> None:
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                     КриптоБлокнот v1.0                      ║
║            Система шифрования текстовых файлов              ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def _confirm_overwrite(path: str) -> bool:
    if not os.path.exists(path):
        return True
    response = input(f"Файл {path} уже существует. Перезаписать? (y/N): ").strip()
    return response.lower() == "y"


def interactive_mode() -> None:
    while True:
        print("\n" + "=" * 55)
        print("Доступные действия:")
        print("  1. Зашифровать файл")
        print("  2. Расшифровать файл")
        print("  3. Взломать шифр Цезаря (частотный анализ)")
        print("  4. Сравнить скорость алгоритмов")
        print("  5. Выйти")
        print("=" * 55)

        choice = input("Выберите действие (1-5): ").strip()

        if choice == "1":
            file_path = input("Путь к файлу: ").strip()
            if not os.path.exists(file_path):
                print("Ошибка: файл не найден")
                continue

            print("\nДоступные алгоритмы:")
            print("  1. Цезарь (учебный, нестойкий)")
            print("  2. Атбаш (простая обфускация)")
            print("  3. XOR (бытовой уровень)")
            print("  4. RC4 (потоковый шифр)")
            print("  5. AES-256-GCM (рекомендуется)")

            algo_choice = input("Выберите алгоритм (1-5): ").strip()
            algo_map: dict[str, Algorithm] = {
                "1": "caesar",
                "2": "atbash",
                "3": "xor",
                "4": "rc4",
                "5": "aes",
            }
            algorithm = algo_map.get(algo_choice)
            if not algorithm:
                print("Неверный выбор")
                continue

            password = "" if algorithm == "atbash" else getpass.getpass("Введите пароль: ")
            if not password and algorithm != "atbash":
                print("Пароль не может быть пустым")
                continue

            output_path = file_path + get_file_extension(algorithm)
            if not _confirm_overwrite(output_path):
                print("Операция отменена")
                continue

            try:
                ok = process_file(
                    file_path,
                    output_path,
                    algorithm=algorithm,
                    password=password,
                    mode="encrypt",
                    overwrite=True,
                )
                if ok:
                    print(f"✅ Файл успешно зашифрован: {output_path}")
            except Exception as e:
                print(f"❌ Ошибка: {e}")

        elif choice == "2":
            file_path = input("Путь к зашифрованному файлу: ").strip()
            if not os.path.exists(file_path):
                print("Ошибка: файл не найден")
                continue

            ext_map: dict[str, Algorithm] = {
                ".cae": "caesar",
                ".atb": "atbash",
                ".xor": "xor",
                ".rc4": "rc4",
                ".aes": "aes",
            }
            ext = os.path.splitext(file_path)[1].lower()
            algorithm = ext_map.get(ext)
            if not algorithm:
                print("Не удалось определить алгоритм. Выберите вручную:")
                print("  1. Цезарь  2. Атбаш  3. XOR  4. RC4  5. AES")
                algo_choice = input("Выберите (1-5): ").strip()
                algo_map: dict[str, Algorithm] = {
                    "1": "caesar",
                    "2": "atbash",
                    "3": "xor",
                    "4": "rc4",
                    "5": "aes",
                }
                algorithm = algo_map.get(algo_choice)
                if not algorithm:
                    print("Неверный выбор")
                    continue

            password = "" if algorithm == "atbash" else getpass.getpass("Введите пароль: ")
            base = os.path.splitext(file_path)[0]
            output_path = base + "_decrypted"
            if not _confirm_overwrite(output_path):
                print("Операция отменена")
                continue

            try:
                ok = process_file(
                    file_path,
                    output_path,
                    algorithm=algorithm,
                    password=password,
                    mode="decrypt",
                    overwrite=True,
                )
                if ok:
                    print(f"✅ Файл успешно расшифрован: {output_path}")
            except Exception as e:
                print(f"❌ Ошибка: {e}")

        elif choice == "3":
            file_path = input("Путь к зашифрованному файлу: ").strip()
            if not os.path.exists(file_path):
                print("Ошибка: файл не найден")
                continue
            try:
                key, out_path = crack_caesar_file(file_path)
                print(f"Найден вероятный ключ: {key}")
                print(f"Расшифрованный файл сохранён: {out_path}")
            except Exception as e:
                print(f"❌ Ошибка: {e}")

        elif choice == "4":
            print("Тестирование скорости... (это может занять несколько секунд)")
            try:
                results = benchmark_algorithms()
                print("\n" + "-" * 50)
                print("Результаты тестирования (шифрование 10 МБ):")
                print("-" * 50)
                for name, time_val in results.seconds_by_algo.items():
                    if time_val is not None:
                        print(f"  {name.upper():<10} : {time_val:.4f} сек")
                    else:
                        print(f"  {name.upper():<10} : библиотека не установлена")
                print("-" * 50)
            except Exception as e:
                print(f"❌ Ошибка при тестировании: {e}")

        elif choice == "5":
            print("До свидания!")
            break
        else:
            print("Неверный выбор. Попробуйте снова.")


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="КриптоБлокнот — шифрование файлов")
    parser.add_argument("--encrypt", action="store_true", help="Режим шифрования")
    parser.add_argument("--decrypt", action="store_true", help="Режим дешифрования")
    parser.add_argument("--crack", action="store_true", help="Взлом шифра Цезаря")
    parser.add_argument("--benchmark", action="store_true", help="Тест скорости")
    parser.add_argument("--in", dest="input_file", help="Входной файл")
    parser.add_argument("--out", dest="output_file", help="Выходной файл")
    parser.add_argument("--algo", choices=["caesar", "atbash", "xor", "rc4", "aes"], help="Алгоритм")
    parser.add_argument("--key", help="Пароль/ключ")
    parser.add_argument("--overwrite", action="store_true", help="Разрешить перезапись выходного файла")
    return parser


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if len(argv) == 0:
        print_banner()
        interactive_mode()
        return

    if args.benchmark:
        results = benchmark_algorithms()
        print("\nРезультаты тестирования (шифрование 10 МБ):")
        for name, time_val in results.seconds_by_algo.items():
            if time_val is not None:
                print(f"  {name.upper()}: {time_val:.4f} сек")
            else:
                print(f"  {name.upper()}: библиотека не установлена")
        return

    if args.crack:
        if not args.input_file:
            print("Ошибка: укажите файл для взлома (--in)")
            return
        key, out_path = crack_caesar_file(args.input_file, args.output_file)
        print(f"Найден вероятный ключ: {key}")
        print(f"Расшифрованный файл сохранён: {out_path}")
        return

    if (args.encrypt or args.decrypt) and args.input_file and args.algo:
        mode = "encrypt" if args.encrypt else "decrypt"
        password = args.key if args.key is not None else ("" if args.algo == "atbash" else getpass.getpass("Введите пароль: "))

        output_file = args.output_file
        if not output_file:
            if mode == "encrypt":
                output_file = args.input_file + get_file_extension(args.algo)
            else:
                output_file = os.path.splitext(args.input_file)[0] + "_decrypted"

        if os.path.exists(output_file) and not args.overwrite:
            print(f"Ошибка: файл {output_file} уже существует (добавьте --overwrite)")
            return

        try:
            ok = process_file(
                args.input_file,
                output_file,
                algorithm=args.algo,
                password=password,
                mode=mode,
                overwrite=True,
            )
            if ok:
                print(f"✅ Успешно! Результат: {output_file}")
            else:
                print("❌ Операция отменена")
        except Exception as e:
            print(f"❌ Ошибка: {e}")
        return

    parser.print_help()


if __name__ == "__main__":
    main()

