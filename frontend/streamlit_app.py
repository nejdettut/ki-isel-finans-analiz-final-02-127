# -*- coding: utf-8 -*-
"""
AI Finans Asistanı - Streamlit Arayüzü
Kullanıcıların harcama verilerini girdiği ve görselleştirilmiş raporları incelediği premium arayüz.
"""

import streamlit as st
import requests
import sys
import os
from dotenv import load_dotenv

# Root dizinini import yoluna ekle (Direct Agent modunda FinanceAgent'ı yükleyebilmek için)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Ortam değişkenlerini yükle (yerel ortam için)
load_dotenv()

# Streamlit Cloud Secrets desteği (.env yoksa st.secrets'ten oku)
def get_secret(key: str, default: str = "") -> str:
    """Önce os.environ, sonra st.secrets, en son default değerini döner."""
    val = os.environ.get(key, "")
    if val:
        return val
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default

# Sayfa Yapılandırması (Geniş görünüm, başlık ve ikon)
st.set_page_config(
    page_title="AI Kişisel Finans Asistanı",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# PREMIUM AESTHETIC STYLE INJECTION (CSS & Fonts)
# ---------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

/* Global Font Değişimi */
html, body, [class*="css"] {
    font-family: 'Outfit', sans-serif;
}

/* Gradient Başlık Stili */
.main-title {
    background: linear-gradient(135deg, #00C6FF, #0072FF);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 700;
    font-size: 2.8rem;
    margin-bottom: 0.2rem;
    display: inline-block;
}

.sub-title {
    color: #8A99AD;
    font-size: 1.1rem;
    margin-bottom: 2rem;
    font-weight: 300;
}

/* Glassmorphism Kart Tasarımları */
.card {
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-radius: 16px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    padding: 1.5rem;
    margin-bottom: 1.2rem;
    box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.08);
    transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
}

.card:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 40px 0 rgba(0, 198, 255, 0.15);
    border: 1px solid rgba(0, 198, 255, 0.3);
}

/* Kategori Bazlı Kart Renkleri */
.category-card {
    border-left: 5px solid #00C6FF;
}
.category-title {
    font-size: 1.2rem;
    font-weight: 600;
    margin-bottom: 0.8rem;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* Sonuç Listeleri */
.expense-item {
    font-size: 0.95rem;
    padding: 0.4rem 0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}
.expense-item:last-child {
    border-bottom: none;
}

/* Bilgi ve Öneri Kutuları */
.analysis-box {
    background: rgba(13, 148, 136, 0.1);
    border-left: 4px solid #0d9488;
    border-radius: 8px;
    padding: 1rem;
    margin-bottom: 1rem;
}

.suggestion-box {
    background: rgba(245, 158, 11, 0.1);
    border-left: 4px solid #f59e0b;
    border-radius: 8px;
    padding: 1rem;
    margin-bottom: 1rem;
}

/* Animasyonlar */
@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}
.animated {
    animation: fadeInUp 0.5s ease-out forwards;
}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# SIDEBAR YAPILANDIRMASI
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("### 💰 AI Finans Asistanı")
    st.markdown("Harcama metinlerinizi yapay zeka ile analiz edip bütçe kontrolü sağlayın.")
    st.markdown("---")
    
    # Çalışma Modu Seçimi (Streamlit Cloud'da Serverless varsayılan)
    mode = st.radio(
        "Çalışma Modu",
        options=["Doğrudan Agent Modu (Serverless)", "Backend API Modu"],
        index=0,
        help="Doğrudan Agent Modu backend sunucusu olmadan LLM çağrısı yapar (Streamlit Cloud için idealdir). Backend API Modu ise FastAPI sunucusuna istek atar."
    )
    
    backend_url = "http://localhost:8000"
    gemini_key_input = ""
    groq_key_input = ""
    
    if mode == "Backend API Modu":
        backend_url = st.text_input("FastAPI Sunucu URL'si", value=get_secret("BACKEND_URL", "http://localhost:8000"))
    else:
        st.info("Doğrudan Agent Modu seçildi. API anahtarlarınızı aşağıya girebilirsiniz (girilmezse ortam değişkenlerinden / Streamlit Secrets'ten okunur).")
        gemini_key_input = st.text_input("Gemini API Key", type="password", value=get_secret("GEMINI_API_KEY"))
        groq_key_input = st.text_input("Groq API Key", type="password", value=get_secret("GROQ_API_KEY"))
        
    st.markdown("---")
    st.markdown("#### 📖 Nasıl Kullanılır?")
    st.markdown(
        "1. Harcama verilerinizi serbest metin olarak giriş alanına yazın.\n"
        "2. Fatura SMS'leri, alışveriş notları veya günlük harcamalarınızı ekleyebilirsiniz.\n"
        "3. **Analiz Et** butonuna tıklayarak AI raporunuzu oluşturun."
    )
    
    st.markdown("---")
    with st.expander("💡 Örnek Giriş Şablonları"):
        st.code(
            "Bu ay kira için ev sahibine 8500 TL gönderdim. "
            "Market alışverişi Migros'ta 2450 TL tuttu. "
            "Netflix aboneliğim 189 TL ve Spotify 85 TL çekildi. "
            "Arkadaşlarla kahve içtik 320 TL ödedim. "
            "Metrobüs kartıma 200 TL yükleme yaptım."
        )
        st.markdown("---")
        st.code(
            "Dün akşam yemeği dışarıda 850 TL. "
            "Elektrik faturası 620 TL, doğalgaz 1200 TL geldi. "
            "Spor salonu üyeliği için karttan 950 TL çekildi. "
            "Taksi ücreti 250 lira ödedim."
        )

# ---------------------------------------------------------
# API ÇAĞRISI VE DOĞRUDAN AGENT YÜKLEYİCİ
# ---------------------------------------------------------
def call_backend_api(user_input: str, url: str) -> dict:
    """FastAPI backend sunucusuna analiz isteği gönderir."""
    try:
        response = requests.post(
            f"{url.rstrip('/')}/analyze",
            json={"user_input": user_input},
            timeout=60
        )
        if response.status_code == 200:
            return response.json()
        else:
            try:
                err_detail = response.json().get("detail", response.text)
            except:
                err_detail = response.text
            return {"status": "error", "message": f"API Sunucu Hatası ({response.status_code}): {err_detail}"}
    except requests.exceptions.ConnectionError:
        return {
            "status": "error",
            "message": f"FastAPI sunucusuna bağlanılamadı ({url}). Lütfen backend sunucunuzun çalıştığından emin olun veya sol menüden 'Doğrudan Agent Modu'na geçin."
        }
    except Exception as e:
        return {"status": "error", "message": f"Bağlantı hatası: {str(e)}"}

def run_agent_locally(user_input: str, gemini_key: str, groq_key: str) -> dict:
    """Streamlit üzerinden doğrudan FinanceAgent sınıfını çalıştırır."""
    try:
        # FinanceAgent'ı yükle
        from backend.agent import FinanceAgent
        
        # Eğer formdan anahtarlar girildiyse onları kullan, yoksa .env'e güven
        g_key = gemini_key if gemini_key.strip() else None
        q_key = groq_key if groq_key.strip() else None
        
        agent = FinanceAgent(gemini_api_key=g_key, groq_api_key=q_key)
        return agent.analyze(user_input)
    except Exception as e:
        return {"status": "error", "message": f"Doğrudan Agent çalıştırılırken hata oluştu: {str(e)}"}

# ---------------------------------------------------------
# YARDIMCI GÖRSEL PARSER FONKSİYONLARI
# ---------------------------------------------------------
def parse_extraction(text: str):
    """Extraction çıktısını liste olarak ayrıştırır."""
    items = []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        if "Kalem:" in line and "Tutar:" in line:
            try:
                # Format: Kalem: [isim] | Tutar: [değer]
                parts = line.split("|")
                kalem = parts[0].replace("Kalem:", "").strip()
                tutar = parts[1].replace("Tutar:", "").strip()
                items.append((kalem, tutar))
            except:
                items.append((line, ""))
        else:
            items.append((line, ""))
    return items

def parse_categories(text: str):
    """Categorization çıktısını kategorilerine göre sözlük yapısına çevirir."""
    categories = {}
    current_category = None
    
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        if line.lower().startswith("kategori:"):
            # Örn: Kategori: yemek
            current_category = line.split(":", 1)[1].strip().lower()
            categories[current_category] = []
        elif line.startswith("-") and current_category:
            # Örn: - market | Tutar: 450 TL
            item = line[1:].strip()
            categories[current_category].append(item)
            
    return categories

# ---------------------------------------------------------
# ANA SAYFA ARAYÜZÜ
# ---------------------------------------------------------
# Başlık Bölümü
st.markdown('<div class="main-title">💰 AI Kişisel Finans & Harcama Asistanı</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Yapay zeka tabanlı finansal analiz, kategorizasyon ve akıllı tasarruf danışmanı.</div>', unsafe_allow_html=True)

# Girdi Bölümü
st.subheader("📝 Harcama Detaylarınızı Girin")
user_text = st.text_area(
    label="Harcama Metni",
    label_visibility="collapsed",
    placeholder="Örnek: Bu ay ev kirası olarak 9000 TL ödedim. Market harcamam 2500 TL tuttu. İnternet faturası 240 TL, Netflix ise 189 TL çekildi. Ek olarak ulaşıma 600 TL harcadım ve sinemaya gidip 250 TL verdim.",
    height=180
)

# Analiz Butonu
col_btn, _ = st.columns([1, 4])
with col_btn:
    analyze_clicked = st.button("🔍 Analiz Et", type="primary", use_container_width=True)

# İşlem Aşaması
if analyze_clicked:
    if not user_text or len(user_text.strip()) < 10:
        st.warning("Lütfen analizin sağlıklı olabilmesi için en az 10 karakterlik bir harcama metni girin.")
    else:
        with st.spinner("🤖 AI Ajanı finansal verilerinizi analiz ediyor, lütfen bekleyin..."):
            if mode == "Backend API Modu":
                result = call_backend_api(user_text, backend_url)
            else:
                result = run_agent_locally(user_text, gemini_key_input, groq_key_input)
                
        if result.get("status") == "error":
            st.error(result.get("message"))
        else:
            st.balloons()
            st.success("✅ Analiz başarıyla tamamlandı! Aşağıdaki sekmelerden detayları inceleyebilirsiniz.")
            
            # Sonuçları Session State'e kaydet (sekme geçişlerinde kaybolmaması için)
            st.session_state["analysis_results"] = result

# ---------------------------------------------------------
# SONUÇ GÖSTERİM BÖLÜMÜ
# ---------------------------------------------------------
if "analysis_results" in st.session_state:
    res = st.session_state["analysis_results"]
    
    # 4 Tab Yapısı
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Harcama Listesi", 
        "🗂️ Kategoriler", 
        "📈 AI Analizi", 
        "💡 Tasarruf Önerileri"
    ])
    
    # --- TAB 1: HARCAMA LİSTESİ ---
    with tab1:
        st.markdown('<div class="animated">', unsafe_allow_html=True)
        st.subheader("📋 Ayıklanan Harcama Kalemleri")
        
        extracted_text = res.get("extracted_expenses", "")
        parsed_items = parse_extraction(extracted_text)
        
        if parsed_items:
            col_list, col_raw = st.columns([2, 1])
            with col_list:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                # Tablo veya şık HTML listesi gösterimi
                html_list = ""
                for index, (item, value) in enumerate(parsed_items):
                    html_list += f"""
                    <div class="expense-item">
                        <strong>🏷️ {item}</strong> 
                        <span style="float: right; color: #00C6FF; font-weight: bold;">{value}</span>
                    </div>
                    """
                st.markdown(html_list, unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
            with col_raw:
                st.markdown('<div class="card">', unsafe_allow_html=True)
                st.markdown("<strong>Ham Çıktı:</strong>", unsafe_allow_html=True)
                st.text(extracted_text)
                st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("Harcama kalemi ayıklanamadı.")
        st.markdown('</div>', unsafe_allow_html=True)
        
    # --- TAB 2: KATEGORİLER ---
    with tab2:
        st.markdown('<div class="animated">', unsafe_allow_html=True)
        st.subheader("🗂️ Harcama Kategorizasyonu")
        
        categorized_text = res.get("categorized_expenses", "")
        parsed_cats = parse_categories(categorized_text)
        
        category_icons = {
            "kira": "🏠",
            "yemek": "🍔",
            "ulaşım": "🚗",
            "eğlence": "🎬",
            "abonelik": "📅",
            "diğer": "🛍️"
        }
        category_names = {
            "kira": "Kira & Konut",
            "yemek": "Yemek & Market",
            "ulaşım": "Ulaşım & Seyahat",
            "eğlence": "Eğlence & Kültür",
            "abonelik": "Abonelik & Hizmet",
            "diğer": "Diğer Harcamalar"
        }
        
        if parsed_cats:
            # 3 sütunlu grid yapısı
            cat_keys = list(category_names.keys())
            cols = st.columns(3)
            
            for idx, cat in enumerate(cat_keys):
                col_target = cols[idx % 3]
                with col_target:
                    items = parsed_cats.get(cat, [])
                    icon = category_icons.get(cat, "🛍️")
                    name = category_names.get(cat, cat.capitalize())
                    
                    st.markdown(f'<div class="card category-card" style="border-left: 5px solid #0072FF;">', unsafe_allow_html=True)
                    st.markdown(f'<div class="category-title">{icon} {name}</div>', unsafe_allow_html=True)
                    
                    if items:
                        html_items = ""
                        for it in items:
                            # Tutar ayıklama veya normal gösterme
                            html_items += f'<div class="expense-item">{it}</div>'
                        st.markdown(html_items, unsafe_allow_html=True)
                    else:
                        st.markdown('<div style="color: #636e72; font-style: italic;">Harcama yok</div>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.info("Kategorizasyon verisi işlenemedi. Ham çıktı:")
            st.code(categorized_text)
        st.markdown('</div>', unsafe_allow_html=True)
        
    # --- TAB 3: AI ANALİZİ ---
    with tab3:
        st.markdown('<div class="animated">', unsafe_allow_html=True)
        st.subheader("📈 Harcama Profili & Risk Analizi")
        analysis_text = res.get("analysis", "")
        
        st.markdown('<div class="card" style="border-left: 5px solid #0d9488;">', unsafe_allow_html=True)
        # Markdown içeriğini göster
        st.markdown(analysis_text)
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
    # --- TAB 4: TASARRUF ÖNERİLERİ ---
    with tab4:
        st.markdown('<div class="animated">', unsafe_allow_html=True)
        st.subheader("💡 Yapay Zeka Tasarruf Önerileri")
        suggestions_text = res.get("suggestions", "")
        
        st.markdown('<div class="card" style="border-left: 5px solid #f59e0b;">', unsafe_allow_html=True)
        # Markdown içeriğini göster
        st.markdown(suggestions_text)
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #8A99AD; font-size: 0.85rem; padding: 1rem 0;'>"
    "Bu uygulama <strong>Google Gemini (gemini-1.5-flash)</strong> ve yedek olarak "
    "<strong>Groq (llama-3.3-70b-versatile)</strong> altyapısını kullanmaktadır.<br>"
    "Kişisel Finans AI Agent Projesi v1.0 MVP | 2026"
    "</div>",
    unsafe_allow_html=True
)
