import os
import tempfile
from pathlib import Path

import streamlit as st

from modules.stt import transcribe
from modules.summarizer import summarize
from modules.utils import is_audio_file, get_file_size_mb, generate_filename

st.set_page_config(
    page_title="AI Конспекты",
    page_icon="📝",
    layout="centered",
)

st.title("📝 ИИ-помощник для составления конспектов")
st.markdown("Загрузите аудиозапись лекции, встречи или подкаста — и получите структурированный конспект.")

UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("output")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

MAX_FILE_SIZE_MB = 500
WHISPER_MODELS = ["base", "small", "medium", "large-v3"]
WHISPER_LANGUAGES = {
    "Русский": "ru",
    "English": "en",
    "Автоопределение": None,
}

if "summary" not in st.session_state:
    st.session_state.summary = None
if "transcript" not in st.session_state:
    st.session_state.transcript = None
if "audio_path" not in st.session_state:
    st.session_state.audio_path = None
if "processing" not in st.session_state:
    st.session_state.processing = False

with st.sidebar:
    st.header("⚙️ Настройки")

    whisper_model = st.selectbox(
        "Модель распознавания речи",
        WHISPER_MODELS,
        index=0,
        help="base — быстрая и лёгкая, large-v3 — самая точная (требует много ресурсов)",
    )

    lang_label = st.selectbox(
        "Язык аудио",
        list(WHISPER_LANGUAGES.keys()),
        index=0,
    )
    lang_code = WHISPER_LANGUAGES[lang_label]

    st.divider()
    st.caption("Конспект строится автоматически из распознанного текста.")

    st.divider()
    st.caption("Создано с ❤️ для удобных конспектов")

uploaded_file = st.file_uploader(
    "Выберите аудиофайл",
    type=["mp3", "wav", "m4a", "ogg", "flac", "wma"],
    disabled=st.session_state.processing,
)

if uploaded_file:
    if is_audio_file(uploaded_file.name):
        col1, col2 = st.columns(2)
        with col1:
            st.audio(uploaded_file, format="audio/wav")
        with col2:
            st.write(f"**Файл:** {uploaded_file.name}")
            st.write(f"**Размер:** {len(uploaded_file.getvalue()) / 1024 / 1024:.1f} МБ")

        process_btn = st.button(
            "🚀 Обработать и составить конспект",
            type="primary",
            use_container_width=True,
            disabled=st.session_state.processing,
        )

        if process_btn:
            st.session_state.processing = True
            progress_bar = st.progress(0, text="Инициализация...")

            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1], dir=str(UPLOAD_DIR)) as tmp:
                tmp.write(uploaded_file.getbuffer())
                audio_path = tmp.name

            try:
                progress_bar.progress(20, text="🔄 Распознавание речи...")
                with st.spinner("Распознавание речи..."):
                    result = transcribe(audio_path, model_size=whisper_model, language=lang_code)

                st.session_state.transcript = result["text"]

                progress_bar.progress(60, text="🧠 Составление конспекта...")
                with st.spinner("🧠 Составляем конспект..."):
                    summary_result = summarize(result["text"])

                if summary_result["success"]:
                    st.session_state.summary = summary_result["summary"]
                    progress_bar.progress(100, text="✅ Готово!")
                else:
                    st.error(summary_result["error"])
                    st.session_state.summary = None

            except Exception as e:
                st.error(f"Ошибка: {e}")
            finally:
                os.unlink(audio_path)
                st.session_state.processing = False

    else:
        st.error("Неподдерживаемый формат файла. Используйте MP3, WAV, M4A, OGG, FLAC или WMA.")

if st.session_state.transcript and st.session_state.summary:
    tab1, tab2, tab3 = st.tabs(["📄 Конспект", "📜 Полный текст", "💾 Сохранить"])

    with tab1:
        st.markdown(st.session_state.summary)

    with tab2:
        st.text_area("Распознанный текст", st.session_state.transcript, height=400)

    with tab3:
        filename = generate_filename()
        filepath = OUTPUT_DIR / filename

        combined = f"""# Конспект

{st.session_state.summary}

---

*Сгенерировано ИИ-помощником | {filename}*
"""
        filepath.write_text(combined, encoding="utf-8")

        with open(filepath, "rb") as f:
            st.download_button(
                "📥 Скачать конспект (TXT)",
                data=f,
                file_name=filename,
                mime="text/plain",
                use_container_width=True,
            )

        st.success(f"Конспект сохранён: `{filepath}`")

elif st.session_state.transcript and not st.session_state.summary:
    st.info("Распознавание выполнено, но конспект не создан. Проверьте ошибки выше.")
