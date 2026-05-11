# Frontend DNA Analyzer (AI-Supported Reverse Engineering Engine)

Bu framework, modern web sitelerinin "frontend DNA'sını" analiz etmek, görsel tasarım sistemlerini, component mimarilerini ve animasyon mantıklarını çözmek için tasarlanmış production-grade bir sistemdir.

## Özellikler

- **Async Browser Automation:** Playwright tabanlı gerçek browser ortamı, auto-scroll, tembel yüklenen(lazy) resimlerin tetiklenmesi.
- **Style & Token Extraction:** Computed CSS, inline style, renk/tipografi token çıkarma.
- **AI Component Classification:** LLM kullanarak (Gemini/OpenAI) DOM üzerinde akıllı component tespiti.
- **Visual Analysis:** OpenCV ile ekran görüntüsü, whitespace ve layout analizi (Skeleton mimarisi dahil).
- **Clean Architecture:** Modüler yapı, dependency injection (AIFactory) ve SOLID prensipleri.
- **CLI Desteği:** `click` ve `rich` tabanlı gelişmiş komut satırı arayüzü.

## Kurulum

1. Virtual environment oluşturun ve aktif edin:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```

2. Gereksinimleri yükleyin:
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

3. Çevre değişkenlerini ayarlayın (Örn: `.env` veya sistem değişkeni). Hangi modeli kullanacaksanız onun API anahtarını ekleyin:
   ```bash
   set GEMINI_API_KEY="sizin_gemini_api_anahtariniz"
   set QWEN_API_KEY="sizin_qwen_api_anahtariniz"
   set DEEPSEEK_API_KEY="sizin_deepseek_api_anahtariniz"
   set OPENROUTER_API_KEY="sizin_openrouter_api_anahtariniz"
   
   # OpenRouter için varsayılan olarak "z-ai/glm-4.5-air:free" modeli seçilidir.
   # Tercih edebileceğiniz diğer ücretsiz güçlü alternatifler:
   # 1. z-ai/glm-4.5-air:free (Varsayılan - Uzun context ve iyi analiz)
   # 2. nvidia/nemotron-4-340b-instruct:free (NVIDIA Nemotron - Yüksek parametre)
   # 3. minimax/minimax-m2.5:free (MiniMax - İyi performans)
   
   # Modeli değiştirmek isterseniz:
   set OPENROUTER_MODEL="z-ai/glm-4.5-air:free"
   
   # Ollama için API key gerekmez, doğrudan localhost'a bağlanır.
   ```

## Kullanım

### Web Sitesi Analizi
Belirtilen URL'yi ziyaret eder, computed CSS, bileşen hiyerarşisi ve design token'ları çıkartıp JSON formatında kaydeder. `--ai-provider` parametresi ile modeli seçebilirsiniz: `gemini`, `qwen`, `deepseek`, `openrouter`, `ollama` veya `mock`.

```bash
python main.py analyze https://example.com --format=json --ai-provider=qwen
```

### Proje Yapısı
- `core/crawler/`: Playwright web crawler motoru.
- `core/extractor/`: BeautifulSoup ve CSS parse mekanizmaları.
- `core/analyzer/`: Design token ve pattern çıkartma işlemleri.
- `core/ai/`: Gemini ve diğer modellerin entegrasyon fabrikası.
- `core/visual/`: OpenCV ve Pillow ekran görüntüsü analizcisi.
- `core/exporter/`: JSON, HTML vs. dışa aktarma modülü.
- `models/`: Pydantic veri şemaları.
