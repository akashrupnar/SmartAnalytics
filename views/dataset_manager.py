import streamlit as st
import pandas as pd

st.title("🗂 Dataset Manager")

# Check if dataset exists
if "df" not in st.session_state:
    st.warning("⚠️ Please upload a dataset from the Dashboard first.")
    st.stop()

df = st.session_state["df"]

st.subheader("📊 Dataset Information")

col1, col2 = st.columns(2)

with col1:
    st.metric("Rows", len(df))
    st.metric("Columns", len(df.columns))

with col2:
    st.metric("Missing Values", int(df.isnull().sum().sum()))
    st.metric("Duplicate Rows", int(df.duplicated().sum()))

st.divider()

st.subheader("📋 Column Data Types")
st.dataframe(df.dtypes.astype(str).reset_index().rename(
    columns={"index": "Column", 0: "Data Type"}
))

st.divider()

st.subheader("👀 Dataset Preview")
st.dataframe(df.head(10), use_container_width=True)

st.divider()

st.subheader("🧹 Data Cleaning")

duplicates = int(df.duplicated().sum())

if duplicates > 0:

    if st.button("Remove Duplicate Rows"):

        df = df.drop_duplicates()

        st.session_state["df"] = df

        st.success("✅ Duplicate rows removed successfully.")

else:
    st.success("✅ No duplicate rows found.")

st.divider()

st.subheader("📥 Download Clean Dataset")

csv = df.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download CSV",
    csv,
    "clean_dataset.csv",
    "text/csv"
)