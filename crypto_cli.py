#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CryptoNotepad command-line interface.

Supports an interactive menu and a non-interactive argparse mode.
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
║                      CryptoNotepad 1.0                       ║
║                 File encryption utility                      ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def _confirm_overwrite(path: str) -> bool:
    if not os.path.exists(path):
        return True
    response = input(f"File {path} already exists. Overwrite? (y/N): ").strip()
    return response.lower() == "y"


def interactive_mode() -> None:
    while True:
        print("\n" + "=" * 55)
        print("Actions:")
        print("  1. Encrypt a file")
        print("  2. Decrypt a file")
        print("  3. Crack a Caesar cipher (frequency analysis)")
        print("  4. Compare algorithm speed")
        print("  5. Exit")
        print("=" * 55)

        choice = input("Choose an action (1-5): ").strip()

        if choice == "1":
            file_path = input("Path to the file: ").strip()
            if not os.path.exists(file_path):
                print("Error: file not found")
                continue

            print("\nAlgorithms:")
            print("  1. Caesar (educational, not secure)")
            print("  2. Atbash (simple obfuscation)")
            print("  3. XOR (repeating key)")
            print("  4. RC4 (stream cipher)")
            print("  5. AES-256-GCM (recommended)")

            algo_choice = input("Choose an algorithm (1-5): ").strip()
            algo_map: dict[str, Algorithm] = {
                "1": "caesar",
                "2": "atbash",
                "3": "xor",
                "4": "rc4",
                "5": "aes",
            }
            algorithm = algo_map.get(algo_choice)
            if not algorithm:
                print("Invalid choice")
                continue

            password = "" if algorithm == "atbash" else getpass.getpass("Password: ")
            if not password and algorithm != "atbash":
                print("Password cannot be empty")
                continue

            output_path = file_path + get_file_extension(algorithm)
            if not _confirm_overwrite(output_path):
                print("Cancelled")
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
                    print(f"Encrypted file written to {output_path}")
            except Exception as e:
                print(f"Error: {e}")

        elif choice == "2":
            file_path = input("Path to the encrypted file: ").strip()
            if not os.path.exists(file_path):
                print("Error: file not found")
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
                print("Could not detect the algorithm. Choose it manually:")
                print("  1. Caesar  2. Atbash  3. XOR  4. RC4  5. AES")
                algo_choice = input("Choose (1-5): ").strip()
                algo_map: dict[str, Algorithm] = {
                    "1": "caesar",
                    "2": "atbash",
                    "3": "xor",
                    "4": "rc4",
                    "5": "aes",
                }
                algorithm = algo_map.get(algo_choice)
                if not algorithm:
                    print("Invalid choice")
                    continue

            password = "" if algorithm == "atbash" else getpass.getpass("Password: ")
            base = os.path.splitext(file_path)[0]
            output_path = base + "_decrypted"
            if not _confirm_overwrite(output_path):
                print("Cancelled")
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
                    print(f"Decrypted file written to {output_path}")
            except Exception as e:
                print(f"Error: {e}")

        elif choice == "3":
            file_path = input("Path to the encrypted file: ").strip()
            if not os.path.exists(file_path):
                print("Error: file not found")
                continue
            try:
                key, out_path = crack_caesar_file(file_path)
                print(f"Most likely key: {key}")
                print(f"Decrypted file written to {out_path}")
            except Exception as e:
                print(f"Error: {e}")

        elif choice == "4":
            print("Running the speed test. This can take a few seconds.")
            try:
                results = benchmark_algorithms()
                print("\n" + "-" * 50)
                print("Results (encrypting 10 MB):")
                print("-" * 50)
                for name, time_val in results.seconds_by_algo.items():
                    if time_val is not None:
                        print(f"  {name.upper():<10} : {time_val:.4f} s")
                    else:
                        print(f"  {name.upper():<10} : library is not installed")
                print("-" * 50)
            except Exception as e:
                print(f"Benchmark failed: {e}")

        elif choice == "5":
            print("Goodbye.")
            break
        else:
            print("Invalid choice. Try again.")


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="CryptoNotepad file encryption")
    parser.add_argument("--encrypt", action="store_true", help="Encrypt the input file")
    parser.add_argument("--decrypt", action="store_true", help="Decrypt the input file")
    parser.add_argument("--crack", action="store_true", help="Crack a Caesar ciphertext")
    parser.add_argument("--benchmark", action="store_true", help="Time every algorithm")
    parser.add_argument("--in", dest="input_file", help="Input file")
    parser.add_argument("--out", dest="output_file", help="Output file")
    parser.add_argument("--algo", choices=["caesar", "atbash", "xor", "rc4", "aes"], help="Algorithm")
    parser.add_argument("--key", help="Password or key")
    parser.add_argument("--overwrite", action="store_true", help="Replace the output file if it exists")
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
        print("\nResults (encrypting 10 MB):")
        for name, time_val in results.seconds_by_algo.items():
            if time_val is not None:
                print(f"  {name.upper()}: {time_val:.4f} s")
            else:
                print(f"  {name.upper()}: library is not installed")
        return

    if args.crack:
        if not args.input_file:
            print("Error: pass the file to crack with --in")
            return
        key, out_path = crack_caesar_file(args.input_file, args.output_file)
        print(f"Most likely key: {key}")
        print(f"Decrypted file written to {out_path}")
        return

    if (args.encrypt or args.decrypt) and args.input_file and args.algo:
        mode = "encrypt" if args.encrypt else "decrypt"
        password = args.key if args.key is not None else ("" if args.algo == "atbash" else getpass.getpass("Password: "))

        output_file = args.output_file
        if not output_file:
            if mode == "encrypt":
                output_file = args.input_file + get_file_extension(args.algo)
            else:
                output_file = os.path.splitext(args.input_file)[0] + "_decrypted"

        if os.path.exists(output_file) and not args.overwrite:
            print(f"Error: {output_file} already exists (pass --overwrite)")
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
                print(f"Done. Result: {output_file}")
            else:
                print("Cancelled")
        except Exception as e:
            print(f"Error: {e}")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
