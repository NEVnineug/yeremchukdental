# Yeremchuk Dental — сайт клініки

Новий сайт стоматології Yeremchuk Dental (Івано-Франківськ, Чернівці). Статичний, швидкий, без залежностей:
HTML генерується скриптом `build.py` із контенту в `src/content/*.json`, готовий сайт лежить у `docs/`
(можна публікувати на GitHub Pages, Cloudflare Pages, Netlify або будь-якому хостингу).

## Структура

| Шлях | Що це |
|---|---|
| `build.py` | генератор: шаблони всіх сторінок, SEO-розмітка (title, description, canonical, Open Graph, JSON-LD), sitemap.xml, robots.txt |
| `src/content/` | контент, перенесений з поточного сайту: прайси ІФ і Чернівців, послуги, лікарі, відгуки, питання, статті, роботи «до/після»; `categories.json` — структуровані блоки для 14 головних напрямів |
| `src/assets/css/main.css` | дизайн-система (кольори бренду, типографіка, компоненти) |
| `src/assets/js/main.js` | меню, модальні вікна, форми з валідацією й маскою телефону, слайдери, «до/після», відео, карти, пошук по послугах і прайсу |
| `src/assets/js/config.js` | **налаштування: куди надсилати заявки, ID Google Tag Manager** |
| `src/assets/brand/` | векторний логотип і знак |
| `src/static/` | фавікони, web-manifest |
| `tools/` | `extract.py` / `fetch_images.py` — перенесення контенту й зображень зі старого сайту; `check_links.py` — перевірка посилань; `lead-worker.js` — приклад прийому заявок у Telegram |
| `docs/` | зібраний сайт (не редагувати вручну) |

## Збірка

```bash
python3 build.py
```

```bash
python3 tools/check_links.py
```

Перегляд локально:

```bash
python3 -m http.server 8080 --directory docs
```

Посилання всередині сайту відносні, тому він працює і на домені, і в підпапці (наприклад, GitHub Pages проєкту).
Canonical-адреси та sitemap вказують на `https://yeremchukdental.ua`. URL сторінок збережено як на старому сайті — позиції в пошуку не втрачаються.

## Перед запуском — обов’язково

1. **Прийом заявок.** Зараз `formEndpoint` у `src/assets/js/config.js` порожній: форми показують «Дякуємо», але заявка нікуди не відправляється (у консолі буде попередження).
   Розгорніть `tools/lead-worker.js` (Cloudflare Worker → Telegram-бот, інструкція у файлі) або вкажіть будь-який свій endpoint, що приймає POST JSON, і перезберіть сайт.
   Поля заявки: `name, phone, city, service, comment, form, source, page, page_title, created, utm_*`.
2. **Аналітика.** Вкажіть `gtmId` (на старому сайті був `GTM-53PCR5RR`). Сайт надсилає в `dataLayer` події `generate_lead`, `modal_open`, `video_play`, `contact_click`.
3. Перевірте ціни: на сторінці онлайн-консультації старого сайту була вказана ціна 550 грн, а в прайсі — 750 грн; на новому сайті використано прайс (750 грн).

## Як оновлювати контент

Змініть потрібний JSON у `src/content/` (наприклад, ціну в `prices_if.json`) і запустіть `python3 build.py`.
Ціни «від …» на картках послуг автоматично беруться з прайсу (`categories.json → price_from`).
