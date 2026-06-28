# 🤖 AI Agent Tabanlı Kişisel Finans & Harcama Asistanı
## Kapsamlı Proje Geliştirme Prompt Dökümanı

---

## 📋 PROJE KİMLİK KARTI

| Alan | Detay |
|------|-------|
| **Proje Adı** | AI Finans Asistan Agent |
| **Versiyon** | v1.0 MVP |
| **Mimari** | Agentic Pipeline (Multi-step LLM) |
| **Backend** | FastAPI + Python |
| **Frontend** | Streamlit |
| **LLM Sağlayıcılar** | Google Gemini Pro/Flash + Groq (Llama 3) |
| **Deployment** | GitHub + Streamlit Cloud |
| **Hedef Kitle** | Harcamalarını takip etmek isteyen bireyler |

---

## 🧠 BÖLÜM 1 — GENEL SİSTEM PROMPT'U (ANA YÖNERGELERİ İÇEREN MASTER PROMPT)

Bu prompt, projeyi sıfırdan inşa edecek bir AI asistana (Claude, ChatGPT vb.) verilecek ana talimattır.

---

### 1.1 MASTER PROJECT PROMPT

```
Sen Python ve yapay zeka konusunda uzman bir senior backend geliştiricisin.
Aynı zamanda LLM tabanlı ajan sistemleri tasarlama konusunda deneyimlisin.

Bana aşağıdaki projeyi adım adım, modüler ve production-ready şekilde inşa etmemi sağlayacak 
kodları, açıklamaları ve mimarisi ile birlikte yaz.

---

PROJE: AI Agent Tabanlı Kişisel Finans & Harcama Asistanı

AMAÇ:
Kullanıcının serbest metin olarak girdiği harcama verilerini (banka SMS'leri, 
alışveriş listeleri, el yazısı notlar vb.) alarak:
1. Harcama kalemlerini ayıkla
2. Kategorilere ayır (kira, yemek, ulaşım, eğlence, abonelik, diğer)
3. Harcama oranlarını analiz et
4. Riskli / gereksiz harcamaları tespit et
5. Tasarruf alanlarını belirle
6. Kullanıcıya net, maddeli, uygulanabilir öneriler sun

MİMARİ:
- backend/ klasöründe FastAPI uygulaması
  ├── app.py       → FastAPI endpoint'leri
  ├── agent.py     → Agent Controller (akış yöneticisi)
  └── prompts.py   → Tüm prompt şablonları

- frontend/ klasöründe Streamlit arayüzü
  └── streamlit_app.py

- .env dosyası → API anahtarları (GEMINI_API_KEY, GROQ_API_KEY)
- requirements.txt
- README.md

KULLANILAN TEKNOLOJİLER:
- Python 3.11+
- FastAPI (backend API)
- Streamlit (kullanıcı arayüzü)
- Google Gemini Pro veya Flash (birincil LLM)
- Groq API / Llama 3 (yedek LLM — fallback)
- python-dotenv (ortam değişkenleri)
- httpx veya requests (API çağrıları)
- Pydantic (veri doğrulama)

AGENT AKIŞ DİYAGRAMI:
Kullanıcı Girdisi → Metin Analizi → Harcama Kalemleri → 
Kategori & Oran Analizi → Risk/Gereksiz Harcama → 
Tasarruf Önerileri → Finansal Rapor

KURALLAR:
- Her adım ayrı bir prompt fonksiyonu olmalı (modüler)
- Gemini başarısız olursa otomatik Groq'a geç (fallback)
- API anahtarları .env'den okunmalı
- FastAPI endpoint'i /analyze POST isteği almalı
- Streamlit, FastAPI'ye istek atarak sonuç göstermeli
- Kodlar Türkçe yorum satırları içermeli
- Hata yönetimi (try/except) eklenmiş olmalı

Başlamadan önce tüm dosya yapısını göster, 
sonra her dosyayı sırayla yaz.
```

---

## 📁 BÖLÜM 2 — DOSYA BAZLI GELİŞTİRME PROMPT'LARI

Her dosya için ayrı, özelleşmiş prompt'lar. Bu prompt'ları dosyayı oluştururken kullanırsın.

---

### 2.1 `prompts.py` İÇİN PROMPT

```
Python'da prompts.py adında bir dosya yaz.
Bu dosya bir kişisel finans AI agent'ının tüm prompt şablonlarını içerecek.

Aşağıdaki prompt'ların her birini ayrı bir fonksiyon veya string sabiti olarak tanımla:

─────────────────────────────────────────────

1. SYSTEM_PROMPT (string sabiti)
   İçerik:
   "Sen deneyimli bir kişisel finans danışmanısın.
    Kullanıcıların harcama alışkanlıklarını analiz eder,
    gereksiz giderleri tespit eder
    ve net, uygulanabilir tasarruf önerileri sunarsın.
    Cevapların açık, maddeli ve sade olmalıdır."

─────────────────────────────────────────────

2. get_extraction_prompt(user_input: str) → str
   Görev: Metinden harcama kalemlerini ve tutarlarını ayıkla.
   Kurallar:
   - Tutar yoksa tahminde bulunma, boş bırak
   - Çıktıyı SADECE şu formatta ver:
     Kalem: [isim] | Tutar: [değer veya "belirtilmemiş"]
   Değişken: {user_input} → kullanıcının girdiği ham metin

─────────────────────────────────────────────

3. get_categorization_prompt(expense_list: str) → str
   Görev: Harcama listesini kategorilere ayır.
   Kategoriler: kira, yemek, ulaşım, eğlence, abonelik, diğer
   Çıktı formatı:
     Kategori: [kategori adı]
     - [kalem 1]
     - [kalem 2]
   Değişken: {expense_list} → 2. adımdan gelen ayıklanmış liste

─────────────────────────────────────────────

4. get_analysis_prompt(categorized_data: str) → str
   Görev: Kategorilere göre harcama analizi yap.
   İstenenler:
   - En yüksek harcama alanları
   - Riskli veya gereksiz görünen kalemler
   - Genel harcama örüntüsü yorumu
   Değişken: {categorized_data} → 3. adımdan gelen kategorili veri

─────────────────────────────────────────────

5. get_suggestion_prompt(analysis_result: str) → str
   Görev: Analize göre tasarruf önerileri üret.
   Kurallar:
   - Net ve maddeli yaz
   - Gerçekçi, uygulanabilir öneriler olsun
   - 3 ile 7 öneri arasında sun
   - Her öneriyi neden yaptığını kısaca açıkla
   Değişken: {analysis_result} → 4. adımdan gelen analiz sonucu

─────────────────────────────────────────────

Tüm fonksiyonlar f-string kullanarak değişkenleri yerleştirsin.
Dosyanın üstüne Türkçe açıklama satırı ekle.
```

---

### 2.2 `agent.py` İÇİN PROMPT

```
Python'da agent.py adında bir Agent Controller dosyası yaz.
Bu dosya kişisel finans asistanının 6 adımlı pipeline akışını yönetecek.

─────────────────────────────────────────────
SINIF YAPISI: FinanceAgent

__init__(self):
  - Gemini API bağlantısını kur (google.generativeai kullan)
  - Groq API bağlantısını kur (groq kütüphanesi kullan)
  - prompts.py'dan tüm prompt fonksiyonlarını import et
  - API anahtarlarını .env'den python-dotenv ile oku

─────────────────────────────────────────────
YARDIMCI METOT: _call_llm(self, prompt: str) → str

Görev: LLM'e istek at, yanıt döndür.
Mantık:
  1. Önce Gemini'ye dene
     - Model: gemini-1.5-flash (hızlı ve ücretsiz)
     - system_instruction olarak SYSTEM_PROMPT kullan
     - Hata olursa log yaz: "Gemini başarısız, Groq'a geçiliyor..."
  2. Gemini başarısız olursa Groq dene
     - Model: llama3-8b-8192
     - System mesajı olarak SYSTEM_PROMPT ekle
     - Hata olursa Exception fırlat: "Her iki LLM de yanıt vermedi"
  Hata yönetimi: try/except blokları ile

─────────────────────────────────────────────
ANA METOT: analyze(self, user_input: str) → dict

Bu metot 5 adımı sırayla çalıştırır:

Adım 1 — Harcama Ayıklama:
  - get_extraction_prompt(user_input) çağır
  - _call_llm() ile sonuç al
  - Değişken adı: extracted_expenses

Adım 2 — Kategorilere Ayırma:
  - get_categorization_prompt(extracted_expenses) çağır
  - _call_llm() ile sonuç al
  - Değişken adı: categorized_expenses

Adım 3 — Analiz:
  - get_analysis_prompt(categorized_expenses) çağır
  - _call_llm() ile sonuç al
  - Değişken adı: analysis_result

Adım 4 — Öneriler:
  - get_suggestion_prompt(analysis_result) çağır
  - _call_llm() ile sonuç al
  - Değişken adı: suggestions

Dönüş değeri (dict):
{
  "extracted_expenses": ...,
  "categorized_expenses": ...,
  "analysis": ...,
  "suggestions": ...,
  "status": "success"
}

Hata durumunda:
{
  "status": "error",
  "message": hata mesajı
}

─────────────────────────────────────────────
Her adımın başında ve sonunda konsola Türkçe log yaz.
Örnek: "✅ Adım 1 tamamlandı: Harcamalar ayıklandı"
```

---

### 2.3 `app.py` (FastAPI) İÇİN PROMPT

```
Python ile FastAPI kullanarak app.py adında bir REST API dosyası yaz.
Bu API, kişisel finans agent'ını dışarıya açacak.

─────────────────────────────────────────────
IMPORTS VE KURULUM:
- fastapi: FastAPI, HTTPException
- pydantic: BaseModel
- fastapi.middleware.cors: CORSMiddleware (Streamlit bağlantısı için)
- agent.py'dan FinanceAgent import et

─────────────────────────────────────────────
PYDANTIC MODELLERİ:

AnalyzeRequest:
  - user_input: str (zorunlu, min_length=10)
  - Örnek: "Bu ay kira 5000 TL, market 2300 TL, Netflix 139 TL ödedim"

AnalyzeResponse:
  - status: str
  - extracted_expenses: str
  - categorized_expenses: str
  - analysis: str
  - suggestions: str

─────────────────────────────────────────────
ENDPOINT:

POST /analyze
  - Request body: AnalyzeRequest
  - İş mantığı:
    1. FinanceAgent() örneği oluştur
    2. agent.analyze(user_input) çağır
    3. Sonucu AnalyzeResponse olarak döndür
  - Hata yönetimi: status=="error" ise HTTPException(500) fırlat

GET /health
  - Sağlık kontrolü endpoint'i
  - Dönüş: {"status": "ok", "message": "Finans Asistanı çalışıyor"}

─────────────────────────────────────────────
CORS AYARLARI:
- allow_origins: ["*"] (geliştirme için)
- allow_methods: ["*"]
- allow_headers: ["*"]

─────────────────────────────────────────────
APP BAŞLATMA (if __name__ == "__main__"):
  import uvicorn
  uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)

Tüm fonksiyonlara Türkçe docstring ekle.
```

---

### 2.4 `streamlit_app.py` İÇİN PROMPT

```
Streamlit ile kişisel finans asistanı için kullanıcı arayüzü yaz.
Dosya adı: streamlit_app.py
FastAPI backend'e istek atacak.

─────────────────────────────────────────────
SAYFA AYARLARI:
- Başlık: "💰 AI Kişisel Finans Asistanı"
- İkon: 💰
- Layout: wide

─────────────────────────────────────────────
SIDEBAR:
- Uygulama adı ve açıklaması
- Backend URL ayarı (varsayılan: http://localhost:8000)
- "Nasıl Kullanılır?" açıklaması (3-4 madde)
- Örnek giriş metni göster (expandable)

─────────────────────────────────────────────
ANA İÇERİK:

Başlık bölümü:
- Büyük başlık ve alt açıklama

Giriş alanı:
- st.text_area → Harcama bilgilerini gir
  placeholder: "Örnek: Bu ay kira 7500 TL, Migros 1800 TL, 
  Spotify 59 TL, Netflix 139 TL, benzin 800 TL ödedim. 
  Ayrıca sinemaya 2 kez gittim, toplam 350 TL."
  height: 200

- "🔍 Analiz Et" butonu (type="primary")

─────────────────────────────────────────────
ANALİZ SONUÇLARI (4 TAB):

Tab 1 — 📊 Harcama Listesi:
  - extracted_expenses içeriğini göster
  - st.text veya st.code ile

Tab 2 — 🗂️ Kategoriler:
  - categorized_expenses içeriğini göster

Tab 3 — 📈 Analiz:
  - analysis içeriğini göster
  - st.info ile mavi kutuda

Tab 4 — 💡 Öneriler:
  - suggestions içeriğini göster
  - st.success ile yeşil kutuda

─────────────────────────────────────────────
DURUM YÖNETİMİ:
- Analiz sırasında: st.spinner("🤖 AI analiz yapıyor...")
- Başarı: st.balloons() + st.success mesajı
- Hata: st.error ile açıklayıcı mesaj

─────────────────────────────────────────────
API ÇAĞRISI FONKSİYONU:
def call_api(user_input: str, backend_url: str) → dict:
  - requests.post() ile /analyze endpoint'ine POST at
  - timeout=60 (LLM yanıtı zaman alabilir)
  - Hata yönetimi ekle
  - JSON yanıtı döndür

─────────────────────────────────────────────
FOOTER:
- "Bu uygulama Google Gemini ve Groq API kullanmaktadır"
- GitHub linki placeholder
```

---

## 🔧 BÖLÜM 3 — YAPILANDIRMA DOSYALARI PROMPT'LARI

---

### 3.1 `.env` ve `requirements.txt` PROMPT'U

```
Bu proje için aşağıdaki iki dosyayı oluştur:

1. .env.example (gerçek anahtarları olmadan, örnek yapı):
   GEMINI_API_KEY=your_gemini_api_key_here
   GROQ_API_KEY=your_groq_api_key_here
   BACKEND_URL=http://localhost:8000

2. requirements.txt (kullanılan tüm kütüphaneler, sabit versiyonlarla):
   - fastapi
   - uvicorn[standard]
   - streamlit
   - google-generativeai
   - groq
   - python-dotenv
   - requests
   - httpx
   - pydantic

Her paketin neden gerekli olduğunu yanına yorum satırı olarak ekle.
En güncel stabil versiyonları kullan.
```

---

### 3.2 `README.md` PROMPT'U

```
Bu proje için kapsamlı bir README.md dosyası yaz.

İçermesi gerekenler:

# Proje Adı ve Logosu (emoji ile)

## 🎯 Ne Yapar?
Projenin ne işe yaradığını 3-4 cümleyle açıkla.

## 🏗️ Mimari
ASCII ile akış diyagramını göster.

## ⚙️ Kurulum

### Gereksinimler
- Python 3.11+
- Gemini API Key (Google AI Studio'dan ücretsiz)
- Groq API Key (console.groq.com'dan ücretsiz)

### Adımlar (numaralı liste)
1. Repo'yu klonla
2. Sanal ortam oluştur
3. requirements.txt kur
4. .env dosyasını ayarla
5. Backend başlat
6. Streamlit başlat

## 🚀 Streamlit Cloud'a Deploy
Adım adım deployment rehberi yaz.
secrets.toml kullanımını açıkla.

## 📁 Dosya Yapısı
Klasör ağacını göster.

## 🔄 Agent Akışı
Her adımı kısaca açıkla.

## 📝 Örnek Kullanım
Gerçekçi bir örnek girdi ve çıktı göster.

## 🛠️ Teknolojiler
Kullanılan tüm teknolojileri logolarıyla listele.

Türkçe yaz, samimi ve anlaşılır bir dil kullan.
```

---

## 🚀 BÖLÜM 4 — DEPLOYMENT PROMPT'LARI

---

### 4.1 STREAMLIT CLOUD DEPLOYMENT PROMPT'U

```
Bu FastAPI + Streamlit projesini Streamlit Cloud'a deploy etmek için 
gereken tüm ayarları ve adımları açıkla.

Şunları içersin:

1. GitHub Repo Yapısı
   - Hangi dosyalar repo'da olmalı
   - .gitignore içeriği (.env dahil)

2. Streamlit Cloud Secrets Ayarı
   - secrets.toml formatı
   - Streamlit arayüzünde secrets nasıl eklenir

3. Backend Sorununu Çöz
   Streamlit Cloud'da FastAPI backend çalışmaz.
   Çözüm: FastAPI'yi kaldır, agent.py'ı doğrudan Streamlit'ten çağır.
   Bunu nasıl yapacağımızı göster (app.py olmadan çalışan versiyon).

4. Streamlit'te API Key Kullanımı
   import streamlit as st
   GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
   GROQ_API_KEY = st.secrets["GROQ_API_KEY"]

5. requirements.txt Düzenlemesi
   Streamlit Cloud için gereksiz paketleri çıkar.

6. Deploy Adımları (screenshot açıklamalarıyla)
   - GitHub'a push et
   - share.streamlit.io'ya gir
   - Repo bağla
   - Secrets ekle
   - Deploy et
```

---

### 4.2 HATA AYIKLAMA (DEBUG) PROMPT'U

```
Kişisel finans AI agent projemde şu hata oluşuyor:
[HATA MESAJINI BURAYA YAZ]

Proje yapısı:
- backend/agent.py (FinanceAgent sınıfı, Gemini + Groq fallback)
- backend/prompts.py (5 prompt fonksiyonu)
- backend/app.py (FastAPI, POST /analyze endpoint)
- frontend/streamlit_app.py (Streamlit UI)

Olası nedenler ve çözümleri sırala.
Önce en olası nedenden başla.
Her çözüm için kod örneği ver.
```

---

## 🧪 BÖLÜM 5 — TEST & GELİŞTİRME PROMPT'LARI

---

### 5.1 TEST VERİSİ OLUŞTURMA PROMPT'U

```
Kişisel finans AI asistanı için 5 farklı test senaryosu yaz.
Her senaryo farklı bir kullanıcı tipini temsil etsin:

1. Öğrenci (düşük gelir, yüksek eğlence harcaması)
2. Orta gelirli çalışan (aidat, kredi, market)
3. Banka SMS formatında mesajlar
4. Düzensiz/dağınık yazılmış metin
5. İngilizce-Türkçe karışık metin

Her senaryo için:
- Girdi metni (gerçekçi, Türkçe)
- Beklenen kategori dağılımı
- Beklenen risk tespiti
- Beklenen 3 öneri

Türk lirası cinsinden gerçekçi rakamlar kullan (2024-2025 fiyatları).
```

---

### 5.2 PROMPT OPTİMİZASYON PROMPT'U

```
Mevcut finans agent prompt'larımı iyileştir.

Mevcut extraction prompt'um:
---
{mevcut_promptu_buraya_yapıştır}
---

Sorunlar:
- Bazen tutarları yanlış ayıklıyor
- Kalem isimlerini standart hale getirmiyor
- Birden fazla aynı kategoriyi tekrarlıyor

Yeni prompt versiyonu yaz ve şu iyileştirmeleri ekle:
1. Output formatı daha katı olsun (JSON veya pipe-separated)
2. Para birimi normalizasyonu (TL, ₺, lira → standart)
3. Tekrarlı kalemleri birleştir
4. "Yaklaşık" ifadelerini işaretle

Önceki ve sonraki versiyon karşılaştırması göster.
```

---

## 📊 BÖLÜM 6 — GENİŞLETME PROMPT'LARI (v2.0 İÇİN)

---

### 6.1 GRAFİK EKLEME PROMPT'U

```
Mevcut Streamlit finans asistanına görsel grafikler ekle.

Kullan: plotly.express veya matplotlib

Eklenecek grafikler:
1. Pasta grafik → Kategorilere göre harcama dağılımı
2. Bar grafik → En yüksek 5 harcama kalemi
3. Gauge grafik → "Harcama Sağlık Skoru" (0-100)

Bunun için agent.py'a yeni bir metot ekle:
parse_for_charts(self, categorized_data: str) → dict

Bu metot:
- Kategorili metni ayrıştırır
- {"kira": 5000, "yemek": 2300, ...} formatında dict döndürür
- Ayrıştıramazsa default değerler kullanır

Streamlit tarafında bu dict'i alarak grafikleri çiz.
```

---

### 6.2 BÜTÇE KARŞILAŞTIRMA PROMPT'U

```
Finans asistanına aylık bütçe karşılaştırma özelliği ekle.

Kullanıcı iki şey girecek:
1. Aylık geliri (sayısal)
2. Harcama metni (mevcut)

Yeni prompt fonksiyonu yaz: get_budget_analysis_prompt()
Bu prompt:
- Gelir/harcama oranını hesapla
- %50 kural (ihtiyaç), %30 kural (istek), %20 kural (tasarruf) ile karşılaştır
- Kullanıcının bu kurala göre nerede olduğunu söyle
- Hangi kategoride bütçe aşımı var, hesapla

FastAPI'ye yeni endpoint ekle: POST /budget-analysis
Streamlit'e yeni sekme ekle: "💼 Bütçe Analizi"
```

---

## 📝 BÖLÜM 7 — HIZLI BAŞLANGIÇ PROMPT'LARI (CHEATSHEET)

Bunları kısa "tek seferlik" görevler için kullan.

---

### 7.1 SADECE PROMPTS.PY YAZ
```
Kişisel finans AI agent için prompts.py dosyasını yaz.
5 fonksiyon: system_prompt, extraction, categorization, analysis, suggestion.
Her biri f-string kullansın. Türkçe yorum satırları ekle.
```

### 7.2 SADECE AGENT.PY YAZ
```
Gemini + Groq fallback kullanan FinanceAgent sınıfını yaz.
Sınıf: FinanceAgent | Metotlar: __init__, _call_llm, analyze
Hata yönetimi ekle. Türkçe log mesajları kullan.
```

### 7.3 SADECE STREAMLIT YAZ
```
FastAPI'ye bağlanan Streamlit finans asistanı arayüzü yaz.
4 tab: Harcama Listesi, Kategoriler, Analiz, Öneriler.
Spinner, success, error durumları ekle.
```

### 7.4 GİTHUB'A HAZIRLA
```
Bu projeyi GitHub'a atmak için .gitignore ve commit mesajları hazırla.
Hassas dosyaları (.env, __pycache__) hariç tut.
İlk commit mesajını ve README için rozet (badge) önerisi yaz.
```

---

## 🔑 BÖLÜM 8 — API KEY KURULUM REHBERİ

### Gemini API Key (Ücretsiz)
1. https://aistudio.google.com adresine git
2. "Get API Key" butonuna tıkla
3. Yeni proje oluştur veya mevcut seç
4. API Key'i kopyala → `.env`'e yapıştır

### Groq API Key (Ücretsiz)
1. https://console.groq.com adresine git
2. Kayıt ol / giriş yap
3. "API Keys" → "Create API Key"
4. Key'i kopyala → `.env`'e yapıştır

### .env Dosyası
```
GEMINI_API_KEY=AIza...
GROQ_API_KEY=gsk_...
```

---

## ✅ BÖLÜM 9 — KONTROL LİSTESİ

Projeyi tamamlarken bu listeyi takip et:

### Geliştirme Aşaması
- [ ] `prompts.py` yazıldı ve test edildi
- [ ] `agent.py` yazıldı — Gemini çalışıyor
- [ ] `agent.py` — Groq fallback çalışıyor
- [ ] `app.py` FastAPI endpoint'leri çalışıyor
- [ ] `streamlit_app.py` backend'e bağlanıyor
- [ ] 5 test senaryosu çalıştırıldı

### Deployment Aşaması
- [ ] GitHub repo oluşturuldu
- [ ] `.env` `.gitignore`'a eklendi
- [ ] `requirements.txt` güncellendi
- [ ] Streamlit Cloud'da proje oluşturuldu
- [ ] Secrets (API Key'ler) eklendi
- [ ] Canlı URL test edildi

### Kalite Kontrol
- [ ] Türkçe metin girişi doğru çalışıyor
- [ ] Hata durumları kullanıcıya gösteriliyor
- [ ] Fallback (Gemini → Groq) test edildi
- [ ] Mobil görünüm kontrol edildi

---

## 💡 PRO İPUÇLARI

**Prompt Mühendisliği:**
- Her prompt'u tek bir göreve odakla
- Çıktı formatını kesin belirle (JSON, madde listesi vb.)
- "Tahmin etme, bilmiyorsan boş bırak" kuralını ekle

**Hata Yönetimi:**
- Gemini rate limit'e çarparsa Groq otomatik devreye girer
- Ağ hatalarında kullanıcıya anlaşılır mesaj göster
- LLM yanıtı boş gelirse default mesaj kullan

**Performance:**
- Streamlit'te `st.cache_resource` ile agent'ı önbelleğe al
- Uzun analizlerde `st.progress` ile ilerleme göster
- Timeout değerini 60 saniye olarak ayarla

---

*Bu döküman Nejdet TUT tarafından AI Agent Kişisel Finans Asistanı projesi için hazırlanmıştır.*
*Versiyon: 1.0 | Tarih: 2025*
