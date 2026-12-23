"""Language Translation Tool - CodeAlpha AI Internship, Task 1."""
from io import BytesIO

import requests
import streamlit as st
from deep_translator import GoogleTranslator
from gtts import gTTS
from gtts.lang import tts_langs

MAX_CHARS = 5000  # Google Translate's per-request limit


@st.cache_data
def get_languages():
    """Return {language name: language code}."""
    return GoogleTranslator().get_supported_languages(as_dict=True)


def split_text(text, limit=450):
    """Split text into pieces of at most `limit` bytes (MyMemory allows 500)."""
    while len(text.encode()) > limit:
        piece = text.encode()[:limit].decode(errors="ignore")
        cut = piece.rfind(" ") + 1 or len(piece)
        yield text[:cut]
        text = text[cut:]
    yield text


def translate_mymemory(text, source, target):
    """Backup translation using the free MyMemory API."""
    if source == "auto":
        source = "Autodetect"
    results = []
    for piece in split_text(text):
        if not piece.strip():
            continue
        response = requests.get(
            "https://api.mymemory.translated.net/get",
            params={"q": piece, "langpair": f"{source}|{target}"},
            timeout=15,
        )
        response.raise_for_status()
        data = response.json()
        if int(data["responseStatus"]) != 200:
            raise RuntimeError(data["responseDetails"])
        results.append(data["responseData"]["translatedText"])
    return " ".join(results)


def translate(text, source, target):
    """Use Google Translate first; if it fails, use MyMemory."""
    try:
        return GoogleTranslator(source=source, target=target).translate(text), "Google Translate"
    except Exception:
        return translate_mymemory(text, source, target), "MyMemory"


def speak(text, code):
    """Return MP3 audio for the text, or None if speech is unavailable."""
    if code not in tts_langs():
        return None
    audio = BytesIO()
    gTTS(text=text, lang=code).write_to_fp(audio)
    return audio.getvalue()


st.set_page_config(page_title="Language Translator")
st.title("Language Translation Tool")

languages = get_languages()
names = sorted(languages)

col1, col2 = st.columns(2)
source = col1.selectbox("Source language", ["auto detect"] + names)
target = col2.selectbox("Target language", names, index=names.index("tamil"))
text = st.text_area("Enter text", height=150, max_chars=MAX_CHARS)

if st.button("Translate", type="primary"):
    st.session_state.pop("result", None)
    if not text.strip():
        st.warning("Please enter some text.")
    else:
        try:
            src = "auto" if source == "auto detect" else languages[source]
            tgt = languages[target]
            result, service = translate(text, src, tgt)
            st.session_state.result = (result, tgt, service)
        except Exception as error:
            st.error(f"Translation failed: {error}")

if "result" in st.session_state:
    result, code, service = st.session_state.result
    st.subheader("Translation")
    st.code(result, language=None, wrap_lines=True)  # has a built-in copy button
    st.caption(f"Translated by {service}")
    if st.button("Listen"):
        try:
            audio = speak(result, code)
            if audio:
                st.audio(audio, format="audio/mp3")
            else:
                st.info("Speech is not available for this language.")
        except Exception as error:
            st.error(f"Text-to-speech failed: {error}")