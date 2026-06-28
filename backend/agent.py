# -*- coding: utf-8 -*-
"""
AI Finans Asistanı - Agent Controller
Gemini (Birincil) ve Groq (Fallback) API'lerini kullanarak çok adımlı analiz hattını yönetir.
"""

import os
import sys
from dotenv import load_dotenv
import google.generativeai as genai
from groq import Groq

# Windows konsol kodlama sorunlarını önlemek için stdout/stderr kodlamasını UTF-8 yapıyoruz
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except AttributeError:
    pass

# prompts.py importunu esnek hale getiriyoruz
try:
    from backend import prompts
except ImportError:
    import prompts

class FinanceAgent:
    """
    Kişisel finans analiz akışını yöneten Ajan Sınıfı.
    """
    def __init__(self, gemini_api_key: str = None, groq_api_key: str = None):
        """
        Agent ayarlarını yükler ve LLM istemcilerini yapılandırır.
        """
        load_dotenv()
        
        self.gemini_api_key = gemini_api_key or os.getenv("GEMINI_API_KEY")
        self.groq_api_key = groq_api_key or os.getenv("GROQ_API_KEY")
        
        # Gemini Kurulumu
        if self.gemini_api_key:
            try:
                genai.configure(api_key=self.gemini_api_key)
                self.gemini_model = genai.GenerativeModel(
                    model_name="gemini-1.5-flash",
                    system_instruction=prompts.SYSTEM_PROMPT
                )
                print("[OK] Gemini istemcisi basariyla kuruldu.")
            except Exception as e:
                self.gemini_model = None
                print(f"[Hata] Gemini kurulum hatasi: {str(e)}")
        else:
            self.gemini_model = None
            print("[UYARI] GEMINI_API_KEY bulunamadi. Gemini devre disi.")

        # Groq Kurulumu
        if self.groq_api_key:
            try:
                self.groq_client = Groq(api_key=self.groq_api_key)
                print("[OK] Groq istemcisi basariyla kuruldu.")
            except Exception as e:
                self.groq_client = None
                print(f"[Hata] Groq kurulum hatasi: {str(e)}")
        else:
            self.groq_client = None
            print("[UYARI] GROQ_API_KEY bulunamadi. Groq fallback devre disi.")


    def _call_llm(self, prompt: str) -> str:
        """
        Gemini ile LLM çağrısı yapar. Başarısız olursa Groq'a geçiş yapar (Fallback).
        """
        # 1. Gemini'yi Dene
        if self.gemini_model:
            try:
                response = self.gemini_model.generate_content(prompt)
                if response.text and response.text.strip():
                    return response.text.strip()
                else:
                    raise ValueError("Gemini bos bir yanit dondu.")
            except Exception as e:
                print(f"[UYARI] Gemini basarisiz, Groq'a geciliyor... Hata: {str(e)}")
        else:
            print("[UYARI] Gemini istemcisi yapilandirilmamis, dogrudan Groq deneniyor...")

        # 2. Gemini Başarısız Olduysa Groq Dene
        if self.groq_client:
            try:
                chat_completion = self.groq_client.chat.completions.create(
                    messages=[
                        {"role": "system", "content": prompts.SYSTEM_PROMPT},
                        {"role": "user", "content": prompt}
                    ],
                    model="llama-3.3-70b-versatile",
                    temperature=0.3
                )
                response_text = chat_completion.choices[0].message.content
                if response_text and response_text.strip():
                    return response_text.strip()
                else:
                    raise ValueError("Groq bos bir yanit dondu.")
            except Exception as e:
                raise Exception(f"[Hata] Her iki LLM de yanit vermedi. Son hata: {str(e)}")
        else:
            raise Exception("[Hata] Her iki LLM de devre disi veya yapilandirilmamis (API anahtarlari eksik).")

    def analyze(self, user_input: str) -> dict:
        """
        4 adımlı finansal analiz hattını (pipeline) sırayla çalıştırır.
        """
        print("\n=== AI FINANS AJANI ANALIZI BASLADI ===")
        print(f"Girdi Uzunlugu: {len(user_input)} karakter")
        
        try:
            # ADIM 1: Harcama Ayıklama
            print("[Adim 1] Harcama kalemleri ayiklaniyor...")
            extraction_prompt = prompts.get_extraction_prompt(user_input)
            extracted_expenses = self._call_llm(extraction_prompt)
            print("[OK] Adim 1 tamamlandi: Harcamalar ayiklandi.")
            print(f"Ayiklanan Harcamalar:\n{extracted_expenses}\n" + "-"*40)
            
            # ADIM 2: Kategorilere Ayırma
            print("[Adim 2] Harcamalar kategorize ediliyor...")
            categorization_prompt = prompts.get_categorization_prompt(extracted_expenses)
            categorized_expenses = self._call_llm(categorization_prompt)
            print("[OK] Adim 2 tamamlandi: Harcamalar kategorilere ayrildi.")
            print(f"Kategorize Edilen Veri:\n{categorized_expenses}\n" + "-"*40)
            
            # ADIM 3: Analiz
            print("[Adim 3] Harcama dagilimi ve risk analizi yapiliyor...")
            analysis_prompt = prompts.get_analysis_prompt(categorized_expenses)
            analysis_result = self._call_llm(analysis_prompt)
            print("[OK] Adim 3 tamamlandi: Risk ve oruntu analizi bitti.")
            print(f"Analiz Sonucu:\n{analysis_result}\n" + "-"*40)
            
            # ADIM 4: Öneriler
            print("[Adim 4] Tasarruf onerileri olusturuluyor...")
            suggestion_prompt = prompts.get_suggestion_prompt(analysis_result)
            suggestions = self._call_llm(suggestion_prompt)
            print("[OK] Adim 4 tamamlandi: Tasarruf onerileri hazirlandi.")
            print(f"Oneriler:\n{suggestions}\n" + "-"*40)
            
            print("=== ANALIZ BASARIYLA TAMAMLANDI ===\n")
            return {
                "extracted_expenses": extracted_expenses,
                "categorized_expenses": categorized_expenses,
                "analysis": analysis_result,
                "suggestions": suggestions,
                "status": "success"
            }
            
        except Exception as e:
            error_msg = str(e)
            print(f"[Hata] Analiz sirasinda hata olustu: {error_msg}")
            return {
                "status": "error",
                "message": error_msg
            }

if __name__ == "__main__":
    # Test çalıştırması
    print("Agent testi başlatılıyor...")
    agent = FinanceAgent()
    test_input = "Dün markete 450 TL verdim, metroya 30 TL bastım. Akşam sinema 120 TL tuttu. Aylık kira 8000 lira ödüyorum."
    res = agent.analyze(test_input)
    print("Sonuç:", res)
