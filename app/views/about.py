import streamlit as st

import core

A = core.BASE / "assets"
core.page_header("About the project", "MPALA (Muzzle Pattern Analysis and Livestock Authentication) is a deep learning system for identifying individual cattle from muzzle photos.")

a, b = st.columns(2, gap="large")
a.markdown('<div class="card eq" style="min-height:190px"><h4>The problem</h4><p>Ear tags and branding can injure cattle and can be lost or tampered with. '
           'A cow\'s muzzle has a unique pattern of beads and ridges that can identify it from a photograph, without touching the animal.</p></div>', unsafe_allow_html=True)
b.markdown('<div class="card eq" style="min-height:190px"><h4>The aim</h4><p>To build and evaluate a system that identifies cattle from muzzle images, including animals it has never seen, '
           'and to test how it holds up under image compression and on ordinary hardware.</p></div>', unsafe_allow_html=True)

st.markdown("### Method")
c = st.columns(4, gap="medium")
for col, (t, d) in zip(c, [("Detection", "YOLOv5s finds the muzzle. Crops are levelled using the nostrils and resized to 300 x 300."),
                           ("Enhancement", "CLAHE (clip limit 2.0, 8 x 8 grid) and an unsharp mask (amount 0.5) bring out the ridges."),
                           ("Classification", "ResNet50, VGG16_BN and Wide ResNet50 with transfer learning, weighted loss and augmentation, 30 epochs."),
                           ("Unseen animals", "A ResNet50 trained with triplet loss produces 128-number embeddings that are compared by distance.")]):
    col.markdown(f'<div class="card eq"><h4>{t}</h4><p>{d}</p></div>', unsafe_allow_html=True)

st.markdown("### Preprocessing")
cols = st.columns(4)
for col, (img, cap) in zip(cols, [("step_original.jpg", "Original"), ("step_crop.jpg", "Muzzle crop"), ("step_clahe.jpg", "CLAHE"), ("step_sharp.jpg", "CLAHE + sharpening")]):
    col.image(str(A / img), caption=cap, width="stretch")

st.markdown("### Data")
d1, d2 = st.columns(2, gap="large")
d1.markdown("- 4,994 annotated images; **4,431** used from **242** animals\n- 558 images had no muzzle box; 2 animals had too few photos\n"
            "- 4 to 62 images per animal (median 15)\n- Detection and unseen-animal models: split by animal (169 train, 36 validation, 37 test), so no animal appears in two sets\n"
            "- Classifiers: split within each animal, keeping near-identical shots together")
d2.markdown('<div class="card"><h4>Limitations</h4><ul><li>Detector training was stopped early, at epoch 19 of 50</li><li>Alignment can fail on side views</li>'
            '<li>About 1 in 6 different-animal pairs were wrongly accepted on unseen animals</li><li>Compression was tested on processed crops, not original photos</li>'
            '<li>This is a prototype, so do not use its output as proof of ownership</li></ul></div>', unsafe_allow_html=True)

st.markdown("### Team")
core.html('<span class="chip">Faith Mwangi</span><span class="chip">Yahya Mohammed</span><span class="chip">USIU-Africa</span>')
