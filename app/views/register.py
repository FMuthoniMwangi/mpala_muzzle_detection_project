import streamlit as st
from PIL import Image

import core

core.page_header("Register a new animal", "Add an animal to the system with at least three clear muzzle photos taken from slightly different angles.")
left, right = st.columns([1.1, 1], gap="large")
with left:
    with st.form("register"):
        a, b, c = st.columns(3)
        new_id = a.text_input("Animal ID", placeholder="e.g. L32")
        breed = b.text_input("Breed (optional)")
        age = c.text_input("Age (optional)")
        files = st.file_uploader("Muzzle photos (3 or more)", type=core.TYPES, accept_multiple_files=True)
        submit = st.form_submit_button("Register animal", type="primary")
    if submit:
        cow_id = new_id.strip().upper()
        if not core.valid_id(cow_id):
            st.error("Enter an ID using letters, numbers, - or _.")
        elif cow_id in core.registry:
            st.error(f"{cow_id} is already registered. Use a new ID.")
        elif len(files) < 3:
            st.error("Upload at least three photos.")
        else:
            with st.spinner("Processing photos..."):
                crops = [c for c in (core.prepare(Image.open(f)) for f in files) if c is not None]
            if len(crops) < 3:
                st.error(f"Only {len(crops)} photos had a visible muzzle. At least 3 are needed.")
            else:
                core.add_animal(cow_id, crops, breed, age)
                st.session_state["registered"] = (cow_id, crops)
                st.rerun()
with right:
    if "registered" in st.session_state:
        cow_id, crops = st.session_state.pop("registered")
        core.result_card("ok", "Registered", cow_id, f"Saved with {len(crops)} photos. It can now be identified and verified.")
        for col, c in zip(st.columns(min(3, len(crops))), crops[:3]):
            col.image(c, width="stretch")
    else:
        core.html(f'<div class="card"><h4>Currently registered</h4><p style="font-size:34px;font-weight:700;color:#2f4f0b;margin:0">{len(core.registry)} animals</p>'
                  '<p>New animals stay registered while the app keeps running. Download <code>models/registry.pt</code> to keep them.</p></div>')
