import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import asyncio
import os
import urllib.request
import json

# Import our backend
from core.crawler.engine import BrowserEngine
from core.extractor.dom_analyzer import DOMAnalyzer
from core.analyzer.design_tokens import DesignTokenExtractor
from core.ai.factory import AIFactory
from core.exporter.json_builder import JSONExporter

class FrontendAnalyzerGUI:
    def __init__(self, root):
        self.load_env()
        self.root = root
        self.root.title("Frontend DNA Analyzer - AI Reconstructor")
        self.root.geometry("750x600")
        
        # Style definition
        style = ttk.Style()
        style.theme_use('clam')
        
        # Variables
        self.api_key_var = tk.StringVar(value=os.environ.get("OPENROUTER_API_KEY", ""))
        self.model_var = tk.StringVar(value=os.environ.get("OPENROUTER_MODEL", "z-ai/glm-4.5-air:free"))
        
        self.create_widgets()

    def load_env(self):
        if os.path.exists("config.txt"):
            with open("config.txt", "r", encoding="utf-8") as f:
                for line in f:
                    if "=" in line:
                        key, val = line.strip().split("=", 1)
                        os.environ[key] = val
        
    def create_widgets(self):
        # Notebook for Tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # ---- TAB 1: Ana Menü ----
        self.main_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.main_frame, text='Ana Menü')
        
        # URL Input
        url_frame = ttk.Frame(self.main_frame)
        url_frame.pack(fill='x', padx=15, pady=20)
        
        ttk.Label(url_frame, text="Web Sitesi URL:", font=('Segoe UI', 10, 'bold')).pack(side='left', padx=(0, 10))
        self.url_entry = ttk.Entry(url_frame, width=50, font=('Segoe UI', 10))
        self.url_entry.insert(0, "https://")
        self.url_entry.pack(side='left', fill='x', expand=True)
        
        # Start Button
        self.start_btn = ttk.Button(url_frame, text="▶ Analizi Başlat", command=self.start_analysis)
        self.start_btn.pack(side='left', padx=(10, 0))
        
        # Progress Log
        log_frame = ttk.Frame(self.main_frame)
        log_frame.pack(fill='both', expand=True, padx=15, pady=(0, 15))
        
        ttk.Label(log_frame, text="İlerleyiş (Terminal):", font=('Segoe UI', 10, 'bold')).pack(anchor='w')
        self.log_area = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD, height=20, bg='#1e1e1e', fg='#00ff00', font=('Consolas', 10))
        self.log_area.pack(fill='both', expand=True, pady=(5,0))
        self.log_area.insert(tk.END, "Sistem hazır. Lütfen bir URL girin ve Başlat'a tıklayın.\n\n")
        
        # ---- TAB 2: Ayarlar ----
        self.settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.settings_frame, text='⚙ Ayarlar (API & Model)')
        
        # API Key
        api_frame = ttk.Frame(self.settings_frame)
        api_frame.pack(fill='x', padx=20, pady=20)
        
        ttk.Label(api_frame, text="OpenRouter API Key:", font=('Segoe UI', 10, 'bold')).pack(anchor='w')
        self.api_entry = ttk.Entry(api_frame, textvariable=self.api_key_var, show="*", width=60, font=('Segoe UI', 10))
        self.api_entry.pack(fill='x', pady=(5, 0))
        
        # Model Selection
        model_frame = ttk.Frame(self.settings_frame)
        model_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Label(model_frame, text="Kullanılacak Yapay Zeka Modeli:", font=('Segoe UI', 10, 'bold')).pack(anchor='w')
        
        # Modelleri Dinamik Çek
        models = self.fetch_free_openrouter_models()
        self.model_combo = ttk.Combobox(model_frame, textvariable=self.model_var, values=models, state="readonly", width=50, font=('Segoe UI', 10))
        self.model_combo.pack(fill='x', pady=(5, 0))
        
        # Refresh Button
        ttk.Button(model_frame, text="🔄 Ücretsiz Modelleri Yenile", command=self.refresh_models).pack(anchor='w', pady=(5,0))
        
        # Save Button
        save_frame = ttk.Frame(self.settings_frame)
        save_frame.pack(fill='x', padx=20, pady=20)
        
        ttk.Button(save_frame, text="💾 Ayarları Kaydet", command=self.save_settings).pack(side='left')
        
    def fetch_free_openrouter_models(self):
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/models")
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode())
                free_models = []
                for model in data.get('data', []):
                    pricing = model.get('pricing', {})
                    # Eğer input ve output fiyatı tam "0" ise model ücretsizdir
                    if pricing.get('prompt') == "0" and pricing.get('completion') == "0":
                        free_models.append(model.get('id'))
                return sorted(free_models)
        except Exception as e:
            return [os.environ.get("OPENROUTER_MODEL", "qwen/qwen-2.5-72b-instruct:free")]

    def refresh_models(self):
        self.model_combo['values'] = ["Yükleniyor..."]
        self.root.update_idletasks()
        models = self.fetch_free_openrouter_models()
        self.model_combo['values'] = models
        if models:
            self.model_combo.set(models[0])
            self.model_var.set(models[0])
        messagebox.showinfo("Başarılı", f"OpenRouter API'den {len(models)} adet güncel ücretsiz model çekildi!")
        
    def log(self, message):
        # Tkinter arayüzünü arkaplan (thread) işlemlerinden güvenli şekilde güncellemek için
        self.root.after(0, self._safe_log, message)
        
    def _safe_log(self, message):
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        
    def _append_stream(self, token):
        self.log_area.insert(tk.END, token)
        self.log_area.see(tk.END)
        
    def save_settings(self):
        api_key = self.api_key_var.get().strip()
        model = self.model_var.get().strip()
        
        if not api_key:
            messagebox.showwarning("Uyarı", "Lütfen bir API Key girin.")
            return
            
        os.environ["OPENROUTER_API_KEY"] = api_key
        os.environ["OPENROUTER_MODEL"] = model
        
        with open("config.txt", "w", encoding="utf-8") as f:
            f.write(f"OPENROUTER_API_KEY={api_key}\n")
            f.write(f"OPENROUTER_MODEL={model}\n")
        
        messagebox.showinfo("Başarılı", f"Ayarlar kaydedildi ve sisteme entegre edildi!\n\nSeçilen Model: {model}")
        
    def start_analysis(self):
        url = self.url_entry.get().strip()
        if not url or url == "https://":
            messagebox.showwarning("Uyarı", "Lütfen analiz edilecek web sitesinin adresini girin.")
            return
            
        api_key = os.environ.get("OPENROUTER_API_KEY")
        if not api_key:
            messagebox.showerror("Hata", "Lütfen önce Ayarlar sekmesine girip OpenRouter API Key'inizi kaydedin.")
            return
            
        self.start_btn.config(state='disabled')
        self.log_area.delete(1.0, tk.END)
        self.log(f"--- Analiz Başlatılıyor: {url} ---\n")
        
        # Run async task in a thread so GUI doesn't freeze
        thread = threading.Thread(target=self.run_asyncio_loop, args=(url,))
        thread.daemon = True
        thread.start()
        
    def run_asyncio_loop(self, url):
        asyncio.run(self.perform_analysis(url))
        
    async def perform_analysis(self, url):
        try:
            self.log("[+] Browser motoru başlatılıyor...")
            browser_engine = BrowserEngine()
            
            self.log(f"[+] {url} adresine gidiliyor ve DOM yakalanıyor...")
            page_state = await browser_engine.capture_state(url)
            
            self.log("[+] HTML & CSS ayrıştırılıyor...")
            dom_analyzer = DOMAnalyzer(page_state)
            raw_data = await dom_analyzer.extract()
            
            self.log("[+] Tasarım sistemleri (Design Tokens) çıkarılıyor...")
            token_extractor = DesignTokenExtractor(raw_data)
            design_system = token_extractor.extract_tokens()
            
            model_name = os.environ.get("OPENROUTER_MODEL", "qwen/qwen-2.5-72b-instruct:free")
            self.log(f"[+] {model_name} ile Yapay Zeka Component Analizi başlatıldı...")
            self.log("    └─ Ücretsiz modeller yoğunlukta 1-5 dk arası sürebilir. Canlı yayın akışı başlatılıyor:\n")
            self.log("--------------------------------------------------")
            
            ai_provider = AIFactory.create("openrouter")
            
            def handle_chunk(token):
                self.root.after(0, self._append_stream, token)
                
            components = await ai_provider.classify_components(raw_data, chunk_callback=handle_chunk)
            
            self.log("\n--------------------------------------------------")
            if not components:
                self.log("\n[!] UYARI: Yapay zeka modeli analiz yapamadı veya API hatası verdi!")
                self.log("    └─ Model sunucuları yoğun olabilir veya 'HTML' yanıtını parse edemedi.")
                self.log("    └─ Lütfen Ayarlar sekmesinden modeli değiştirip tekrar deneyin.")
                return
            
            self.log(f"[+] {len(components)} adet component tespit edildi. JSON olarak kaydediliyor...")
            exporter = JSONExporter()
            await exporter.export(url, design_system, components)
            
            self.log("\n[✓] İŞLEM BAŞARIYLA TAMAMLANDI! Sonuçlar projenizdeki 'output' klasörüne kaydedildi.")
        except Exception as e:
            self.log(f"\n[X] SİSTEM HATASI OLUŞTU: {str(e)}")
        finally:
            self.root.after(0, lambda: self.start_btn.config(state='normal'))

if __name__ == "__main__":
    root = tk.Tk()
    app = FrontendAnalyzerGUI(root)
    root.mainloop()
