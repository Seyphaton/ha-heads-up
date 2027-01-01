// Heads Up panel: the messages of a summary, one card each with its own buttons (D-335).

export const STRINGS = {
  en: { title: "Summary", one: "1 message", many: "{n} messages", close: "Close", details: "Delivery details", dismiss: "Dismiss", ack: "Acknowledge", done: "Nothing left to do.", missing: "This summary is not available.", failed: "That did not work. The message may have ended.", private: "A personal message. Its text is not shown here.", state_dismissed: "Dismissed", state_acknowledged: "Acknowledged", state_resolved: "Resolved", state_gone: "No longer active" },
  de: { title: "Zusammenfassung", one: "1 Meldung", many: "{n} Meldungen", close: "Schließen", details: "Zustelldetails", dismiss: "Verwerfen", ack: "Bestätigen", done: "Nichts mehr zu tun.", missing: "Diese Zusammenfassung ist nicht verfügbar.", failed: "Das hat nicht geklappt. Die Meldung ist vielleicht beendet.", private: "Eine persönliche Nachricht. Ihr Text wird hier nicht gezeigt.", state_dismissed: "Verworfen", state_acknowledged: "Bestätigt", state_resolved: "Erledigt", state_gone: "Nicht mehr aktiv" },
  fr: { title: "Résumé", one: "1 message", many: "{n} messages", close: "Fermer", details: "Détails de livraison", dismiss: "Ignorer", ack: "Acquitter", done: "Plus rien à faire.", missing: "Ce résumé n'est pas disponible.", failed: "Cela n'a pas fonctionné. Le message est peut-être terminé.", private: "Un message personnel. Son texte n'est pas affiché ici.", state_dismissed: "Ignoré", state_acknowledged: "Acquitté", state_resolved: "Résolu", state_gone: "Plus actif" },
  es: { title: "Resumen", one: "1 mensaje", many: "{n} mensajes", close: "Cerrar", details: "Detalles de entrega", dismiss: "Descartar", ack: "Confirmar", done: "No queda nada por hacer.", missing: "Este resumen no está disponible.", failed: "No ha funcionado. Puede que el mensaje haya terminado.", private: "Un mensaje personal. Su texto no se muestra aquí.", state_dismissed: "Descartado", state_acknowledged: "Confirmado", state_resolved: "Resuelto", state_gone: "Ya no está activo" },
};

const COLORS = { critical: "var(--error-color, #db4437)", warning: "var(--warning-color, #ffa600)", success: "var(--success-color, #43a047)", info: "var(--info-color, #039be5)" };

// The buttons of one message, in the order of the popup: its own, Acknowledge, Dismiss.
export function buttonsFor(item) {
  const out = (item.actions || []).map((a) => ({ kind: "action", label: a.label, destructive: a.destructive, payload: { type: "heads_up/action", key: a.key, channel: "popup" } }));
  if (item.ack) out.push({ kind: "ack", payload: { type: "heads_up/acknowledge" } });
  if (item.dismissible) out.push({ kind: "dismiss", payload: { type: "heads_up/dismiss" } });
  return out;
}

export function colorOf(item) {
  const color = item.color || item.severity_color;
  return /^(#[0-9a-f]{3,8}|[a-z]+|var\(--[\w-]+\))$/i.test(color || "") ? color : COLORS[item.severity] || COLORS.info;
}

// The look follows Home Assistant's own dialogs and tile cards, on its theme variables.
const CSS = `
.hu-sheet.hu-cards { width: min(560px, calc(100% - 32px)); border: none; border-radius: var(--ha-dialog-border-radius, 24px); background: var(--card-background-color, #fff); font-family: var(--ha-font-family-body, Roboto, sans-serif); -webkit-font-smoothing: antialiased; }
.hu-cards .head { align-items: center; gap: 4px; padding: 12px 16px 8px 8px; border-bottom: none; background: var(--card-background-color, #fff); z-index: 1; }
.hu-cards .head h2 { font-size: var(--ha-font-size-xl, 20px); font-weight: 400; line-height: 28px; }
.hu-cards .head .count { font-size: var(--ha-font-size-s, 12px); line-height: 16px; color: var(--secondary-text-color); }
.hu-cards time { flex: none; align-self: flex-start; font-size: var(--ha-font-size-s, 12px); line-height: 20px; color: var(--secondary-text-color); }
.hu-cards .close { display: grid; place-items: center; color: var(--primary-text-color); --mdc-icon-size: 24px; }
.hu-cards .close:hover { background: var(--secondary-background-color, #e5e5e5); }
.hu-cards .list { display: flex; flex-direction: column; gap: 8px; padding: 4px 16px 8px; }
.hu-cards article { border: 1px solid var(--divider-color, #e0e0e0); border-radius: var(--ha-card-border-radius, 12px); padding: 12px; }
.hu-cards .top { display: flex; gap: 12px; align-items: center; }
.hu-cards .badge { flex: none; display: grid; place-items: center; width: 40px; height: 40px; border-radius: 50%; color: var(--c); background: color-mix(in srgb, var(--c) 20%, transparent); --mdc-icon-size: 24px; }
.hu-cards .names { min-width: 0; flex: 1; }
.hu-cards h3 { margin: 0; font-size: var(--ha-font-size-m, 14px); font-weight: 500; line-height: 20px; color: var(--primary-text-color); overflow-wrap: anywhere; }
.hu-cards .meta { font-size: var(--ha-font-size-s, 12px); line-height: 16px; color: var(--secondary-text-color); }
.hu-cards .msg { margin: 8px 0 0 52px; font-size: var(--ha-font-size-m, 14px); line-height: 20px; white-space: pre-wrap; overflow-wrap: anywhere; }
.hu-cards .image { display: block; width: calc(100% - 52px); max-height: 220px; margin: 12px 0 0 52px; object-fit: cover; border-radius: var(--ha-card-border-radius, 12px); }
.hu-cards progress { appearance: none; display: block; width: calc(100% - 52px); height: 4px; margin: 12px 0 0 52px; border: none; border-radius: 2px; overflow: hidden; background: var(--divider-color, #e0e0e0); }
.hu-cards progress::-webkit-progress-bar { background: var(--divider-color, #e0e0e0); }
.hu-cards progress::-webkit-progress-value { background: var(--c); }
.hu-cards progress::-moz-progress-bar { background: var(--c); }
.hu-cards .actions { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; margin-top: 12px; }
.hu-cards button.btn { min-height: 40px; padding: 0 12px; border: none; border-radius: 20px; background: transparent; color: var(--primary-color, #03a9f4); font: inherit; font-size: var(--ha-font-size-m, 14px); font-weight: 500; cursor: pointer; }
.hu-cards button.btn:hover { background: color-mix(in srgb, currentColor 8%, transparent); }
.hu-cards button.btn.tonal { background: color-mix(in srgb, currentColor 14%, transparent); }
.hu-cards button.btn.destructive { color: var(--error-color, #db4437); }
.hu-cards button:focus-visible { outline: 2px solid var(--primary-color, #03a9f4); outline-offset: 2px; }
.hu-cards article.handled { background: var(--secondary-background-color, #f5f5f5); border-color: transparent; }
.hu-cards article.handled .badge { color: var(--secondary-text-color); background: color-mix(in srgb, var(--secondary-text-color) 14%, transparent); }
.hu-cards article.handled h3, .hu-cards article.handled .msg { color: var(--secondary-text-color); }
.hu-cards .error { margin-top: 8px; font-size: var(--ha-font-size-s, 12px); color: var(--error-color, #db4437); }
.hu-cards .foot { display: flex; justify-content: center; padding: 0 16px 12px; }
.hu-cards .foot .btn { color: var(--secondary-text-color); }
.hu-cards .done { text-align: center; font-size: var(--ha-font-size-m, 14px); color: var(--secondary-text-color); padding: 8px 16px; }
@media (max-width: 480px) { .hu-sheet.hu-cards { width: 100%; border-radius: var(--ha-dialog-border-radius, 24px) var(--ha-dialog-border-radius, 24px) 0 0; } }
`;

const ICONS = { critical: "mdi:alert-octagon", warning: "mdi:alert", success: "mdi:check-circle", info: "mdi:information" };

function el(tag, props = {}, children = []) {
  const node = document.createElement(tag);
  Object.assign(node, props);
  node.append(...children);
  return node;
}

async function picture(hass, path) {
  if (!path.startsWith("/") || path.startsWith("//") || path.includes("authSig=")) return path;
  return (await hass.callWS({ type: "auth/sign_path", path, expires: 3600 })).path;
}

function card(item, { hass, failedId, s, t, clock, onAction }) {
  const buttons = buttonsFor(item);
  const node = el("article", { className: buttons.length ? "" : "handled" });
  node.style.setProperty("--c", colorOf(item));
  // Severity is a word and an icon, not only a color.
  const severity = item.severity_label || s.severity[item.severity] || item.severity;
  const state = item.state === "open" ? "" : t[`state_${item.state}`] || "";
  const names = el("div", { className: "names" }, [
    el("h3", { textContent: item.title || severity }),
    el("div", { className: "meta", textContent: [item.title ? severity : "", item.subtitle, state].filter(Boolean).join(" · ") }),
  ]);
  const badge = el("div", { className: "badge" }, [el("ha-icon", { icon: item.icon || ICONS[item.severity] || ICONS.info })]);
  const sent = el("time", { textContent: clock(item.sent_at) });
  if (item.sent_at) sent.dateTime = item.sent_at;
  node.append(el("div", { className: "top" }, [badge, names, sent]));
  node.append(el("div", { className: "msg", textContent: item.private ? t.private : item.message }));
  if (Number.isFinite(item.progress_value)) node.append(el("progress", { max: 100, value: item.progress_value }));
  if (item.image) {
    const img = el("img", { className: "image", alt: "" });
    img.addEventListener("error", () => img.remove());
    picture(hass, item.image).then((src) => (img.src = src), () => img.remove());
    node.append(img);
  }
  if (buttons.length) {
    const row = el("div", { className: "actions" });
    // Dismiss stays quiet and leads the row; what acts on the message is tinted and comes last.
    for (const button of [...buttons].sort((a, b) => (b.kind === "dismiss") - (a.kind === "dismiss"))) {
      const b = el("button", { type: "button", className: "btn", textContent: button.label || t[button.kind] });
      if (button.kind !== "dismiss") b.classList.add("tonal");
      if (button.destructive) b.classList.add("destructive");
      b.addEventListener("click", () => {
        b.disabled = true;
        onAction(item, button.payload);
      });
      row.append(b);
    }
    node.append(row);
  }
  if (failedId === item.id) node.append(el("div", { className: "error", role: "alert", textContent: t.failed }));
  return node;
}

// The same cards without the sheet around them, for the message list of a user (D-338).
export function list(items, options) {
  return el("div", { className: "hu-cards" }, [
    el("style", { textContent: CSS }),
    el("div", { className: "list" }, items.map((item) => card(item, options))),
  ]);
}

export function render(sheet, options) {
  const { items, t, sentAt, clock, onClose, onDetails } = options;
  sheet.classList.add("hu-cards");
  const close = el("button", { type: "button", className: "close" }, [el("ha-icon", { icon: "mdi:close" })]);
  close.setAttribute("aria-label", t.close);
  close.addEventListener("click", onClose);
  const count = items.length === 1 ? t.one : t.many.replace("{n}", items.length);
  const heading = el("div", {}, [
    el("h2", { id: "hu-sheet-title", textContent: t.title }),
    el("div", { className: "count", textContent: [count, clock(sentAt)].filter(Boolean).join(" · ") }),
  ]);
  const parts = [
    el("style", { textContent: CSS }),
    el("div", { className: "head" }, [close, heading]),
    el("div", { className: "list" }, items.map((item) => card(item, options))),
  ];
  if (!items.some((item) => buttonsFor(item).length)) parts.push(el("div", { className: "done", textContent: t.done }));
  if (onDetails) {
    const details = el("button", { type: "button", className: "btn", textContent: t.details });
    details.addEventListener("click", onDetails);
    parts.push(el("div", { className: "foot" }, [details]));
  }
  sheet.replaceChildren(...parts);
}
