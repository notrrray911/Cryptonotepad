# КриптоБлокнот

Портативный учебный инструмент для шифрования и дешифрования файлов с выбором алгоритма:
**Цезарь**, **Атбаш**, **XOR**, **RC4**, **AES-256-GCM**.

## Быстрый старт (Windows)

Установка зависимостей:

```bash
python -m pip install -r requirements.txt
```

## Консольная версия (CLI)

Интерактивный режим:

```bash
python crypto_cli.py
```

Шифрование:

```bash
python crypto_cli.py --encrypt --algo aes --in secret.txt
```

Расшифрование:

```bash
python crypto_cli.py --decrypt --algo aes --in secret.txt.aes --out secret.txt --overwrite
```

Взлом Цезаря (частотный анализ):

```bash
python crypto_cli.py --crack --in text.txt.cae
```

Бенчмарк:

```bash
python crypto_cli.py --benchmark
```

## Веб-версия (Streamlit)

Запуск:

```bash
streamlit run app.py
```

## Сборка в .exe (PyInstaller)

Сборка одного исполняемого файла:

```bash
pyinstaller --onefile --name "CryptoNotebook" crypto_cli.py
```

Готовый файл будет в `dist/CryptoNotebook.exe`.

## Структура проекта

- `crypto_core.py`: алгоритмы и файловые операции
- `crypto_cli.py`: консольное меню и режим командной строки
- `app.py`: веб-интерфейс на Streamlit

