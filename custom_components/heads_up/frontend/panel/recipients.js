// Heads Up panel: Recipients page (D-119): profiles of persons and groups of speakers.

export const STRINGS = {
  en: {
    title: "Recipients",
    phones: "Phones",
    col_group: "Group",
    col_call: "In calls",
    col_speakers: "Speakers now",
    phones_none: "none",
    phones_usable: "{n} of {total}",
    phones_aria: "Phones: {text}",
    intro: "Who can receive what. A tick means the person accepts the channel and it can work. A mark means it is accepted but cannot work yet; point at it for the reason. Select a person to change devices, channels, the mail address and where the person is.",
    profiles: "People",
    groups: "Speaker groups",
    group_intro: "A group stands for its speakers. In calls it is written as the group name followed by (group).",
    device_detected: "detected",
    device_manual: "added",
    device_missing_service: "service not found",
    device_removed: "removed",
    no_devices: "No device: push is skipped for this person.",
    no_user: "No Home Assistant user: no popup.",
    primary: "Primary device",
    remove: "Remove this device",
    add_device: "Add a device",
    add_device_none: "Choose a device…",
    channels: "Accepted channels",
    enabled: "Receives notifications",
    enabled_hint: "Off: this person gets nothing on any channel, also not critical messages or messages that name them directly. Banners without a target stay visible on their dashboard. Devices and channels below are kept for when you switch it on again.",
    disabled: "disabled",
    channel_banner: "Banner",
    channel_push: "Push",
    channel_popup: "Popup",
    channel_mail: "Mail",
    channel_inbox: "Inbox",
    mail_address: "Mail address",
    mail_address_hint: "Where this person's mail goes. Mail also has to be switched on in the accepted channels. Without an address, mail to this person fails.",
    zone_home: "Home",
    location: "Where this person is",
    kind: "Type",
    kind_person: "Person",
    kind_screen: "Shared screen",
    kind_hint: "A shared screen is one several people look at. It is always in one zone and never counts as somebody at home. If a message reaches only screens through an audience, Fallback treats it as reaching nobody.",
    screen: "screen",
    screen_zone: "Where the screen stands",
    screen_zone_hint: "At home, Not home, audiences by zone and the Presence policy use this zone.",
    place_always: "Always here",
    place_never: "Never here",
    location_hint: "Without a choice below, Heads Up uses where Home Assistant says the person is: the zone of {person}. Choose Always here or Never here for an answer that does not change, or an input boolean or binary sensor where the location is not reliable; the person counts as in the zone while it is on. Used by At home, Not home, Last to leave, First home, audiences by zone and the Presence policy.",
    location_ha: "Home Assistant: {state}",
    now_in: "in the zone now",
    now_out: "not in the zone now",
    now_unknown: "unknown now",
    entity_now: "{entity} is {state} now.",
    person: "Person",
    ch_on: "accepted",
    ch_off: "not accepted",
    ch_warn_device: "no device",
    ch_warn_user: "no Home Assistant user",
    ch_warn_address: "no address",
    destinations: "Own channel destinations",
    destinations_hint: "Tick the channel under Accepted channels and enter where it reaches this person.",
    destination_value: "Passed to {action} as target. Separate several with commas.",
    destination_none: "None",
    ch_warn_destination: "no destination entered",
    members: "Speakers",
    areas: "Areas",
    new_group: "New group",
    call_name: "In calls: {name}",
    speakers_now: "{n} speakers reach it now",
    none_groups: "You have no speaker groups yet.",
    reset: "Reset to the detected devices",
  },
  de: {
    title: "Empfänger",
    phones: "Telefone",
    col_group: "Gruppe",
    col_call: "In Aufrufen",
    col_speakers: "Lautsprecher jetzt",
    phones_none: "keine",
    phones_usable: "{n} von {total}",
    phones_aria: "Telefone: {text}",
    intro: "Wer was erhalten kann. Ein Haken heißt: Die Person nimmt den Kanal an und er kann funktionieren. Ein Zeichen heißt: angenommen, aber noch nicht nutzbar; zeige darauf für den Grund. Wähle eine Person, um Geräte, Kanäle, die E-Mail-Adresse und den Aufenthaltsort zu ändern.",
    profiles: "Personen",
    groups: "Lautsprechergruppen",
    group_intro: "Eine Gruppe steht für ihre Lautsprecher. In Aufrufen wird sie als Gruppenname gefolgt von (group) geschrieben.",
    device_detected: "gefunden",
    device_manual: "hinzugefügt",
    device_missing_service: "Dienst nicht gefunden",
    device_removed: "entfernt",
    no_devices: "Kein Gerät: Push wird für diese Person übersprungen.",
    no_user: "Kein Home-Assistant-Benutzer: kein Popup.",
    primary: "Hauptgerät",
    remove: "Dieses Gerät entfernen",
    add_device: "Gerät hinzufügen",
    add_device_none: "Gerät wählen…",
    channels: "Angenommene Kanäle",
    enabled: "Erhält Benachrichtigungen",
    enabled_hint: "Aus: Diese Person erhält auf keinem Kanal etwas, auch keine kritischen Meldungen und auch nicht, wenn sie direkt genannt wird. Banner ohne Ziel bleiben auf ihrem Dashboard sichtbar. Geräte und Kanäle unten bleiben für das Wiedereinschalten erhalten.",
    disabled: "deaktiviert",
    channel_banner: "Banner",
    channel_push: "Push",
    channel_popup: "Popup",
    channel_mail: "E-Mail",
    channel_inbox: "Posteingang",
    mail_address: "E-Mail-Adresse",
    mail_address_hint: "Wohin die Mail dieser Person geht. E-Mail muss auch bei den angenommenen Kanälen aktiviert sein. Ohne Adresse scheitert Mail an diese Person.",
    zone_home: "Zuhause",
    location: "Wo diese Person ist",
    kind: "Typ",
    kind_person: "Person",
    kind_screen: "Gemeinsamer Bildschirm",
    kind_hint: "Ein gemeinsamer Bildschirm ist einer, auf den mehrere Personen schauen. Er ist immer in einer Zone und zählt nie als jemand zu Hause. Erreicht eine Meldung über eine Zielgruppe nur Bildschirme, gilt sie für Fallback als niemandem zugestellt.",
    screen: "Bildschirm",
    screen_zone: "Wo der Bildschirm steht",
    screen_zone_hint: "Zu Hause, Nicht zu Hause, Zielgruppen nach Zone und die Richtlinie Anwesenheit nutzen diese Zone.",
    place_always: "Immer hier",
    place_never: "Nie hier",
    location_hint: "Ohne Auswahl unten nutzt Heads Up, wo die Person laut Home Assistant ist: die Zone von {person}. Wähle Immer hier oder Nie hier für eine Antwort, die sich nicht ändert, oder einen Eingabe-Schalter oder binären Sensor, wo der Standort nicht zuverlässig ist; die Person gilt als in der Zone, solange er an ist. Gilt für At home, Not home, Last to leave, First home, Zielgruppen nach Zone und die Richtlinie Anwesenheit.",
    location_ha: "Home Assistant: {state}",
    now_in: "gerade in der Zone",
    now_out: "gerade nicht in der Zone",
    now_unknown: "gerade unbekannt",
    entity_now: "{entity} ist gerade {state}.",
    person: "Person",
    ch_on: "angenommen",
    ch_off: "nicht angenommen",
    ch_warn_device: "kein Gerät",
    ch_warn_user: "kein Home-Assistant-Benutzer",
    ch_warn_address: "keine Adresse",
    destinations: "Ziele eigener Kanäle",
    destinations_hint: "Wähle den Kanal unter den akzeptierten Kanälen aus und trage ein, wo er diese Person erreicht.",
    destination_value: "Wird {action} als target übergeben. Mehrere mit Kommas trennen.",
    destination_none: "Keines",
    ch_warn_destination: "kein Ziel eingetragen",
    members: "Lautsprecher",
    areas: "Bereiche",
    new_group: "Neue Gruppe",
    call_name: "In Aufrufen: {name}",
    speakers_now: "{n} Lautsprecher erreichen sie jetzt",
    none_groups: "Du hast noch keine Lautsprechergruppen.",
    reset: "Auf die gefundenen Geräte zurücksetzen",
  },
  fr: {
    title: "Destinataires",
    phones: "Téléphones",
    col_group: "Groupe",
    col_call: "Dans les appels",
    col_speakers: "Haut-parleurs maintenant",
    phones_none: "aucun",
    phones_usable: "{n} sur {total}",
    phones_aria: "Téléphones : {text}",
    intro: "Qui peut recevoir quoi. Une coche signifie que la personne accepte le canal et qu'il peut fonctionner. Un signe signifie accepté mais pas encore utilisable ; survolez-le pour la raison. Sélectionnez une personne pour changer appareils, canaux, adresse e-mail et lieu.",
    profiles: "Personnes",
    groups: "Groupes de haut-parleurs",
    group_intro: "Un groupe représente ses haut-parleurs. Dans les appels, il s'écrit avec le nom du groupe suivi de (group).",
    device_detected: "détecté",
    device_manual: "ajouté",
    device_missing_service: "service introuvable",
    device_removed: "retiré",
    no_devices: "Aucun appareil : le push est ignoré pour cette personne.",
    no_user: "Pas d'utilisateur Home Assistant : pas de fenêtre contextuelle.",
    primary: "Appareil principal",
    remove: "Retirer cet appareil",
    add_device: "Ajouter un appareil",
    add_device_none: "Choisir un appareil…",
    channels: "Canaux acceptés",
    enabled: "Reçoit les notifications",
    enabled_hint: "Désactivé : cette personne ne reçoit rien sur aucun canal, pas même les messages critiques ni quand elle est nommée directement. Les bannières sans cible restent visibles sur son tableau de bord. Les appareils et canaux ci-dessous sont conservés pour la réactivation.",
    disabled: "désactivé",
    channel_banner: "Bannière",
    channel_push: "Push",
    channel_popup: "Fenêtre",
    channel_mail: "Courriel",
    channel_inbox: "Boîte de réception",
    mail_address: "Adresse de courriel",
    mail_address_hint: "Où va le courriel de cette personne. Courriel doit aussi être activé dans les canaux acceptés. Sans adresse, le courriel à cette personne échoue.",
    zone_home: "Maison",
    location: "Où est cette personne",
    kind: "Type",
    kind_person: "Personne",
    kind_screen: "Écran partagé",
    kind_hint: "Un écran partagé est un écran que plusieurs personnes regardent. Il est toujours dans une zone et ne compte jamais comme quelqu'un à la maison. Si un message n'atteint que des écrans par une audience, la politique de repli considère qu'il n'a atteint personne.",
    screen: "écran",
    screen_zone: "Où se trouve l'écran",
    screen_zone_hint: "À la maison, Pas à la maison, les audiences par zone et la politique Présence utilisent cette zone.",
    place_always: "Toujours ici",
    place_never: "Jamais ici",
    location_hint: "Sans choix ci-dessous, Heads Up utilise l'endroit où Home Assistant situe la personne : la zone de {person}. Choisissez Toujours ici ou Jamais ici pour une réponse qui ne change pas, ou un interrupteur d'entrée ou un capteur binaire là où la position n'est pas fiable ; la personne compte comme dans la zone tant qu'il est allumé. Utilisé pour At home, Not home, Last to leave, First home, les audiences par zone et la politique Présence.",
    location_ha: "Home Assistant : {state}",
    now_in: "dans la zone en ce moment",
    now_out: "hors de la zone en ce moment",
    now_unknown: "inconnu en ce moment",
    entity_now: "{entity} est {state} en ce moment.",
    person: "Personne",
    ch_on: "accepté",
    ch_off: "non accepté",
    ch_warn_device: "aucun appareil",
    ch_warn_user: "aucun utilisateur Home Assistant",
    ch_warn_address: "aucune adresse",
    destinations: "Destinations de vos canaux",
    destinations_hint: "Cochez le canal parmi les canaux acceptés et saisissez où il atteint cette personne.",
    destination_value: "Transmise à {action} comme target. Séparez-en plusieurs par des virgules.",
    destination_none: "Aucune",
    ch_warn_destination: "aucune destination saisie",
    members: "Haut-parleurs",
    areas: "Zones",
    new_group: "Nouveau groupe",
    call_name: "Dans les appels : {name}",
    speakers_now: "{n} haut-parleurs l'atteignent maintenant",
    none_groups: "Vous n'avez pas encore de groupe de haut-parleurs.",
    reset: "Revenir aux appareils détectés",
  },
  es: {
    title: "Destinatarios",
    phones: "Teléfonos",
    col_group: "Grupo",
    col_call: "En llamadas",
    col_speakers: "Altavoces ahora",
    phones_none: "ninguno",
    phones_usable: "{n} de {total}",
    phones_aria: "Teléfonos: {text}",
    intro: "Quién puede recibir qué. Una marca de verificación significa que la persona acepta el canal y puede funcionar. Un signo significa aceptado pero aún sin poder funcionar; apunta a él para ver el motivo. Selecciona una persona para cambiar dispositivos, canales, la dirección de correo y dónde está.",
    profiles: "Personas",
    groups: "Grupos de altavoces",
    group_intro: "Un grupo representa a sus altavoces. En las llamadas se escribe con el nombre del grupo seguido de (group).",
    device_detected: "detectado",
    device_manual: "añadido",
    device_missing_service: "servicio no encontrado",
    device_removed: "quitado",
    no_devices: "Sin dispositivo: el push se omite para esta persona.",
    no_user: "Sin usuario de Home Assistant: sin ventana emergente.",
    primary: "Dispositivo principal",
    remove: "Quitar este dispositivo",
    add_device: "Añadir un dispositivo",
    add_device_none: "Elige un dispositivo…",
    channels: "Canales aceptados",
    enabled: "Recibe notificaciones",
    enabled_hint: "Desactivado: esta persona no recibe nada por ningún canal, ni mensajes críticos ni aunque se la nombre directamente. Los banners sin destino siguen visibles en su panel. Los dispositivos y canales de abajo se conservan para cuando la reactives.",
    disabled: "desactivado",
    channel_banner: "Aviso",
    channel_push: "Push",
    channel_popup: "Ventana",
    channel_mail: "Correo",
    channel_inbox: "Bandeja de entrada",
    mail_address: "Dirección de correo",
    mail_address_hint: "A dónde va el correo de esta persona. Correo también debe estar activado en los canales aceptados. Sin dirección, el correo a esta persona falla.",
    zone_home: "Casa",
    location: "Dónde está esta persona",
    kind: "Tipo",
    kind_person: "Persona",
    kind_screen: "Pantalla compartida",
    kind_hint: "Una pantalla compartida es una que miran varias personas. Está siempre en una zona y nunca cuenta como alguien en casa. Si un mensaje solo llega a pantallas por una audiencia, la política de reserva considera que no llegó a nadie.",
    screen: "pantalla",
    screen_zone: "Dónde está la pantalla",
    screen_zone_hint: "En casa, Fuera de casa, las audiencias por zona y la política Presencia usan esta zona.",
    place_always: "Siempre aquí",
    place_never: "Nunca aquí",
    location_hint: "Sin elegir nada abajo, Heads Up usa dónde dice Home Assistant que está la persona: la zona de {person}. Elige Siempre aquí o Nunca aquí para una respuesta que no cambia, o un interruptor de entrada o un sensor binario donde la ubicación no sea fiable; la persona cuenta como en la zona mientras está encendido. Se usa para At home, Not home, Last to leave, First home, las audiencias por zona y la política Presencia.",
    location_ha: "Home Assistant: {state}",
    now_in: "en la zona ahora",
    now_out: "fuera de la zona ahora",
    now_unknown: "desconocido ahora",
    entity_now: "{entity} está {state} ahora.",
    person: "Persona",
    ch_on: "aceptado",
    ch_off: "no aceptado",
    ch_warn_device: "sin dispositivo",
    ch_warn_user: "sin usuario de Home Assistant",
    ch_warn_address: "sin dirección",
    destinations: "Destinos de canales propios",
    destinations_hint: "Marca el canal en los canales aceptados e indica dónde llega a esta persona.",
    destination_value: "Se pasa a {action} como target. Separa varios con comas.",
    destination_none: "Ninguno",
    ch_warn_destination: "sin destino indicado",
    members: "Altavoces",
    areas: "Áreas",
    new_group: "Nuevo grupo",
    call_name: "En las llamadas: {name}",
    speakers_now: "{n} altavoces lo alcanzan ahora",
    none_groups: "Aún no tienes grupos de altavoces.",
    reset: "Volver a los dispositivos detectados",
  },
};

// The channels a profile can accept, in the order of the list.
export const PROFILE_CHANNELS = ["banner", "push", "popup", "mail", "inbox"];
const DEFAULT_CHANNELS = ["banner", "push", "popup", "inbox"]; // mail is opt-in per person
const SCREEN_CHANNELS = ["banner", "popup"];
// Stored instead of an entity: the recipient is always or never in the zone (D-316).
export const FIXED_PLACES = ["always", "never"];

// Up to two initials of a name: the round mark in front of a person's row.
export function initials(name) {
  return String(name).trim().split(/\s+/).filter(Boolean).slice(0, 2).map((w) => w[0].toUpperCase()).join("") || "?";
}

export function fill(template, params) {
  return Object.entries(params).reduce((text, [key, value]) => text.replace(`{${key}}`, value ?? ""), template);
}

// On/off entities that can stand for a zone (D-220, D-229), plus the stored one when it is gone.
export function homeEntities(hass, current) {
  if (FIXED_PLACES.includes(current)) current = "";
  // Heads Up's own audience sensors are left out: a zone from an audience would go in circles.
  const ids = Object.keys(hass?.states || {}).filter((id) => ["binary_sensor", "input_boolean"].includes(id.split(".")[0]) && hass?.entities?.[id]?.platform !== "heads_up").sort();
  if (current && !ids.includes(current)) ids.push(current);
  return ids;
}

// The editable values of a profile: what is manual, what was removed, the primary and the channels.
export function profileValues(profile) {
  return {
    manual: profile.devices.filter((d) => d.source === "manual").map((d) => d.device_id),
    removed: [...(profile.removed || [])],
    primary: profile.primary || "",
    channels: [...profile.channels],
    mail_address: profile.mail_address || "",
    // Only when the profile holds any, as for a profile from before the user's own channels.
    ...(Object.keys(profile.custom_targets || {}).length ? { custom_targets: Object.fromEntries(Object.entries(profile.custom_targets).map(([id, v]) => [id, { ...v }])) } : {}),
    home_entity: profile.home_entity || "",
    zone_entities: { ...(profile.zone_entities || {}) },
    ...(profile.shared_screen ? { shared_screen: true, screen_zone: profile.screen_zone || "" } : {}),
    enabled: profile.enabled !== false,
  };
}

// Making a recipient a shared screen, or a person again: channels that were never changed follow
// the type, a choice of the admin's own is kept.
export function setScreen(values, on) {
  const [from, to] = on ? [DEFAULT_CHANNELS, SCREEN_CHANNELS] : [SCREEN_CHANNELS, DEFAULT_CHANNELS];
  const untouched = values.channels.length === from.length && from.every((c) => values.channels.includes(c));
  return { ...values, shared_screen: on, screen_zone: values.screen_zone || "", channels: untouched ? [...to] : values.channels };
}

// The destinations that hold something, as they are stored.
export function filledTargets(targets) {
  const out = {};
  for (const [id, value] of Object.entries(targets || {}).sort()) {
    const values = (value?.values || []).map((v) => String(v).trim()).filter(Boolean);
    if (values.length) out[id] = { values };
    else if (value?.entity_id) out[id] = { entity_id: value.entity_id };
    else if (value?.service) out[id] = { service: value.service };
  }
  return out;
}

// One choice of the list of a person's own destination: "entity:notify.x" or "service:x".
export function ownChoice(value) {
  if (value?.entity_id) return `entity:${value.entity_id}`;
  return value?.service ? `service:${value.service}` : "";
}

export function ownValue(choice) {
  const [kind, ...rest] = String(choice).split(":");
  if (!rest.length) return {};
  return kind === "entity" ? { entity_id: rest.join(":") } : { service: rest.join(":") };
}

// The custom channels with a destination for each person, from heads_up/panel_config.
export function personChannels(data) {
  return (data?.custom_channels || []).filter((c) => c.mode !== "fixed" && c.channel_id);
}

// A profile equal to the detected devices needs no subentry.
export function isDefault(values) {
  return (
    values.enabled !== false &&
    !values.shared_screen &&
    values.manual.length === 0 &&
    values.removed.length === 0 &&
    !values.primary &&
    !values.mail_address &&
    Object.keys(filledTargets(values.custom_targets)).length === 0 &&
    values.channels.every((c) => PROFILE_CHANNELS.includes(c)) &&
    !values.home_entity &&
    !Object.values(values.zone_entities || {}).some(Boolean) &&
    PROFILE_CHANNELS.every((c) => values.channels.includes(c) === DEFAULT_CHANNELS.includes(c))
  );
}

export function toProfileData(person, values, creating) {
  // The built-in channels in their order, then the user's own.
  const data = { channels: [...PROFILE_CHANNELS.filter((c) => values.channels.includes(c)), ...values.channels.filter((c) => !PROFILE_CHANNELS.includes(c))] };
  const targets = filledTargets(values.custom_targets);
  if (Object.keys(targets).length) data.custom_targets = targets;
  if (creating) data.person = person;
  if (values.enabled === false) data.enabled = false;
  if (values.manual.length) data.devices = [...values.manual];
  if (values.removed.length) data.removed_devices = [...values.removed];
  if (values.primary) data.primary = values.primary;
  if (String(values.mail_address || "").trim()) data.mail_address = String(values.mail_address).trim();
  if (values.shared_screen) {
    data.shared_screen = true;
    if (values.screen_zone) data.screen_zone = values.screen_zone;
  }
  // A fixed answer for Home has its own field: the other takes entities only.
  if (FIXED_PLACES.includes(values.home_entity)) data.home_fixed = values.home_entity;
  else if (values.home_entity) data.home_entity = values.home_entity;
  const zones = Object.fromEntries(Object.entries(values.zone_entities || {}).filter(([, e]) => e).sort());
  if (Object.keys(zones).length) data.zone_entities = zones;
  return data;
}

// Whether Home Assistant puts the person in a zone, as the integration reads it without an
// override: Home is the state `home`; another zone is in `in_zones` or is the state's name.
export function haInZone(state, zone) {
  if (!state || ["unknown", "unavailable"].includes(state.state)) return null;
  if (zone === "zone.home") return state.state === "home";
  return (state.attributes?.in_zones || []).includes(zone) || state.state === zone.split(".")[1];
}

// Zones in the order of the editor: Home first, then by name.
export function zoneOrder(zones) {
  return [...(zones || [])].sort((a, b) => (a.id === "zone.home" ? -1 : b.id === "zone.home" ? 1 : a.name.localeCompare(b.name)));
}

// A device can be removed (detected ones) or dropped again (added ones); the primary must stay in use.
export function removeDevice(values, deviceId, source) {
  const next = { ...values, manual: [...values.manual], removed: [...values.removed] };
  if (source === "manual") next.manual = next.manual.filter((id) => id !== deviceId);
  else if (!next.removed.includes(deviceId)) next.removed.push(deviceId);
  if (next.primary === deviceId) next.primary = "";
  return next;
}

export function restoreDevice(values, deviceId) {
  return { ...values, removed: values.removed.filter((id) => id !== deviceId) };
}

export function addDevice(values, deviceId) {
  if (!deviceId || values.manual.includes(deviceId)) return values;
  return { ...values, manual: [...values.manual, deviceId], removed: values.removed.filter((id) => id !== deviceId) };
}

export function validateGroup(values, existing, ownName) {
  const problems = {};
  const name = String(values.name || "").trim();
  const taken = existing.filter((n) => n.toLowerCase() !== String(ownName || "").toLowerCase());
  if (!name) problems.name = "name_required";
  else if (name.toLowerCase().endsWith(" (group)")) problems.name = "name_has_suffix";
  else if (taken.some((n) => n.toLowerCase() === name.toLowerCase())) problems.name = "name_exists";
  if ((values.members || []).length === 0 && (values.areas || []).length === 0) problems.members = "group_empty";
  return problems;
}

export function groupData(values) {
  return { name: String(values.name).trim(), members: [...values.members], areas: [...values.areas] };
}

// How one channel stands for one person: "off" (not accepted), "on", or "on" with a `warn` when it
// is accepted but cannot work: push without a usable device, popup without a Home Assistant user,
// mail without an address.
// The Companion phones of a person: how many of them can be reached ("1 of 2"), or none.
export function phonesLabel(profile, t) {
  const devices = profile.devices || [];
  if (devices.length === 0) return t.phones_none;
  return fill(t.phones_usable, { n: devices.filter((d) => d.service_found).length, total: devices.length });
}

export function channelState(profile, channel) {
  if (!(profile.channels || []).includes(channel)) return { channel, state: "off", warn: null };
  let warn = null;
  if (channel === "push" && !(profile.devices || []).some((d) => d.service_found)) warn = "device";
  if (channel === "popup" && !profile.user) warn = "user";
  if (channel === "mail" && !String(profile.mail_address || "").trim()) warn = "address";
  if (channel.startsWith("custom_") && !(profile.custom_targets || {})[channel]) warn = "destination";
  return { channel, state: "on", warn };
}

// The table layout is ui.TABLE_CSS (as Audiences, Severities, Channels); these are this page's parts.
const PEOPLE_CSS = `
.hu-page .rec-initial { display: inline-flex; align-items: center; justify-content: center; flex: none; width: 28px; height: 28px; border-radius: 50%; background: var(--primary-color); color: var(--text-primary-color, #fff); font-size: 12px; font-weight: 600; }
.hu-page .tl-list { margin-bottom: 16px; }
.hu-page .tl-list.people { --tl-cols: minmax(0, 1.4fr) minmax(0, 1fr) repeat(var(--rec-channels, 5), 64px); }
.hu-page .tl-list.groups { --tl-cols: minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1fr); }
.hu-page .tl-title { margin: 8px 16px 4px; }
/* A badge moves under the name in a narrow row instead of squeezing the name out. */
.hu-page .people .tl-lead { flex-wrap: wrap; row-gap: 4px; }
.hu-page .tl-list > .hint { margin: 0 16px 8px; }
.hu-page .tl-list .tl-title + .tl-head + .tl-item, .hu-page .tl-list .hint + .tl-head + .tl-item { border-top: 1px solid var(--divider-color); }
.hu-page .people .tl-head span:nth-child(n+3), .hu-page .people .tl-cell.ch { text-align: center; }
.hu-page .tl-cell.ch.on .mark { color: var(--success-color, #2e7d32); }
.hu-page .tl-cell.ch.warn .mark { color: var(--warning-color, #b26a00); font-weight: 700; }
.hu-page .tl-cell.ch.off .mark { color: var(--secondary-text-color); }
.hu-page .tl-cell.phones.none { color: var(--warning-color, #b26a00); }
.hu-page .tl-body > section { margin: 0; }
.hu-page .tl-list > .row { padding: 8px 16px 12px; }
fieldset.loc { border: 1px solid var(--divider-color); border-radius: 8px; margin: 12px 0; padding: 8px 12px 12px; min-width: 0; }
fieldset.loc legend { padding: 0 4px; font-weight: 500; }
.loc-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 4px 16px; margin-top: 8px; }
.loc-grid label.field { margin: 0; }
`;

export function mount(container, ctx) {
  const { t, s, ui } = ctx;
  const { el } = ui;
  let hass = ctx.hass;
  let data = null;
  let profile = null; // the open person's row: { person, values, view }
  let group = null; // the open group's row: { key, own, values }; key "new" for a new group
  let message = "";
  const root = el("div", { className: "hu-page" });
  container.append(root);
  const regName = (id) => data.choices.registrations.find((r) => r.id === id)?.name ?? id;
  // The built-in channels a profile can accept, then the user's own with a destination each.
  const profileChannels = () => [...PROFILE_CHANNELS, ...personChannels(data).map((c) => c.channel_id)];

  const rowId = (prefix, key) => `hu-${prefix}-${String(key).replace(/[^a-zA-Z0-9_-]/g, "_")}`;
  const focusRow = (id) => root.querySelector(`[aria-controls="${id}"]`)?.focus();

  // One row per person: name, phones, a mark per channel. The row opens the person's settings
  // underneath, as on the Audiences and Severities pages.
  function profileRow(p) {
    const id = rowId("person", p.person);
    const isOpen = profile?.person === p.person;
    const off = p.enabled === false;
    const states = profileChannels().map((channel) => channelState(p, channel));
    const lead = [el("span", { className: "rec-initial", textContent: initials(p.name), "aria-hidden": "true" }), el("span", { className: "tl-name", textContent: p.name })];
    if (p.shared_screen) lead.push(el("span", { className: "badge", textContent: t.screen }));
    if (off) lead.push(el("span", { className: "badge", textContent: t.disabled }));
    const phones = phonesLabel(p, t);
    const said = (c) => (c.state === "off" ? t.ch_off : c.warn ? t[`ch_warn_${c.warn}`] : t.ch_on);
    const cells = [
      { label: t.phones, node: el("span", { textContent: phones, title: fill(t.phones_aria, { text: phones }) }), muted: true },
      ...states.map((c) => {
        const mark = el("span", { className: "mark", textContent: c.state === "off" ? "–" : c.warn ? "!" : "✓", title: `${s.channel[c.channel]}: ${said(c)}` });
        return { label: s.channel[c.channel], node: mark };
      }),
    ];
    const { item, row } = ui.tableRow({
      id,
      lead,
      cells,
      open: isOpen,
      dim: off,
      label: `${p.name}${off ? `, ${t.disabled}` : ""}. ${fill(t.phones_aria, { text: phones })}. ${states.map((c) => `${s.channel[c.channel]}: ${said(c)}`).join(", ")}`,
      onToggle: () => {
        message = "";
        profile = isOpen ? null : { person: p.person, view: p, values: profileValues(p) };
        render();
        focusRow(id);
      },
      body: isOpen ? profileEditor() : null,
    });
    // The channel cells carry their state as a class for the colour of the mark.
    const meta = row.querySelectorAll(".tl-cell");
    meta[0]?.classList.add("phones", ...((p.devices || []).some((d) => d.service_found) ? [] : ["none"]));
    states.forEach((c, n) => meta[n + 1]?.classList.add("ch", c.state === "off" ? "off" : c.warn ? "warn" : "on"));
    return item;
  }

  function peopleTable() {
    const box = el("section", { className: "tl-list people" }, [el("h2", { className: "tl-title", textContent: t.profiles })]);
    box.style.setProperty("--rec-channels", String(profileChannels().length));
    box.append(ui.tableHead([t.person, t.phones, ...profileChannels().map((c) => s.channel[c] || c)]));
    for (const p of data.profiles) box.append(profileRow(p));
    return box;
  }

  function profileEditor() {
    const { view } = profile;
    const values = profile.values;
    const box = el("div");
    box.append(ui.checkbox(t.enabled, values.enabled !== false, (on) => { values.enabled = on; render(); }));
    box.append(el("div", { className: "hint", textContent: t.enabled_hint }));
    if (!view.user) box.append(el("div", { className: "hint problems", textContent: t.no_user }));
    const kinds = [{ value: "", label: t.kind_person }, { value: "screen", label: t.kind_screen }];
    box.append(ui.field(t.kind, ui.selectInput(kinds, values.shared_screen ? "screen" : "", (v) => { profile.values = setScreen(values, v === "screen"); render(); }), t.kind_hint));
    const devices = [];
    for (const d of view.devices) {
      const kept = d.source === "manual" ? values.manual.includes(d.device_id) : !values.removed.includes(d.device_id);
      if (kept) devices.push(d);
    }
    for (const id of values.manual) {
      if (!view.devices.some((d) => d.device_id === id)) {
        devices.push({ device_id: id, name: regName(id), service_found: true, source: "manual" });
      }
    }
    const list = el("ul", { className: "list" });
    if (devices.length === 0) list.append(el("li", { className: "sub", textContent: t.no_devices }));
    for (const d of devices) {
      const radio = el("input", { type: "radio", name: "primary", checked: values.primary === d.device_id });
      radio.addEventListener("change", () => { values.primary = d.device_id; render(); });
      const drop = el("button", { type: "button", textContent: t.remove });
      drop.addEventListener("click", () => { profile.values = removeDevice(values, d.device_id, d.source); render(); });
      const bad = d.service_found ? [] : [el("span", { className: "badge bad", textContent: t.device_missing_service })];
      list.append(el("li", {}, [el("label", { className: "inline" }, [radio, el("span", { textContent: `${d.name || d.device_id} · ${d.source === "manual" ? t.device_manual : t.device_detected}` }), ...bad]), drop]));
    }
    box.append(el("div", { className: "hint", textContent: t.primary }), list);
    for (const id of values.removed) {
      const back = el("button", { type: "button", textContent: `${regName(id)} · ${t.device_removed} · ${s.common.add}` });
      back.addEventListener("click", () => { profile.values = restoreDevice(values, id); render(); });
      box.append(back);
    }
    const present = new Set([...view.devices.map((d) => d.device_id), ...values.manual]);
    const options = [{ value: "", label: t.add_device_none }, ...data.choices.registrations.filter((r) => !present.has(r.id) || values.removed.includes(r.id)).map((r) => ({ value: r.id, label: r.name }))];
    box.append(ui.field(t.add_device, ui.selectInput(options, "", (v) => { profile.values = addDevice(values, v); render(); })));
    box.append(ui.field(t.mail_address, ui.textInput(values.mail_address || "", (v) => { values.mail_address = v; }), t.mail_address_hint));
    box.append(values.shared_screen ? screenSection(values) : locationSection(view, values));
    box.append(ui.chips(t.channels, profileChannels().map((c) => ({ value: c, label: t[`channel_${c}`] || s.channel[c] || c })), values.channels, (list) => { values.channels = list; }));
    if (personChannels(data).length) box.append(destinationSection(values));
    const status = el("div", { className: "hint", textContent: message });
    const save = el("button", { type: "button", className: "primary", textContent: s.common.save });
    save.disabled = values.channels.length === 0;
    save.addEventListener("click", saveProfile);
    const cancel = el("button", { type: "button", textContent: s.common.cancel });
    cancel.addEventListener("click", () => { const id = rowId("person", profile.person); profile = null; render(); focusRow(id); });
    const row = el("div", { className: "row" }, [save, cancel]);
    if (view.subentry_id) {
      const reset = el("button", { type: "button", className: "danger", textContent: t.reset });
      reset.addEventListener("click", resetProfile);
      row.append(reset);
    }
    box.append(status, row);
    if (view.subentry_id) box.append(el("div", { className: "hint", textContent: s.common.yaml }), ui.yamlBlock(ui.toYaml({ person: view.person, enabled: values.enabled !== false, channels: values.channels.map(ui.shortChannel), destinations: Object.fromEntries(Object.entries(filledTargets(values.custom_targets)).map(([id, value]) => [ui.shortChannel(id), value])), devices: values.manual, removed_devices: values.removed, primary: values.primary || null, mail_address: values.mail_address || null, shared_screen: values.shared_screen || null, screen_zone: values.screen_zone || null, home_entity: values.home_entity || null, zone_entities: toProfileData(view.person, values, false).zone_entities || null }), s.common));
    return box;
  }

  // This person's destination for each of the user's own channels that has one per person.
  function destinationSection(values) {
    const section = el("fieldset", { className: "loc" }, [el("legend", { textContent: t.destinations })]);
    section.append(el("div", { className: "hint", textContent: t.destinations_hint }));
    const grid = el("div", { className: "loc-grid" });
    values.custom_targets ||= {};
    for (const channel of personChannels(data)) {
      const id = channel.channel_id;
      const current = values.custom_targets[id];
      if (channel.mode === "person_value") {
        const input = ui.textInput((current?.values || []).join(", "), (v) => { values.custom_targets[id] = { values: v.split(",") }; }, { spellcheck: false, autocapitalize: "off" });
        grid.append(ui.field(channel.name, input, fill(t.destination_value, { action: channel.destination })));
        continue;
      }
      const options = [
        ...(data.choices.notify_entities || []).map((e) => ({ value: `entity:${e.id}`, label: `${e.name} (${e.id})` })),
        ...(data.choices.notify_services || []).filter((n) => n !== "send_message").map((n) => ({ value: `service:${n}`, label: `notify.${n}` })),
      ];
      const chosen = ownChoice(current);
      if (chosen && !options.some((o) => o.value === chosen)) options.push({ value: chosen, label: chosen.split(":")[1] });
      grid.append(ui.field(channel.name, ui.selectInput([{ value: "", label: t.destination_none }, ...options], chosen, (v) => { values.custom_targets[id] = ownValue(v); })));
    }
    section.append(grid);
    return section;
  }

  // A shared screen has one place and no location of its own.
  function screenSection(values) {
    const zones = zoneOrder(data.choices.zones).map((z) => ({ value: z.id === "zone.home" ? "" : z.id, label: z.id === "zone.home" ? t.zone_home : z.name }));
    return ui.field(t.screen_zone, ui.selectInput(zones, values.screen_zone || "", (v) => { values.screen_zone = v; }), t.screen_zone_hint);
  }

  // Per zone: Home Assistant's location of the person (the default, with what it says now) or
  // an on/off entity that overrides it for that zone (D-229).
  function locationSection(view, values) {
    const state = hass?.states?.[view.person];
    const grid = el("div", { className: "loc-grid" });
    for (const zone of zoneOrder(data.choices.zones)) {
      const isHome = zone.id === "zone.home";
      const current = (isHome ? values.home_entity : values.zone_entities[zone.id]) || "";
      const now = haInZone(state, zone.id);
      const ha = fill(t.location_ha, { state: now === null ? t.now_unknown : now ? t.now_in : t.now_out });
      const note = el("span", { className: "hint" });
      const showNote = (id) => {
        const found = id ? hass?.states?.[id] : null;
        note.textContent = id && !FIXED_PLACES.includes(id) ? fill(t.entity_now, { entity: id, state: found ? found.state : "—" }) : "";
      };
      const choices = homeEntities(hass, current).map((id) => ({ value: id, label: id }));
      const fixed = FIXED_PLACES.map((value) => ({ value, label: t[`place_${value}`] }));
      const select = ui.selectInput([{ value: "", label: ha }, ...fixed, ...choices], current, (v) => {
        if (isHome) values.home_entity = v;
        else values.zone_entities[zone.id] = v;
        showNote(v);
      });
      showNote(current);
      const item = ui.field(isHome ? t.zone_home : zone.name, select);
      item.append(note);
      grid.append(item);
    }
    return el("fieldset", { className: "loc" }, [el("legend", { textContent: t.location }), el("div", { className: "hint", textContent: fill(t.location_hint, { person: view.person }) }), grid]);
  }

  // One row per speaker group: name, how calls name it, how many speakers reach it now.
  function groupRow(g) {
    const key = g.subentry_id || g.name;
    const id = rowId("group", key);
    const isOpen = group?.key === key;
    const lead = [el("ha-icon", { icon: "mdi:speaker-multiple" }), el("span", { className: "tl-name", textContent: g.name })];
    if (g.used_by.length) lead.push(el("span", { className: "badge", textContent: g.used_by.join(", ") }));
    const { item } = ui.tableRow({
      id,
      lead,
      cells: [
        { label: t.col_call, node: el("code", { textContent: g.call_name, title: g.call_name }) },
        { label: t.col_speakers, node: el("span", { textContent: String(g.speakers.length) }), muted: !g.speakers.length },
      ],
      open: isOpen,
      label: `${g.name}. ${fill(t.call_name, { name: g.call_name })}. ${fill(t.speakers_now, { n: g.speakers.length })}`,
      onToggle: () => {
        message = "";
        group = isOpen ? null : { key, own: g, values: { name: g.name, members: [...(g.data.members || [])], areas: [...(g.data.areas || [])] } };
        render();
        focusRow(id);
      },
      body: isOpen ? groupEditor() : null,
    });
    return item;
  }

  // A new group opens as its own row at the end of the list.
  function newGroupRow() {
    const id = rowId("group", "new");
    const { item } = ui.tableRow({
      id,
      lead: [el("ha-icon", { icon: "mdi:plus-circle-outline" }), el("span", { className: "tl-name", textContent: t.new_group })],
      // Empty cells keep the chevron in the last column.
      cells: [{ node: el("span") }, { node: el("span") }],
      open: true,
      onToggle: () => { group = null; render(); },
      body: groupEditor(),
    });
    return item;
  }

  function groupsTable() {
    const box = el("section", { className: "tl-list groups" }, [el("h2", { className: "tl-title", textContent: t.groups }), el("div", { className: "hint", textContent: t.group_intro })]);
    if (data.groups.length) box.append(ui.tableHead([t.col_group, t.col_call, t.col_speakers]));
    for (const g of data.groups) box.append(groupRow(g));
    if (group?.key === "new") box.append(newGroupRow());
    else if (!data.groups.length) box.append(el("div", { className: "tl-empty", textContent: t.none_groups }));
    if (group?.key !== "new") {
      const add = el("button", { type: "button", className: "primary", textContent: s.common.add });
      add.addEventListener("click", () => { message = ""; profile = null; group = { key: "new", own: null, values: { name: "", members: [], areas: [] } }; render(); focusRow(rowId("group", "new")); });
      box.append(el("div", { className: "row" }, [add]));
    }
    return box;
  }

  function groupEditor() {
    const { own, values } = group;
    const box = el("div");
    box.append(ui.field(s.common.name, ui.textInput(values.name, (v) => { values.name = v; paint(); })));
    box.append(ui.chips(t.members, data.choices.speakers.map((id) => ({ value: id, label: ui.recipientLabel(id, data.choices) })), values.members, (list) => { values.members = list; paint(); }, true));
    box.append(ui.chips(t.areas, data.choices.areas.map((a) => ({ value: a.id, label: a.name })), values.areas, (list) => { values.areas = list; paint(); }, true));
    const status = el("div", { className: "hint" });
    status.setAttribute("role", "status");
    status.setAttribute("aria-live", "polite");
    const save = el("button", { type: "button", className: "primary", textContent: s.common.save });
    save.addEventListener("click", saveGroup);
    const cancel = el("button", { type: "button", textContent: s.common.cancel });
    cancel.addEventListener("click", () => { const id = rowId("group", group.key); group = null; render(); focusRow(id); });
    const row = el("div", { className: "row" }, [save, cancel]);
    if (own) {
      const blocked = own.used_by.length > 0;
      const del = el("button", { type: "button", className: "danger", textContent: s.common.delete, disabled: blocked });
      del.addEventListener("click", removeGroup);
      row.append(del);
      if (blocked) box.append(el("div", { className: "hint problems", textContent: fill(s.common.in_use, { names: own.used_by.join(", ") }) }));
    }
    box.append(status, row);
    if (own) box.append(el("div", { className: "hint", textContent: s.common.yaml }), ui.yamlBlock(ui.toYaml({ name: own.name, ...own.data }), s.common));
    function paint() {
      const found = validate();
      const codes = Object.values(found);
      save.disabled = codes.length > 0;
      status.className = codes.length ? "hint problems" : "hint ok";
      status.textContent = codes.length ? codes.map((c) => ui.errorText(c, ctx.language)).join(" ") : message || s.common.valid;
    }
    paint();
    return box;
  }

  const validate = () => validateGroup(group.values, data.groups.map((g) => g.name), group.own?.name);

  function render() {
    ui.lockHeight(root);
    root.replaceChildren(el("style", { textContent: ui.BASE_CSS + ui.TABLE_CSS + PEOPLE_CSS }), el("h1", { textContent: t.title }));
    root.append(el("div", { className: "hint", textContent: t.intro }));
    root.append(peopleTable(), groupsTable());
  }

  async function saveProfile() {
    const { person, view, values } = profile;
    if (isDefault(values)) {
      if (view.subentry_id) await ui.removeSubentry(hass, data.entry_id, view.subentry_id);
    } else {
      const result = await ui.runFlow(hass, data.entry_id, "recipient_profile", view.subentry_id, toProfileData(person, values, !view.subentry_id));
      if (!result.ok) {
        message = Object.values(result.errors).map((c) => ui.errorText(c, ctx.language)).join(" ");
        render();
        return;
      }
    }
    profile = null;
    message = "";
    await load();
  }

  async function resetProfile() {
    await ui.removeSubentry(hass, data.entry_id, profile.view.subentry_id);
    profile = null;
    await load();
  }

  async function saveGroup() {
    const { own, values } = group;
    const result = await ui.runFlow(hass, data.entry_id, "recipient_group", own?.subentry_id, groupData(values));
    if (!result.ok) {
      message = Object.values(result.errors).map((c) => ui.errorText(c, ctx.language)).join(" ");
      render();
      return;
    }
    group = null;
    message = "";
    await load();
  }

  async function removeGroup() {
    const { own } = group;
    if (own.used_by.length > 0 || !window.confirm(fill(s.common.delete_confirm, { name: own.name }))) return;
    await ui.removeSubentry(hass, data.entry_id, own.subentry_id);
    group = null;
    await load();
  }

  // A link from another page (?person=…) opens that person's row, once.
  let wanted = new URLSearchParams(globalThis.location?.search || "").get("person");

  async function load() {
    data = await hass.callWS({ type: "heads_up/panel_config" });
    const found = data.profiles.find((p) => p.person === wanted);
    wanted = null;
    if (found) profile = { person: found.person, view: found, values: profileValues(found) };
    render();
    if (found) root.querySelector(`[aria-controls="${rowId("person", found.person)}"]`)?.scrollIntoView({ block: "start" });
  }

  root.append(el("div", { textContent: "…" }));
  load().catch(() => root.replaceChildren(el("div", { textContent: "…" })));
  return {
    setHass(value) {
      hass = value;
    },
    destroy() {
      root.remove();
    },
  };
}
