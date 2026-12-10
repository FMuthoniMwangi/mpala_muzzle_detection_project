import streamlit as st

st.set_page_config(page_title="MPALA | Cattle Muzzle Identification", layout="wide", initial_sidebar_state="collapsed")
import core  # noqa: E402

core.inject_css()
pages = [
    st.Page("views/home.py", title="Home", default=True),
    st.Page("views/identify.py", title="Identify"),
    st.Page("views/verify.py", title="Verify"),
    st.Page("views/register.py", title="Register"),
    st.Page("views/results.py", title="Results"),
    st.Page("views/about.py", title="About"),
]
st.navigation(pages, position="top").run()
core.html('<div class="foot">MPALA: Muzzle Pattern Analysis and Livestock Authentication<br>'
          'Faith Mwangi and Yahya Mohammed &middot; USIU-Africa &middot; Prototype for research use</div>')
