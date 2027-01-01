// Heads Up admin panel: the shell (D-117). One plain ES module, no build step (D-021).
// Pages are separate files under panel/, loaded when opened. Text only via textContent.

export const NAV = [
  { id: "overview", pages: ["status"] },
  { id: "configuration", pages: ["channels", "audiences", "recipients", "policies", "severities"] },
  { id: "watch", pages: ["rules"] },
  { id: "settings", pages: ["general"] },
  { id: "tests", pages: ["test", "messages"] },
  { id: "faq", pages: ["faq", "examples", "card", "policy-help"] },
];
// Group paths of earlier versions, so a bookmark still opens the right page.
const OLD_GROUPS = { notifications: "test" };
// A user who is no administrator gets two pages, both drawn by mine.js (D-338).
export const USER_PAGES = ["status", "messages"];

export function isAdmin(hass) {
  return hass?.user?.is_admin !== false;
}

export function userPage(page) {
  return USER_PAGES.includes(page) ? page : DEFAULT_PAGE;
}

// Page id to the module that renders it. A page without a module shows a note.
export const MODULES = {
  status: "overview.js",
  test: "test_send.js",
  messages: "messages.js",
  rules: "rules.js",
  general: "settings.js",
  audiences: "audiences.js",
  recipients: "recipients.js",
  policies: "policies.js",
  "policy-help": "policy_help.js",
  severities: "severities.js",
  channels: "channels.js",
  faq: "help.js",
  examples: "help.js",
  card: "help.js",
};
export const DEFAULT_PAGE = "status";
export const BASE_PATH = "/heads-up";

export const STRINGS = {
  en: {
    shared: {"buttons": {"title": "Buttons", "tap": "Tap action", "add": "Add button", "remove": "Remove", "label": "Button text", "key": "Key", "key_hint": "Names the button in the event heads_up_banner_action.", "dismiss": "Also closes the message", "destructive": "Red text (destructive)", "require_auth": "Needs an unlocked phone (push)", "action": "When pressed", "path": "Path in Home Assistant", "address": "Web address", "entity": "Entity", "perform": "Action", "data": "Data as JSON (optional)", "max": "Up to 3 buttons.", "custom_note": "This action is kept as it is. Change it in the full form on the integration page.", "tap_hint": "What happens when someone taps the banner or the push.", "kinds": {"none": "Nothing", "navigate": "Open a page of Home Assistant", "url": "Open a web address", "more-info": "Show an entity", "perform-action": "Run an action", "custom": "Other"}, "problems": {"action_incomplete": "Fill in the field above.", "data_invalid": "The data must be valid JSON, like {\"brightness\": 100}.", "label_required": "Enter the button text.", "key_invalid": "The key may have lowercase letters, digits, _ and -.", "key_duplicate": "Two buttons have the same key.", "dismiss_needs_dismissible": "Closing needs “Viewers can dismiss it”."}}, "common": {"copy": "Copy", "copied": "Copied.", "copy_failed": "Copy did not work: select the text and copy it.", "save": "Save", "cancel": "Cancel", "delete": "Delete", "edit": "Edit", "add": "Add", "name": "Name", "saved": "Saved.", "deleted": "Deleted.", "delete_confirm": "Delete {name}?", "in_use": "In use by {names}. Remove it from those policies first.", "valid": "No problems.", "problems": "Problems", "yaml": "Stored as YAML", "none": "none", "yes": "yes", "enabled": "Enabled", "back": "Back to the list"}, "log_cleared_plain": "Cleared", "severity": {"critical": "Critical", "warning": "Warning", "info": "Info", "passive": "Passive"}, "channel": {"banner": "Banner", "push": "Push", "popup": "Popup", "speak": "Speak", "persistent": "Persistent Notification", "mail": "Mail", "inbox": "Inbox"}, "ago_now": "just now", "ago_min": "{n} min ago", "ago_hour": "{n} h ago", "ago_day": "{n} d ago", "in_now": "any moment", "in_min": "in {n} min", "in_hour": "in {n} h", "in_day": "in {n} d", "state_held": "In the summary of {policy}", "state_escalating_pending": "Escalation {policy} sends {when} unless someone acknowledges", "state_escalating_sent": "Escalation {policy} was sent, nobody acknowledged yet", "state_reminding": "Reminding ({policy}), next {when}", "state_snoozed": "Snoozed, back {when}", "state_acknowledged": "Acknowledged", "log_created": "Created ({severity}, {channels})", "log_escalation_sent": "Escalation sent: {detail}", "log_reminder_sent": "Reminder sent: {detail}", "log_acknowledged": "Acknowledged by {detail}", "log_acknowledged_anon": "Acknowledged", "log_dismissed": "Dismissed by {detail}", "log_dismissed_anon": "Dismissed", "log_snoozed": "Snoozed by {detail}", "log_snoozed_anon": "Snoozed", "log_unsnoozed": "Snooze ended for {detail}", "log_unsnoozed_anon": "Snooze ended", "log_summary_sent": "Summary sent on {channel} ({n} messages)", "log_fallback_sent": "Fallback sent: {detail}", "log_skipped": "Skipped on {channel}: {reason}", "log_failed": "Failed on {channel}: {reason}", "log_expired": "Expired", "log_cleared": "Cleared ({reason})", "att_rule_limit": "Rule {subject} shows 50 banners; {count} more matches are left out.", "att_rule_entity": "Rule {subject} watches {detail}, which is unavailable.", "att_device_service": "{subject}: the device {detail} has no notify service in Home Assistant.", "att_person_no_device": "{subject} has no usable device: push is skipped.", "att_group_empty": "Recipient group {subject} has no speaker that exists.", "att_policy_invalid": "Policy {subject} is invalid: {reason}.", "att_policy_target": "Policy {subject} names an audience or group that no longer exists.", "att_reference_missing": "{subject} uses the policy {detail}, which no longer exists.", "att_reference_missing_messages": "The message \"{subject}\" names a policy that was deleted, so no policy runs for it. It ends by itself; the Message Log shows it.", "att_reference_missing_rules": "The watch rule \"{subject}\" uses a policy that was deleted. Edit the rule and choose another policy.", "att_speech_engine_none": "Speech on speakers cannot work: Home Assistant has no text-to-speech engine. Set one up, then choose it in Settings > Speech.", "att_speech_engine_choose": "Speech on speakers cannot work: Home Assistant has several text-to-speech engines ({subject}). Choose one in Settings > Speech.", "att_speech_engine_missing": "Speech on speakers cannot work: the chosen text-to-speech engine {subject} does not exist. Choose another in Settings > Speech.", "att_quiet_entity_missing": "{subject}: quiet hours follow {detail}, which is missing or unavailable, so they are never quiet.", "att_mail_service_missing": "The notify service {subject} that sends mail does not exist.", "att_no_critical_escalation": "No escalation policy covers critical messages.", "att_delivery_failed": "{count} sends on {subject} failed in the last 24 hours: {reason}.", "reason": {"waiting_for_condition": "waiting for its condition", "ended_while_stopped": "ended while Home Assistant was stopped", "no_recipients": "nobody to send to", "channel_unavailable": "channel not available", "no_usable_device": "no usable device", "no_mail_address": "no mail address", "no_mail_service": "no mail service chosen", "service_not_found": "service not found", "channel_not_accepted": "channel not accepted by the profile", "recipient_disabled": "recipient is disabled", "presence_unknown": "presence unknown", "person_not_found": "person no longer exists", "quiet_hours": "quiet hours", "cooldown": "same text said less than the repeat pause ago (Settings > Speech)", "already_spoken": "already said", "popup_off": "popups off for this severity", "no_user": "no Home Assistant user", "entity_missing": "speaker missing", "send_failed": "sending failed", "no_tts_engine": "no text-to-speech engine", "no_announce_entity": "no Alexa announce or speak entity", "max_wait_exceeded": "waited long enough", "no_longer_needed": "no longer needed", "audience_missing": "audience deleted", "group_missing": "group deleted", "dismissed": "dismissed", "snoozed": "snoozed", "nothing_to_say": "nothing to say", "not_clearable": "cannot be taken back", "device_missing": "device missing", "cleared": "cleared", "expired": "expired", "condition": "condition ended", "dismissed_global": "dismissed for everyone", "evicted": "evicted", "rule": "rule ended", "admin": "cleared by an admin", "clear_all": "cleared with all", "unknown_type": "unknown policy type", "after_required": "no time set", "channels_required": "no channels", "channel_unknown": "channel not allowed", "every_required": "no interval", "max_required": "no maximum", "window_empty": "empty time window", "when_required": "no trigger", "time_invalid": "invalid time", "wait_invalid": "invalid wait", "user_mismatch": "wrong user", "rate_limited": "over the rate limit", "duplicate": "same as the last update", "target_missing": "destination missing", "target_unavailable": "destination unavailable", "channel_missing": "channel deleted", "already_sent": "already sent", "no_destination": "no destination entered"}, "hint": {"no_tts_engine": "Choose a text-to-speech engine in Settings > Speech. If the list has none, set one up in Home Assistant first.", "send_failed": "Home Assistant or the device refused the call. The Home Assistant log (search for heads_up) names the cause.", "service_not_found": "The service this channel calls does not exist in Home Assistant. Check that the device or integration is still set up.", "entity_missing": "The speaker is not in Home Assistant any more. Edit the recipient group or audience that names it."}, "result": {"sent": "sent", "held": "held", "skipped": "skipped", "failed": "failed", "cleared": "cleared", "planned": "planned", "acknowledged": "acknowledged", "dismissed": "dismissed", "snoozed": "snoozed", "unsnoozed": "snooze ended", "escalated": "escalated", "summary": "summary", "fallback": "fallback"}, "att_escalation_quiet": "Escalation {subject} can be caught by quiet hours {detail}: add an Always gets through entry for its people, or narrow one of the two.", "att_escalation_presence": "Escalation {subject} can be held by Presence {detail} when its people are away, and then reaches nobody.", "att_presence_conflict": "Presence {subject} and {detail} contradict each other: messages that fit both never arrive.", "att_escalation_held": "Escalation {subject} was held, dropped or sent quietly by a hold {count} times in the last 24 hours.", "att_escalation_unreached": "Escalation {subject} reached nobody {count} times in the last 24 hours.", "log_escalation_held": "Escalation {detail} was caught by a hold: {reason}", "log_escalation_unreached": "Escalation {detail} reached nobody", "by_policy": "by {policy}", "att_channel_target_missing": "Channel {subject} sends to {detail}, which does not exist.", "att_policy_channel": "Policy {subject} names a channel that no longer exists.", "att_channel_person_missing": "{detail}: the destination for channel {subject} does not exist."},
    title: "Heads Up",
    my_messages: "My messages",
    menu: "Open the sidebar",
    groups: { overview: "Overview", configuration: "Configuration", watch: "Banner watch rules", settings: "Settings", tests: "Test & Logs", faq: "Help" },
    pages: { status: "Status", test: "Test send", rules: "Watch rules", messages: "Message Log", audiences: "Audiences", recipients: "Recipients", policies: "Policies", severities: "Severities", channels: "Channels", general: "General", faq: "FAQ", examples: "Notify examples", card: "Card examples", "policy-help": "How policies work together" },
    not_built: "This page is not available.",
    loading: "Loading…",
    load_failed: "The page could not be loaded. Reload the browser page.",
    nav_label: "Heads Up pages",
  },
  de: {
    shared: {"buttons": {"title": "Schaltflächen", "tap": "Tippaktion", "add": "Schaltfläche hinzufügen", "remove": "Entfernen", "label": "Text der Schaltfläche", "key": "Schlüssel", "key_hint": "Benennt die Schaltfläche im Ereignis heads_up_banner_action.", "dismiss": "Schließt auch die Meldung", "destructive": "Roter Text (zerstörerisch)", "require_auth": "Braucht ein entsperrtes Telefon (Push)", "action": "Beim Drücken", "path": "Pfad in Home Assistant", "address": "Webadresse", "entity": "Entität", "perform": "Aktion", "data": "Daten als JSON (optional)", "max": "Bis zu 3 Schaltflächen.", "custom_note": "Diese Aktion bleibt unverändert. Ändere sie im vollständigen Formular auf der Integrationsseite.", "tap_hint": "Was passiert, wenn jemand auf das Banner oder den Push tippt.", "kinds": {"none": "Nichts", "navigate": "Eine Seite von Home Assistant öffnen", "url": "Eine Webadresse öffnen", "more-info": "Eine Entität anzeigen", "perform-action": "Eine Aktion ausführen", "custom": "Andere"}, "problems": {"action_incomplete": "Fülle das Feld darüber aus.", "data_invalid": "Die Daten müssen gültiges JSON sein, etwa {\"brightness\": 100}.", "label_required": "Gib den Text der Schaltfläche ein.", "key_invalid": "Der Schlüssel darf Kleinbuchstaben, Ziffern, _ und - enthalten.", "key_duplicate": "Zwei Schaltflächen haben denselben Schlüssel.", "dismiss_needs_dismissible": "Schließen braucht „Betrachter können es ausblenden“."}}, "common": {"copy": "Kopieren", "copied": "Kopiert.", "copy_failed": "Kopieren hat nicht geklappt: Text markieren und kopieren.", "save": "Speichern", "cancel": "Abbrechen", "delete": "Löschen", "edit": "Bearbeiten", "add": "Hinzufügen", "name": "Name", "saved": "Gespeichert.", "deleted": "Gelöscht.", "delete_confirm": "{name} löschen?", "in_use": "Wird von {names} verwendet. Entferne es zuerst aus diesen Richtlinien.", "valid": "Keine Probleme.", "problems": "Probleme", "yaml": "Gespeichert als YAML", "none": "keine", "yes": "ja", "enabled": "Aktiv", "back": "Zurück zur Liste"}, "log_cleared_plain": "Entfernt", "severity": {"critical": "Kritisch", "warning": "Warnung", "info": "Info", "passive": "Passiv"}, "channel": {"banner": "Banner", "push": "Push", "popup": "Popup", "speak": "Sprache", "persistent": "Persistente Benachrichtigung", "mail": "E-Mail", "inbox": "Posteingang"}, "ago_now": "gerade eben", "ago_min": "vor {n} Min.", "ago_hour": "vor {n} Std.", "ago_day": "vor {n} T.", "in_now": "gleich", "in_min": "in {n} Min.", "in_hour": "in {n} Std.", "in_day": "in {n} T.", "state_held": "In der Zusammenfassung von {policy}", "state_escalating_pending": "Eskalation {policy} sendet {when}, wenn niemand bestätigt", "state_escalating_sent": "Eskalation {policy} wurde gesendet, noch niemand hat bestätigt", "state_reminding": "Erinnerung ({policy}), nächste {when}", "state_snoozed": "Zurückgestellt, zurück {when}", "state_acknowledged": "Bestätigt", "log_created": "Erstellt ({severity}, {channels})", "log_escalation_sent": "Eskalation gesendet: {detail}", "log_reminder_sent": "Erinnerung gesendet: {detail}", "log_acknowledged": "Bestätigt von {detail}", "log_acknowledged_anon": "Bestätigt", "log_dismissed": "Ausgeblendet von {detail}", "log_dismissed_anon": "Ausgeblendet", "log_snoozed": "Zurückgestellt von {detail}", "log_snoozed_anon": "Zurückgestellt", "log_unsnoozed": "Zurückstellung beendet für {detail}", "log_unsnoozed_anon": "Zurückstellung beendet", "log_summary_sent": "Zusammenfassung gesendet auf {channel} ({n} Meldungen)", "log_fallback_sent": "Ersatz gesendet: {detail}", "log_skipped": "Übersprungen auf {channel}: {reason}", "log_failed": "Fehlgeschlagen auf {channel}: {reason}", "log_expired": "Abgelaufen", "log_cleared": "Entfernt ({reason})", "att_rule_limit": "Regel {subject} zeigt 50 Banner; {count} weitere Treffer werden ausgelassen.", "att_rule_entity": "Regel {subject} überwacht {detail}, das nicht verfügbar ist.", "att_device_service": "{subject}: Das Gerät {detail} hat keinen Benachrichtigungsdienst in Home Assistant.", "att_person_no_device": "{subject} hat kein nutzbares Gerät: Push wird übersprungen.", "att_group_empty": "Die Empfängergruppe {subject} hat keinen vorhandenen Lautsprecher.", "att_policy_invalid": "Richtlinie {subject} ist ungültig: {reason}.", "att_policy_target": "Richtlinie {subject} nennt eine Zielgruppe oder Gruppe, die es nicht mehr gibt.", "att_reference_missing": "{subject} verwendet die Richtlinie {detail}, die es nicht mehr gibt.", "att_reference_missing_messages": "Die Meldung \"{subject}\" nennt eine gelöschte Richtlinie, deshalb läuft keine Richtlinie für sie. Sie endet von selbst; das Meldungsprotokoll zeigt sie.", "att_reference_missing_rules": "Die Überwachungsregel \"{subject}\" verwendet eine Richtlinie, die gelöscht wurde. Bearbeite die Regel und wähle eine andere Richtlinie.", "att_speech_engine_none": "Sprachausgabe auf Lautsprechern funktioniert nicht: Home Assistant hat keine Text-zu-Sprache-Engine. Richte eine ein und wähle sie unter Einstellungen > Sprache.", "att_speech_engine_choose": "Sprachausgabe auf Lautsprechern funktioniert nicht: Home Assistant hat mehrere Text-zu-Sprache-Engines ({subject}). Wähle eine unter Einstellungen > Sprache.", "att_speech_engine_missing": "Sprachausgabe auf Lautsprechern funktioniert nicht: Die gewählte Text-zu-Sprache-Engine {subject} gibt es nicht. Wähle eine andere unter Einstellungen > Sprache.", "att_quiet_entity_missing": "{subject}: Die Ruhezeit folgt {detail}, das fehlt oder nicht verfügbar ist, deshalb ist nie Ruhezeit.", "att_mail_service_missing": "Der Notify-Dienst {subject}, der E-Mails sendet, existiert nicht.", "att_no_critical_escalation": "Keine Eskalationsrichtlinie deckt kritische Meldungen ab.", "att_delivery_failed": "{count} Sendungen über {subject} sind in den letzten 24 Stunden fehlgeschlagen: {reason}.", "reason": {"waiting_for_condition": "wartet auf ihre Bedingung", "ended_while_stopped": "endete, während Home Assistant gestoppt war", "no_recipients": "niemand zum Senden", "channel_unavailable": "Kanal nicht verfügbar", "no_usable_device": "kein nutzbares Gerät", "no_mail_address": "keine E-Mail-Adresse", "no_mail_service": "kein Mail-Dienst gewählt", "service_not_found": "Dienst nicht gefunden", "channel_not_accepted": "Kanal vom Profil nicht akzeptiert", "recipient_disabled": "Empfänger ist deaktiviert", "presence_unknown": "Anwesenheit unbekannt", "person_not_found": "Person gibt es nicht mehr", "quiet_hours": "Ruhezeit", "cooldown": "gleicher Text vor weniger als der Wiederholungspause gesagt (Einstellungen > Sprache)", "already_spoken": "schon gesagt", "popup_off": "Popups für diesen Schweregrad aus", "no_user": "kein Home-Assistant-Benutzer", "entity_missing": "Lautsprecher fehlt", "send_failed": "Senden fehlgeschlagen", "no_tts_engine": "keine Text-zu-Sprache-Engine", "no_announce_entity": "keine Alexa-Entität zum Ansagen oder Sprechen", "max_wait_exceeded": "lange genug gewartet", "no_longer_needed": "nicht mehr nötig", "audience_missing": "Zielgruppe gelöscht", "group_missing": "Gruppe gelöscht", "dismissed": "ausgeblendet", "snoozed": "zurückgestellt", "nothing_to_say": "nichts zu sagen", "not_clearable": "kann nicht zurückgenommen werden", "device_missing": "Gerät fehlt", "cleared": "entfernt", "expired": "abgelaufen", "condition": "Bedingung beendet", "dismissed_global": "für alle ausgeblendet", "evicted": "verdrängt", "rule": "Regel beendet", "admin": "von einem Admin entfernt", "clear_all": "mit allen entfernt", "unknown_type": "unbekannte Richtlinienart", "after_required": "keine Zeit gesetzt", "channels_required": "keine Kanäle", "channel_unknown": "Kanal nicht erlaubt", "every_required": "kein Intervall", "max_required": "kein Maximum", "window_empty": "leeres Zeitfenster", "when_required": "kein Auslöser", "time_invalid": "ungültige Uhrzeit", "wait_invalid": "ungültige Wartezeit", "user_mismatch": "falscher Benutzer", "rate_limited": "über dem Limit", "duplicate": "gleich wie die letzte Aktualisierung", "target_missing": "Ziel fehlt", "target_unavailable": "Ziel nicht verfügbar", "channel_missing": "Kanal gelöscht", "already_sent": "schon gesendet", "no_destination": "kein Ziel eingetragen"}, "hint": {"no_tts_engine": "Wähle in Einstellungen > Sprache eine Text-zu-Sprache-Engine. Gibt es keine, richte zuerst eine in Home Assistant ein.", "send_failed": "Home Assistant oder das Gerät hat den Aufruf abgelehnt. Das Home-Assistant-Protokoll (nach heads_up suchen) nennt die Ursache.", "service_not_found": "Den Dienst, den dieser Kanal aufruft, gibt es in Home Assistant nicht. Prüfe, ob das Gerät oder die Integration noch eingerichtet ist.", "entity_missing": "Der Lautsprecher ist nicht mehr in Home Assistant. Bearbeite die Empfängergruppe oder Zielgruppe, die ihn nennt."}, "result": {"sent": "gesendet", "held": "zurückgehalten", "skipped": "übersprungen", "failed": "fehlgeschlagen", "cleared": "entfernt", "planned": "geplant", "acknowledged": "bestätigt", "dismissed": "ausgeblendet", "snoozed": "zurückgestellt", "unsnoozed": "Zurückstellung beendet", "escalated": "eskaliert", "summary": "Zusammenfassung", "fallback": "Ersatz"}, "att_escalation_quiet": "Die Eskalation {subject} kann von der Ruhezeit {detail} abgefangen werden: Lege einen Eintrag Kommt immer durch für ihre Leute an oder schränke eine der beiden ein.", "att_escalation_presence": "Die Eskalation {subject} kann von der Anwesenheit {detail} zurückgehalten werden, wenn ihre Leute weg sind, und erreicht dann niemanden.", "att_presence_conflict": "Die Anwesenheit {subject} und {detail} widersprechen sich: Meldungen, die auf beide passen, kommen nie an.", "att_escalation_held": "Die Eskalation {subject} wurde in den letzten 24 Stunden {count}-mal zurückgehalten, verworfen oder leise gesendet.", "att_escalation_unreached": "Die Eskalation {subject} hat in den letzten 24 Stunden {count}-mal niemanden erreicht.", "log_escalation_held": "Eskalation {detail} wurde abgefangen: {reason}", "log_escalation_unreached": "Eskalation {detail} hat niemanden erreicht", "by_policy": "durch {policy}", "att_channel_target_missing": "Der Kanal {subject} sendet an {detail}, das es nicht gibt.", "att_policy_channel": "Richtlinie {subject} nennt einen Kanal, den es nicht mehr gibt.", "att_channel_person_missing": "{detail}: Das Ziel für den Kanal {subject} gibt es nicht."},
    title: "Heads Up",
    my_messages: "Meine Meldungen",
    menu: "Seitenleiste öffnen",
    groups: { overview: "Übersicht", configuration: "Konfiguration", watch: "Banner-Überwachungsregeln", settings: "Einstellungen", tests: "Test & Protokolle", faq: "Hilfe" },
    pages: { status: "Status", test: "Testsenden", rules: "Überwachungsregeln", messages: "Meldungsprotokoll", audiences: "Zielgruppen", recipients: "Empfänger", policies: "Richtlinien", severities: "Schweregrade", channels: "Kanäle", general: "Allgemein", faq: "FAQ", examples: "Notify-Beispiele", card: "Karten-Beispiele", "policy-help": "Wie Richtlinien zusammenwirken" },
    not_built: "Diese Seite ist nicht verfügbar.",
    loading: "Lädt…",
    load_failed: "Die Seite konnte nicht geladen werden. Lade die Browserseite neu.",
    nav_label: "Heads-Up-Seiten",
  },
  fr: {
    shared: {"buttons": {"title": "Boutons", "tap": "Action au toucher", "add": "Ajouter un bouton", "remove": "Retirer", "label": "Texte du bouton", "key": "Clé", "key_hint": "Nomme le bouton dans l'événement heads_up_banner_action.", "dismiss": "Ferme aussi le message", "destructive": "Texte rouge (destructif)", "require_auth": "Demande un téléphone déverrouillé (push)", "action": "Au clic", "path": "Chemin dans Home Assistant", "address": "Adresse web", "entity": "Entité", "perform": "Action", "data": "Données en JSON (facultatif)", "max": "Jusqu'à 3 boutons.", "custom_note": "Cette action reste telle quelle. Modifiez-la dans le formulaire complet de la page de l'intégration.", "tap_hint": "Ce qui se passe quand on touche la bannière ou le push.", "kinds": {"none": "Rien", "navigate": "Ouvrir une page de Home Assistant", "url": "Ouvrir une adresse web", "more-info": "Afficher une entité", "perform-action": "Exécuter une action", "custom": "Autre"}, "problems": {"action_incomplete": "Remplissez le champ ci-dessus.", "data_invalid": "Les données doivent être du JSON valide, par exemple {\"brightness\": 100}.", "label_required": "Saisissez le texte du bouton.", "key_invalid": "La clé peut avoir des minuscules, des chiffres, _ et -.", "key_duplicate": "Deux boutons ont la même clé.", "dismiss_needs_dismissible": "Fermer demande « Les personnes peuvent la masquer »."}}, "common": {"copy": "Copier", "copied": "Copié.", "copy_failed": "La copie a échoué : sélectionnez le texte et copiez-le.", "save": "Enregistrer", "cancel": "Annuler", "delete": "Supprimer", "edit": "Modifier", "add": "Ajouter", "name": "Nom", "saved": "Enregistré.", "deleted": "Supprimé.", "delete_confirm": "Supprimer {name} ?", "in_use": "Utilisé par {names}. Retirez-le d'abord de ces politiques.", "valid": "Aucun problème.", "problems": "Problèmes", "yaml": "Stocké en YAML", "none": "aucun", "yes": "oui", "enabled": "Activée", "back": "Retour à la liste"}, "log_cleared_plain": "Supprimé", "severity": {"critical": "Critique", "warning": "Avertissement", "info": "Info", "passive": "Passif"}, "channel": {"banner": "Bannière", "push": "Push", "popup": "Fenêtre", "speak": "Voix", "persistent": "Notification persistante", "mail": "Courriel", "inbox": "Boîte de réception"}, "ago_now": "à l'instant", "ago_min": "il y a {n} min", "ago_hour": "il y a {n} h", "ago_day": "il y a {n} j", "in_now": "dans un instant", "in_min": "dans {n} min", "in_hour": "dans {n} h", "in_day": "dans {n} j", "state_held": "Dans le résumé de {policy}", "state_escalating_pending": "L'escalade {policy} envoie {when} si personne ne confirme", "state_escalating_sent": "L'escalade {policy} a été envoyée, personne n'a encore confirmé", "state_reminding": "Rappel ({policy}), prochain {when}", "state_snoozed": "Reporté, retour {when}", "state_acknowledged": "Confirmé", "log_created": "Créé ({severity}, {channels})", "log_escalation_sent": "Escalade envoyée : {detail}", "log_reminder_sent": "Rappel envoyé : {detail}", "log_acknowledged": "Confirmé par {detail}", "log_acknowledged_anon": "Confirmé", "log_dismissed": "Masqué par {detail}", "log_dismissed_anon": "Masqué", "log_snoozed": "Reporté par {detail}", "log_snoozed_anon": "Reporté", "log_unsnoozed": "Report terminé pour {detail}", "log_unsnoozed_anon": "Report terminé", "log_summary_sent": "Résumé envoyé sur {channel} ({n} messages)", "log_fallback_sent": "Repli envoyé : {detail}", "log_skipped": "Ignoré sur {channel} : {reason}", "log_failed": "Échec sur {channel} : {reason}", "log_expired": "Expiré", "log_cleared": "Supprimé ({reason})", "att_rule_limit": "La règle {subject} affiche 50 bannières ; {count} autres résultats sont omis.", "att_rule_entity": "La règle {subject} surveille {detail}, qui est indisponible.", "att_device_service": "{subject} : l'appareil {detail} n'a pas de service de notification dans Home Assistant.", "att_person_no_device": "{subject} n'a pas d'appareil utilisable : le push est ignoré.", "att_group_empty": "Le groupe de destinataires {subject} n'a aucun haut-parleur existant.", "att_policy_invalid": "La politique {subject} est invalide : {reason}.", "att_policy_target": "La politique {subject} nomme une audience ou un groupe qui n'existe plus.", "att_reference_missing": "{subject} utilise la politique {detail}, qui n'existe plus.", "att_reference_missing_messages": "Le message \"{subject}\" nomme une politique supprimée, donc aucune politique ne s'applique. Il se termine de lui-même ; le journal des messages le montre.", "att_reference_missing_rules": "La règle de surveillance \"{subject}\" utilise une politique supprimée. Modifiez la règle et choisissez une autre politique.", "att_speech_engine_none": "La voix sur les haut-parleurs ne peut pas fonctionner : Home Assistant n'a aucun moteur de synthèse vocale. Configurez-en un, puis choisissez-le dans Paramètres > Voix.", "att_speech_engine_choose": "La voix sur les haut-parleurs ne peut pas fonctionner : Home Assistant a plusieurs moteurs de synthèse vocale ({subject}). Choisissez-en un dans Paramètres > Voix.", "att_speech_engine_missing": "La voix sur les haut-parleurs ne peut pas fonctionner : le moteur de synthèse vocale choisi {subject} n'existe pas. Choisissez-en un autre dans Paramètres > Voix.", "att_quiet_entity_missing": "{subject} : les heures calmes suivent {detail}, absent ou indisponible, elles ne sont donc jamais actives.", "att_mail_service_missing": "Le service notify {subject} qui envoie les e-mails n'existe pas.", "att_no_critical_escalation": "Aucune politique d'escalade ne couvre les messages critiques.", "att_delivery_failed": "{count} envois sur {subject} ont échoué ces dernières 24 heures : {reason}.", "reason": {"waiting_for_condition": "attend sa condition", "ended_while_stopped": "terminé pendant que Home Assistant était arrêté", "no_recipients": "personne à qui envoyer", "channel_unavailable": "canal indisponible", "no_usable_device": "aucun appareil utilisable", "no_mail_address": "aucune adresse e-mail", "no_mail_service": "aucun service de courriel choisi", "service_not_found": "service introuvable", "channel_not_accepted": "canal refusé par le profil", "recipient_disabled": "destinataire désactivé", "presence_unknown": "présence inconnue", "person_not_found": "la personne n'existe plus", "quiet_hours": "heures calmes", "cooldown": "même texte dit il y a moins que la pause de répétition (Paramètres > Voix)", "already_spoken": "déjà dit", "popup_off": "fenêtres désactivées pour cette gravité", "no_user": "aucun utilisateur Home Assistant", "entity_missing": "haut-parleur absent", "send_failed": "échec de l'envoi", "no_tts_engine": "aucun moteur de synthèse vocale", "no_announce_entity": "aucune entité Alexa pour annoncer ou parler", "max_wait_exceeded": "attente suffisante", "no_longer_needed": "plus nécessaire", "audience_missing": "audience supprimée", "group_missing": "groupe supprimé", "dismissed": "masqué", "snoozed": "reporté", "nothing_to_say": "rien à dire", "not_clearable": "ne peut pas être repris", "device_missing": "appareil absent", "cleared": "supprimé", "expired": "expiré", "condition": "condition terminée", "dismissed_global": "masqué pour tous", "evicted": "évincé", "rule": "règle terminée", "admin": "supprimé par un administrateur", "clear_all": "supprimé avec tous", "unknown_type": "type de politique inconnu", "after_required": "aucun délai", "channels_required": "aucun canal", "channel_unknown": "canal non autorisé", "every_required": "aucun intervalle", "max_required": "aucun maximum", "window_empty": "plage vide", "when_required": "aucun déclencheur", "time_invalid": "heure invalide", "wait_invalid": "attente invalide", "user_mismatch": "mauvais utilisateur", "rate_limited": "au-delà de la limite", "duplicate": "identique à la dernière mise à jour", "target_missing": "destination absente", "target_unavailable": "destination indisponible", "channel_missing": "canal supprimé", "already_sent": "déjà envoyé", "no_destination": "aucune destination saisie"}, "hint": {"no_tts_engine": "Choisissez un moteur de synthèse vocale dans Paramètres > Voix. S'il n'y en a aucun, configurez-en d'abord un dans Home Assistant.", "send_failed": "Home Assistant ou l'appareil a refusé l'appel. Le journal de Home Assistant (cherchez heads_up) donne la cause.", "service_not_found": "Le service appelé par ce canal n'existe pas dans Home Assistant. Vérifiez que l'appareil ou l'intégration est toujours configuré.", "entity_missing": "Le haut-parleur n'est plus dans Home Assistant. Modifiez le groupe de destinataires ou l'audience qui le nomme."}, "result": {"sent": "envoyé", "held": "retenu", "skipped": "ignoré", "failed": "échec", "cleared": "supprimé", "planned": "prévu", "acknowledged": "confirmé", "dismissed": "masqué", "snoozed": "reporté", "unsnoozed": "report terminé", "escalated": "escaladé", "summary": "résumé", "fallback": "repli"}, "att_escalation_quiet": "L'escalade {subject} peut être arrêtée par les heures calmes {detail} : ajoutez une entrée Passe toujours pour ses personnes, ou restreignez l'une des deux.", "att_escalation_presence": "L'escalade {subject} peut être retenue par la présence {detail} quand ses personnes sont absentes, et ne joint alors personne.", "att_presence_conflict": "Les présences {subject} et {detail} se contredisent : les messages qui correspondent aux deux n'arrivent jamais.", "att_escalation_held": "L'escalade {subject} a été retenue, abandonnée ou envoyée discrètement {count} fois ces dernières 24 heures.", "att_escalation_unreached": "L'escalade {subject} n'a joint personne {count} fois ces dernières 24 heures.", "log_escalation_held": "Escalade {detail} arrêtée : {reason}", "log_escalation_unreached": "Escalade {detail} n'a joint personne", "by_policy": "par {policy}", "att_channel_target_missing": "Le canal {subject} envoie à {detail}, qui n'existe pas.", "att_policy_channel": "La règle {subject} nomme un canal qui n'existe plus.", "att_channel_person_missing": "{detail} : la destination du canal {subject} n'existe pas."},
    title: "Heads Up",
    my_messages: "Mes messages",
    menu: "Ouvrir la barre latérale",
    groups: { overview: "Vue d'ensemble", configuration: "Configuration", watch: "Règles de surveillance des bannières", settings: "Réglages", tests: "Test et journaux", faq: "Aide" },
    pages: { status: "État", test: "Envoi de test", rules: "Règles de surveillance", messages: "Journal des messages", audiences: "Audiences", recipients: "Destinataires", policies: "Politiques", severities: "Gravités", channels: "Canaux", general: "Général", faq: "FAQ", examples: "Exemples notify", card: "Exemples de carte", "policy-help": "Comment les règles agissent ensemble" },
    not_built: "Cette page n'est pas disponible.",
    loading: "Chargement…",
    load_failed: "La page n'a pas pu être chargée. Rechargez la page du navigateur.",
    nav_label: "Pages Heads Up",
  },
  es: {
    shared: {"buttons": {"title": "Botones", "tap": "Acción al tocar", "add": "Añadir botón", "remove": "Quitar", "label": "Texto del botón", "key": "Clave", "key_hint": "Nombra el botón en el evento heads_up_banner_action.", "dismiss": "También cierra el mensaje", "destructive": "Texto rojo (destructivo)", "require_auth": "Pide un teléfono desbloqueado (push)", "action": "Al pulsar", "path": "Ruta en Home Assistant", "address": "Dirección web", "entity": "Entidad", "perform": "Acción", "data": "Datos en JSON (opcional)", "max": "Hasta 3 botones.", "custom_note": "Esta acción se queda como está. Cámbiala en el formulario completo de la página de la integración.", "tap_hint": "Qué pasa cuando alguien toca el banner o el push.", "kinds": {"none": "Nada", "navigate": "Abrir una página de Home Assistant", "url": "Abrir una dirección web", "more-info": "Mostrar una entidad", "perform-action": "Ejecutar una acción", "custom": "Otra"}, "problems": {"action_incomplete": "Rellena el campo de arriba.", "data_invalid": "Los datos deben ser JSON válido, como {\"brightness\": 100}.", "label_required": "Escribe el texto del botón.", "key_invalid": "La clave puede tener minúsculas, dígitos, _ y -.", "key_duplicate": "Dos botones tienen la misma clave.", "dismiss_needs_dismissible": "Cerrar necesita «Se puede descartar»."}}, "common": {"copy": "Copiar", "copied": "Copiado.", "copy_failed": "No se pudo copiar: selecciona el texto y cópialo.", "save": "Guardar", "cancel": "Cancelar", "delete": "Eliminar", "edit": "Editar", "add": "Añadir", "name": "Nombre", "saved": "Guardado.", "deleted": "Eliminado.", "delete_confirm": "¿Eliminar {name}?", "in_use": "Lo usan {names}. Quítalo primero de esas políticas.", "valid": "Sin problemas.", "problems": "Problemas", "yaml": "Guardado como YAML", "none": "ninguno", "yes": "sí", "enabled": "Activa", "back": "Volver a la lista"}, "log_cleared_plain": "Borrado", "severity": {"critical": "Crítico", "warning": "Aviso", "info": "Info", "passive": "Pasivo"}, "channel": {"banner": "Aviso", "push": "Push", "popup": "Ventana", "speak": "Voz", "persistent": "Notificación persistente", "mail": "Correo", "inbox": "Bandeja de entrada"}, "ago_now": "ahora mismo", "ago_min": "hace {n} min", "ago_hour": "hace {n} h", "ago_day": "hace {n} d", "in_now": "en un momento", "in_min": "en {n} min", "in_hour": "en {n} h", "in_day": "en {n} d", "state_held": "En el resumen de {policy}", "state_escalating_pending": "El escalado {policy} envía {when} si nadie confirma", "state_escalating_sent": "El escalado {policy} se envió, nadie ha confirmado aún", "state_reminding": "Recordando ({policy}), próximo {when}", "state_snoozed": "Pospuesto, vuelve {when}", "state_acknowledged": "Confirmado", "log_created": "Creado ({severity}, {channels})", "log_escalation_sent": "Escalado enviado: {detail}", "log_reminder_sent": "Recordatorio enviado: {detail}", "log_acknowledged": "Confirmado por {detail}", "log_acknowledged_anon": "Confirmado", "log_dismissed": "Descartado por {detail}", "log_dismissed_anon": "Descartado", "log_snoozed": "Pospuesto por {detail}", "log_snoozed_anon": "Pospuesto", "log_unsnoozed": "Pospuesto terminado para {detail}", "log_unsnoozed_anon": "Pospuesto terminado", "log_summary_sent": "Resumen enviado en {channel} ({n} mensajes)", "log_fallback_sent": "Alternativa enviada: {detail}", "log_skipped": "Omitido en {channel}: {reason}", "log_failed": "Falló en {channel}: {reason}", "log_expired": "Caducado", "log_cleared": "Borrado ({reason})", "att_rule_limit": "La regla {subject} muestra 50 banners; se omiten {count} coincidencias más.", "att_rule_entity": "La regla {subject} vigila {detail}, que no está disponible.", "att_device_service": "{subject}: el dispositivo {detail} no tiene servicio de notificación en Home Assistant.", "att_person_no_device": "{subject} no tiene dispositivo utilizable: el push se omite.", "att_group_empty": "El grupo de destinatarios {subject} no tiene ningún altavoz que exista.", "att_policy_invalid": "La política {subject} no es válida: {reason}.", "att_policy_target": "La política {subject} nombra una audiencia o grupo que ya no existe.", "att_reference_missing": "{subject} usa la política {detail}, que ya no existe.", "att_reference_missing_messages": "El mensaje \"{subject}\" nombra una política eliminada, por lo que no se aplica ninguna política. Termina por sí solo; el registro de mensajes lo muestra.", "att_reference_missing_rules": "La regla de vigilancia \"{subject}\" usa una política eliminada. Edita la regla y elige otra política.", "att_speech_engine_none": "La voz en altavoces no puede funcionar: Home Assistant no tiene ningún motor de texto a voz. Configura uno y elígelo en Ajustes > Voz.", "att_speech_engine_choose": "La voz en altavoces no puede funcionar: Home Assistant tiene varios motores de texto a voz ({subject}). Elige uno en Ajustes > Voz.", "att_speech_engine_missing": "La voz en altavoces no puede funcionar: el motor de texto a voz elegido {subject} no existe. Elige otro en Ajustes > Voz.", "att_quiet_entity_missing": "{subject}: las horas de silencio siguen a {detail}, que falta o no está disponible, así que nunca hay silencio.", "att_mail_service_missing": "El servicio notify {subject} que envía los correos no existe.", "att_no_critical_escalation": "Ninguna política de escalado cubre los mensajes críticos.", "att_delivery_failed": "{count} envíos por {subject} fallaron en las últimas 24 horas: {reason}.", "reason": {"waiting_for_condition": "espera su condición", "ended_while_stopped": "terminó mientras Home Assistant estaba detenido", "no_recipients": "nadie a quien enviar", "channel_unavailable": "canal no disponible", "no_usable_device": "ningún dispositivo utilizable", "no_mail_address": "sin dirección de correo", "no_mail_service": "sin servicio de correo elegido", "service_not_found": "servicio no encontrado", "channel_not_accepted": "canal no aceptado por el perfil", "recipient_disabled": "destinatario desactivado", "presence_unknown": "presencia desconocida", "person_not_found": "la persona ya no existe", "quiet_hours": "horas de silencio", "cooldown": "mismo texto dicho hace menos que la pausa de repetición (Ajustes > Voz)", "already_spoken": "ya dicho", "popup_off": "ventanas desactivadas para esta gravedad", "no_user": "sin usuario de Home Assistant", "entity_missing": "falta el altavoz", "send_failed": "falló el envío", "no_tts_engine": "sin motor de texto a voz", "no_announce_entity": "sin entidad de Alexa para anunciar o hablar", "max_wait_exceeded": "esperó lo suficiente", "no_longer_needed": "ya no hace falta", "audience_missing": "audiencia borrada", "group_missing": "grupo borrado", "dismissed": "descartado", "snoozed": "pospuesto", "nothing_to_say": "nada que decir", "not_clearable": "no se puede retirar", "device_missing": "falta el dispositivo", "cleared": "borrado", "expired": "caducado", "condition": "condición terminada", "dismissed_global": "descartado para todos", "evicted": "desalojado", "rule": "regla terminada", "admin": "borrado por un administrador", "clear_all": "borrado con todos", "unknown_type": "tipo de política desconocido", "after_required": "sin tiempo", "channels_required": "sin canales", "channel_unknown": "canal no permitido", "every_required": "sin intervalo", "max_required": "sin máximo", "window_empty": "franja vacía", "when_required": "sin disparador", "time_invalid": "hora no válida", "wait_invalid": "espera no válida", "user_mismatch": "usuario incorrecto", "rate_limited": "por encima del límite", "duplicate": "igual que la última actualización", "target_missing": "falta el destino", "target_unavailable": "destino no disponible", "channel_missing": "canal eliminado", "already_sent": "ya enviado", "no_destination": "sin destino indicado"}, "hint": {"no_tts_engine": "Elige un motor de texto a voz en Ajustes > Voz. Si no hay ninguno, configura primero uno en Home Assistant.", "send_failed": "Home Assistant o el dispositivo rechazó la llamada. El registro de Home Assistant (busca heads_up) indica la causa.", "service_not_found": "El servicio que llama este canal no existe en Home Assistant. Comprueba que el dispositivo o la integración sigue configurado.", "entity_missing": "El altavoz ya no está en Home Assistant. Edita el grupo de destinatarios o la audiencia que lo nombra."}, "result": {"sent": "enviado", "held": "retenido", "skipped": "omitido", "failed": "falló", "cleared": "borrado", "planned": "previsto", "acknowledged": "confirmado", "dismissed": "descartado", "snoozed": "pospuesto", "unsnoozed": "pospuesto terminado", "escalated": "escalado", "summary": "resumen", "fallback": "alternativa"}, "att_escalation_quiet": "El escalado {subject} puede quedar atrapado por las horas de silencio {detail}: añade una entrada Siempre pasa para sus personas, o limita una de las dos.", "att_escalation_presence": "El escalado {subject} puede quedar retenido por la presencia {detail} cuando sus personas están fuera, y entonces no llega a nadie.", "att_presence_conflict": "Las presencias {subject} y {detail} se contradicen: los mensajes que encajan con ambas nunca llegan.", "att_escalation_held": "El escalado {subject} fue retenido, descartado o enviado en silencio {count} veces en las últimas 24 horas.", "att_escalation_unreached": "El escalado {subject} no llegó a nadie {count} veces en las últimas 24 horas.", "log_escalation_held": "Escalado {detail} atrapado: {reason}", "log_escalation_unreached": "Escalado {detail} no llegó a nadie", "by_policy": "por {policy}", "att_channel_target_missing": "El canal {subject} envía a {detail}, que no existe.", "att_policy_channel": "La política {subject} nombra un canal que ya no existe.", "att_channel_person_missing": "{detail}: el destino del canal {subject} no existe."},
    title: "Heads Up",
    my_messages: "Mis mensajes",
    menu: "Abrir la barra lateral",
    groups: { overview: "Resumen", configuration: "Configuración", watch: "Reglas de vigilancia de avisos", settings: "Ajustes", tests: "Prueba y registros", faq: "Ayuda" },
    pages: { status: "Estado", test: "Envío de prueba", rules: "Reglas de vigilancia", messages: "Registro de mensajes", audiences: "Audiencias", recipients: "Destinatarios", policies: "Políticas", severities: "Gravedades", channels: "Canales", general: "General", faq: "Preguntas", examples: "Ejemplos de notify", card: "Ejemplos de tarjeta", "policy-help": "Cómo actúan juntas las reglas" },
    not_built: "Esta página no está disponible.",
    loading: "Cargando…",
    load_failed: "No se pudo cargar la página. Recarga la página del navegador.",
    nav_label: "Páginas de Heads Up",
  },
};

// The table of a language, English where a key is missing.
export function table(strings, language) {
  const code = String(language || "en").split("-")[0];
  const own = strings[code] || {};
  const base = strings.en;
  return new Proxy(own, {
    get: (target, key) => (key in target ? target[key] : base[key]),
    has: (target, key) => key in target || key in base,
  });
}

export function groupOf(page) {
  return NAV.find((group) => group.pages.includes(page)) || null;
}

// The page for a route path such as "/general" or a group such as "/settings" (its first page);
// unknown paths show the first page.
export function pageFromPath(path) {
  const id = String(path || "").split("/").filter(Boolean)[0];
  if (groupOf(id)) return id;
  if (OLD_GROUPS[id]) return OLD_GROUPS[id];
  const group = NAV.find((g) => g.id === id);
  return group ? group.pages[0] : DEFAULT_PAGE;
}

// The second row: the pages of the group, or nothing for a group with one page (D-103).
export function secondRow(page) {
  const group = groupOf(page);
  return group && group.pages.length > 1 ? group.pages : [];
}

export function pageUrl(page) {
  return `${BASE_PATH}/${page}`;
}

export function moduleUrl(base, version, file) {
  return `${base}/${file}?v=${version}`;
}


// Shared wording of the pages (the tables are in STRINGS.<language>.shared). The server sends
// structured fields and no text (D-118).
const MIN = 60000;
const HOUR = 60 * MIN;
const DAY = 24 * HOUR;

function fillIn(text, params) {
  return Object.entries(params).reduce((out, [key, value]) => out.replace(`{${key}}`, value ?? ""), text);
}

export function timeAgo(iso, now, s) {
  const diff = now - Date.parse(iso);
  if (diff < MIN) return s.ago_now;
  if (diff < HOUR) return fillIn(s.ago_min, { n: Math.floor(diff / MIN) });
  if (diff < DAY) return fillIn(s.ago_hour, { n: Math.floor(diff / HOUR) });
  return fillIn(s.ago_day, { n: Math.floor(diff / DAY) });
}

export function inTime(iso, now, s) {
  const diff = Date.parse(iso) - now;
  if (!iso || diff < MIN) return s.in_now;
  if (diff < HOUR) return fillIn(s.in_min, { n: Math.ceil(diff / MIN) });
  if (diff < DAY) return fillIn(s.in_hour, { n: Math.round(diff / HOUR) });
  return fillIn(s.in_day, { n: Math.round(diff / DAY) });
}

export function reasonText(code, s) {
  return (code && s.reason[code]) || code || "";
}

export function reasonHint(code, s) {
  return (code && s.hint && s.hint[code]) || "";
}

// A channel of the user's own that has no name here, such as a deleted one, without the prefix
// of its ID: the prefix belongs to calls, not to the panel (D-315).
export function shortName(channel) {
  return String(channel).replace(/^custom_/, "");
}

function ownFallback(names) {
  return new Proxy(names, {
    get: (target, key) => target[key] ?? (typeof key === "string" && key.startsWith("custom_") ? shortName(key) : undefined),
  });
}

// The names of the user's own channels, in the tables that name channels (D-301).
export function withChannels(table, names) {
  const out = { ...table };
  for (const key of ["channel", "channel_names"]) if (out[key]) out[key] = ownFallback({ ...out[key], ...names });
  return out;
}

export function channelName(channel, s) {
  return s.channel[channel] || channel;
}

export function stateText(state, now, s) {
  const when = state.due || state.until ? inTime(state.due || state.until, now, s) : "";
  const policy = state.policy || "";
  switch (state.state) {
    case "held":
      return fillIn(s.state_held, { policy });
    case "escalating":
      return state.phase === "sent"
        ? fillIn(s.state_escalating_sent, { policy })
        : fillIn(s.state_escalating_pending, { policy, when });
    case "reminding":
      return fillIn(s.state_reminding, { policy, when });
    case "snoozed":
      return fillIn(s.state_snoozed, { when });
    default:
      return s.state_acknowledged;
  }
}

export function logText(entry, s) {
  const [first, second] = String(entry.detail ?? "").split("|");
  const named = (key) => (entry.detail ? fillIn(s[key], { detail: entry.detail }) : s[`${key}_anon`]);
  switch (entry.kind) {
    case "created":
      return fillIn(s.log_created, {
        severity: s.severity[entry.severity] || entry.severity,
        channels: String(entry.detail ?? "").split(",").map((c) => channelName(c, s)).join(", "),
      });
    case "acknowledged":
    case "dismissed":
    case "snoozed":
    case "unsnoozed":
      return named(`log_${entry.kind}`);
    case "escalation_sent":
    case "reminder_sent":
    case "fallback_sent":
      return fillIn(s[`log_${entry.kind}`], { detail: entry.detail });
    case "escalation_held":
      return fillIn(s.log_escalation_held, { detail: first, reason: reasonText(second, s) });
    case "escalation_unreached":
      return fillIn(s.log_escalation_unreached, { detail: entry.detail });
    case "summary_sent":
      return fillIn(s.log_summary_sent, { channel: channelName(first, s), n: second });
    case "skipped":
    case "failed":
      return fillIn(s[`log_${entry.kind}`], { channel: channelName(first, s), reason: reasonText(second, s) });
    case "cleared":
      // A plain clear needs no reason in brackets.
      return entry.detail && entry.detail !== "cleared"
        ? fillIn(s.log_cleared, { reason: reasonText(entry.detail, s) })
        : s.log_cleared_plain;
    default:
      return s.log_expired;
  }
}

export function attentionText(item, s) {
  // A missing policy reads differently for a message (it ends by itself) and for a watch rule
  // (it needs a new policy), so the page of the item picks the sentence.
  const text = s[`att_${item.kind}_${item.page}`] || s[`att_${item.kind}`] || item.kind;
  return fillIn(text, {
    subject: item.kind === "delivery_failed" ? channelName(item.subject, s) : item.subject,
    detail: item.detail,
    count: item.count,
    reason: reasonText(item.detail, s),
  });
}

export function messageTitle(message) {
  return message.title || message.message || message.id;
}

const CSS = `
:host { display: block; min-height: 100vh; background: var(--primary-background-color); color: var(--primary-text-color);
  font-family: var(--paper-font-body1_-_font-family, Roboto, sans-serif); }
header { display: flex; align-items: center; gap: 8px; height: 56px; padding: 0 12px; background: var(--app-header-background-color, var(--primary-color));
  color: var(--app-header-text-color, var(--text-primary-color, #fff)); }
header h1 { font-size: 20px; font-weight: 500; margin: 0; }
button { font: inherit; cursor: pointer; }
.menu { min-width: 48px; min-height: 48px; border: none; background: transparent; color: inherit; font-size: 22px; }
nav .row { display: flex; gap: 4px; overflow-x: auto; padding: 0 8px; background: var(--card-background-color); border-bottom: 1px solid var(--divider-color); }
nav button { min-height: 48px; padding: 0 14px; border: none; border-bottom: 3px solid transparent; background: transparent; color: var(--secondary-text-color); white-space: nowrap; }
nav button[aria-current="page"] { color: var(--primary-color); border-bottom-color: var(--primary-color); font-weight: 600; }
nav .second { gap: 8px; max-width: 900px; margin: 0 auto; padding: 12px 16px 0; background: transparent; border-bottom: none; }
nav .second button { min-height: 36px; padding: 0 16px; border: 1px solid var(--divider-color); border-radius: 18px; background: transparent; color: var(--primary-text-color); font-weight: 400; }
nav .second button[aria-current="page"] { background: var(--primary-color); border-color: var(--primary-color); color: var(--text-primary-color, #fff); font-weight: 500; }
@media (max-width: 480px) {
  /* Every group stays visible and tappable instead of scrolling out of sight. */
  nav .row { flex-wrap: wrap; overflow-x: visible; }
  nav .row button { flex: 1 1 auto; }
}
nav button:focus-visible, .menu:focus-visible { outline: 3px solid var(--primary-color); outline-offset: -3px; }
main { max-width: 900px; margin: 0 auto; padding: 16px; }
.note { color: var(--secondary-text-color); padding: 24px 0; }
`;

function node(tag, props = {}, children = []) {
  const created = document.createElement(tag);
  Object.assign(created, props);
  for (const child of children) created.append(child);
  return created;
}

// vitest runs without a DOM: the class only needs a base there.
const Base = typeof HTMLElement !== "undefined" ? HTMLElement : class {};

// A copy of a strings table whose severity words (`severity`, `severity_names`, `severities`) use
// the labels of the Severities page; the Severities page itself keeps the built-in names.
export function withLabels(table, labels) {
  if (!labels || Object.keys(labels).length === 0) return table;
  const out = { ...table };
  for (const key of ["severity", "severity_names"]) {
    if (out[key] && typeof out[key] === "object") out[key] = { ...out[key], ...labels };
  }
  return out;
}

class HeadsUpPanel extends Base {
  constructor() {
    super();
    this._hass = null;
    this._page = null;
    this._mounted = null;
    this._token = 0;
    this.attachShadow({ mode: "open" });
  }

  set hass(value) {
    this._hass = value;
    if (!this._built) this._build();
    this._mounted?.setHass?.(value);
  }

  get hass() {
    return this._hass;
  }

  set narrow(value) {
    this._narrow = value;
    if (this._built) this._renderHeader();
  }

  set route(value) {
    this._route = value;
    if (this._built) this._open(pageFromPath(value?.path));
  }

  set panel(value) {
    this._config = value?.config || {};
  }

  get _t() {
    return table(STRINGS, this._hass?.language);
  }

  _build() {
    this._built = true;
    const root = this.shadowRoot;
    root.append(node("style", { textContent: CSS }));
    this._header = node("header");
    this._nav = node("nav");
    this._main = node("main");
    root.append(this._header, this._nav, this._main);
    this._renderHeader();
    this._open(pageFromPath(this._route?.path));
    this._firstOpening();
  }

  _renderHeader() {
    const t = this._t;
    this._header.replaceChildren();
    if (this._narrow) {
      const menu = node("button", { type: "button", className: "menu", textContent: "☰" });
      menu.setAttribute("aria-label", t.menu);
      menu.addEventListener("click", () =>
        this.dispatchEvent(new CustomEvent("hass-toggle-menu", { bubbles: true, composed: true })),
      );
      this._header.append(menu);
    }
    this._header.append(node("h1", { textContent: t.title }));
  }

  _renderNav() {
    const t = this._t;
    this._nav.replaceChildren();
    this._nav.setAttribute("aria-label", t.nav_label);
    const first = node("div", { className: "row" });
    if (!isAdmin(this._hass)) {
      for (const page of USER_PAGES) {
        const button = node("button", { type: "button", textContent: page === DEFAULT_PAGE ? t.groups.overview : t.my_messages });
        if (page === this._page) button.setAttribute("aria-current", "page");
        button.addEventListener("click", () => this.navigate(page));
        first.append(button);
      }
      this._nav.append(first);
      return;
    }
    const group = groupOf(this._page);
    for (const g of NAV) {
      const button = node("button", { type: "button", textContent: t.groups[g.id] });
      if (g === group) button.setAttribute("aria-current", "page");
      button.addEventListener("click", () => this.navigate(g.pages[0]));
      first.append(button);
    }
    this._nav.append(first);
    const pages = secondRow(this._page);
    if (pages.length > 0) {
      const second = node("div", { className: "row second" });
      for (const page of pages) {
        const button = node("button", { type: "button", textContent: t.pages[page] });
        if (page === this._page) button.setAttribute("aria-current", "page");
        button.addEventListener("click", () => this.navigate(page));
        second.append(button);
      }
      this._nav.append(second);
    }
  }

  // The introduction is a tour inside the Overview (D-244). On the first opening any other page
  // goes to the Overview, where the tour shows; it never covers the page.
  async _firstOpening() {
    if (!isAdmin(this._hass)) return; // the tour explains the configuration pages
    try {
      const welcome = await this._hass.callWS({ type: "heads_up/welcome_get" });
      // The route arrives after the first `hass`, so the page is read when the answer is in.
      if (welcome.show && this._page !== DEFAULT_PAGE) this.navigate(DEFAULT_PAGE);
    } catch (err) {
      // The tour is a convenience: a failure must not block the panel.
    }
  }

  // The Overview in tour mode, from Settings or from its own hint.
  openWelcome() {
    this.navigate(DEFAULT_PAGE, { tour: "1" });
  }

  // `query` filters the page it opens, such as { audience: key } for the Message Log.
  navigate(page, query) {
    const search = query ? `?${new URLSearchParams(query)}` : "";
    history.pushState(null, "", `${pageUrl(page)}${search}`);
    window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
    this._open(page);
  }

  async _open(requested) {
    const page = isAdmin(this._hass) ? requested : userPage(requested);
    if (page === this._page && this._mounted) return;
    this._page = page;
    this._renderNav();
    const t = this._t;
    const token = ++this._token;
    this._mounted?.destroy?.();
    this._mounted = null;
    this._main.replaceChildren(node("div", { className: "note", textContent: t.loading }));
    const file = isAdmin(this._hass) ? MODULES[page] : "mine.js";
    if (!file) {
      this._main.replaceChildren(node("div", { className: "note", textContent: t.not_built }));
      return;
    }
    try {
      const base = this._config?.base ?? "/heads_up/panel";
      const version = this._config?.v ?? "";
      const mod = await import(moduleUrl(base, version, file));
      // The helpers the editor pages share are loaded once, under the same versioned URL scheme.
      this._ui ||= await import(moduleUrl(base, version, "ui.js"));
      if (token !== this._token) return; // another page was opened meanwhile
      // Labels of the Severities page replace the severity words of every page (D-223).
      let labels = {};
      try {
        const display = await this._hass.callWS({ type: "heads_up/severity_display" });
        labels = Object.fromEntries(Object.entries(display || {}).filter(([, v]) => v?.label).map(([k, v]) => [k, v.label]));
      } catch (err) {
        labels = {};
      }
      if (token !== this._token) return;
      let own = [];
      try {
        own = (await this._hass.callWS({ type: "heads_up/custom_channels" })) || [];
      } catch (err) {
        own = [];
      }
      if (token !== this._token) return;
      const channels = Object.fromEntries(own.map((c) => [c.id, c.name]));
      const personal = own.filter((c) => c.per_person).map((c) => c.id);
      const named = (source) => withChannels(withLabels(source, labels), channels);
      const container = node("div");
      this._main.replaceChildren(container);
      this._mounted = mod.mount(container, {
        hass: this._hass,
        t: named(table(mod.STRINGS, this._hass?.language)),
        s: named(this._t.shared),
        customChannels: channels,
        personalChannels: personal,
        ui: this._ui,
        page,
        language: this._hass?.language,
        fmt: { timeAgo, inTime, stateText, logText, attentionText, reasonText, reasonHint, channelName, messageTitle },
        navigate: (target, query) => this.navigate(target, query),
        openWelcome: () => this.openWelcome(),
        loadModule: (file) => import(moduleUrl(base, version, file)),
        tableFor: (module) => named(table(module.STRINGS, this._hass?.language)),
      });
    } catch (err) {
      if (token === this._token) this._main.replaceChildren(node("div", { className: "note", textContent: t.load_failed }));
    }
  }
}

// The element is named after the version of the panel files, like the name the server registers.
// A browser cannot replace a defined element, so a page left open during an update would go on
// using the old script; a new name makes Home Assistant use the new one.
export function elementName(url) {
  const version = new URL(url).searchParams.get("v");
  return version ? `heads-up-panel-${version.split("-").pop()}` : "heads-up-panel";
}

const ELEMENT = elementName(import.meta.url);
if (typeof customElements !== "undefined" && !customElements.get(ELEMENT)) {
  customElements.define(ELEMENT, HeadsUpPanel);
}
