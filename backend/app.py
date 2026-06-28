# -*- coding: utf-8 -*-
"""
AI Finans Asistanı - FastAPI Backend API sunucusu
Streamlit veya diğer istemcilerle konuşacak REST API uç noktalarını tanımlar.
"""

import sys
import os

try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except AttributeError:
    pass

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

# İmport yolunu çözümlüyoruz (hem doğrudan hem modül olarak çalıştırılabilmesi için)
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from backend.agent import FinanceAgent
except ImportError:
    from agent import FinanceAgent


# FastAPI Uygulaması Tanımı
app = FastAPI(
    title="AI Kişisel Finans & Harcama Asistanı API",
    description="Kullanıcı metinlerinden harcamaları ayıklayan, kategorize eden ve tasarruf önerileri sunan API.",
    version="1.0.0"
)

# CORS Ayarları (Geliştirme aşamasında Streamlit ve diğer istemcilerin bağlanabilmesi için)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic İstek ve Yanıt Şemaları
class AnalyzeRequest(BaseModel):
    user_input: str = Field(
        ...,
        min_length=10,
        description="Analiz edilecek finansal metin (harcamalar, faturalar, SMS'ler vb.)",
        examples=["Bu ay kira 7500 TL, market 2400 TL, Netflix aboneliği 139 TL ödedim. Sinema için ise 300 TL harcadım."]
    )

class AnalyzeResponse(BaseModel):
    status: str = Field(..., description="İşlem durumu (success veya error)")
    extracted_expenses: str = Field(..., description="Ayıklanmış harcamalar listesi")
    categorized_expenses: str = Field(..., description="Kategorilerine göre listelenmiş harcamalar")
    analysis: str = Field(..., description="Harcama örüntüleri ve risk analizi")
    suggestions: str = Field(..., description="Özelleştirilmiş tasarruf önerileri")

class ErrorResponse(BaseModel):
    status: str = Field("error", description="Hata durumu")
    message: str = Field(..., description="Hatanın detay açıklaması")

# Global Ajan Nesnesi (Her istekte yeniden oluşturulmaması için önbellekte tutuyoruz)
finance_agent = FinanceAgent()

@app.post("/analyze", response_model=AnalyzeResponse, responses={500: {"model": ErrorResponse}})
async def analyze_expenses(request: AnalyzeRequest):
    """
    Kullanıcının gönderdiği finansal metni analiz eder.
    4 adımlı pipeline'ı çalıştırır ve ayıklanmış, kategorize edilmiş veri ile analiz ve önerileri döndürür.
    """
    print(f"[INFO] POST /analyze istegi alindi. Girdi: '{request.user_input[:50]}...'")
    
    result = finance_agent.analyze(request.user_input)
    
    if result.get("status") == "error":
        print(f"[HATA] Analiz basarisiz: {result.get('message')}")
        raise HTTPException(
            status_code=500,
            detail=result.get("message", "Analiz süreci tamamlanamadı.")
        )
        
    return AnalyzeResponse(
        status="success",
        extracted_expenses=result["extracted_expenses"],
        categorized_expenses=result["categorized_expenses"],
        analysis=result["analysis"],
        suggestions=result["suggestions"]
    )

@app.get("/health")
async def health_check():
    """
    API'nin çalışır durumda olup olmadığını kontrol eder.
    """
    # Gemini ve Groq durum kontrolü
    gemini_status = "active" if finance_agent.gemini_api_key else "inactive"
    groq_status = "active" if finance_agent.groq_api_key else "inactive"
    
    return {
        "status": "ok",
        "message": "Finans Asistanı API çalışıyor.",
        "services": {
            "gemini": gemini_status,
            "groq": groq_status
        }
    }

if __name__ == "__main__":
    # Uvicorn ile API'yi başlatıyoruz
    print("[INFO] API sunucusu uvicorn ile baslatiliyor...")
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
