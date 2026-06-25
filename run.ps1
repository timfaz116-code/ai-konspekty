$env:PYTHONPATH = "F:\python_packages"
$env:PATH = "F:\python_packages\bin;$env:PATH"
$env:STREAMLIT_EMAIL = "skip@localhost"
$env:STREAMLIT_SERVER_HEADLESS = "true"
python -m streamlit run main.py
