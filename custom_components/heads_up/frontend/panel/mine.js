// The Heads Up panel of a user who is no administrator (D-338): their own messages, their open
// warnings and the activity counts. The server only sends what is theirs; nothing here configures
// or sends a test.

export const STRINGS = {
  en: { status: "Status", quiet: "No open warnings.", open_one: "1 open warning", open_many: "{n} open warnings", activity: "Activity of the household", notifications: "Notifications", critical: "Critical", failed: "Failed", escalations: "Escalations", week: "Week", month: "Month", year: "Year", day: "24 hours", none: "No messages yet.", loading: "Loading…", load_failed: "This could not be loaded.", open_summary: "Open the messages", all: "All messages" },
  de: { status: "Status", quiet: "Keine offenen Warnungen.", open_one: "1 offene Warnung", open_many: "{n} offene Warnungen", activity: "Aktivität im Haushalt", notifications: "Meldungen", critical: "Kritisch", failed: "Fehlgeschlagen", escalations: "Eskalationen", week: "Woche", month: "Monat", year: "Jahr", day: "24 Stunden", none: "Noch keine Meldungen.", loading: "Wird geladen…", load_failed: "Das konnte nicht geladen werden.", open_summary: "Meldungen öffnen", all: "Alle Meldungen" },
  fr: { status: "État", quiet: "Aucun avertissement ouvert.", open_one: "1 avertissement ouvert", open_many: "{n} avertissements ouverts", activity: "Activité du foyer", notifications: "Notifications", critical: "Critiques", failed: "Échecs", escalations: "Escalades", week: "Semaine", month: "Mois", year: "Année", day: "24 heures", none: "Aucun message pour l'instant.", loading: "Chargement…", load_failed: "Impossible de charger.", open_summary: "Ouvrir les messages", all: "Tous les messages" },
  es: { status: "Estado", quiet: "No hay avisos abiertos.", open_one: "1 aviso abierto", open_many: "{n} avisos abiertos", activity: "Actividad del hogar", notifications: "Notificaciones", critical: "Críticas", failed: "Fallidas", escalations: "Escaladas", week: "Semana", month: "Mes", year: "Año", day: "24 horas", none: "Todavía no hay mensajes.", loading: "Cargando…", load_failed: "No se ha podido cargar.", open_summary: "Abrir los mensajes", all: "Todos los mensajes" },
};

export const PERIODS = [["24h", "day"], ["week", "week"], ["month", "month"], ["year", "year"]];
export const NUMBERS = ["notifications", "critical", "failed", "escalations"];

export function summaryFromUrl(search) {
  return new URLSearchParams(search || "").get("message");
}

export function statusText(count, t) {
  if (!count) return t.quiet;
  return count === 1 ? t.open_one : t.open_many.replace("{n}", count);
}

const CSS = `
.hu-mine { display: flex; flex-direction: column; align-items: center; gap: 16px; }
.hu-mine > * { width: min(560px, 100%); box-sizing: border-box; }
.hu-mine .hu-cards .list { padding: 0; }
.hu-mine .box { background: var(--card-background-color); border: 1px solid var(--divider-color); border-radius: var(--ha-card-border-radius, 12px); padding: 16px; }
.hu-mine h2 { margin: 0 0 8px; font-size: 16px; font-weight: 500; }
.hu-mine .numbers { display: grid; grid-template-columns: repeat(auto-fit, minmax(110px, 1fr)); gap: 8px; }
.hu-mine .number strong { display: block; font-size: 28px; font-weight: 400; }
.hu-mine .number span { color: var(--secondary-text-color); font-size: 13px; }
.hu-mine select { min-height: 40px; margin-bottom: 8px; padding: 0 8px; border-radius: 8px; border: 1px solid var(--divider-color); background: var(--card-background-color); color: var(--primary-text-color); font: inherit; }
.hu-mine .hu-sheet.hu-cards { width: min(560px, 100%); border-radius: var(--ha-card-border-radius, 12px); }
.hu-mine .head { display: flex; }
.hu-mine .head h2 { margin: 0; }
.hu-mine .close { flex: none; width: 48px; height: 48px; border: none; border-radius: 24px; background: transparent; cursor: pointer; }
.hu-mine button:focus-visible { outline: 3px solid var(--primary-color); outline-offset: 2px; }
`;

const REFRESH_MS = 5000;

function el(tag, props = {}, children = []) {
  const node = document.createElement(tag);
  Object.assign(node, props);
  node.append(...children);
  return node;
}

export function mount(container, ctx) {
  let hass = ctx.hass;
  let view = null;
  let period = "week";
  let painted = "";
  let failedId = null;
  let token = 0;
  const host = el("div", { className: "hu-mine" });
  container.replaceChildren(el("style", { textContent: CSS }), host);
  const t = ctx.t;
  host.append(el("div", { textContent: t.loading }));

  async function act(item, payload) {
    failedId = null;
    try {
      await hass.callWS({ ...payload, banner_id: item.id });
    } catch (err) {
      failedId = item.id;
    }
    painted = "";
    await load();
  }

  async function load() {
    const mine = ++token;
    const summary = ctx.page === "messages" ? summaryFromUrl(location.search) : null;
    let data;
    try {
      view ||= await ctx.loadModule("summary.js");
      if (summary) data = await hass.callWS({ type: "heads_up/summary", message_id: summary });
      else if (ctx.page === "messages") data = await hass.callWS({ type: "heads_up/my_messages" });
      else data = await hass.callWS({ type: "heads_up/my_overview", period });
    } catch (err) {
      // A summary that is gone or not theirs falls back to the list. Otherwise keep what shows.
      if (summary && err?.code === "not_found") return ctx.navigate("messages");
      if (!painted) host.replaceChildren(el("div", { textContent: t.load_failed }));
      return;
    }
    if (mine !== token) return;
    const key = JSON.stringify([summary, period, data, failedId]);
    if (key === painted) return; // a repaint would move the focus and the scroll position
    painted = key;
    paint(summary, data);
  }

  function cards(items) {
    const words = ctx.tableFor(view);
    return view.list(items, { hass, t: words, s: ctx.s, failedId, clock, onAction: act });
  }

  function clock(iso) {
    const date = new Date(iso || "");
    return Number.isNaN(date.getTime()) ? "" : date.toLocaleString(ctx.language, { dateStyle: "short", timeStyle: "short" });
  }

  function paint(summary, data) {
    if (summary) {
      const sheet = el("div", { className: "hu-sheet" });
      view.render(sheet, {
        hass, items: data.items, sentAt: data.sent_at, clock, failedId, s: ctx.s, t: ctx.tableFor(view), onAction: act,
        onClose: () => ctx.navigate("messages"),
      });
      host.replaceChildren(sheet);
    } else if (ctx.page === "messages") {
      const parts = data.items.length ? [cards(data.items)] : [el("div", { className: "box", textContent: t.none })];
      // A summary opens as its messages, one card each.
      for (const item of data.items.filter((i) => i.summary)) {
        const button = el("button", { type: "button", className: "btn", textContent: t.open_summary });
        button.addEventListener("click", () => ctx.navigate("messages", { message: item.id }));
        const card = [...parts[0].querySelectorAll("article")][data.items.indexOf(item)];
        const row = card?.querySelector(".actions");
        if (row) row.append(button);
        else card?.append(el("div", { className: "actions" }, [button]));
      }
      host.replaceChildren(...parts);
    } else {
      const status = el("section", { className: "box" }, [el("h2", { textContent: t.status }), el("div", { textContent: statusText(data.status.count, t) })]);
      const select = el("select", {}, PERIODS.map(([value, name]) => el("option", { value, textContent: t[name] })));
      select.value = period;
      select.setAttribute("aria-label", t.activity);
      select.addEventListener("change", () => {
        period = select.value;
        load();
      });
      const numbers = NUMBERS.map((name) => el("div", { className: "number" }, [el("strong", { textContent: String(data.numbers[name]?.value ?? 0) }), el("span", { textContent: t[name] })]));
      const activity = el("section", { className: "box" }, [el("h2", { textContent: t.activity }), select, el("div", { className: "numbers" }, numbers)]);
      host.replaceChildren(status, ...(data.status.items.length ? [cards(data.status.items)] : []), activity);
    }
  }

  const changed = () => load();
  window.addEventListener("location-changed", changed);
  const timer = setInterval(() => document.visibilityState === "visible" && load(), REFRESH_MS);
  load();

  return {
    setHass(value) {
      hass = value;
    },
    destroy() {
      window.removeEventListener("location-changed", changed);
      clearInterval(timer);
    },
  };
}
