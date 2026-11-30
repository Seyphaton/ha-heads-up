// Heads Up panel: the channels the user adds on the Channels page (D-301). Each is a config
// subentry mapped to one notify call, saved through the integration's own flow (D-119).

export const STRINGS = {
  en: {
    heading: "Your channels",
    intro: "A channel of your own sends a notify call: to one fixed destination, or to a destination for each person.",
    mode: "Who it reaches",
    modes: { fixed: "One fixed destination", person_target: "Each person's own entity or action", person_value: "One action, a value per person" },
    mode_hint: "Cannot be changed later.",
    own_each: "Each person's own entity or action",
    value_each: "a value per person",
    profile_hint: "Each person ticks this channel and enters their destination on the Recipients page.",
    person_placeholders: " With a destination per person also {person} and {person_id}.",
    test_person: "Test with",
    test_nobody: "Nobody has entered a destination for this channel.",
    col_channel: "Channel",
    col_target: "Sends to",
    none: "No channels of your own.",
    add: "Add channel",
    new_name: "New channel",
    name: "Name",
    id: "ID (optional)",
    id_hint: "Used in calls and cannot be changed later. Empty: made from the name.",
    in_call: "In a call",
    kind: "Send to",
    kinds: { entity: "Notify entity", service: "Notify action" },
    entity: "Notify entity",
    service: "Notify action",
    choose: "Choose",
    target: "Target (optional)",
    target_hint: "Passed to the action as target. Separate several with commas.",
    data: "Extra data (optional, JSON)",
    data_hint: "Passed to the action as data, for example {\"parse_mode\": \"html\"}.",
    title_template: "Title",
    title_hint: "Empty: the title of the message.",
    message_template: "Message",
    message_hint: "Empty: the text of the message.",
    placeholders: "Placeholders: {severity}, {title} (the title, or the message when there is none), {message}, {id}, {tag}.",
    quiet: "When Quiet hours says send quietly",
    quiet_options: { send: "Send", skip: "Skip" },
    per_minute: "Messages per minute (1 to 600)",
    per_minute_hint: "More are skipped. Critical messages are always sent.",
    limits: "No buttons, nothing is taken back when a message ends, and an update is not sent again.",
    test: "Send test",
    test_hint: "Sends one test message now, whatever the policies say. Save changes first.",
    test_sent: "The test was sent.",
    test_failed: "The test was not sent: {reason}.",
    missing: "The destination does not exist now.",
    invalid: "This channel cannot be used. Save it again.",
    used_by: "Used by {names}. Remove it from those policies first.",
    errors: {
      target_mode_unknown: "Choose who the channel reaches.",
      name_required: "Enter a name.",
      name_exists: "Another channel already has this name.",
      channel_id_invalid: "The ID has up to 40 lowercase letters, digits or _.",
      channel_id_exists: "Another channel already has this ID.",
      notify_entity_required: "Choose a notify entity.",
      notify_entity_not_found: "This notify entity does not exist.",
      notify_service_required: "Choose a notify action.",
      notify_service_unknown: "This notify action does not exist.",
      service_target_too_long: "At most 20 targets of up to 254 characters.",
      service_data_not_mapping: "The extra data must be a JSON object, like {\"key\": \"value\"}.",
      custom_template_too_long: "A title has at most 200 characters, a message at most 2000.",
      custom_template_placeholder: "A template uses a placeholder that does not exist.",
      per_minute_range: "Messages per minute is a whole number from 1 to 600.",
      flow_failed: "Could not save. Try again.",
    },
  },
  de: {
    heading: "Eigene Kanäle",
    intro: "Ein eigener Kanal sendet einen Notify-Aufruf: an ein festes Ziel oder an ein Ziel je Person.",
    mode: "Wen er erreicht",
    modes: { fixed: "Ein festes Ziel", person_target: "Eigene Entität oder Aktion je Person", person_value: "Eine Aktion, ein Wert je Person" },
    mode_hint: "Später nicht änderbar.",
    own_each: "Eigene Entität oder Aktion je Person",
    value_each: "ein Wert je Person",
    profile_hint: "Jede Person wählt diesen Kanal auf der Seite Empfänger aus und trägt ihr Ziel ein.",
    person_placeholders: " Bei einem Ziel je Person auch {person} und {person_id}.",
    test_person: "Testen mit",
    test_nobody: "Niemand hat ein Ziel für diesen Kanal eingetragen.",
    col_channel: "Kanal",
    col_target: "Sendet an",
    none: "Keine eigenen Kanäle.",
    add: "Kanal hinzufügen",
    new_name: "Neuer Kanal",
    name: "Name",
    id: "ID (optional)",
    id_hint: "Wird in Aufrufen verwendet und kann später nicht geändert werden. Leer: aus dem Namen gebildet.",
    in_call: "In einem Aufruf",
    kind: "Senden an",
    kinds: { entity: "Notify-Entität", service: "Notify-Aktion" },
    entity: "Notify-Entität",
    service: "Notify-Aktion",
    choose: "Wählen",
    target: "Ziel (optional)",
    target_hint: "Wird der Aktion als target übergeben. Mehrere mit Kommas trennen.",
    data: "Zusätzliche Daten (optional, JSON)",
    data_hint: "Wird der Aktion als data übergeben, zum Beispiel {\"parse_mode\": \"html\"}.",
    title_template: "Titel",
    title_hint: "Leer: der Titel der Meldung.",
    message_template: "Nachricht",
    message_hint: "Leer: der Text der Meldung.",
    placeholders: "Platzhalter: {severity}, {title} (der Titel, sonst die Nachricht), {message}, {id}, {tag}.",
    quiet: "Wenn die Ruhezeit leise senden verlangt",
    quiet_options: { send: "Senden", skip: "Überspringen" },
    per_minute: "Meldungen pro Minute (1 bis 600)",
    per_minute_hint: "Weitere werden übersprungen. Kritische Meldungen werden immer gesendet.",
    limits: "Keine Schaltflächen, nichts wird zurückgenommen, wenn eine Meldung endet, und eine Aktualisierung wird nicht erneut gesendet.",
    test: "Test senden",
    test_hint: "Sendet jetzt eine Testmeldung, unabhängig von den Richtlinien. Speichere Änderungen zuerst.",
    test_sent: "Der Test wurde gesendet.",
    test_failed: "Der Test wurde nicht gesendet: {reason}.",
    missing: "Das Ziel existiert gerade nicht.",
    invalid: "Dieser Kanal ist nicht nutzbar. Speichere ihn erneut.",
    used_by: "Verwendet von {names}. Entferne ihn zuerst aus diesen Richtlinien.",
    errors: {
      target_mode_unknown: "Wähle, wen der Kanal erreicht.",
      name_required: "Gib einen Namen ein.",
      name_exists: "Ein anderer Kanal hat diesen Namen bereits.",
      channel_id_invalid: "Die ID hat bis zu 40 Kleinbuchstaben, Ziffern oder _.",
      channel_id_exists: "Ein anderer Kanal hat diese ID bereits.",
      notify_entity_required: "Wähle eine Notify-Entität.",
      notify_entity_not_found: "Diese Notify-Entität gibt es nicht.",
      notify_service_required: "Wähle eine Notify-Aktion.",
      notify_service_unknown: "Diese Notify-Aktion gibt es nicht.",
      service_target_too_long: "Höchstens 20 Ziele mit je bis zu 254 Zeichen.",
      service_data_not_mapping: "Die zusätzlichen Daten müssen ein JSON-Objekt sein, etwa {\"key\": \"value\"}.",
      custom_template_too_long: "Ein Titel hat höchstens 200 Zeichen, eine Nachricht höchstens 2000.",
      custom_template_placeholder: "Eine Vorlage nutzt einen Platzhalter, den es nicht gibt.",
      per_minute_range: "Meldungen pro Minute ist eine ganze Zahl von 1 bis 600.",
      flow_failed: "Speichern fehlgeschlagen. Versuche es erneut.",
    },
  },
  fr: {
    heading: "Vos canaux",
    intro: "Un canal à vous envoie un appel notify : à une destination fixe ou à une destination par personne.",
    mode: "Qui il atteint",
    modes: { fixed: "Une destination fixe", person_target: "L'entité ou l'action de chaque personne", person_value: "Une action, une valeur par personne" },
    mode_hint: "Non modifiable ensuite.",
    own_each: "L'entité ou l'action de chaque personne",
    value_each: "une valeur par personne",
    profile_hint: "Chaque personne coche ce canal et saisit sa destination sur la page Destinataires.",
    person_placeholders: " Avec une destination par personne aussi {person} et {person_id}.",
    test_person: "Tester avec",
    test_nobody: "Personne n'a saisi de destination pour ce canal.",
    col_channel: "Canal",
    col_target: "Envoie à",
    none: "Aucun canal à vous.",
    add: "Ajouter un canal",
    new_name: "Nouveau canal",
    name: "Nom",
    id: "ID (facultatif)",
    id_hint: "Utilisé dans les appels et non modifiable ensuite. Vide : formé à partir du nom.",
    in_call: "Dans un appel",
    kind: "Envoyer à",
    kinds: { entity: "Entité de notification", service: "Action de notification" },
    entity: "Entité de notification",
    service: "Action de notification",
    choose: "Choisir",
    target: "Cible (facultatif)",
    target_hint: "Transmise à l'action comme target. Séparez-en plusieurs par des virgules.",
    data: "Données supplémentaires (facultatif, JSON)",
    data_hint: "Transmises à l'action comme data, par exemple {\"parse_mode\": \"html\"}.",
    title_template: "Titre",
    title_hint: "Vide : le titre du message.",
    message_template: "Message",
    message_hint: "Vide : le texte du message.",
    placeholders: "Variables : {severity}, {title} (le titre, sinon le message), {message}, {id}, {tag}.",
    quiet: "Quand les heures calmes demandent un envoi discret",
    quiet_options: { send: "Envoyer", skip: "Ignorer" },
    per_minute: "Messages par minute (1 à 600)",
    per_minute_hint: "Les suivants sont ignorés. Les messages critiques sont toujours envoyés.",
    limits: "Pas de boutons, rien n'est repris quand un message se termine, et une mise à jour n'est pas renvoyée.",
    test: "Envoyer un test",
    test_hint: "Envoie un message de test maintenant, quelles que soient les règles. Enregistrez d'abord.",
    test_sent: "Le test a été envoyé.",
    test_failed: "Le test n'a pas été envoyé : {reason}.",
    missing: "La destination n'existe pas pour le moment.",
    invalid: "Ce canal est inutilisable. Enregistrez-le de nouveau.",
    used_by: "Utilisé par {names}. Retirez-le d'abord de ces règles.",
    errors: {
      target_mode_unknown: "Choisissez qui le canal atteint.",
      name_required: "Saisissez un nom.",
      name_exists: "Un autre canal porte déjà ce nom.",
      channel_id_invalid: "L'ID compte au plus 40 minuscules, chiffres ou _.",
      channel_id_exists: "Un autre canal a déjà cet ID.",
      notify_entity_required: "Choisissez une entité de notification.",
      notify_entity_not_found: "Cette entité de notification n'existe pas.",
      notify_service_required: "Choisissez une action de notification.",
      notify_service_unknown: "Cette action de notification n'existe pas.",
      service_target_too_long: "Au plus 20 cibles de 254 caractères.",
      service_data_not_mapping: "Les données supplémentaires doivent être un objet JSON, comme {\"key\": \"value\"}.",
      custom_template_too_long: "Un titre a au plus 200 caractères, un message au plus 2000.",
      custom_template_placeholder: "Un modèle utilise une variable qui n'existe pas.",
      per_minute_range: "Messages par minute est un nombre entier de 1 à 600.",
      flow_failed: "Échec de l'enregistrement. Réessayez.",
    },
  },
  es: {
    heading: "Tus canales",
    intro: "Un canal propio envía una llamada notify: a un destino fijo o a un destino por persona.",
    mode: "A quién llega",
    modes: { fixed: "Un destino fijo", person_target: "La entidad o acción de cada persona", person_value: "Una acción, un valor por persona" },
    mode_hint: "No se puede cambiar después.",
    own_each: "La entidad o acción de cada persona",
    value_each: "un valor por persona",
    profile_hint: "Cada persona marca este canal y escribe su destino en la página Destinatarios.",
    person_placeholders: " Con un destino por persona también {person} y {person_id}.",
    test_person: "Probar con",
    test_nobody: "Nadie ha escrito un destino para este canal.",
    col_channel: "Canal",
    col_target: "Envía a",
    none: "No hay canales propios.",
    add: "Añadir canal",
    new_name: "Canal nuevo",
    name: "Nombre",
    id: "ID (opcional)",
    id_hint: "Se usa en las llamadas y no se puede cambiar después. Vacío: se forma a partir del nombre.",
    in_call: "En una llamada",
    kind: "Enviar a",
    kinds: { entity: "Entidad de notificación", service: "Acción de notificación" },
    entity: "Entidad de notificación",
    service: "Acción de notificación",
    choose: "Elegir",
    target: "Destino (opcional)",
    target_hint: "Se pasa a la acción como target. Separa varios con comas.",
    data: "Datos adicionales (opcional, JSON)",
    data_hint: "Se pasan a la acción como data, por ejemplo {\"parse_mode\": \"html\"}.",
    title_template: "Título",
    title_hint: "Vacío: el título del mensaje.",
    message_template: "Mensaje",
    message_hint: "Vacío: el texto del mensaje.",
    placeholders: "Marcadores: {severity}, {title} (el título, o el mensaje si no hay), {message}, {id}, {tag}.",
    quiet: "Cuando las horas de silencio piden enviar sin sonido",
    quiet_options: { send: "Enviar", skip: "Omitir" },
    per_minute: "Mensajes por minuto (1 a 600)",
    per_minute_hint: "Los demás se omiten. Los mensajes críticos se envían siempre.",
    limits: "Sin botones, nada se retira cuando un mensaje termina y una actualización no se vuelve a enviar.",
    test: "Enviar prueba",
    test_hint: "Envía ahora un mensaje de prueba, digan lo que digan las políticas. Guarda antes los cambios.",
    test_sent: "Se envió la prueba.",
    test_failed: "No se envió la prueba: {reason}.",
    missing: "El destino no existe ahora.",
    invalid: "Este canal no se puede usar. Guárdalo de nuevo.",
    used_by: "Usado por {names}. Quítalo antes de esas políticas.",
    errors: {
      target_mode_unknown: "Elige a quién llega el canal.",
      name_required: "Escribe un nombre.",
      name_exists: "Otro canal ya tiene este nombre.",
      channel_id_invalid: "El ID tiene hasta 40 letras minúsculas, cifras o _.",
      channel_id_exists: "Otro canal ya tiene este ID.",
      notify_entity_required: "Elige una entidad de notificación.",
      notify_entity_not_found: "Esta entidad de notificación no existe.",
      notify_service_required: "Elige una acción de notificación.",
      notify_service_unknown: "Esta acción de notificación no existe.",
      service_target_too_long: "Como máximo 20 destinos de 254 caracteres.",
      service_data_not_mapping: "Los datos adicionales deben ser un objeto JSON, como {\"key\": \"value\"}.",
      custom_template_too_long: "Un título tiene como máximo 200 caracteres y un mensaje 2000.",
      custom_template_placeholder: "Una plantilla usa un marcador que no existe.",
      per_minute_range: "Mensajes por minuto es un número entero de 1 a 600.",
      flow_failed: "No se pudo guardar. Inténtalo de nuevo.",
    },
  },
};

export const PLACEHOLDERS = ["severity", "title", "message", "id", "tag"];
export const PERSON_PLACEHOLDERS = ["person", "person_id"]; // a channel with a destination each
export const MODES = ["fixed", "person_target", "person_value"];
const PREFIX = "custom_";

export function fill(template, params) {
  return Object.entries(params).reduce((text, [key, value]) => text.replace(`{${key}}`, value ?? ""), template);
}

export function blankValues() {
  return { name: "", channel_id: "", target_mode: "fixed", target_kind: "entity", entity_id: "", service: "", target: "", data: "", title: "", message: "", quiet: "send", per_minute: 10 };
}

export function fromChannel(channel) {
  const data = channel.data || {};
  return {
    ...blankValues(),
    name: channel.name,
    channel_id: data.channel_id || "",
    target_mode: data.target_mode || "fixed",
    target_kind: data.target_kind || "entity",
    entity_id: data.entity_id || "",
    service: data.service || "",
    target: (data.service_target || []).join(", "),
    data: data.service_data ? JSON.stringify(data.service_data, null, 2) : "",
    title: data.title || "",
    message: data.message || "",
    quiet: data.quiet || "send",
    per_minute: data.per_minute ?? 10,
  };
}

// The extra data as an object; undefined when the field is empty, null when it is no JSON object.
export function parseData(text) {
  if (!String(text || "").trim()) return undefined;
  try {
    const value = JSON.parse(text);
    return value && typeof value === "object" && !Array.isArray(value) ? value : null;
  } catch (err) {
    return null;
  }
}

// What a channel of these values sends to: "entity", "service" or nothing of its own.
export function kindOf(values) {
  if (values.target_mode === "person_target") return "";
  return values.target_mode === "person_value" ? "service" : values.target_kind;
}

// Extra data goes to a notify action: the channel's, or a person's own one.
export function takesData(values) {
  return values.target_mode !== "fixed" || values.target_kind === "service";
}

// What goes to the channel flow: the fields of the chosen mode and kind, optional ones only
// when set. The mode is chosen when the channel is added.
export function toFlowData(values, isNew) {
  const data = { name: String(values.name).trim(), quiet: values.quiet, per_minute: Number(values.per_minute) };
  if (isNew && String(values.channel_id).trim()) data.channel_id = String(values.channel_id).trim();
  if (isNew) data.target_mode = values.target_mode;
  const kind = kindOf(values);
  if (kind) data.target_kind = kind;
  if (kind === "entity" && values.entity_id) data.entity_id = values.entity_id;
  if (kind === "service" && values.service) data.service = values.service;
  if (values.target_mode === "fixed" && kind === "service") {
    const targets = splitValues(values.target);
    if (targets.length) data.service_target = targets;
  }
  if (takesData(values)) {
    const extra = parseData(values.data);
    if (extra) data.service_data = extra;
  }
  for (const key of ["title", "message"]) if (String(values[key] || "").trim()) data[key] = String(values[key]).trim();
  return data;
}

export function splitValues(text) {
  return String(text || "").split(",").map((v) => v.trim()).filter(Boolean);
}

function templateProblem(text, limit, allowed) {
  const value = String(text || "");
  if (value.length > limit) return "custom_template_too_long";
  return [...value.matchAll(/\{(\w*)\}/g)].some((m) => !allowed.includes(m[1])) ? "custom_template_placeholder" : null;
}

// The problems the page can see before saving, as the error codes of the server.
export function validate(values, isNew) {
  const found = [];
  if (!String(values.name).trim()) found.push("name_required");
  const id = String(values.channel_id || "").trim();
  if (isNew && id && !/^custom_[a-z0-9_]{1,40}$/.test(id.startsWith(PREFIX) ? id : PREFIX + id)) found.push("channel_id_invalid");
  const kind = kindOf(values);
  if (kind === "entity" && !values.entity_id) found.push("notify_entity_required");
  if (kind === "service" && !values.service) found.push("notify_service_required");
  if (takesData(values) && parseData(values.data) === null) found.push("service_data_not_mapping");
  const allowed = values.target_mode === "fixed" ? PLACEHOLDERS : [...PLACEHOLDERS, ...PERSON_PLACEHOLDERS];
  for (const [key, limit] of [["title", 200], ["message", 2000]]) {
    const problem = templateProblem(values[key], limit, allowed);
    if (problem && !found.includes(problem)) found.push(problem);
  }
  const rate = Number(values.per_minute);
  if (!Number.isInteger(rate) || rate < 1 || rate > 600) found.push("per_minute_range");
  return found;
}

// The stored settings under the editor, without the ID that the call snippet shows.
export function storedYaml(channel) {
  const { channel_id: _id, ...data } = channel.data || {};
  return { name: channel.name, ...data };
}

// Where a channel sends, in words, for its row.
export function destinationText(channel, t) {
  if (channel.mode === "person_target") return t.own_each;
  if (channel.mode === "person_value") return `${channel.destination} · ${t.value_each}`;
  return channel.destination;
}

// The persons a channel per person can be tested with: those who entered a destination.
export function testPersons(channel, profiles) {
  return (profiles || []).filter((p) => (p.custom_targets || {})[channel.channel_id]).map((p) => ({ value: p.person, label: p.name }));
}

// The section of the Channels page. It keeps its own state and repaints only itself.
export function section(ctx) {
  const { t, s, ui, fmt } = ctx;
  const { el } = ui;
  const hass = () => ctx.hass();
  let data = null;
  let open = null; // a channel ID, "new" or nothing
  let values = null;
  let message = "";
  const root = el("div", { className: "ch-custom" });

  const problemText = (code) => t.errors[code] || code;
  const current = () => data.custom_channels.find((c) => c.channel_id === open);

  function toggle(id) {
    open = open === id ? null : id;
    message = "";
    const found = open && open !== "new" ? current() : null;
    values = open ? (found ? fromChannel(found) : blankValues()) : null;
    render();
  }

  async function load() {
    data = await hass().callWS({ type: "heads_up/panel_config" });
    render();
  }

  async function save(own) {
    const result = await ui.runFlow(hass(), data.entry_id, "channel", own?.subentry_id, toFlowData(values, !own));
    if (!result.ok) {
      message = Object.values(result.errors).map(problemText).join(" ");
      render();
      return;
    }
    open = null;
    values = null;
    message = "";
    await load();
  }

  async function remove(own) {
    if (own.used_by.length > 0 || !window.confirm(fill(s.common.delete_confirm, { name: own.name }))) return;
    await ui.removeSubentry(hass(), data.entry_id, own.subentry_id);
    open = null;
    values = null;
    await load();
  }

  function form(own) {
    const box = el("div", { className: "tl-grid" });
    const wide = (node) => el("div", { className: "tl-wide" }, [node]);
    const hint = (text) => el("div", { className: "hint tl-wide", textContent: text });
    const status = el("div", { className: "hint" });
    status.setAttribute("role", "status");
    status.setAttribute("aria-live", "polite");
    const saveButton = el("button", { type: "button", className: "primary", textContent: s.common.save });
    saveButton.addEventListener("click", () => save(own));
    const test = own ? el("button", { type: "button", textContent: t.test }) : null;
    const saved = own ? JSON.stringify(toFlowData(fromChannel(own), false)) : "";
    const paint = () => {
      const found = validate(values, !own);
      saveButton.disabled = found.length > 0;
      if (test) test.disabled = own.problem === "invalid" || JSON.stringify(toFlowData(values, false)) !== saved;
      status.className = found.length || message ? "hint problems" : "hint ok";
      status.textContent = found.length ? found.map(problemText).join(" ") : message || s.common.valid;
    };
    const set = (key) => (value) => {
      values[key] = value;
      message = "";
      paint();
    };
    const choose = (key, options) => ui.selectInput([{ value: "", label: t.choose }, ...options], values[key], set(key));

    box.append(ui.field(t.name, ui.textInput(values.name, set("name"))));
    if (!own) box.append(ui.field(t.id, ui.textInput(values.channel_id, set("channel_id"), { placeholder: "family_chat", spellcheck: false, autocapitalize: "off" }), t.id_hint));
    if (!own) box.append(ui.field(t.mode, ui.selectInput(MODES.map((k) => ({ value: k, label: t.modes[k] })), values.target_mode, (v) => { values.target_mode = v; message = ""; render(); }), t.mode_hint));
    if (values.target_mode !== "fixed") box.append(hint(t.profile_hint));
    if (values.target_mode === "fixed") box.append(ui.field(t.kind, ui.selectInput(["entity", "service"].map((k) => ({ value: k, label: t.kinds[k] })), values.target_kind, (v) => { values.target_kind = v; message = ""; render(); })));
    const kind = kindOf(values);
    if (kind === "entity") {
      const options = (data.choices.notify_entities || []).map((e) => ({ value: e.id, label: `${e.name} (${e.id})` }));
      if (values.entity_id && !options.some((o) => o.value === values.entity_id)) options.push({ value: values.entity_id, label: values.entity_id });
      box.append(ui.field(t.entity, choose("entity_id", options)));
    } else if (kind === "service") {
      const names = (data.choices.notify_services || []).filter((n) => n !== "send_message");
      if (values.service && !names.includes(values.service)) names.push(values.service);
      box.append(ui.field(t.service, choose("service", names.map((n) => ({ value: n, label: `notify.${n}` })))));
      if (values.target_mode === "fixed") box.append(wide(ui.field(t.target, ui.textInput(values.target, set("target"), { spellcheck: false, autocapitalize: "off" }), t.target_hint)));
    }
    if (takesData(values)) {
      const extra = el("textarea", { value: values.data, rows: 4, spellcheck: false });
      extra.addEventListener("input", () => set("data")(extra.value));
      box.append(wide(ui.field(t.data, extra, t.data_hint)));
    }
    box.append(wide(ui.field(t.title_template, ui.textInput(values.title, set("title")), t.title_hint)));
    const body = el("textarea", { value: values.message, rows: 3 });
    body.addEventListener("input", () => set("message")(body.value));
    box.append(wide(ui.field(t.message_template, body, t.message_hint)), hint(values.target_mode === "fixed" ? t.placeholders : t.placeholders + t.person_placeholders));
    box.append(ui.field(t.quiet, ui.selectInput(["send", "skip"].map((k) => ({ value: k, label: t.quiet_options[k] })), values.quiet, set("quiet"))));
    box.append(ui.field(t.per_minute, ui.numberInput(values.per_minute, (v) => set("per_minute")(Number.isNaN(v) ? "" : v), { min: 1, max: 600 }), t.per_minute_hint));
    box.append(hint(t.limits));

    const actions = el("div", { className: "tl-actions tl-wide" }, [saveButton]);
    const cancel = el("button", { type: "button", textContent: s.common.cancel });
    cancel.addEventListener("click", () => toggle(open));
    actions.append(cancel);
    if (own) {
      const result = el("div", { className: "hint tl-wide" });
      result.setAttribute("role", "status");
      const persons = testPersons(own, data.profiles);
      let person = persons[0]?.value;
      if (own.mode !== "fixed") {
        if (persons.length) box.append(ui.field(t.test_person, ui.selectInput(persons, person, (v) => { person = v; })));
        else box.append(hint(t.test_nobody));
      }
      test.addEventListener("click", async () => {
        if (own.mode !== "fixed" && !person) {
          result.className = "hint tl-wide problems";
          result.textContent = t.test_nobody;
          return;
        }
        result.textContent = "…";
        try {
          const sent = await hass().callWS({ type: "heads_up/channel_test", channel_id: own.channel_id, ...(person ? { person } : {}) });
          result.className = `hint tl-wide ${sent.result === "sent" ? "ok" : "problems"}`;
          result.textContent = sent.result === "sent" ? t.test_sent : fill(t.test_failed, { reason: fmt.reasonText(sent.reason, s) });
        } catch (err) {
          result.className = "hint tl-wide problems";
          result.textContent = fill(t.test_failed, { reason: (err && err.message) || String(err) });
        }
      });
      const del = el("button", { type: "button", textContent: s.common.delete, disabled: own.used_by.length > 0 });
      del.addEventListener("click", () => remove(own));
      actions.append(test, del);
      if (own.used_by.length) box.append(hint(fill(t.used_by, { names: own.used_by.join(", ") })));
      box.append(wide(status), actions, hint(t.test_hint), result);
      // The one place the whole ID is shown: how a call names this channel (D-315).
      box.append(wide(el("div", { className: "ch-sub", textContent: t.in_call })), wide(ui.yamlBlock(ui.toYaml({ channels: [own.channel_id] }), s.common)));
      box.append(wide(ui.yamlBlock(ui.toYaml(storedYaml(own)), s.common)));
    } else {
      box.append(wide(status), actions);
    }
    paint();
    return box;
  }

  function render() {
    root.replaceChildren(el("h2", { textContent: t.heading }), el("div", { className: "hint", textContent: t.intro }));
    const rows = [];
    const channels = [...data.custom_channels, ...(open === "new" ? [{ channel_id: "new", name: t.new_name }] : [])];
    for (const channel of channels) {
      const id = `hu-custom-${channel.channel_id}`;
      const isOpen = open === channel.channel_id;
      const isNew = channel.channel_id === "new";
      const note = channel.problem === "missing" ? t.missing : channel.problem === "invalid" ? t.invalid : "";
      const target = el("span", { textContent: [isNew ? "" : destinationText(channel, t), note].filter(Boolean).join(" · ") });
      const { item } = ui.tableRow({
        id,
        lead: [
          el("ha-icon", { icon: channel.problem ? "mdi:alert-outline" : "mdi:send-outline" }),
          el("span", { className: "tl-name", textContent: channel.name }),
        ],
        cells: [{ label: "", node: target }],
        open: isOpen,
        label: [channel.name, target.textContent].filter(Boolean).join(", "),
        onToggle: () => {
          toggle(channel.channel_id);
          root.querySelector(`[aria-controls="${id}"]`)?.focus();
        },
        body: isOpen ? el("div", {}, [form(isNew ? null : channel)]) : null,
      });
      rows.push(item);
    }
    if (rows.length) root.append(el("section", { className: "tl-list" }, [ui.tableHead([t.col_channel, t.col_target]), ...rows]));
    else root.append(el("div", { className: "hint", textContent: t.none }));
    if (open !== "new") {
      const add = el("button", { type: "button", textContent: t.add });
      add.addEventListener("click", () => toggle("new"));
      root.append(el("div", { className: "tl-actions" }, [add]));
    }
  }

  load().catch(() => root.replaceChildren(el("div", { textContent: "…" })));
  return root;
}
