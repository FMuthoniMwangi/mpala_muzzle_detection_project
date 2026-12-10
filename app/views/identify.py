from pathlib import Path

import streamlit as st
from PIL import Image, ImageOps

import core

core.page_header("Identify an animal", "Upload a muzzle photo. The system finds the muzzle and compares it with every registered animal.")
left, right = st.columns([1, 1.15], gap="large")
with left:
    upload = st.file_uploader("Muzzle photo", type=core.TYPES, key="identify")
    with st.expander("Tips for a good photo"):
        st.markdown("- Photograph the muzzle straight on, close and in focus\n- Use daylight and avoid strong shadows\n"
                    "- Keep the whole muzzle in the frame\n- Send photos at high quality; heavy compression lowers accuracy")
    if upload:
        photo = Image.open(upload)
        st.image(ImageOps.exif_transpose(photo), caption="Uploaded photo", width="stretch")

with right:
    if not upload:
        core.html('<div class="card"><h4>Result</h4><p>Upload a photo to see the closest match.</p></div>')
    else:
        with st.spinner("Analysing the photo..."):
            crop = core.prepare(photo)
            top = core.distances(core.embed([crop]))[:3] if crop is not None else None
        if crop is None:
            core.result_card("warn", "No muzzle found", "Try another photo", "Use a closer, sharper photo with the whole muzzle visible.")
        else:
            cow, d = top[0]
            if d <= core.THRESHOLD:
                info = core.registry[cow]["info"]
                core.result_card("ok", "Match found", cow, f"Distance {d:.3f} (limit {core.THRESHOLD:.3f}). {info}")
            else:
                core.result_card("bad", "Not registered", "Unknown animal",
                                 f"Nearest was {cow} at {d:.3f}, above the limit of {core.THRESHOLD:.3f}.")
            st.markdown("**What the model compared**")
            st.image(crop, width=220)
            st.markdown("**Closest registered animals**")
            for col, (c, v) in zip(st.columns(3), top):
                p = core.registry[c]["photo"]
                if Path(p).exists():
                    col.image(p, width="stretch")
                col.caption(f"{c} | distance {v:.3f}")
            st.caption("A smaller distance means a closer match. About 1 in 6 different-animal pairs were wrongly accepted when tested on unseen cattle, so treat results as guidance, not proof.")
