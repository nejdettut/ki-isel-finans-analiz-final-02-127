# 💰 AI Finans Asistanı Agent (v1.0 MVP)

Serbest metin olarak girilen harcama verilerini (banka SMS'leri, fatura bildirimleri, el yazısı alışveriş listeleri vb.) analiz eden, kategorize eden, bütçe risk analizi yapan ve kişiye özel akıllı tasarruf önerileri üreten yapay zeka tabanlı kişisel finans asistanı.

---

## 🎯 Ne Yapar?
1. **Harcama Kalemi Ayıklama:** Girdiğiniz serbest metinlerden harcama başlıklarını ve tutarlarını ayrıştırır. Para birimlerini standart hale getirir (Örn. TL).
2. **Akıllı Kategorizasyon:** Harcamaları *kira, yemek, ulaşım, eğlence, abonelik ve diğer* kategorilerine otomatik olarak yerleştirir.
3. **Finansal Risk Analizi:** En yüksek harcama yapılan alanları belirler, gereksiz veya potansiyel risk teşkil eden giderleri analiz eder.
4. **Kişiselleştirilmiş Tasarruf Önerileri:** Kullanıcıya özel, uygulanabilir ve nedenleri açıklanmış 3 ile 7 arasında tasarruf önerisi sunar.

---

## 🏗️ Mimari ve Akış Şeması

Uygulama, çok adımlı LLM zinciri (Multi-step Agentic Pipeline) modeline dayanmaktadır. Birincil LLM olarak **Google Gemini (gemini-1.5-flash)** kullanılır. Gemini başarısız olursa, otomatik olarak **Groq (llama-3.3-70b-versatile)** modeline geçiş yapılır (Fallback).

```
                      ┌─────────────────────────┐
                      │ Kullanıcı Harcama Metni │
                      └────────────┬────────────┘
                                   │
                                   ▼
                      ┌─────────────────────────┐
                      │   Adım 1: Ayıklama      │ (prompts.get_extraction_prompt)
                      └────────────┬────────────┘
                                   │
                                   ▼
                      ┌─────────────────────────┐
                      │  Adım 2: Kategorize     │ (prompts.get_categorization_prompt)
                      └────────────┬────────────┘
                                   │
                                   ▼
                      ┌─────────────────────────┐
                      │   Adım 3: AI Analizi    │ (prompts.get_analysis_prompt)
                      └────────────┬────────────┘
                                   │
                                   ▼
                      ┌─────────────────────────┐
                      │  Adım 4: Akıllı Öneri   │ (prompts.get_suggestion_prompt)
                      └────────────┬────────────┘
                                   │
                                   ▼
                      ┌─────────────────────────┐
                      │  Görsel Finans Raporu   │ (Streamlit Dashboard)
                      └─────────────────────────┘
```

---

## ⚙️ Kurulum ve Çalıştırma

### Gereksinimler
- Python 3.11+
- [Google AI Studio](https://aistudio.google.com/) üzerinden alınmış ücretsiz bir **Gemini API Key**
- [Groq Console](https://console.groq.com/) üzerinden alınmış ücretsiz bir **Groq API Key** (Yedek model için)

### Adım Adım Kurulum

1. **Projeyi Klonlayın veya İlgili Diziye Geçin:**
   ```bash
   cd kişisel-finans-analizi-final02-127
   ```

2. **Sanal Ortam Oluşturun ve Aktifleştirin:**
   ```bash
   python -m venv venv
   # Windows için:
   .\venv\Scripts\activate
   # macOS/Linux için:
   source venv/bin/activate
   ```

3. **Gerekli Paketleri Yükleyin:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ortam Değişkenlerini Yapılandırın:**
   Kök dizindeki `.env` dosyasını açıp API anahtarlarınızı girin:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   GROQ_API_KEY=your_groq_api_key_here
   BACKEND_URL=http://localhost:8000
   ```

5. **FastAPI Backend Sunucusunu Başlatın:**
   ```bash
   python backend/app.py
   ```
   Backend varsayılan olarak `http://localhost:8000` adresinde çalışacaktır. Sağlık kontrolü için `http://localhost:8000/health` adresine gidebilirsiniz.

6. **Streamlit Frontend Uygulamasını Başlatın:**
   Yeni bir terminal açıp sanal ortamı aktifleştirdikten sonra şu komutu çalıştırın:
   ```bash
   streamlit run frontend/streamlit_app.py
   ```
   Tarayıcınızda otomatik olarak açılan sayfada asistanı kullanmaya başlayabilirsiniz!

---

## 🚀 Streamlit Cloud'a Dağıtım (Deployment)

Uygulamayı GitHub üzerinden Streamlit Cloud'a ücretsiz olarak deploy edebilirsiniz:

1. **GitHub Deposu Oluşturma:**
   Projeyi GitHub'a yükleyin. `.env` ve `venv/` dosyalarını `.gitignore`'a eklediğinizden emin olun.
   
2. **Streamlit Cloud Üzerinde Secrets Ekleme:**
   FastAPI backend sunucusu Streamlit Cloud üzerinde doğrudan çalışmayacağından, sol menüdeki **Doğrudan Agent Modu (Serverless)** seçeneğini kullanabilirsiniz. Streamlit Cloud panelinde uygulamanızın ayarlarına giderek **Secrets** alanına API anahtarlarınızı girin:
   ```toml
   GEMINI_API_KEY = "AIza..."
   GROQ_API_KEY = "gsk_..."
   ```
   Uygulama bu anahtarları `st.secrets` veya ortam değişkenleri üzerinden otomatik olarak okuyacak ve backend sunucusuna ihtiyaç duymadan doğrudan çalışacaktır.

---

## 📁 Proje Klasör Yapısı

```
kişisel-finans-analizi-final02-127/
│
├── backend/
│   ├── __init__.py
│   ├── agent.py         # Gemini + Groq bağlantıları ve akış yönetimi
│   ├── app.py           # FastAPI uç noktaları (REST API)
│   └── prompts.py       # Ajan için optimize edilmiş prompt şablonları
│
├── frontend/
│   └── streamlit_app.py # Premium Streamlit Arayüzü (CSS tasarımlı)
│
├── .env                 # API Anahtarları (Yerel kullanım)
├── .env.example         # Örnek çevre değişkenleri dosyası
├── requirements.txt     # Python kütüphaneleri
└── README.md            # Proje dökümantasyonu
```

---

## 🔄 Çok Adımlı Agent Akışı

1. **Ayıklama:** Girilen ham metinden `"Kalem: [Harcama] | Tutar: [Değer]"` formatında veri üretilir. Belirtilmeyen tutarlar `"belirtilmemiş"` olarak işaretlenir.
2. **Kategorizasyon:** Ayıklanan harcamalar `kira`, `yemek`, `ulaşım`, `eğlence`, `abonelik` veya `diğer` başlığı altına toplanır.
3. **Analiz:** Harcamaların dağılımı incelenerek en çok para harcanan yerler, gereksiz görünen abonelik veya aktiviteler raporlanır.
4. **Öneriler:** Analiz sonuçlarına dayanarak, kullanıcının bütçesini iyileştirecek uygulanabilir tasarruf maddeleri üretilir.

---

## 🛠️ Kullanılan Teknolojiler

- **Backend:** [FastAPI](https://fastapi.tiangolo.com/), [Uvicorn](https://www.uvicorn.org/)
- **Frontend:** [Streamlit](https://streamlit.io/)
- **Yapay Zeka (LLM):** [Google Gemini API](https://aistudio.google.com/), [Groq API](https://console.groq.com/) (Llama-3.3-70b / Gemini-1.5-Flash)
- **Veri & Yapılandırma:** [Pydantic v2](https://docs.pydantic.dev/), [python-dotenv](https://saurabh-kumar.github.io/python-dotenv/)
