# -*- coding: utf-8 -*-
"""
Kişisel Finans AI Agent Prompt Şablonları
Bu dosya kişisel finans asistanının LLM adımlarında kullandığı tüm prompt şablonlarını içerir.
"""

# AI Ajanının temel rolü ve davranış kuralları
SYSTEM_PROMPT = (
    "Sen deneyimli bir kişisel finans danışmanısın. "
    "Kullanıcıların harcama alışkanlıklarını analiz eder, "
    "gereksiz giderleri tespit eder ve net, uygulanabilir tasarruf önerileri sunarsın. "
    "Cevapların açık, maddeli ve sade olmalıdır. Yanıtlarını Türkçe dilinde vermelisin."
)

def get_extraction_prompt(user_input: str) -> str:
    """
    Kullanıcının girdiği serbest metinden harcama kalemlerini ve tutarlarını ayıklamak için prompt üretir.
    """
    return f"""
Aşağıdaki kullanıcı metninden harcama kalemlerini ve tutarlarını ayıkla.

Kurallar:
1. Kesinlikle kendi kafandan tutar uydurma. Eğer metinde tutar belirtilmemişse "belirtilmemiş" yaz.
2. Para birimlerini standart hale getir. (Örn: 5000 lira, 5000 TL, 5000 ₺ -> 5000 TL formatına dönüştür).
3. "Yaklaşık", "civarında" gibi ifadeler varsa bunu belirt. (Örn: "yaklaşık 500 TL" -> "500 TL (yaklaşık)").
4. Aynı harcama kalemi birden fazla kez tekrarlanıyorsa ve tutarları aynıysa bunları birleştirerek listele.
5. Sadece ve sadece aşağıdaki formatta çıktı ver. Başka hiçbir açıklama, giriş veya sonuç yazısı ekleme:

Kalem: [Harcama Kalemi] | Tutar: [Değer veya "belirtilmemiş"]

Girdi Metni:
"{user_input}"
"""

def get_categorization_prompt(expense_list: str) -> str:
    """
    Ayıklanan harcama listesini kategorilere ayırmak için prompt üretir.
    """
    return f"""
Sana verilen harcama listesini aşağıdaki 6 kategoriden uygun olanlara ayır:
Kategoriler: kira, yemek, ulaşım, eğlence, abonelik, diğer

Kurallar:
1. Harcama listesindeki her bir kalemi en uygun tek bir kategoriye ata.
2. Çıktıyı tam olarak aşağıdaki formatta ver. Başka hiçbir şey yazma:

Kategori: [kategori adı]
- [kalem 1] | Tutar: [değer]
- [kalem 2] | Tutar: [değer]

Harcama Listesi:
{expense_list}
"""

def get_analysis_prompt(categorized_data: str) -> str:
    """
    Kategorize edilmiş harcamaları analiz etmek için prompt üretir.
    """
    return f"""
Aşağıdaki kategorize edilmiş harcama verilerini analiz et.

Analizde şunları içermelisin:
1. En yüksek harcama yapılan alanlar hangileridir?
2. Riskli, gereksiz veya tasarruf potansiyeli yüksek görünen harcama kalemleri nelerdir?
3. Kullanıcının genel harcama örüntüsü/alışkanlığı hakkında yorumun nedir?

Analizini net, anlaşılır ve maddeler halinde yaz.

Kategorize Edilmiş Veri:
{categorized_data}
"""

def get_suggestion_prompt(analysis_result: str) -> str:
    """
    Harcama analizine göre tasarruf önerileri üretmek için prompt üretir.
    """
    return f"""
Aşağıdaki finansal analiz sonucuna dayanarak kullanıcıya özel tasarruf önerileri üret.

Kurallar:
1. Öneriler son derece net, pratik ve maddeli olmalıdır.
2. Gerçekçi ve uygulanabilir öneriler sun.
3. En az 3, en fazla 7 öneri oluştur.
4. Her öneriyi neden sunduğunu kısaca açıkla (Analizdeki hangi bulguya dayandığını belirt).
5. Yanıtı dost canlısı ve motive edici bir dille yaz.

Analiz Sonucu:
{analysis_result}
"""
