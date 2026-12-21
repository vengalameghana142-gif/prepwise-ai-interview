"""Configuration lookup shared by local and hosted app environments."""

import os

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


def get_setting(name: str, default: str = "") -> str:
    try:
        value = st.secrets.get(name)
    except StreamlitSecretNotFoundError:
        value = None

    if value is None:
        value = os.getenv(name, default)
    return str(value).strip()
