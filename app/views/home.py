import streamlit as st

import core

A = core.BASE / "assets"
core.html("""<div class="hero"><div class="tag">Livestock authentication</div>
<h1>Identify cattle by their muzzle pattern</h1>
<p>Every cow has a unique pattern of beads and ridges on its muzzle, much like a fingerprint. MPALA finds the muzzle in a
photo and matches it against registered animals, with no ear tag or brand needed.</p></div>""")

c = st.columns(4)
for col, (n, l) in zip(c, [("242", "cattle in the dataset"), ("4,431", "annotated muzzle images"),
                           ("95.0%", "accuracy on known cattle"), ("73.4%", "top-1 match on unseen cattle")]):
    col.markdown(core.stat(n, l), unsafe_allow_html=True)

st.markdown("### How it works")
cols = st.columns(4, gap="medium")
steps = [("Step 1", "Find the muzzle", "A YOLOv5 detector locates the muzzle in the photo.", "step_original.jpg"),
         ("Step 2", "Crop and level", "The muzzle is cropped, levelled using the nostrils and resized to 300 x 300.", "step_crop.jpg"),
         ("Step 3", "Bring out the ridges", "CLAHE and a light sharpening step make the ridge pattern clearer.", "step_sharp.jpg"),
         ("Step 4", "Compare", "A ResNet50 turns the crop into 128 numbers. Photos of the same cow end up close together.", None)]
for col, (s, t, d, img) in zip(cols, steps):
    with col:
        if img:
            st.image(str(A / img), width="stretch")
        else:
            col.markdown('<div class="stat big"><div class="n">128</div><div class="l">numbers describe each muzzle</div></div>', unsafe_allow_html=True)
        col.markdown(f'<div class="step">{s}</div><h4 style="margin:2px 0 4px;color:#2f4f0b">{t}</h4><p style="color:#34421f;font-size:15px">{d}</p>', unsafe_allow_html=True)

st.markdown("### What you can do")
a, b, c3 = st.columns(3, gap="medium")
for col, (title, text, page, label) in zip([a, b, c3], [
        ("Identify", "Upload a photo and find the closest registered animal, or find out that it is not registered.", "views/identify.py", "Open Identify"),
        ("Verify", "Check whether a photo belongs to the animal it is claimed to be.", "views/verify.py", "Open Verify"),
        ("Register", "Add a new animal using three or more muzzle photos.", "views/register.py", "Open Register")]):
    with col:
        col.markdown(f'<div class="card sm"><h4>{title}</h4><p>{text}</p></div>', unsafe_allow_html=True)
        st.page_link(page, label=label)
