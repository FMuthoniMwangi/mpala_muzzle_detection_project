import streamlit as st
from PIL import Image, ImageOps

import core

core.page_header("Verify a claim", "Choose a registered animal, upload a photo, and check whether the photo shows that animal.")
left, right = st.columns([1, 1.15], gap="large")
with left:
    claimed = st.selectbox("Claimed animal ID", sorted(core.registry))
    upload = st.file_uploader("Muzzle photo", type=core.TYPES, key="verify")
    if upload:
        photo = Image.open(upload)
        st.image(ImageOps.exif_transpose(photo), caption="Uploaded photo", width="stretch")
with right:
    if not upload:
        core.html('<div class="card"><h4>Result</h4><p>Select an ID and upload a photo to verify.</p></div>')
    else:
        with st.spinner("Analysing the photo..."):
            crop = core.prepare(photo)
            d = dict(core.distances(core.embed([crop])))[claimed] if crop is not None else None
        if crop is None:
            core.result_card("warn", "No muzzle found", "Try another photo", "Use a closer, sharper photo with the whole muzzle visible.")
        elif d <= core.THRESHOLD:
            core.result_card("ok", "Verified", f"Match with {claimed}", f"Distance {d:.3f} (limit {core.THRESHOLD:.3f}).")
        else:
            core.result_card("bad", "Not verified", f"No match with {claimed}", f"Distance {d:.3f} is above the limit of {core.THRESHOLD:.3f}.")
        if crop is not None:
            st.image(crop, caption="What the model compared", width=220)
