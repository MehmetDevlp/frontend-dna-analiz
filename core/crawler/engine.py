from playwright.async_api import async_playwright
from core.utils.logger import logger
import asyncio

class BrowserEngine:
    def __init__(self):
        self.browser = None
        self.context = None

    async def capture_state(self, url: str) -> dict:
        async with async_playwright() as p:
            self.browser = await p.chromium.launch(headless=True)
            self.context = await self.browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                device_scale_factor=2,
            )
            page = await self.context.new_page()
            
            logger.info(f"Loading {url}...")
            try:
                # 'networkidle' çok fazla tracker olan sitelerde timeout'a düşer.
                # Bu yüzden 'domcontentloaded' kullanıp biraz manuel bekletiyoruz.
                await page.goto(url, wait_until='domcontentloaded', timeout=60000)
                await page.wait_for_timeout(5000)  # JS ve API'lerin yüklenmesi için 5 saniye ek süre
            except Exception as e:
                logger.warning(f"Sayfa tam yüklenemedi veya timeout oldu, mevcut yapı ile devam ediliyor: {e}")
            
            # Auto scroll to trigger lazy loading
            try:
                await self._auto_scroll(page)
            except Exception as e:
                logger.warning(f"Auto-scroll sırasında hata: {e}")
            
            # Extract computed styles and outer HTML
            # Optimizasyon: Yalnızca anlamlı etiketleri veya ID/Class'a sahip olanları çekiyoruz
            extracted_data = await page.evaluate('''() => {
                // Sadece görsel veya yapısal anlamı olan elementleri filtrele
                const elements = document.querySelectorAll('div, section, header, footer, nav, article, a, button, h1, h2, h3, h4, p, span, img, svg');
                const data = [];
                let count = 0;
                
                elements.forEach(el => {
                    // Sayfa çok büyükse performansı korumak için max 1500 element sınırla
                    if (count > 1500) return;
                    
                    const rect = el.getBoundingClientRect();
                    // Görünmez elementleri atla
                    if (rect.width === 0 || rect.height === 0) return;
                    
                    const computed = window.getComputedStyle(el);
                    data.push({
                        tag: el.tagName,
                        classes: el.className,
                        rect: {
                            width: rect.width,
                            height: rect.height,
                            top: rect.top,
                            left: rect.left
                        },
                        computed_styles: {
                            color: computed.color,
                            backgroundColor: computed.backgroundColor,
                            fontFamily: computed.fontFamily,
                            fontSize: computed.fontSize,
                            display: computed.display,
                            flex: computed.flex,
                            margin: computed.margin,
                            padding: computed.padding,
                            borderRadius: computed.borderRadius,
                            boxShadow: computed.boxShadow
                        }
                    });
                    count++;
                });
                return {
                    html: document.documentElement.outerHTML,
                    elements: data
                };
            }''')
            
            await self.browser.close()
            return extracted_data

    async def _auto_scroll(self, page):
        # Optimizasyon: Sonsuz kaydırmayı engellemek için maksimum 15 adım sınırı eklendi
        await page.evaluate('''async () => {
            await new Promise((resolve) => {
                let totalHeight = 0;
                let distance = 500;
                let maxScrolls = 15; 
                let scrollCount = 0;
                
                let timer = setInterval(() => {
                    let scrollHeight = document.body.scrollHeight;
                    window.scrollBy(0, distance);
                    totalHeight += distance;
                    scrollCount++;
                    
                    if(totalHeight >= scrollHeight - window.innerHeight || scrollCount >= maxScrolls){
                        clearInterval(timer);
                        resolve();
                    }
                }, 150);
            });
        }''')
