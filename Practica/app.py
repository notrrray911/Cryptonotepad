#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
КриптоБлокнот — веб-интерфейс на Streamlit.

Запуск:
  streamlit run app.py
"""

from __future__ import annotations

import os
from typing import Final

import streamlit as st

from crypto_core import decrypt_bytes, encrypt_bytes, get_file_extension


ALGO_LABELS: Final[dict[str, str]] = {
    "aes": "AES-256-GCM (рекомендуется)",
    "xor": "XOR",
    "rc4": "RC4 (учебный, не рекомендуется для важных данных)",
    "caesar": "Цезарь (учебный, нестойкий)",
    "atbash": "Атбаш (обфускация, без пароля)",
}


def _algo_label_to_code(label: str) -> str:
    for code, lbl in ALGO_LABELS.items():
        if lbl == label:
            return code
    raise ValueError("Неизвестный алгоритм")


def main() -> None:
    st.set_page_config(page_title="КриптоБлокнот", page_icon="🔐", layout="centered")
    st.title("🔐 КриптоБлокнот")
    st.caption("Шифрование/дешифрование файлов с выбором алгоритма (учебный проект).")

    col1, col2 = st.columns(2)
    with col1:
        mode = st.radio("Режим", ["Зашифровать", "Расшифровать"], horizontal=True)
    with col2:
        algo_label = st.selectbox("Алгоритм", list(ALGO_LABELS.values()), index=0)

    algorithm = _algo_label_to_code(algo_label)

    uploaded = st.file_uploader("Файл", type=None)
    password = ""
    if algorithm != "atbash":
        password = st.text_input("Пароль", type="password", help="Для AES пароль преобразуется в ключ через PBKDF2.")
    else:
        st.info("Для Атбаш пароль не нужен.")

    if uploaded is None:
        st.stop()

    data = uploaded.read()
    filename = uploaded.name or "file"
    base, ext = os.path.splitext(filename)

    if st.button("Выполнить", type="primary"):
        try:
            if mode == "Зашифровать":
                out = encrypt_bytes(data, algorithm, password)
                out_name = filename + get_file_extension(algorithm)
                st.success("Готово: файл зашифрован.")
            else:
                out = decrypt_bytes(data, algorithm, password)
                out_name = f"{base}_decrypted{ext or ''}"
                st.success("Готово: файл расшифрован.")

            st.download_button(
                "Скачать результат",
                data=out,
                file_name=out_name,
                mime="application/octet-stream",
            )
        except Exception as e:
            st.error(str(e))

    with st.expander("Подсказки по безопасности"):
        st.markdown(
            "- **AES-256-GCM** — лучший выбор для важных данных.\n"
            "- **RC4, XOR, Цезарь, Атбаш** — учебные/бытовые варианты; не используйте для критичных секретов.\n"
            "- Если вы забыли пароль от AES — восстановить файл невозможно."
        )


if __name__ == "__main__":
    main()