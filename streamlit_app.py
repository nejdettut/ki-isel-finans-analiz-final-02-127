# -*- coding: utf-8 -*-
"""
Streamlit Cloud Entry Point Redirector
Bu dosya Streamlit Cloud ortamında uygulamanın varsayılan olarak doğrudan frontend/streamlit_app.py dosyasını çalıştırmasını sağlar.
"""
import os
import sys

# Proje kök dizinini Python arama yoluna ekle
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

# Frontend uygulamasını çalıştır
frontend_path = os.path.join(ROOT_DIR, "frontend", "streamlit_app.py")
with open(frontend_path, "r", encoding="utf-8") as f:
    code = compile(f.read(), frontend_path, 'exec')
    exec(code, globals())
