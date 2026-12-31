// Heads Up panel: Message Log page (D-118): recent messages and the delivery trace of one.

export const STRINGS = {
  en: {
    filter_audience: "Messages sent to {name}: {n} of {total} in the log.",
    filter_none: "No message sent to {name} is in the log any more.",
    filter_text: "Search title, text or ID",
    filter_severity: "Severity",
    filter_any: "All",
    filter_source: "Source",
    source_rule: "Watch rule",
    source_call: "Action call",
    filter_state: "State",
    state_active: "Showing",
    state_ended: "Ended",
    state_acknowledged: "Acknowledged",
    filter_channel: "Channel",
    filter_from: "From",
    filter_to: "To",
    filter_clear: "Clear filters",
    filter_count: "{n} of {total} messages match.",
    filter_empty: "No message matches the filters.",
    show_all: "Show all",
    inactive: "inactive",
    tap_hint: "Select a message to see where it was delivered.",
    close: "Close",
    unknown_phone: "Unknown phone ({id})",
    deliveries_title: "Deliveries",
    purpose_title: "Not sent on purpose",
    purpose_note: "Left out because of your settings. They are not counted as missed.",
    title: "Message Log",
    recent: "Recent messages",
    recent_hint: "Kept across restarts; old entries are deleted after the time set in the history settings.",
    none: "No message yet.",
    active: "active",
    ended: "ended ({reason})",
    from_rule: "watch rule",
    trace: "Delivery trace",
    pick: "Choose a message to see its delivery trace.",
    time: "Time",
    channel: "Channel",
    recipient: "Recipient",
    result: "Result",
    timers: "Escalations and reminders",
    timer_escalation: "Escalation {policy}",
    timer_reminder: "Reminder {policy}",
    timer_deliver: "Delivery {policy}",
    timer_state_planned: "waiting, {when}",
    timer_state_sent: "done",
    timer_state_cleared: "stopped",
    timer_state_skipped: "skipped",
    ack: "Acknowledged by {names}",
    ack_count: "Acknowledged ({n})",
    held: "Held for a summary.",
    deliveries: "Deliveries now",
    no_entries: "No delivery was recorded for this message.",
    refresh: "Refresh",
    loading: "Loading…",
    load_failed: "The messages could not be loaded.",
    trace_failed: "The trace could not be loaded.",
    results: { sent: "sent", held: "held", skipped: "skipped", failed: "failed" },
  },
  de: {
    filter_audience: "Meldungen an {name}: {n} von {total} im Protokoll.",
    filter_none: "Keine Meldung an {name} ist mehr im Protokoll.",
    filter_text: "Titel, Text oder ID suchen",
    filter_severity: "Dringlichkeit",
    filter_any: "Alle",
    filter_source: "Herkunft",
    source_rule: "Überwachungsregel",
    source_call: "Aktionsaufruf",
    filter_state: "Zustand",
    state_active: "Wird angezeigt",
    state_ended: "Beendet",
    state_acknowledged: "Bestätigt",
    filter_channel: "Kanal",
    filter_from: "Von",
    filter_to: "Bis",
    filter_clear: "Filter zurücksetzen",
    filter_count: "{n} von {total} Meldungen passen.",
    filter_empty: "Keine Meldung passt zu den Filtern.",
    show_all: "Alle zeigen",
    inactive: "inaktiv",
    tap_hint: "Wähle eine Meldung, um zu sehen, wohin sie zugestellt wurde.",
    close: "Schließen",
    unknown_phone: "Unbekanntes Telefon ({id})",
    deliveries_title: "Zustellungen",
    purpose_title: "Absichtlich nicht gesendet",
    purpose_note: "Wegen deiner Einstellungen ausgelassen. Sie zählen nicht als verpasst.",
    title: "Meldungsprotokoll",
    recent: "Letzte Meldungen",
    recent_hint: "Bleibt über Neustarts erhalten; alte Einträge werden nach der in den Verlaufseinstellungen gewählten Zeit gelöscht.",
    none: "Noch keine Meldung.",
    active: "aktiv",
    ended: "beendet ({reason})",
    from_rule: "Überwachungsregel",
    trace: "Zustellprotokoll",
    pick: "Wähle eine Meldung, um ihr Zustellprotokoll zu sehen.",
    time: "Zeit",
    channel: "Kanal",
    recipient: "Empfänger",
    result: "Ergebnis",
    timers: "Eskalationen und Erinnerungen",
    timer_escalation: "Eskalation {policy}",
    timer_reminder: "Erinnerung {policy}",
    timer_deliver: "Zustellung {policy}",
    timer_state_planned: "wartet, {when}",
    timer_state_sent: "erledigt",
    timer_state_cleared: "gestoppt",
    timer_state_skipped: "übersprungen",
    ack: "Bestätigt von {names}",
    ack_count: "Bestätigt ({n})",
    held: "Für eine Zusammenfassung zurückgehalten.",
    deliveries: "Zustellungen jetzt",
    no_entries: "Für diese Meldung wurde keine Zustellung aufgezeichnet.",
    refresh: "Aktualisieren",
    loading: "Lädt…",
    load_failed: "Die Meldungen konnten nicht geladen werden.",
    trace_failed: "Das Protokoll konnte nicht geladen werden.",
    results: { sent: "gesendet", held: "zurückgehalten", skipped: "übersprungen", failed: "fehlgeschlagen" },
  },
  fr: {
    filter_audience: "Messages envoyés à {name} : {n} sur {total} dans le journal.",
    filter_none: "Aucun message envoyé à {name} n'est encore dans le journal.",
    filter_text: "Chercher titre, texte ou ID",
    filter_severity: "Gravité",
    filter_any: "Tous",
    filter_source: "Origine",
    source_rule: "Règle de surveillance",
    source_call: "Appel d'action",
    filter_state: "État",
    state_active: "Affiché",
    state_ended: "Terminé",
    state_acknowledged: "Acquitté",
    filter_channel: "Canal",
    filter_from: "Du",
    filter_to: "Au",
    filter_clear: "Effacer les filtres",
    filter_count: "{n} messages sur {total} correspondent.",
    filter_empty: "Aucun message ne correspond aux filtres.",
    show_all: "Tout afficher",
    inactive: "inactif",
    tap_hint: "Choisissez un message pour voir où il a été livré.",
    close: "Fermer",
    unknown_phone: "Téléphone inconnu ({id})",
    deliveries_title: "Livraisons",
    purpose_title: "Volontairement non envoyé",
    purpose_note: "Exclus selon vos réglages. Ils ne comptent pas comme manqués.",
    title: "Journal des messages",
    recent: "Messages récents",
    recent_hint: "Conservés après un redémarrage ; les anciennes entrées sont supprimées après la durée choisie dans les réglages de l'historique.",
    none: "Aucun message pour l'instant.",
    active: "actif",
    ended: "terminé ({reason})",
    from_rule: "règle de surveillance",
    trace: "Trace de livraison",
    pick: "Choisissez un message pour voir sa trace de livraison.",
    time: "Heure",
    channel: "Canal",
    recipient: "Destinataire",
    result: "Résultat",
    timers: "Escalades et rappels",
    timer_escalation: "Escalade {policy}",
    timer_reminder: "Rappel {policy}",
    timer_deliver: "Livraison {policy}",
    timer_state_planned: "en attente, {when}",
    timer_state_sent: "terminé",
    timer_state_cleared: "arrêté",
    timer_state_skipped: "ignoré",
    ack: "Confirmé par {names}",
    ack_count: "Confirmé ({n})",
    held: "Retenu pour un résumé.",
    deliveries: "Livraisons actuelles",
    no_entries: "Aucune livraison n'a été enregistrée pour ce message.",
    refresh: "Actualiser",
    loading: "Chargement…",
    load_failed: "Les messages n'ont pas pu être chargés.",
    trace_failed: "La trace n'a pas pu être chargée.",
    results: { sent: "envoyé", held: "retenu", skipped: "ignoré", failed: "échec" },
  },
  es: {
    filter_audience: "Mensajes enviados a {name}: {n} de {total} en el registro.",
    filter_none: "Ningún mensaje enviado a {name} sigue en el registro.",
    filter_text: "Buscar título, texto o ID",
    filter_severity: "Gravedad",
    filter_any: "Todos",
    filter_source: "Origen",
    source_rule: "Regla de vigilancia",
    source_call: "Llamada a la acción",
    filter_state: "Estado",
    state_active: "Mostrándose",
    state_ended: "Terminado",
    state_acknowledged: "Confirmado",
    filter_channel: "Canal",
    filter_from: "Desde",
    filter_to: "Hasta",
    filter_clear: "Quitar filtros",
    filter_count: "{n} de {total} mensajes coinciden.",
    filter_empty: "Ningún mensaje coincide con los filtros.",
    show_all: "Mostrar todo",
    inactive: "inactivo",
    tap_hint: "Elige un mensaje para ver dónde se entregó.",
    close: "Cerrar",
    unknown_phone: "Teléfono desconocido ({id})",
    deliveries_title: "Entregas",
    purpose_title: "No enviado a propósito",
    purpose_note: "Excluidos por tu configuración. No cuentan como no alcanzados.",
    title: "Registro de mensajes",
    recent: "Mensajes recientes",
    recent_hint: "Se conservan tras un reinicio; las entradas antiguas se borran pasado el tiempo elegido en los ajustes del historial.",
    none: "Aún no hay mensajes.",
    active: "activo",
    ended: "terminado ({reason})",
    from_rule: "regla de vigilancia",
    trace: "Traza de entrega",
    pick: "Elige un mensaje para ver su traza de entrega.",
    time: "Hora",
    channel: "Canal",
    recipient: "Destinatario",
    result: "Resultado",
    timers: "Escalados y recordatorios",
    timer_escalation: "Escalado {policy}",
    timer_reminder: "Recordatorio {policy}",
    timer_deliver: "Entrega {policy}",
    timer_state_planned: "esperando, {when}",
    timer_state_sent: "hecho",
    timer_state_cleared: "detenido",
    timer_state_skipped: "omitido",
    ack: "Confirmado por {names}",
    ack_count: "Confirmado ({n})",
    held: "Retenido para un resumen.",
    deliveries: "Entregas ahora",
    no_entries: "No se registró ninguna entrega para este mensaje.",
    refresh: "Actualizar",
    loading: "Cargando…",
    load_failed: "No se pudieron cargar los mensajes.",
    trace_failed: "No se pudo cargar la traza.",
    results: { sent: "enviado", held: "retenido", skipped: "omitido", failed: "falló" },
  },
};

const REFRESH_MS = 10000;

export function fill(template, params) {
  return Object.entries(params).reduce((text, [key, value]) => text.replace(`{${key}}`, value ?? ""), template);
}

// "2 sent, 1 skipped": the counts of the results of a message, in a fixed order.
export function resultsLine(results, t) {
  return ["sent", "held", "skipped", "failed"]
    .filter((key) => (results?.[key] ?? 0) > 0)
    .map((key) => `${results[key]} ${t.results[key]}`)
    .join(", ");
}

export function statusLabel(message, t, s, reasonText) {
  if (message.active) return t.active;
  const reason = reasonText(message.reason, s);
  // A watch rule whose condition is false is not active, but nothing ended: it has no reason.
  return reason ? fill(t.ended, { reason }) : t.inactive;
}


// "device:<id>" is a phone: show its name, or a short id when the device is gone. Anything else is
// labelled by the editors' shared label function (person, speaker, group).
export function recipientName(value, label, t) {
  if (!value) return "";
  if (!value.startsWith("device:")) return label(value);
  const id = value.slice(7);
  const name = label(id);
  return name === id ? fill(t.unknown_phone, { id: id.slice(0, 4) }) : name;
}

// The trace entries of one message (newest first) as groups: one per channel, result and reason
// within a minute, with the recipients listed once. Five skipped persons become one line.
export const DELIVERY_CHANNELS = ["banner", "push", "popup", "speak", "persistent", "mail", "inbox"];
// A channel of the user's own starts with `custom_` (D-301).
const deliveryChannel = (channel) => DELIVERY_CHANNELS.includes(channel) || String(channel).startsWith("custom_");

export function groupEntries(entries, label, t, windowMs = 60000) {
  const groups = [];
  for (const entry of entries) {
    const reason = entry.reason || "";
    const group = groups.find(
      (g) => g.channel === entry.channel && g.result === entry.result && g.reason === reason && (g.by ?? "") === (entry.by ?? "") && (g.timer?.policy ?? "") === (entry.timer?.policy ?? "") && Math.abs(Date.parse(g.time) - Date.parse(entry.time)) <= windowMs,
    );
    // Only a delivery channel has recipients worth naming; the other rows (acknowledged, timer)
    // carry internal ids.
    const who = deliveryChannel(entry.channel) ? recipientName(entry.recipient, label, t) : entry.channel === "" ? entry.who || "" : "";
    if (group) {
      if (who && !group.recipients.includes(who)) group.recipients.push(who);
    } else {
      // `by`: the policy that held, dropped or quieted it (DESIGN §25.8).
      groups.push({ channel: entry.channel, result: entry.result, reason, time: entry.time, recipients: who ? [who] : [], timer: entry.timer || null, by: entry.by || null });
    }
  }
  return groups;
}

function el(tag, props = {}, children = []) {
  const created = document.createElement(tag);
  Object.assign(created, props);
  for (const child of children) created.append(child);
  return created;
}

const CSS = `
.hu-messages section { background: var(--card-background-color); border: 1px solid var(--divider-color); border-radius: 12px; padding: 16px; margin-bottom: 16px; }
.hu-messages h2 { font-size: 16px; margin: 0 0 8px; }
.hu-messages .filter { display: flex; flex-wrap: wrap; gap: 8px 12px; align-items: center; margin: 10px 0 4px; padding: 8px 12px; border-radius: 8px; background: var(--secondary-background-color); font-size: 14px; }
.hu-messages .filter button { min-height: 36px; padding: 0 12px; border-radius: 8px; border: 1px solid var(--divider-color); background: transparent; color: var(--primary-text-color); font: inherit; cursor: pointer; }
.hu-messages .filters { display: flex; flex-wrap: wrap; gap: 8px 12px; margin: 10px 0 4px; }
.hu-messages .filters label { display: flex; flex-direction: column; gap: 2px; font-size: 13px; color: var(--secondary-text-color); }
.hu-messages .filters input, .hu-messages .filters select { min-height: 40px; padding: 0 8px; border-radius: 8px; border: 1px solid var(--divider-color); background: var(--card-background-color); color: var(--primary-text-color); font: inherit; }
.hu-messages .filters .text { flex: 1 1 220px; }
.hu-messages .filters .text input { width: 100%; box-sizing: border-box; }
.hu-messages ul { list-style: none; margin: 0; padding: 0; }
.hu-messages .msgs li { margin-top: 8px; }
.hu-messages button.row { display: flex; align-items: center; gap: 12px; width: 100%; text-align: left; min-height: 56px; padding: 10px 12px; border: 1px solid var(--divider-color); border-radius: 10px; background: var(--secondary-background-color, transparent); color: var(--primary-text-color); font: inherit; cursor: pointer; }
.hu-messages button.row:hover { border-color: var(--primary-color); }
.hu-messages button.row:active { background: var(--divider-color); }
.hu-messages button.row .main { flex: 1; min-width: 0; overflow-wrap: anywhere; }
.hu-messages button.row .chev { font-size: 24px; line-height: 1; color: var(--primary-color); }
.hu-messages button:focus-visible { outline: 3px solid var(--primary-color); outline-offset: 2px; }
.hu-messages .sub { color: var(--secondary-text-color); font-size: 13px; }
.hu-messages .sev { font-weight: 600; margin-right: 6px; }
.hu-messages .refresh { min-height: 40px; margin-top: 12px; padding: 0 14px; border-radius: 8px; border: 1px solid var(--divider-color); background: transparent; color: var(--primary-text-color); font: inherit; cursor: pointer; }
.hu-sheet { width: min(560px, calc(100% - 24px)); max-height: 85vh; padding: 0; border: 1px solid var(--divider-color); border-radius: 16px; background: var(--card-background-color); color: var(--primary-text-color); }
.hu-sheet::backdrop { background: rgba(0, 0, 0, 0.5); }
.hu-sheet .head { position: sticky; top: 0; display: flex; align-items: flex-start; gap: 8px; padding: 16px 8px 8px 16px; background: var(--card-background-color); border-bottom: 1px solid var(--divider-color); }
.hu-sheet .head h2 { flex: 1; margin: 0; font-size: 18px; overflow-wrap: anywhere; }
.hu-sheet .close { flex: none; width: 48px; height: 48px; border: none; border-radius: 24px; background: transparent; color: var(--primary-text-color); font-size: 24px; cursor: pointer; }
.hu-sheet .body { padding: 8px 16px 16px; }
.hu-sheet .text { white-space: pre-wrap; overflow-wrap: anywhere; }
.hu-sheet h3 { font-size: 14px; margin: 16px 0 4px; color: var(--secondary-text-color); }
.hu-sheet .group { padding: 10px 0; border-bottom: 1px solid var(--divider-color); overflow-wrap: anywhere; }
.hu-sheet .group .top { display: flex; flex-wrap: wrap; gap: 4px 8px; align-items: baseline; }
.hu-sheet .group .ch { font-weight: 600; }
.hu-sheet .sub { color: var(--secondary-text-color); font-size: 13px; }
@media (max-width: 480px) {
  /* A phone gets a sheet that sits at the bottom edge and fills the width. */
  .hu-sheet { width: 100%; max-width: 100%; margin: auto 0 0; border-radius: 16px 16px 0 0; max-height: 90vh; }
}
`;

// "Escalation Water", "Reminder Water", "Delivery Critical delivery"; any other type shows only the
// policy name instead of a wrong word.
export function timerName(row, t) {
  const text = { escalation: t.timer_escalation, reminder: t.timer_reminder, deliver: t.timer_deliver }[row.type];
  return text ? fill(text, { policy: row.policy }) : row.policy;
}

export const NO_FILTER = { text: "", severity: "", source: "", state: "", channel: "", from: "", to: "" };

export function hasFilter(filter) {
  return Object.values(filter).some(Boolean);
}

// The messages that match every filled filter (D-324). Dates are days in the browser's time zone.
export function filterMessages(list, filter) {
  const text = filter.text.trim().toLowerCase();
  const from = filter.from ? new Date(`${filter.from}T00:00:00`).getTime() : null;
  const to = filter.to ? new Date(`${filter.to}T23:59:59.999`).getTime() : null;
  return list.filter((m) => {
    if (text && ![m.title, m.message, m.id].some((v) => String(v ?? "").toLowerCase().includes(text))) return false;
    if (filter.severity && m.severity !== filter.severity) return false;
    if (filter.source === "rule" && m.source !== "rule") return false;
    if (filter.source === "call" && m.source === "rule") return false;
    if (filter.state === "active" && !m.active) return false;
    if (filter.state === "ended" && !m.ended) return false;
    if (filter.state === "acknowledged" && !(m.states || []).some((x) => x.state === "acknowledged")) return false;
    if (filter.channel && !(m.delivered_channels || []).includes(filter.channel)) return false;
    const created = Date.parse(m.created_at);
    if (from !== null && !(created >= from)) return false;
    if (to !== null && !(created <= to)) return false;
    return true;
  });
}

// The messages that were sent to an audience, by its key.
export function byAudience(list, key) {
  return list.filter((m) => (m.audiences || []).includes(key));
}

export function mount(container, ctx) {
  const { t, s, fmt, ui } = ctx;
  let hass = ctx.hass;
  let list = null;
  let selected = null;
  let trace = null;
  let choices = null;
  let timer = null;
  // Opened from an audience's details: only the messages sent to it (D-227).
  let audience = new URLSearchParams(globalThis.location?.search || "").get("audience");
  let audienceNames = {};
  const root = el("div", { className: "hu-messages" });
  const listHost = el("div");
  // The sheet lives outside the list, so the 10-second refresh never closes it.
  const sheet = el("dialog", { className: "hu-sheet" });
  sheet.setAttribute("aria-labelledby", "hu-sheet-title");
  root.append(el("style", { textContent: CSS }), el("h1", { textContent: t.title, style: "font-size:22px;margin:0 0 16px" }), listHost, sheet);
  container.append(root);
  const now = () => Date.now();
  const label = (value) => (choices && ui ? ui.recipientLabel(value, choices) : value);
  // The Overview's wording of status and reach, loaded from its module (D-250); until it is there
  // the list falls back to the older words.
  let story = null;
  const storyLine = (message) => {
    if (!story) return [fmt.timeAgo(message.created_at, now(), s), statusLabel(message, t, s, fmt.reasonText), resultsLine(message.results, t), message.source === "rule" ? t.from_rule : ""].filter(Boolean).join(" · ");
    const { ov, t: ot } = story;
    const states = message.states || [];
    const item = {
      state: message.ended ? "ended" : states.some((x) => x.state === "acknowledged") ? "acknowledged" : "active",
      snoozed: states.some((x) => x.state === "snoozed"),
      end_reason: message.reason,
      created_at: message.created_at,
      ended_at: message.ended,
    };
    const status = !message.active && !message.ended ? t.inactive : ov.statusOf(item, ot).label;
    const old = now() - Date.parse(message.created_at) >= 24 * 3600000;
    const time = old ? ov.clockText(message.created_at, now(), ctx.language) : fmt.timeAgo(message.created_at, now(), s);
    const channels = (message.delivered_channels || []).map((c) => fmt.channelName(c, s)).join(", ");
    return [status, time, channels, ov.reachText(message.reach, ot), message.source === "rule" ? t.from_rule : ""].filter(Boolean).join(" · ");
  };
  const when = (iso) => {
    const date = new Date(iso);
    const absolute = Number.isNaN(date.getTime()) ? "" : date.toLocaleString(ctx.language, { dateStyle: "short", timeStyle: "short" });
    return [fmt.timeAgo(iso, now(), s), absolute].filter(Boolean).join(" · ");
  };

  function closeSheet() {
    if (typeof sheet.close === "function") sheet.close();
    else sheet.removeAttribute("open");
    onClosed();
  }

  function onClosed() {
    selected = null;
    trace = null;
    if (messageFromUrl()) history.replaceState(null, "", location.pathname);
    if (list) renderList();
  }

  // A tap on a summary opens this page with the message to show, also while it is open.
  const messageFromUrl = () => new URLSearchParams(globalThis.location?.search || "").get("message");
  function openFromUrl() {
    const id = messageFromUrl();
    if (id && id !== selected) select(id);
  }
  sheet.addEventListener("close", onClosed);
  sheet.addEventListener("click", (event) => {
    if (event.target === sheet) closeSheet();
  });

  function traceBody() {
    const body = el("div", { className: "body" });
    if (!trace) return body.append(el("div", { className: "sub", textContent: t.loading })), body;
    if (trace.error) return body.append(el("div", { textContent: t.trace_failed })), body;
    const message = trace.message || {};
    const text = (value) => el("div", { className: "text", textContent: value });
    if (message.message && !message.members) body.append(text(message.message));
    if (trace.held) body.append(el("div", { className: "sub", textContent: t.held }));
    if (trace.acknowledged_count > 0) {
      const names = trace.acknowledged_by.join(", ");
      body.append(el("div", { textContent: names ? fill(t.ack, { names }) : fill(t.ack_count, { n: trace.acknowledged_count }) }));
    }
    if (story && trace.reach) {
      const reached = story.ov.reachText(trace.reach, story.t);
      if (reached) body.append(el("div", { textContent: reached }));
      const excluded = trace.reach.excluded || [];
      if (excluded.length) {
        body.append(el("h3", { textContent: t.purpose_title }), el("div", { className: "sub", textContent: t.purpose_note }));
        body.append(el("ul", {}, excluded.map((name) => el("li", { textContent: `${name}: ${fmt.reasonText(trace.reach.excluded_reasons?.[name], s)}`, style: "padding:2px 0" }))));
      }
    }
    body.append(el("h3", { textContent: t.deliveries_title }));
    if (trace.entries.length === 0) body.append(el("div", { className: "sub", textContent: t.no_entries }));
    // Oldest first, like the path on the Overview (the server sends the newest first).
    for (const group of groupEntries([...trace.entries].reverse(), label, t)) {
      // A reason code with no text (a timer's "escalated") says nothing a reader can use.
      const known = deliveryChannel(group.channel) || Boolean(s.reason[group.reason]);
      const reason = group.reason === "ok" || !known ? "" : fmt.reasonText(group.reason, s);
      const by = group.by ? ` (${(s.by_policy || "{policy}").replace("{policy}", group.by)})` : "";
      const outcome = [s.result[group.result] || group.result, reason].filter(Boolean).join(": ") + by;
      const heading = group.timer ? timerName(group.timer, t) : deliveryChannel(group.channel) ? fmt.channelName(group.channel, s) : "";
      body.append(
        el("div", { className: "group" }, [
          el("div", { className: "top" }, [...(heading ? [el("span", { className: "ch", textContent: heading })] : []), el("span", { className: heading ? "" : "ch", textContent: outcome })]),
          ...(group.recipients.length ? [el("div", { textContent: group.recipients.join(", ") })] : []),
          ...(fmt.reasonHint(group.reason, s) ? [el("div", { className: "sub", textContent: fmt.reasonHint(group.reason, s) })] : []),
          el("div", { className: "sub", textContent: when(group.time) }),
        ]),
      );
    }
    if (trace.timers.length > 0) {
      body.append(el("h3", { textContent: t.timers }));
      body.append(
        el(
          "ul",
          {},
          trace.timers.map((row) => {
            const state = fill(t[`timer_state_${row.state}`] || row.state, { when: row.due ? fmt.inTime(row.due, now(), s) : "" });
            return el("li", { textContent: `${timerName(row, t)}: ${state}`, style: "padding:4px 0" });
          }),
        ),
      );
    }
    return body;
  }

  // A summary opens as its messages, one card each; the delivery details are one button away.
  let items = null;
  let view = null; // summary.js, loaded on first use
  let details = false;
  let painted = "";

  const isSummary = () => Boolean(trace?.message?.members);

  async function loadItems() {
    const id = selected;
    view ||= await ctx.loadModule("summary.js");
    const result = await hass.callWS({ type: "heads_up/panel_summary", message_id: id });
    if (id === selected) items = result.items;
  }

  async function act(item, payload) {
    let failed = false;
    try {
      await hass.callWS({ ...payload, banner_id: item.id });
    } catch (err) {
      failed = true;
    }
    try {
      await loadItems();
    } catch (err) {
      // The next refresh reads them again.
    }
    painted = "";
    renderSheet(failed ? item.id : null);
  }

  // "20:00", with the date when it is not today, as the Overview writes it.
  function clock(iso) {
    if (!iso) return "";
    if (story) return story.ov.clockText(iso, now(), ctx.language);
    return new Date(iso).toLocaleString(ctx.language, { dateStyle: "short", timeStyle: "short" });
  }

  function renderSheet(failedId = null) {
    if (isSummary() && !details && items && view) {
      // Repaint only on a change, so the refresh does not move the focus or the scroll position.
      const key = JSON.stringify([selected, items, failedId]);
      if (key === painted) return;
      painted = key;
      view.render(sheet, {
        hass,
        items,
        sentAt: trace.message.created_at,
        clock,
        failedId,
        s,
        t: ctx.tableFor(view),
        fmt,
        onAction: act,
        onClose: closeSheet,
        onDetails: () => {
          details = true;
          renderSheet();
        },
      });
      return;
    }
    painted = "";
    sheet.classList.remove("hu-cards");
    const message = list?.find((m) => m.id === selected) || trace?.message || { id: selected, title: selected };
    const close = el("button", { type: "button", className: "close", textContent: "×" });
    close.setAttribute("aria-label", t.close);
    close.addEventListener("click", closeSheet);
    const head = el("div", { className: "head" }, [
      el("h2", { id: "hu-sheet-title" }, [el("span", { className: "sev", textContent: s.severity[message.severity] || "" }), document.createTextNode(fmt.messageTitle(message))]),
      close,
    ]);
    sheet.replaceChildren(head, traceBody());
  }

  // The filter bar and the list are built once, so the refresh does not take the focus from a
  // field that is being typed in; it only repaints the rows.
  let box = null;
  let filter = { ...NO_FILTER };
  let rowsHost = null;
  let channelSelect = null;
  let channelKey = "";

  function field(name, control, extra = "") {
    return el("label", { className: extra }, [document.createTextNode(name), control]);
  }

  function dropdown(options, value, onChange) {
    const node = el("select", {}, options.map(([v, text]) => el("option", { value: v, textContent: text })));
    node.value = value;
    node.addEventListener("change", () => onChange(node.value));
    return node;
  }

  function buildFilters() {
    const set = (key) => (value) => {
      filter = { ...filter, [key]: value };
      paintRows();
    };
    const any = ["", t.filter_any];
    const text = el("input", { type: "search", placeholder: t.filter_text });
    text.setAttribute("aria-label", t.filter_text);
    text.addEventListener("input", () => set("text")(text.value));
    channelSelect = el("select");
    channelSelect.addEventListener("change", () => set("channel")(channelSelect.value));
    const from = el("input", { type: "date" });
    from.addEventListener("change", () => set("from")(from.value));
    const to = el("input", { type: "date" });
    to.addEventListener("change", () => set("to")(to.value));
    const clear = el("button", { type: "button", textContent: t.filter_clear });
    clear.addEventListener("click", () => {
      filter = { ...NO_FILTER };
      text.value = from.value = to.value = "";
      for (const node of bar.querySelectorAll("select")) node.value = "";
      paintRows();
    });
    const bar = el("div", { className: "filters" }, [
      field(t.filter_text, text, "text"),
      field(t.filter_severity, dropdown([any, ...Object.keys(s.severity).map((k) => [k, s.severity[k]])], "", set("severity"))),
      field(t.filter_source, dropdown([any, ["rule", t.source_rule], ["call", t.source_call]], "", set("source"))),
      field(t.filter_state, dropdown([any, ["active", t.state_active], ["ended", t.state_ended], ["acknowledged", t.state_acknowledged]], "", set("state"))),
      field(t.filter_channel, channelSelect),
      field(t.filter_from, from),
      field(t.filter_to, to),
      el("div", { style: "align-self:flex-end" }, [clear]),
    ]);
    return bar;
  }

  // The channels that appear in the list, so the filter offers only those.
  function paintChannels() {
    const found = [...new Set(list.flatMap((m) => m.delivered_channels || []))].sort();
    const key = found.join("|");
    if (key === channelKey) return;
    channelKey = key;
    channelSelect.replaceChildren(el("option", { value: "", textContent: t.filter_any }), ...found.map((c) => el("option", { value: c, textContent: fmt.channelName(c, s) })));
    channelSelect.value = found.includes(filter.channel) ? filter.channel : "";
  }

  function renderList() {
    if (!box) {
      rowsHost = el("div");
      box = el("section", {}, [el("h2", { textContent: t.recent }), el("div", { className: "sub", textContent: t.tap_hint }), el("div", { className: "sub", textContent: t.recent_hint }), buildFilters(), rowsHost]);
      const refresh = el("button", { type: "button", className: "refresh", textContent: t.refresh });
      refresh.addEventListener("click", load);
      box.append(refresh);
      listHost.replaceChildren(box);
    }
    paintChannels();
    paintRows();
  }

  function paintRows() {
    const matching = filterMessages(list, filter);
    const shown = audience ? byAudience(matching, audience) : matching;
    const parts = [];
    if (audience) {
      const name = audienceNames[audience] || audience;
      const all = el("button", { type: "button", textContent: t.show_all });
      all.addEventListener("click", () => {
        audience = null;
        history.replaceState(null, "", location.pathname);
        renderList();
      });
      const text = shown.length ? fill(t.filter_audience, { name, n: shown.length, total: list.length }) : fill(t.filter_none, { name });
      parts.push(el("div", { className: "filter" }, [el("span", { textContent: text }), all]));
    }
    if (hasFilter(filter) && list.length) {
      parts.push(el("div", { className: "sub", textContent: matching.length ? fill(t.filter_count, { n: matching.length, total: list.length }) : t.filter_empty }));
    }
    const ul = el("ul", { className: "msgs" });
    if (list.length === 0) ul.append(el("li", { className: "sub", textContent: t.none }));
    for (const message of shown) {
      const row = el("button", { type: "button", className: "row" });
      row.setAttribute("aria-haspopup", "dialog");
      row.append(
        el("span", { className: "main" }, [
          el("span", { className: "sev", textContent: s.severity[message.severity] || message.severity }),
          el("span", { textContent: fmt.messageTitle(message) }),
          el("div", { className: "sub", textContent: storyLine(message) }),
        ]),
        el("span", { className: "chev", textContent: "›" }),
      );
      row.querySelector(".chev").setAttribute("aria-hidden", "true");
      row.addEventListener("click", () => select(message.id));
      ul.append(el("li", {}, [row]));
    }
    rowsHost.replaceChildren(...parts, ul);
  }

  async function select(id) {
    selected = id;
    trace = null;
    items = null;
    details = false;
    painted = "";
    renderSheet();
    if (!sheet.open) {
      if (typeof sheet.showModal === "function") sheet.showModal();
      else sheet.setAttribute("open", "");
    }
    await loadTrace();
  }

  async function loadTrace() {
    if (!selected) return;
    const id = selected;
    try {
      const result = await hass.callWS({ type: "heads_up/panel_trace", message_id: id });
      if (id === selected) trace = result;
      if (id === selected && isSummary()) await loadItems().catch(() => {});
    } catch (err) {
      if (id === selected) trace = { error: true };
    }
    if (id === selected) renderSheet();
  }

  async function load() {
    try {
      list = (await hass.callWS({ type: "heads_up/panel_messages" })).messages;
      renderList();
      if (selected) await loadTrace();
    } catch (err) {
      listHost.replaceChildren(el("div", { textContent: t.load_failed }));
    }
  }

  listHost.append(el("div", { textContent: t.loading }));
  ctx.loadModule("overview.js").then((ov) => {
    story = { ov, t: ctx.tableFor(ov) };
    if (list) renderList();
    if (selected) renderSheet();
  }, () => {});
  // Names for the recipients; without them the log shows the ids.
  hass.callWS({ type: "heads_up/panel_config" }).then((data) => {
    choices = data.choices;
    audienceNames = Object.fromEntries((data.audiences || []).map((x) => [x.key, x.name]));
    if (audience && list) renderList();
    if (selected) renderSheet();
  }, () => {});
  load();
  openFromUrl();
  globalThis.addEventListener?.("location-changed", openFromUrl);
  timer = setInterval(load, REFRESH_MS);
  return {
    setHass(value) {
      hass = value;
    },
    destroy() {
      clearInterval(timer);
      globalThis.removeEventListener?.("location-changed", openFromUrl);
      if (sheet.open && typeof sheet.close === "function") sheet.close();
      root.remove();
    },
  };
}
