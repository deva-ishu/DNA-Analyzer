import streamlit as st
import pandas as pd
import plotly.express as px
import re

st.set_page_config(
    page_title="DNA Sequence Analyzer",
    page_icon="🧬",
    layout="wide"
)

st.title("🧬 DNA Sequence Analyzer")
st.write("Analyze DNA sequences — nucleotide frequency, GC/AT content, RNA transcription, and reverse complement.")

st.markdown("---")

SAMPLES = {
    "Short (19 bp)":  "ATGCGTTAACGGCTATGCA",
    "Medium (57 bp)": "ATGAAACCCGGGTTTATCGATCGATCGATCGATCGATCGATCGATCGCGCGCGATAT",
    "GC Rich":        "ATGCGTAACGGCTATGCAATGCGTAACGGCTATGCAATGCGTAACGGCTATGCA",
}

col_s1, col_s2, col_s3 = st.columns(3)
sample_seq = ""
with col_s1:
    if st.button("Sample: Short (19 bp)"):
        sample_seq = SAMPLES["Short (19 bp)"]
with col_s2:
    if st.button("Sample: Medium (57 bp)"):
        sample_seq = SAMPLES["Medium (57 bp)"]
with col_s3:
    if st.button("Sample: GC Rich"):
        sample_seq = SAMPLES["GC Rich"]

dna_input = st.text_area(
    "Enter DNA Sequence",
    value=sample_seq,
    placeholder="Example: ATGCGTTAACGGCTATGCA",
    height=130,
    help="Only A, T, G, C characters are allowed (case-insensitive). Spaces are ignored."
)


def clean_sequence(seq: str) -> str:
    return re.sub(r"\s+", "", seq.upper())


def reverse_complement(seq: str) -> str:
    complement = str.maketrans("ATGC", "TACG")
    return seq.translate(complement)[::-1]


if st.button("Analyze DNA", type="primary"):
    seq = clean_sequence(dna_input)

    if not seq:
        st.warning("Please enter a DNA sequence.")

    elif not re.fullmatch(r"[ATGC]+", seq):
        invalid_chars = sorted(set(re.sub(r"[ATGC]", "", seq)))
        st.error(
            f"Invalid characters found: **{', '.join(invalid_chars)}**. "
            "Please use only A, T, G, and C."
        )

    else:
        length  = len(seq)
        count_a = seq.count("A")
        count_t = seq.count("T")
        count_g = seq.count("G")
        count_c = seq.count("C")

        gc_content = (count_g + count_c) / length * 100
        at_content = (count_a + count_t) / length * 100

        rna_sequence = seq.replace("T", "U")
        rev_comp     = reverse_complement(seq)

        st.markdown("---")
        st.subheader("Analysis Results")

        m1, m2, m3, m4, m5, m6, m7 = st.columns(7)
        m1.metric("Length",     length)
        m2.metric("A",          count_a)
        m3.metric("T",          count_t)
        m4.metric("G",          count_g)
        m5.metric("C",          count_c)
        m6.metric("GC Content", f"{gc_content:.2f}%")
        m7.metric("AT Content", f"{at_content:.2f}%")

        st.markdown("---")
        st.subheader("Charts")

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            count_df  = pd.DataFrame({
                "Nucleotide": ["A", "T", "G", "C"],
                "Count":      [count_a, count_t, count_g, count_c]
            })
            color_map = {"A": "#60a5fa", "T": "#f87171", "G": "#34d399", "C": "#fbbf24"}
            fig_bar   = px.bar(
                count_df,
                x="Nucleotide",
                y="Count",
                color="Nucleotide",
                color_discrete_map=color_map,
                title="Nucleotide Count",
                text="Count"
            )
            fig_bar.update_traces(textposition="outside")
            fig_bar.update_layout(showlegend=False, yaxis=dict(rangemode="tozero"))
            st.plotly_chart(fig_bar, use_container_width=True)

        with chart_col2:
            content_df = pd.DataFrame({
                "Content Type": ["GC Content", "AT Content"],
                "Percentage":   [round(gc_content, 2), round(at_content, 2)]
            })
            fig_pie = px.pie(
                content_df,
                names="Content Type",
                values="Percentage",
                title="GC vs AT Content",
                color="Content Type",
                color_discrete_map={"GC Content": "#a78bfa", "AT Content": "#38bdf8"},
                hole=0.4
            )
            fig_pie.update_traces(textinfo="percent+label")
            st.plotly_chart(fig_pie, use_container_width=True)

        st.markdown("---")
        st.subheader("Converted Sequences")

        col_r1, col_r2 = st.columns(2)
        with col_r1:
            st.markdown("**RNA Transcript** (T → U)")
            st.code(rna_sequence, language=None)
        with col_r2:
            st.markdown("**Reverse Complement** (3′ → 5′)")
            st.code(rev_comp, language=None)

        st.success("DNA analysis completed successfully!")