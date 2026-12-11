/**
 * Example lead receiver for the Yeremchuk Dental website (Cloudflare Worker).
 * Forwards every form submission to a Telegram chat.
 *
 * Deploy:
 *   1. Create a Telegram bot via @BotFather, get its token; add the bot to the clinic's chat
 *      and get the chat id.
 *   2. Create a Cloudflare Worker with this code. In Settings → Variables add secrets:
 *        TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, ALLOWED_ORIGIN (e.g. https://yeremchukdental.ua)
 *   3. Put the worker URL into src/assets/js/config.js → formEndpoint, rebuild (python3 build.py).
 */
const FORM_NAMES = {
  booking: "Запис на прийом", callback: "Зворотний дзвінок", review: "Новий відгук",
  question: "Питання лікарю", online: "Онлайн-консультація", vacancy: "Вакансія",
  specials: "Підписка на акції", "special-zsu20": "Акція −20% для військових",
};

export default {
  async fetch(request, env) {
    const cors = {
      "Access-Control-Allow-Origin": env.ALLOWED_ORIGIN || "*",
      "Access-Control-Allow-Methods": "POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
    };
    if (request.method === "OPTIONS") return new Response(null, { headers: cors });
    if (request.method !== "POST") return new Response("Method not allowed", { status: 405, headers: cors });

    let d;
    try { d = await request.json(); } catch { return new Response("Bad request", { status: 400, headers: cors }); }
    if (d.website) return new Response("{}", { headers: cors }); // honeypot: silently drop bots
    const phone = String(d.phone || "").replace(/[^\d+()\- ]/g, "").slice(0, 25);
    if (phone.replace(/\D/g, "").length < 10) return new Response("Invalid phone", { status: 422, headers: cors });

    const clean = (v) => String(v || "").replace(/[<>]/g, "").slice(0, 1500);
    const lines = [
      `🦷 <b>${FORM_NAMES[d.form] || "Заявка з сайту"}</b>`,
      `👤 ${clean(d.name)}`,
      `📞 ${phone}`,
      d.city && `📍 ${clean(d.city)}`,
      d.service && `🩺 ${clean(d.service)}`,
      d.comment && `💬 ${clean(d.comment)}`,
      d.source && `🔗 ${clean(d.source)} · ${clean(d.page)}`,
      d.utm_source && `📈 ${clean(d.utm_source)} / ${clean(d.utm_medium)} / ${clean(d.utm_campaign)}`,
    ].filter(Boolean);

    const r = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_TOKEN}/sendMessage`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chat_id: env.TELEGRAM_CHAT_ID, text: lines.join("\n"), parse_mode: "HTML" }),
    });
    return new Response(JSON.stringify({ ok: r.ok }), { status: r.ok ? 200 : 502, headers: { ...cors, "Content-Type": "application/json" } });
  },
};
