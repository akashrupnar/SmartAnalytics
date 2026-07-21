import streamlit as st
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Create Gemini client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

st.set_page_config(page_title="AI Assistant", page_icon="🤖")

st.title("🤖 DataSpark AI Assistant")
st.write("Ask anything about your business.")

# Check if dataset is available
if "df" not in st.session_state:
    st.warning("⚠️ Please upload a dataset from the Dashboard first.")
    st.stop()

df = st.session_state["df"]

question = st.text_area("Enter your question")

if st.button("Ask AI"):

    if question.strip() == "":
        st.warning("Please enter a question.")

    else:
        try:
            # Convert first 100 rows of the dataset into text
            data_preview = df.head(100).to_string()

            prompt = f"""
You are a Business Data Analyst.

Here is the dataset:

{data_preview}

Answer the user's question only using the dataset.

Question:
{question}
"""

            response = client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=prompt
            )

            st.success("Answer")
            st.write(response.text)

        except Exception as e:
            if "503" in str(e):
                st.warning("⚠️ Gemini servers are busy. Please try again in a few seconds.")
            else:
                st.error(f"Error: {e}")