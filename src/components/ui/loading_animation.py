from contextlib import contextmanager
from collections.abc import Iterator

import streamlit as st


@contextmanager
def loading_animation(message: str) -> Iterator[None]:
    with st.spinner(message):
        yield
