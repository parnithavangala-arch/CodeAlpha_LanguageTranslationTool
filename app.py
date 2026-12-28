
import streamlit as st
import requests
import json
import streamlit.components.v1 as components

# Initialise session state
if "input_text" not in st.session_state:
    st.session_state["input_text"] = ""

if "translated_text" not in st.session_state:
    st.session_state["translated_text"] = ""

if "copied_text" not in st.session_state:
    st.session_state["copied_text"] = ""

# Page configuration
st.set_page_config(
    page_title="AI Language Translator",
    page_icon="🌍",
    layout="centered"
)

# Application heading
st.title("🌍 AI Language Translation Tool")

st.write(
    "Translate text from one language to another easily."
)

# Available languages
languages = {
    "English": "en",
    "Hindi": "hi",
    "Telugu": "te",
    "Tamil": "ta",
    "French": "fr",
    "Spanish": "es",
    "German": "de",
    "Japanese": "ja",
    "Chinese": "zh",
    "Arabic": "ar"
}
# Function to translate text

def translate_text(text, source, target):

    url = "https://api.mymemory.translated.net/get"

    params = {
        "q": text.strip(),
        "langpair": f"{source}|{target}",
        "mt": 1
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()

    data = response.json()

    if data.get("responseStatus") != 200:
        raise Exception(data.get("responseDetails", "Translation failed"))

    translated_text = data["responseData"]["translatedText"]

    if not translated_text:
        raise Exception("No translation was returned.")

    return translated_text

# Language selection
st.subheader("Select Languages")

col1, col2 = st.columns(2)

with col1:
    source_language = st.selectbox(
        "From",
        list(languages.keys())
    )

with col2:
    target_language = st.selectbox(
        "To",
        list(languages.keys()),
        index=2
    )

# Text input
st.subheader("Enter Your Text")

if "input_text" not in st.session_state:
    st.session_state["input_text"] = ""

# Function to clear all fields
def clear_fields():
    st.session_state["input_text"] = ""
    st.session_state["translated_text"] = ""
    st.session_state["copied_text"] = ""

input_text = st.text_area(
    "Enter your text",
    height=150,
    key="input_text"
)

# Clear button
st.button(
    "🗑️ Clear",
    use_container_width=True,
    on_click=clear_fields
)

# Translation button
if st.button("🌐 Translate", use_container_width=True):

    if not input_text.strip():
        st.warning("Please enter some text to translate.")

    elif source_language == target_language:
        st.info("Please select two different languages.")

    else:
        try:
            source_code = languages[source_language]
            target_code = languages[target_language]

            with st.spinner("Translating..."):
                translated_text = translate_text(
                    input_text,
                    source_code,
                    target_code
                )

            # Store translation so it remains after reruns
            st.session_state["translated_text"] = translated_text
            st.session_state["copied_text"] = ""

        except requests.exceptions.RequestException:
            st.error("Network error. Please check your internet connection.")

        except Exception as e:
            st.error(f"Translation failed: {e}")


# Display translated text
if st.session_state.get("translated_text"):

    st.success("Translation completed!")

    st.subheader("Translated Text")

    st.text_area(
        "Result",
        value=st.session_state["translated_text"],
        height=150
    )

    st.code(st.session_state["translated_text"], language=None)

# Actual clipboard copy functionality
if st.session_state["translated_text"]:
    translated_json = json.dumps(st.session_state["translated_text"])

    components.html(
        f"""
        <button onclick="copyText()"
            style="
                background-color: #ff4b4b;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 8px;
                cursor: pointer;
                font-size: 16px;
            ">
            📋 Copy Translation
        </button>

        <p id="message"></p>

        <script>
            async function copyText() {{
                const text = {translated_json};

                try {{
                    await navigator.clipboard.writeText(text);
                    document.getElementById("message").innerText =
                        "Translation copied successfully!";
                }} catch (error) {{
                    document.getElementById("message").innerText =
                        "Clipboard access unavailable. Please copy manually.";
                }}
            }}
        </script>
        """,
        height=65
    )
