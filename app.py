import streamlit as st
import pandas as pd
import json
import google.generativeai as genai
from io import BytesIO

def load_css(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css("styles.css")

st.title("Daily English Learning Set Generator")
st.markdown("""
This web application helps learners create a personalized daily English learning set. Users can provide a topic of interest, and the app generates:

1. **Vocabulary** – 9 B1-level words with their part of speech, Thai meaning, example sentences, and translations.  
2. **Collocations** – 5 natural, everyday English collocations with examples, Thai translations, and notes on common mistakes.  
3. **Idiom** – 1 B1-level idiom with its meaning, example sentence, and Thai translation.  

The app uses a Google Gemini LLM for content generation and presents the results in **interactive tables**. Users can easily **download the data as Excel files** for review.
""")
# --- SESSION STATE INITIALIZATION ---
if "df_vocab" not in st.session_state:
    st.session_state.df_vocab = None
if "df_col" not in st.session_state:
    st.session_state.df_col = None
if "df_idiom" not in st.session_state:
    st.session_state.df_idiom = None


# --- SIDEBAR ---
st.sidebar.header("API Keys")
gemini_key = st.sidebar.text_input("Google Gemini API Key")

st.sidebar.markdown("---")

# --- INPUT ---
topic = st.text_input("Enter a topic (e.g., travel, health):")
generate_btn = st.button("Generate Learning Set 🪄")


# --- PROMPT ---
def build_prompt(topic):
    return """
Today, please create a daily learning set for me: “{topic}”

The set must include:

1) 9 vocabulary words (B1 level). Each item:
- the word with part of speech in parentheses  
- the Thai meaning 
- one example sentence (not too simple, not too complex)  
- the Thai translation of the example  

2) 5 collocations. Each item:
- the collocation  
- one example sentence  
- the Thai translation 
- and if learners often make mistakes with it, add a short “Note” about the wrong usage  

3) 1 idiom (B1 level). Include:
- idiom
- Thai meaning
- example sentence
- Thai translation

Very important:
Make sure most of the items are B1-level to be challenging. Some easier words are okay for review, but the majority should feel new and useful.  

Please output **only JSON** in the following exact format:

{{
  "vocabulary": [
    {{
      "word": "",
      "thai_meaning": "",
      "example": "",
      "example_th": ""
    }}
  ],
  "collocations": [
    {{
      "collocation": "",
      "example": "",
      "example_th": "",
      "note": ""
    }}
  ],
  "idiom": {{
    "idiom": "",
    "thai_meaning": "",
    "example": "",
    "example_th": ""
  }}
}}
""".format(topic=topic)


# --- LLM CALL ---
def call_gemini(prompt):
    genai.configure(api_key=gemini_key)
    model = genai.GenerativeModel("gemini-2.5-flash-lite")
    response = model.generate_content(prompt)
    return response.text


# --- Excel Export Function ---
def to_excel(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False)
    return output.getvalue()


# --- PROCESS ---
if generate_btn:
    if not gemini_key:
        st.error("❌ Please enter your Google Gemini API Key.")
        st.stop()

    if not topic.strip():
        st.error("❌ Please enter a topic.")
        st.stop()

    raw_output = call_gemini(build_prompt(topic))

    json_str = raw_output.strip()
    if json_str.startswith("```json"):
      json_str = json_str[7:]
    if json_str.endswith("```"):
      json_str = json_str[:-3]

    try:
        data = json.loads(json_str)

        st.session_state.df_vocab = pd.DataFrame(data["vocabulary"])
        st.session_state.df_vocab.index = range(1, len(st.session_state.df_vocab) + 1)

        st.session_state.df_col = pd.DataFrame(data["collocations"])
        st.session_state.df_col.index = range(1, len(st.session_state.df_col) + 1)

        st.session_state.df_idiom = pd.DataFrame([data["idiom"]])
        st.session_state.df_idiom.index = range(1, len(st.session_state.df_idiom) + 1)

    except Exception as e:
        st.error("Failed to parse JSON. Check the model output format.")
        st.error(str(e))


# --- DISPLAY (ALWAYS FROM SESSION_STATE) ---
if st.session_state.df_vocab is not None:
    st.subheader("Vocabulary (9 words)")
    st.dataframe(st.session_state.df_vocab)
    st.download_button(
        "Download Vocabulary (Excel)",
        data=to_excel(st.session_state.df_vocab),
        file_name="vocabulary.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="download_vocab"
    )

if st.session_state.df_col is not None:
    st.subheader("Collocations (5 items)")
    st.dataframe(st.session_state.df_col)
    st.download_button(
        "Download Collocations (Excel)",
        data=to_excel(st.session_state.df_col),
        file_name="collocations.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="download_collocations"
    )

if st.session_state.df_idiom is not None:
    st.subheader("Idiom (1 item)")
    st.dataframe(st.session_state.df_idiom)
    st.download_button(
        "Download Idiom (Excel)",
        data=to_excel(st.session_state.df_idiom),
        file_name="idiom.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="download_idiom"
    )