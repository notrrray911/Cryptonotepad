#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CryptoNotepad web UI (Streamlit).

Run:
  streamlit run app.py
"""

from __future__ import annotations

import os
from typing import Final

import streamlit as st

from crypto_core import decrypt_bytes, encrypt_bytes, get_file_extension


ALGO_LABELS: Final[dict[str, str]] = {
    "aes": "AES-256-GCM (recommended)",
    "xor": "XOR",
    "rc4": "RC4 (educational, not for important data)",
    "caesar": "Caesar (educational, not secure)",
    "atbash": "Atbash (obfuscation, no password)",
}


def _algo_label_to_code(label: str) -> str:
    for code, lbl in ALGO_LABELS.items():
        if lbl == label:
            return code
    raise ValueError("Unknown algorithm")


def main() -> None:
    st.set_page_config(page_title="CryptoNotepad", page_icon="🔐", layout="centered")
    st.title("CryptoNotepad")
    st.caption("Encrypt and decrypt files with a choice of algorithms.")

    col1, col2 = st.columns(2)
    with col1:
        mode = st.radio("Mode", ["Encrypt", "Decrypt"], horizontal=True)
    with col2:
        algo_label = st.selectbox("Algorithm", list(ALGO_LABELS.values()), index=0)

    algorithm = _algo_label_to_code(algo_label)

    uploaded = st.file_uploader("File", type=None)
    password = ""
    if algorithm != "atbash":
        password = st.text_input(
            "Password",
            type="password",
            help="For AES, the password is stretched into a key with PBKDF2.",
        )
    else:
        st.info("Atbash does not use a password.")

    if uploaded is None:
        st.stop()

    data = uploaded.read()
    filename = uploaded.name or "file"
    base, ext = os.path.splitext(filename)

    if st.button("Run", type="primary"):
        try:
            if mode == "Encrypt":
                out = encrypt_bytes(data, algorithm, password)
                out_name = filename + get_file_extension(algorithm)
                st.success("Done. The file is encrypted.")
            else:
                out = decrypt_bytes(data, algorithm, password)
                out_name = f"{base}_decrypted{ext or ''}"
                st.success("Done. The file is decrypted.")

            st.download_button(
                "Download result",
                data=out,
                file_name=out_name,
                mime="application/octet-stream",
            )
        except Exception as e:
            st.error(str(e))

    with st.expander("Security notes"):
        st.markdown(
            "- **AES-256-GCM** is the right choice for important data.\n"
            "- **RC4, XOR, Caesar, and Atbash** are educational. Do not use them for real secrets.\n"
            "- An AES file cannot be recovered if the password is lost."
        )


if __name__ == "__main__":
    main()
