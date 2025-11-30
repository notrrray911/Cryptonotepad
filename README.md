# CryptoNotepad

A portable file encryption tool with a command-line interface and a small web UI. Pick an algorithm, protect a file with a password, and decrypt it later with the same settings.

AES-256-GCM is the algorithm to use for anything that matters. Caesar, Atbash, XOR, and RC4 are included so the classical and stream ciphers can be compared side by side.

## Features

- Encrypt and decrypt any file
- Five algorithms behind one interface: Caesar, Atbash, XOR, RC4, and AES-256-GCM
- Interactive console menu and a non-interactive command-line mode
- Streamlit web UI for upload, encrypt or decrypt, and download
- Frequency analysis that recovers a Caesar shift for Russian and English text
- Speed comparison on a 10 MB random buffer
- Single-file Windows build with PyInstaller

## Algorithms

| Algorithm | Password | Output extension | Notes |
| --- | --- | --- | --- |
| Caesar | Required | `.cae` | Byte rotation. The shift is the sum of the password bytes modulo 256. Educational only. |
| Atbash | None | `.atb` | Each byte is mirrored (`b` becomes `255 - b`). Obfuscation, not encryption. |
| XOR | Required | `.xor` | Repeating-key XOR. Fine for demos, not for secrets. |
| RC4 | Required | `.rc4` | Textbook stream cipher. Kept for study; do not use it for important data. |
| AES-256-GCM | Required | `.aes` | Password is stretched with PBKDF2-HMAC-SHA256 (100,000 iterations). File layout is `salt (16) + nonce (12) + tag (16) + ciphertext`. |

AES-GCM checks the authentication tag on decrypt. A wrong password or a damaged file is rejected instead of returning garbage.

## Requirements

- Python 3.10 or newer
- Windows, macOS, or Linux for the Python app
- The packaged `.exe` is a Windows console build

## Install

```bash
python -m pip install -r requirements.txt
```

`cryptography` is required for AES. `streamlit` is required for the web UI. `pyinstaller` is required only when you build the executable.

## Command line

Interactive menu:

```bash
python crypto_cli.py
```

Encrypt:

```bash
python crypto_cli.py --encrypt --algo aes --in secret.txt
```

The password is requested in a hidden prompt. Pass `--key` only when you accept that it may show up in shell history.

Decrypt:

```bash
python crypto_cli.py --decrypt --algo aes --in secret.txt.aes --out secret.txt --overwrite
```

If `--out` is omitted, encryption appends the algorithm extension and decryption writes `<name>_decrypted`.

Crack a Caesar ciphertext with frequency analysis:

```bash
python crypto_cli.py --crack --in text.txt.cae
```

Benchmark all algorithms on 10 MB:

```bash
python crypto_cli.py --benchmark
```

| Flag | Meaning |
| --- | --- |
| `--encrypt` / `--decrypt` | Operation |
| `--algo` | `caesar`, `atbash`, `xor`, `rc4`, or `aes` |
| `--in` | Input file |
| `--out` | Output file |
| `--key` | Password. Omit it to be prompted |
| `--overwrite` | Replace an existing output file |
| `--crack` | Caesar frequency analysis |
| `--benchmark` | Timing run |

In the interactive decrypt flow, the algorithm is inferred from the extension (`.cae`, `.atb`, `.xor`, `.rc4`, `.aes`). If the extension is unknown, the menu asks you to choose.

## Web UI

```bash
streamlit run app.py
```

Open the local URL Streamlit prints, choose encrypt or decrypt, pick an algorithm, upload a file, and download the result.

## Build a Windows executable

```bash
pyinstaller --onefile --name CryptoNotepad crypto_cli.py
```

`CryptoNotebook.spec` is the saved PyInstaller spec for that console build. The executable is written to `dist/CryptoNotepad.exe`. Build output is not part of this repository.

## Project layout

```
crypto_core.py        algorithms, file I/O, Caesar crack, benchmark
crypto_cli.py        interactive menu and argparse interface
app.py                Streamlit UI
requirements.txt      Python dependencies
CryptoNotebook.spec   PyInstaller spec for the console executable
```

`crypto_core.py` is the only place that implements the ciphers. The CLI and the web UI both call `encrypt_bytes`, `decrypt_bytes`, and `process_file`.

## Security notes

- Use **AES-256-GCM** for real files. There is no recovery if the password is lost: the key is derived from the password and is not stored.
- Caesar, Atbash, XOR, and RC4 are here for learning. They do not provide modern confidentiality.
- Caesar’s shift is derived from the password, and the crack command can often undo it without the password when the plaintext is natural language.
- Atbash needs no secret at all. Anyone can reverse it.
- Do not commit passwords, and prefer the hidden prompt over `--key`.

## Author

[notrrray911](https://github.com/notrrray911)
