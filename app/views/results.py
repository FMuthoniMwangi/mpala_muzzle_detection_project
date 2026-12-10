import plotly.graph_objects as go
import streamlit as st

import core
from core import BLUE, GREEN, LIME, ORANGE

A = core.BASE / "assets"
core.page_header("Results", "How the system performed on held-out test data. Detection and unseen-animal results use animals that were never seen in training.")


def style(fig, h=380, **kw):
    fig.update_layout(template="plotly_white", height=h, margin=dict(l=10, r=10, t=30, b=10), font=dict(family="Inter, sans-serif", size=14),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", **kw)
    return fig


t1, t2, t3, t4, t5 = st.tabs(["Detection", "Known cattle", "Unseen cattle", "Image compression", "Speed"])

with t1:
    c = st.columns(4)
    for col, (n, l) in zip(c, [("0.948", "precision"), ("0.935", "recall"), ("0.951", "mAP50"), ("0.563", "mAP50-95")]):
        col.markdown(core.stat(n, l), unsafe_allow_html=True)
    st.markdown("&nbsp;")
    st.markdown("YOLOv5s was scored on **616 images of animals it had never seen**. Precision is the share of drawn boxes that were correct, "
                "and recall is the share of real muzzles found. The lower mAP50-95 means box edges are less exact than the detection itself. "
                "Training was stopped at epoch 19 of 50 planned, and most large errors were side views.")

with t2:
    names = ["Wide ResNet50 + WCE + Aug", "ResNet50 + WCE + Aug", "ResNet50 + Aug", "ResNet50 raw crops", "ResNet50 baseline", "ResNet50 + WCE", "VGG16_BN baseline"]
    vals = [95.0, 93.9, 93.8, 91.6, 90.8, 88.9, 85.5]
    fig = go.Figure(go.Bar(x=vals[::-1], y=names[::-1], orientation="h", marker_color=[GREEN] * 6 + [LIME],
                           text=[f"{v}%" for v in vals[::-1]], textposition="outside", cliponaxis=False))
    style(fig, 400, xaxis=dict(range=[0, 105], title="Test accuracy (%)"), title="Classifier comparison, 677 test photos")
    left, right = st.columns([1.5, 1], gap="large")
    left.plotly_chart(fig, width="stretch")
    with right:
        st.markdown("**What this shows**")
        st.markdown("- Wide ResNet50 with weighted loss (WCE) and augmentation was best at **95.0%**\n"
                    "- Augmentation raised ResNet50 from 90.8% to 93.8% (p = 0.001)\n"
                    "- Weighted loss alone lowered accuracy to 88.9% (p = 0.035)\n"
                    "- Alignment and enhancement gave no clear gain (91.6% raw vs 90.8%, p = 0.51)\n"
                    "- All models trained for 30 epochs, keeping the best validation epoch")

with t3:
    c = st.columns(4)
    for col, (n, l) in zip(c, [("73.4%", "top-1 match"), ("0.922", "AUC"), ("85.6%", "same-animal pairs accepted"), ("16.6%", "different-animal pairs wrongly accepted")]):
        col.markdown(core.stat(n, l), unsafe_allow_html=True)
    st.markdown("&nbsp;")
    left, right = st.columns([1, 1.2], gap="large")
    left.image(str(A / "roc.png"), width="stretch")
    with right:
        st.markdown("**Reading the ROC curve**")
        st.markdown("The model compares two photos and decides whether they show the same animal. The curve shows how often correct matches are "
                    "accepted against how often wrong ones are, at every strictness level. The dashed line is random guessing, so a curve bending "
                    "towards the top left is better. Ours has an AUC of **0.922**.")
        st.markdown("Tested on 37 animals never seen in training, so this is harder than recognising animals the model learned.")

with t4:
    q = ["Original", "100", "75", "50", "25"]
    fig = go.Figure()
    fig.add_scatter(x=q, y=[95.0, 95.1, 90.4, 82.1, 65.1], name="Classifier accuracy", mode="lines+markers+text", line=dict(color=BLUE, width=4), marker_size=10,
                    text=["95.0", "95.1", "90.4", "82.1", "65.1"], textposition="top center")
    fig.add_scatter(x=q, y=[73.4, 71.4, 52.7, 45.5, 39.2], name="Unseen-animal top-1", mode="lines+markers+text", line=dict(color=ORANGE, width=4), marker_size=10,
                    text=["73.4", "71.4", "52.7", "45.5", "39.2"], textposition="bottom center")
    style(fig, 420, xaxis_title="JPEG quality (lower means smaller files)", yaxis=dict(title="%", range=[0, 110]), legend=dict(orientation="h", y=1.12))
    left, right = st.columns([1.6, 1], gap="large")
    left.plotly_chart(fig, width="stretch")
    right.markdown("**Why it matters**")
    right.markdown("On farms with weak internet, photos may be compressed before sending. Compression removes the fine ridge detail the model relies on, "
                   "so accuracy drops sharply below quality 75. Photos should be sent at high quality.")

with t5:
    fig = go.Figure()
    models_ = ["YOLOv5s (detection)", "ResNet50 triplet", "Wide ResNet50*"]
    fig.add_bar(x=models_, y=[96.7, 116.7, 452.2], name="CPU", marker_color=BLUE, text=[96.7, 116.7, 452.2], textposition="outside")
    fig.add_bar(x=models_, y=[10.5, 4.3, 4.4], name="GPU", marker_color=ORANGE, text=[10.5, 4.3, 4.4], textposition="outside")
    style(fig, 400, barmode="group", yaxis=dict(title="Milliseconds per image", range=[0, 520]), legend=dict(orientation="h", y=1.12))
    left, right = st.columns([1.6, 1], gap="large")
    left.plotly_chart(fig, width="stretch")
    right.markdown("**What this shows**")
    right.markdown("The triplet model took 4.3 ms per image on a GPU and 116.7 ms on a CPU, about 27 times longer but still roughly a tenth of a second. "
                   "*The CPU time for Wide ResNet50 varied widely between runs, so treat it as approximate. Timings come from a rented RTX 3090 machine.")
