// Heads Up panel: the messages of a summary, one card each with its own buttons (D-333).

export const STRINGS = {
  en: { one: "1 message", many: "{n} messages", close: "Close", details: "Delivery details", dismiss: "Dismiss", ack: "Acknowledge", done: "Nothing left to do.", failed: "That did not work. The message may have ended.", private: "A personal message. Its text is not shown here.", state_dismissed: "Dismissed", state_acknowledged: "Acknowledged", state_resolved: "Resolved", state_gone: "No longer active" },
  de: { one: "1 Meldung", many: "{n} Meldungen", close: "Schließen", details: "Zustelldetails", dismiss: "Verwerfen", ack: "Bestätigen", done: "Nichts mehr zu tun.", failed: "Das hat nicht geklappt. Die Meldung ist vielleicht beendet.", private: "Eine persönliche Nachricht. Ihr Text wird hier nicht gezeigt.", state_dismissed: "Verworfen", state_acknowledged: "Bestätigt", state_resolved: "Erledigt", state_gone: "Nicht mehr aktiv" },
  fr: { one: "1 message", many: "{n} messages", close: "Fermer", details: "Détails de livraison", dismiss: "Ignorer", ack: "Acquitter", done: "Plus rien à faire.", failed: "Cela n'a pas fonctionné. Le message est peut-être terminé.", private: "Un message personnel. Son texte n'est pas affiché ici.", state_dismissed: "Ignoré", state_acknowledged: "Acquitté", state_resolved: "Résolu", state_gone: "Plus actif" },
  es: { one: "1 mensaje", many: "{n} mensajes", close: "Cerrar", details: "Detalles de entrega", dismiss: "Descartar", ack: "Confirmar", done: "No queda nada por hacer.", failed: "No ha funcionado. Puede que el mensaje haya terminado.", private: "Un mensaje personal. Su texto no se muestra aquí.", state_dismissed: "Descartado", state_acknowledged: "Confirmado", state_resolved: "Resuelto", state_gone: "Ya no está activo" },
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

const CSS = `
.hu-sheet.hu-cards { width: min(600px, calc(100% - 24px)); background: var(--primary-background-color, #fafafa); }
.hu-cards .head { background: var(--primary-background-color, #fafafa); border-bottom: none; }
.hu-cards .list { display: flex; flex-direction: column; gap: 12px; padding: 4px 16px 16px; }
.hu-cards article { background: var(--card-background-color); border-radius: 14px; border-left: 6px solid var(--c); padding: 14px 16px; box-shadow: 0 2px 8px rgba(0,0,0,.12); }
.hu-cards article.handled { opacity: .6; }
.hu-cards .sevline { display: flex; align-items: center; gap: 6px; font-size: 12px; font-weight: 600; text-transform: uppercase; color: var(--c); }
.hu-cards .sevline .state { margin-left: auto; color: var(--secondary-text-color); }
.hu-cards h3 { margin: 6px 0 2px; font-size: 17px; color: var(--primary-text-color); overflow-wrap: anywhere; }
.hu-cards .subtitle { color: var(--secondary-text-color); font-size: 14px; }
.hu-cards .msg { margin: 6px 0 0; white-space: pre-wrap; overflow-wrap: anywhere; line-height: 1.45; }
.hu-cards .image { display: block; width: 100%; max-height: 220px; object-fit: cover; border-radius: 8px; margin-top: 10px; }
.hu-cards progress { width: 100%; margin-top: 10px; accent-color: var(--c); }
.hu-cards .actions { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; margin-top: 12px; }
.hu-cards button.btn { min-height: 44px; padding: 0 18px; border-radius: 22px; border: 1px solid var(--divider-color); background: transparent; color: var(--primary-text-color); font: inherit; cursor: pointer; }
.hu-cards button.btn.main { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); border-color: transparent; }
.hu-cards button.btn.destructive { color: var(--error-color, #db4437); }
.hu-cards .error { color: var(--error-color, #db4437); margin-top: 8px; font-size: 14px; }
.hu-cards .foot { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 0 16px 16px; }
.hu-cards .done { text-align: center; color: var(--secondary-text-color); padding: 0 16px 8px; }
@media (max-width: 480px) { .hu-sheet.hu-cards { width: 100%; } }
`;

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

function card(item, { hass, failedId, s, t, onAction }) {
  const buttons = buttonsFor(item);
  const node = el("article", { className: buttons.length ? "" : "handled" });
  node.style.setProperty("--c", colorOf(item));
  const line = el("div", { className: "sevline" });
  if (item.icon) line.append(el("ha-icon", { icon: item.icon }));
  line.append(el("span", { textContent: item.severity_label || s.severity[item.severity] || item.severity }));
  if (item.state !== "open") line.append(el("span", { className: "state", textContent: t[`state_${item.state}`] || "" }));
  node.append(line);
  if (item.title) node.append(el("h3", { textContent: item.title }));
  if (item.subtitle) node.append(el("div", { className: "subtitle", textContent: item.subtitle }));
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
    for (const button of buttons) {
      const b = el("button", { type: "button", className: "btn", textContent: button.label || t[button.kind] });
      if (button.kind !== "action") b.classList.add("main");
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

export function render(sheet, options) {
  const { items, t, onClose, onDetails } = options;
  sheet.classList.add("hu-cards");
  const close = el("button", { type: "button", className: "close", textContent: "×" });
  close.setAttribute("aria-label", t.close);
  close.addEventListener("click", onClose);
  const title = items.length === 1 ? t.one : t.many.replace("{n}", items.length);
  const details = el("button", { type: "button", className: "btn", textContent: t.details });
  details.addEventListener("click", onDetails);
  const done = el("button", { type: "button", className: "btn", textContent: t.close });
  done.addEventListener("click", onClose);
  const parts = [
    el("style", { textContent: CSS }),
    el("div", { className: "head" }, [el("h2", { id: "hu-sheet-title", textContent: title }), close]),
    el("div", { className: "list" }, items.map((item) => card(item, options))),
  ];
  if (!items.some((item) => buttonsFor(item).length)) parts.push(el("div", { className: "done", textContent: t.done }));
  parts.push(el("div", { className: "foot" }, [details, done]));
  sheet.replaceChildren(...parts);
}
