// Heads Up panel: Test send page (D-101, D-120). A preview of a call and the one real send.

export const STRINGS = {
  en: {
    title: "Test send",
    intro: "Try a call before you put it in an automation. The preview shows what would happen now, with the real clock and the real presence. Nothing is sent until you press Send test.",
    content: "Content",
    mode_label: "Editor",
    mode_visual: "Visual editor",
    mode_yaml: "YAML editor",
    send_title: "Send",
    look: "Look",
    f_subtitle: "Subtitle (optional)",
    f_icon: "Icon (optional, like mdi:door)",
    f_color: "Color (optional, #rrggbb)",
    f_icon_url: "Sender icon (optional, a URL or a path)",
    f_image: "Image (optional, a URL or a path)",
    f_progress: "Progress bar from an entity (optional)",
    f_progress_min: "Bar empty at this value (default 0)",
    f_progress_max: "Bar full at this value (default 100)",
    f_progress_value: "Fixed value (instead of an entity)",
    f_progress_interval: "Seconds between two updates (1 to 300, empty: the Channels setting)",
    f_progress_auto: "Update the bar by itself while the entity changes",
    f_timeout: "Lifetime in minutes (optional)",
    timeout_hint: "Without it a test message ends after 10 minutes.",
    f_snooze_minutes: "Snooze choices in minutes",
    f_snooze_custom: "Viewers may choose the duration",
    extra_hint: "Kept from the YAML and not shown in the form: {keys}.",
    f_title: "Title (optional)",
    f_message: "Message",
    f_tts: "Spoken text (optional, speech only)",
    f_volume: "Volume (optional, speech only; media players)",
    volume_unchanged: "Leave as it is",
    f_mail_subject: "Mail subject (optional, mail only)",
    f_mail_body: "Mail text (optional, mail only)",
    call: "The call",
    severity: "Severity",
    tag: "Tag (optional)",
    channels: "Channels",
    policy: "Manual policy",
    policy_none: "None",
    match_automatic: "Match policies automatically",
    match_automatic_hint: "On: policies that match the severity or tags of the message apply automatically. Off: only the manual policies apply, and none if you pick no manual policy. Manual policies always apply.",
    who: "Who, per channel",
    banner_hint: "Banner: no target shows it to everyone; choose an audience or persons to limit it. An audience counts the people it has when the message is created.",
    target_channel: "Channel {channel}",
    target_audience: "Audience",
    target_recipients: "Recipients",
    target_persistent: "No target: it goes to everyone.",
    target_custom: "{channel}: no target, it sends to its own destination.",
    audience_now: "Right now: {names}",
    audience_nobody: "Right now: nobody",
    recipients_count: "{n} chosen",
    result: "Result",
    recipient: "Recipient",
    channel: "Channel",
    all_recipients: "everyone",
    nobody: "nobody",
    held_summary: "Held on every channel for the summary of {policy}.",
    held_until: "held until {when}",
    note_quiet: "quietly",
    via: "Fallback {policy}",
    summary: "Summary",
    policies_applied: "Policies that apply",
    none_applied: "No policy applies.",
    later: "Later steps",
    none_later: "No later step.",
    later_escalation: "Escalation {policy}: after {n} min unless someone acknowledges, also on {channels}.",
    later_reminder: "Reminder {policy}: every {n} min, at most {m} times{channels}.",
    later_away: "Presence {policy}: held until the people it waits for are where it expects them{wait}.",
    later_fallback: "Fallback {policy}: if {when}, it is sent on {channels} instead.",
    later_summarize_every: "Summary {policy}: one summary {n} min after the first held message.",
    later_summarize_at: "Summary {policy}: one summary every day at {time}.",
    later_only: ", only on {channels}",
    later_wait: ", for at most {n} min",
    when_no_audience: "the audience is empty",
    when_failed: "delivery fails",
    when_both: "the audience is empty or delivery fails",
    yaml: "The call as YAML",
    copy: "Copy call",
    copied: "Copied.",
    copy_failed: "Copying is not possible here. Select the text.",
    send: "Send test",
    yaml_in: "Test a pasted call",
    yaml_in_hint: "Paste an action step or only its data. Templates such as {{ trigger.entity_id }} are rendered with the sample values below, as Home Assistant does before it calls the action, and the plan shows what would happen now. Nothing is sent by the plan.",
    yaml_vars: "Sample values (YAML, optional)",
    yaml_vars_hint: "The variables the templates can use, for example trigger with entity_id and to_state.",
    plan_pasted: "Show plan",
    send_pasted: "Send test",
    rendered: "The call after the templates are rendered",
    push_level: "push level {level}",
    send_hint: "Sends one real message with the marker: the title starts with Test, the tag is test, and it ends after 10 minutes unless you set a lifetime. Policies apply.",
    sent: "Sent {id}: {summary}",
    what_happened: "What happened",
    outcome_waiting: "Waiting for the delivery…",
    outcome_none: "No delivery was recorded yet. Open Message Log for the trace.",
    log_hint: "A failed delivery is also written to the Home Assistant log (Settings > System > Logs, search for heads_up).",
    clear: "Clear the test message",
    cleared: "Cleared.",
    preview_failed: "The preview is not available: {text}",
    send_failed: "Sending failed: {text}",
    valid: "The call is valid.",
    problems: { progress_both: "Choose an entity or a fixed value for the progress bar, not both.", message_required: "Enter a message.", channels_required: "Choose at least one channel.", target_required: "{channel} needs a target.", target_exclusive: "{channel}: give either an audience or recipients." },
    tag_hint: "A label for the message, for example water or laundry. Policies can apply to chosen tags, a card can show only banners with one tag, and clearing can remove every message with a tag. Leave it empty for none. This tag decides which policies the preview applies; the test message itself always gets the tag test.",
    behaviour_none: "Nothing here applies: mail and speech cannot be taken back, dismissed or snoozed.",
    behaviour_some: "Mail and speech ignore these choices; the other channels use them.",
    behaviour: "Behaviour",
    dismiss_label: "Dismiss for",
    snooze_label: "Snooze for",
    who_default: "Use the default from Settings",
    who_off: "Nobody",
    who_user: "Only that person",
    who_everyone: "Everyone",
    behaviour_hint: "These choices apply to the real send. The result table does not change with them.",
    pinned_hint: "Nobody can close it. It ends by its timeout, its condition or a clear action; the test message still ends after 10 minutes.",
    ack_title: "Acknowledgement",
    ack_yes: "Someone has to acknowledge it: {policies} escalate or repeat the message until then. Pushes get an Acknowledge button and the card shows one.",
    ack_no: "Nothing waits for an acknowledgement, because no escalation or reminder policy applies. Acknowledging is not a setting of the call: add an Escalation or Reminder policy for this severity and tag, or choose one under Policy.",
  },
  de: {
    title: "Testsenden",
    intro: "Probiere einen Aufruf aus, bevor du ihn in eine Automation übernimmst. Die Vorschau zeigt, was jetzt passieren würde, mit der echten Uhrzeit und der echten Anwesenheit. Gesendet wird erst, wenn du Test senden drückst.",
    content: "Inhalt",
    mode_label: "Editor",
    mode_visual: "Visueller Editor",
    mode_yaml: "YAML-Editor",
    send_title: "Senden",
    look: "Aussehen",
    f_subtitle: "Untertitel (optional)",
    f_icon: "Symbol (optional, wie mdi:door)",
    f_color: "Farbe (optional, #rrggbb)",
    f_icon_url: "Absender-Symbol (optional, eine URL oder ein Pfad)",
    f_image: "Bild (optional, eine URL oder ein Pfad)",
    f_progress: "Fortschrittsbalken aus einer Entität (optional)",
    f_progress_min: "Balken leer bei diesem Wert (Standard 0)",
    f_progress_max: "Balken voll bei diesem Wert (Standard 100)",
    f_progress_value: "Fester Wert (statt einer Entität)",
    f_progress_interval: "Sekunden zwischen zwei Updates (1 bis 300, leer: Einstellung der Kanäle)",
    f_progress_auto: "Den Balken selbst aktualisieren, solange sich die Entität ändert",
    f_timeout: "Lebensdauer in Minuten (optional)",
    timeout_hint: "Ohne Angabe endet eine Testnachricht nach 10 Minuten.",
    f_snooze_minutes: "Wahl für Später, in Minuten",
    f_snooze_custom: "Betrachter dürfen die Dauer wählen",
    extra_hint: "Aus dem YAML übernommen und im Formular nicht gezeigt: {keys}.",
    f_title: "Titel (optional)",
    f_message: "Meldung",
    f_tts: "Gesprochener Text (optional, nur Sprache)",
    f_volume: "Lautstärke (optional, nur Sprache; Mediaplayer)",
    volume_unchanged: "Unverändert lassen",
    f_mail_subject: "Mail-Betreff (optional, nur Mail)",
    f_mail_body: "Mail-Text (optional, nur Mail)",
    call: "Der Aufruf",
    severity: "Schweregrad",
    tag: "Tag (optional)",
    channels: "Kanäle",
    policy: "Manuelle Richtlinie",
    policy_none: "Keine",
    match_automatic: "Richtlinien automatisch zuordnen",
    match_automatic_hint: "An: Richtlinien, die zu Schweregrad oder Tags der Meldung passen, gelten automatisch. Aus: Es gelten nur die manuellen Richtlinien, ohne manuelle Richtlinie keine. Manuelle Richtlinien gelten immer.",
    who: "Wer, je Kanal",
    banner_hint: "Banner: ohne Ziel sehen es alle; wähle eine Zielgruppe oder Personen, um es einzuschränken. Eine Zielgruppe zählt die Personen, die sie beim Erstellen der Meldung hat.",
    target_channel: "Kanal {channel}",
    target_audience: "Zielgruppe",
    target_recipients: "Empfänger",
    target_persistent: "Kein Ziel: geht an alle.",
    target_custom: "{channel}: kein Ziel, sendet an sein eigenes Ziel.",
    audience_now: "Jetzt: {names}",
    audience_nobody: "Jetzt: niemand",
    recipients_count: "{n} gewählt",
    result: "Ergebnis",
    recipient: "Empfänger",
    channel: "Kanal",
    all_recipients: "alle",
    nobody: "niemand",
    held_summary: "Auf jedem Kanal für die Zusammenfassung von {policy} zurückgehalten.",
    held_until: "zurückgehalten bis {when}",
    note_quiet: "leise",
    via: "Ersatz {policy}",
    summary: "Zusammenfassung",
    policies_applied: "Richtlinien, die gelten",
    none_applied: "Keine Richtlinie gilt.",
    later: "Spätere Schritte",
    none_later: "Kein späterer Schritt.",
    later_escalation: "Eskalation {policy}: nach {n} Min., wenn niemand bestätigt, auch auf {channels}.",
    later_reminder: "Erinnerung {policy}: alle {n} Min., höchstens {m} Mal{channels}.",
    later_away: "Anwesenheit {policy}: zurückgehalten, bis die Personen dort sind, wo sie es erwartet{wait}.",
    later_fallback: "Ersatz {policy}: wenn {when}, wird stattdessen auf {channels} gesendet.",
    later_summarize_every: "Zusammenfassung {policy}: eine Zusammenfassung {n} Min. nach der ersten zurückgehaltenen Meldung.",
    later_summarize_at: "Zusammenfassung {policy}: eine Zusammenfassung jeden Tag um {time}.",
    later_only: ", nur auf {channels}",
    later_wait: ", höchstens {n} Min.",
    when_no_audience: "die Zielgruppe leer ist",
    when_failed: "die Zustellung fehlschlägt",
    when_both: "die Zielgruppe leer ist oder die Zustellung fehlschlägt",
    yaml: "Der Aufruf als YAML",
    copy: "Aufruf kopieren",
    copied: "Kopiert.",
    copy_failed: "Kopieren ist hier nicht möglich. Markiere den Text.",
    send: "Test senden",
    yaml_in: "Einen eingefügten Aufruf testen",
    yaml_in_hint: "Füge einen Aktionsschritt oder nur dessen Daten ein. Templates wie {{ trigger.entity_id }} werden mit den Beispielwerten unten gerendert, so wie Home Assistant es vor dem Aufruf der Aktion tut, und der Plan zeigt, was jetzt passieren würde. Der Plan sendet nichts.",
    yaml_vars: "Beispielwerte (YAML, optional)",
    yaml_vars_hint: "Die Variablen, die die Templates nutzen können, zum Beispiel trigger mit entity_id und to_state.",
    plan_pasted: "Plan anzeigen",
    send_pasted: "Test senden",
    rendered: "Der Aufruf nach dem Rendern der Templates",
    push_level: "Push-Stufe {level}",
    send_hint: "Sendet eine echte Meldung mit der Markierung: Der Titel beginnt mit Test, der Tag ist test, und sie endet nach 10 Minuten, wenn du keine Lebensdauer angibst. Richtlinien gelten.",
    sent: "Gesendet {id}: {summary}",
    what_happened: "Was passiert ist",
    outcome_waiting: "Warte auf die Zustellung…",
    outcome_none: "Noch keine Zustellung aufgezeichnet. Öffne das Meldungsprotokoll für den Ablauf.",
    log_hint: "Eine fehlgeschlagene Zustellung steht auch im Home-Assistant-Protokoll (Einstellungen > System > Protokolle, nach heads_up suchen).",
    clear: "Testmeldung entfernen",
    cleared: "Entfernt.",
    preview_failed: "Die Vorschau ist nicht verfügbar: {text}",
    send_failed: "Senden fehlgeschlagen: {text}",
    valid: "Der Aufruf ist gültig.",
    problems: { progress_both: "Wähle für den Fortschrittsbalken eine Entität oder einen festen Wert, nicht beides.", message_required: "Gib eine Meldung ein.", channels_required: "Wähle mindestens einen Kanal.", target_required: "{channel} braucht ein Ziel.", target_exclusive: "{channel}: gib entweder eine Zielgruppe oder Empfänger an." },
    tag_hint: "Ein Etikett für die Meldung, zum Beispiel water oder laundry. Richtlinien können für bestimmte Tags gelten, eine Karte kann nur Banner mit einem Tag zeigen, und beim Entfernen lassen sich alle Meldungen mit einem Tag entfernen. Leer lassen für keins. Dieser Tag bestimmt, welche Richtlinien die Vorschau anwendet; die Testmeldung selbst bekommt immer den Tag test.",
    behaviour_none: "Hier gilt nichts: E-Mail und Sprache lassen sich nicht zurücknehmen, ausblenden oder zurückstellen.",
    behaviour_some: "E-Mail und Sprache ignorieren diese Auswahl; die anderen Kanäle nutzen sie.",
    behaviour: "Verhalten",
    dismiss_label: "Schließen gilt für",
    snooze_label: "Zurückstellen gilt für",
    who_default: "Standard aus den Einstellungen",
    who_off: "Niemand",
    who_user: "Nur diese Person",
    who_everyone: "Alle",
    behaviour_hint: "Diese Auswahl gilt für das echte Senden. Die Ergebnistabelle ändert sich dadurch nicht.",
    pinned_hint: "Niemand kann sie schließen. Sie endet durch ihr Zeitlimit, ihre Bedingung oder eine Löschaktion; die Testmeldung endet trotzdem nach 10 Minuten.",
    ack_title: "Bestätigung",
    ack_yes: "Jemand muss sie bestätigen: {policies} eskalieren oder wiederholen die Meldung bis dahin. Pushes bekommen die Schaltfläche Bestätigen, die Karte zeigt sie auch.",
    ack_no: "Nichts wartet auf eine Bestätigung, weil keine Eskalations- oder Erinnerungsrichtlinie gilt. Bestätigen ist keine Einstellung des Aufrufs: Lege eine Eskalations- oder Erinnerungsrichtlinie für diesen Schweregrad und Tag an oder wähle unter Richtlinie eine.",
  },
  fr: {
    title: "Envoi de test",
    intro: "Essayez un appel avant de le mettre dans une automatisation. L'aperçu montre ce qui se passerait maintenant, avec l'heure réelle et la présence réelle. Rien n'est envoyé avant d'appuyer sur Envoyer le test.",
    content: "Contenu",
    mode_label: "Éditeur",
    mode_visual: "Éditeur visuel",
    mode_yaml: "Éditeur YAML",
    send_title: "Envoyer",
    look: "Apparence",
    f_subtitle: "Sous-titre (facultatif)",
    f_icon: "Icône (facultatif, comme mdi:door)",
    f_color: "Couleur (facultatif, #rrggbb)",
    f_icon_url: "Icône de l'expéditeur (facultatif, une URL ou un chemin)",
    f_image: "Image (facultatif, une URL ou un chemin)",
    f_progress: "Barre de progression d'une entité (facultatif)",
    f_progress_min: "Barre vide à cette valeur (0 par défaut)",
    f_progress_max: "Barre pleine à cette valeur (100 par défaut)",
    f_progress_value: "Valeur fixe (au lieu d'une entité)",
    f_progress_interval: "Secondes entre deux mises à jour (1 à 300, vide : réglage des canaux)",
    f_progress_auto: "Mettre la barre à jour seule tant que l'entité change",
    f_timeout: "Durée de vie en minutes (facultatif)",
    timeout_hint: "Sans cela, un message de test se termine après 10 minutes.",
    f_snooze_minutes: "Choix de report, en minutes",
    f_snooze_custom: "Les personnes peuvent choisir la durée",
    extra_hint: "Repris du YAML et non montré dans le formulaire : {keys}.",
    f_title: "Titre (facultatif)",
    f_message: "Message",
    f_tts: "Texte parlé (facultatif, voix seulement)",
    f_volume: "Volume (facultatif, voix seulement ; lecteurs multimédia)",
    volume_unchanged: "Laisser tel quel",
    f_mail_subject: "Objet du mail (facultatif, mail seulement)",
    f_mail_body: "Texte du mail (facultatif, mail seulement)",
    call: "L'appel",
    severity: "Gravité",
    tag: "Étiquette (facultatif)",
    channels: "Canaux",
    policy: "Politique manuelle",
    policy_none: "Aucune",
    match_automatic: "Associer les politiques automatiquement",
    match_automatic_hint: "Activé : les politiques qui correspondent à la gravité ou aux étiquettes du message s'appliquent automatiquement. Désactivé : seules les politiques manuelles s'appliquent, et aucune si vous n'en choisissez pas. Les politiques manuelles s'appliquent toujours.",
    who: "Qui, par canal",
    banner_hint: "Bannière : sans cible, tout le monde la voit ; choisissez une audience ou des personnes pour la limiter. Une audience compte les personnes qu'elle a à la création du message.",
    target_channel: "Canal {channel}",
    target_audience: "Audience",
    target_recipients: "Destinataires",
    target_persistent: "Pas de cible : va à tout le monde.",
    target_custom: "{channel} : pas de cible, il envoie à sa propre destination.",
    audience_now: "En ce moment : {names}",
    audience_nobody: "En ce moment : personne",
    recipients_count: "{n} choisis",
    result: "Résultat",
    recipient: "Destinataire",
    channel: "Canal",
    all_recipients: "tout le monde",
    nobody: "personne",
    held_summary: "Retenu sur chaque canal pour le résumé de {policy}.",
    held_until: "retenu jusqu'à {when}",
    note_quiet: "discrètement",
    via: "Repli {policy}",
    summary: "Résumé",
    policies_applied: "Politiques qui s'appliquent",
    none_applied: "Aucune politique ne s'applique.",
    later: "Étapes suivantes",
    none_later: "Aucune étape suivante.",
    later_escalation: "Escalade {policy} : après {n} min si personne ne confirme, aussi sur {channels}.",
    later_reminder: "Rappel {policy} : toutes les {n} min, au plus {m} fois{channels}.",
    later_away: "Présence {policy} : retenu jusqu'à ce que les personnes soient là où elle les attend{wait}.",
    later_fallback: "Repli {policy} : si {when}, il est envoyé sur {channels} à la place.",
    later_summarize_every: "Résumé {policy} : un résumé {n} min après le premier message retenu.",
    later_summarize_at: "Résumé {policy} : un résumé chaque jour à {time}.",
    later_only: ", seulement sur {channels}",
    later_wait: ", au plus {n} min",
    when_no_audience: "l'audience est vide",
    when_failed: "la livraison échoue",
    when_both: "l'audience est vide ou la livraison échoue",
    yaml: "L'appel en YAML",
    copy: "Copier l'appel",
    copied: "Copié.",
    copy_failed: "La copie n'est pas possible ici. Sélectionnez le texte.",
    send: "Envoyer le test",
    yaml_in: "Tester un appel collé",
    yaml_in_hint: "Collez une étape d'action ou seulement ses données. Les modèles comme {{ trigger.entity_id }} sont rendus avec les valeurs d'exemple ci-dessous, comme le fait Home Assistant avant d'appeler l'action, et le plan montre ce qui se passerait maintenant. Le plan n'envoie rien.",
    yaml_vars: "Valeurs d'exemple (YAML, facultatif)",
    yaml_vars_hint: "Les variables que les modèles peuvent utiliser, par exemple trigger avec entity_id et to_state.",
    plan_pasted: "Afficher le plan",
    send_pasted: "Envoyer le test",
    rendered: "L'appel après le rendu des modèles",
    push_level: "niveau push {level}",
    send_hint: "Envoie un vrai message avec le marqueur : le titre commence par Test, l'étiquette est test, et il se termine après 10 minutes si vous n'indiquez pas de durée. Les politiques s'appliquent.",
    sent: "Envoyé {id} : {summary}",
    what_happened: "Ce qui s'est passé",
    outcome_waiting: "En attente de la livraison…",
    outcome_none: "Aucune livraison enregistrée pour l'instant. Ouvrez le journal des messages pour la trace.",
    log_hint: "Une livraison échouée est aussi écrite dans le journal de Home Assistant (Réglages > Système > Journaux, cherchez heads_up).",
    clear: "Supprimer le message de test",
    cleared: "Supprimé.",
    preview_failed: "L'aperçu n'est pas disponible : {text}",
    send_failed: "Échec de l'envoi : {text}",
    valid: "L'appel est valide.",
    problems: { progress_both: "Choisissez pour la barre une entité ou une valeur fixe, pas les deux.", message_required: "Saisissez un message.", channels_required: "Choisissez au moins un canal.", target_required: "{channel} a besoin d'une cible.", target_exclusive: "{channel} : indiquez soit une audience soit des destinataires." },
    tag_hint: "Un libellé pour le message, par exemple water ou laundry. Des politiques peuvent s'appliquer à certaines étiquettes, une carte peut n'afficher que les bannières d'une étiquette, et la suppression peut retirer tous les messages d'une étiquette. Laissez vide pour aucune. Cette étiquette décide des politiques que l'aperçu applique ; le message de test reçoit toujours l'étiquette test.",
    behaviour_none: "Rien ne s'applique ici : un courriel et la voix ne peuvent pas être repris, masqués ni reportés.",
    behaviour_some: "Le courriel et la voix ignorent ces choix ; les autres canaux les utilisent.",
    behaviour: "Comportement",
    dismiss_label: "La fermeture s'applique à",
    snooze_label: "Le report s'applique à",
    who_default: "Valeur par défaut des réglages",
    who_off: "Personne",
    who_user: "Seulement cette personne",
    who_everyone: "Tout le monde",
    behaviour_hint: "Ces choix valent pour l'envoi réel. Le tableau de résultat ne change pas avec eux.",
    pinned_hint: "Personne ne peut le fermer. Il se termine par son délai, sa condition ou une action d'effacement ; le message de test se termine quand même après 10 minutes.",
    ack_title: "Confirmation",
    ack_yes: "Quelqu'un doit le confirmer : {policies} escaladent ou répètent le message jusque-là. Les push reçoivent un bouton Confirmer et la carte en montre un.",
    ack_no: "Rien n'attend une confirmation, car aucune politique d'escalade ou de rappel ne s'applique. Confirmer n'est pas un réglage de l'appel : ajoutez une politique d'escalade ou de rappel pour cette gravité et cette étiquette, ou choisissez-en une sous Politique.",
  },
  es: {
    title: "Envío de prueba",
    intro: "Prueba una llamada antes de ponerla en una automatización. La vista previa muestra lo que pasaría ahora, con la hora real y la presencia real. No se envía nada hasta que pulses Enviar prueba.",
    content: "Contenido",
    mode_label: "Editor",
    mode_visual: "Editor visual",
    mode_yaml: "Editor YAML",
    send_title: "Enviar",
    look: "Aspecto",
    f_subtitle: "Subtítulo (opcional)",
    f_icon: "Icono (opcional, como mdi:door)",
    f_color: "Color (opcional, #rrggbb)",
    f_icon_url: "Icono del remitente (opcional, una URL o una ruta)",
    f_image: "Imagen (opcional, una URL o una ruta)",
    f_progress: "Barra de progreso de una entidad (opcional)",
    f_progress_min: "Barra vacía con este valor (0 por defecto)",
    f_progress_max: "Barra llena con este valor (100 por defecto)",
    f_progress_value: "Valor fijo (en lugar de una entidad)",
    f_progress_interval: "Segundos entre dos actualizaciones (1 a 300, vacío: ajuste de canales)",
    f_progress_auto: "Actualizar la barra sola mientras cambie la entidad",
    f_timeout: "Duración en minutos (opcional)",
    timeout_hint: "Sin ello, un mensaje de prueba termina a los 10 minutos.",
    f_snooze_minutes: "Opciones de posponer, en minutos",
    f_snooze_custom: "Se puede elegir la duración",
    extra_hint: "Tomado del YAML y no mostrado en el formulario: {keys}.",
    f_title: "Título (opcional)",
    f_message: "Mensaje",
    f_tts: "Texto hablado (opcional, solo voz)",
    f_volume: "Volumen (opcional, solo voz; reproductores multimedia)",
    volume_unchanged: "Dejar como está",
    f_mail_subject: "Asunto del correo (opcional, solo correo)",
    f_mail_body: "Texto del correo (opcional, solo correo)",
    call: "La llamada",
    severity: "Gravedad",
    tag: "Etiqueta (opcional)",
    channels: "Canales",
    policy: "Política manual",
    policy_none: "Ninguna",
    match_automatic: "Asignar políticas automáticamente",
    match_automatic_hint: "Activado: las políticas que coinciden con la gravedad o las etiquetas del mensaje se aplican automáticamente. Desactivado: solo se aplican las políticas manuales, y ninguna si no eliges ninguna. Las políticas manuales siempre se aplican.",
    who: "Quién, por canal",
    banner_hint: "Aviso: sin destino lo ve todo el mundo; elige una audiencia o personas para limitarlo. Una audiencia cuenta las personas que tiene al crear el mensaje.",
    target_channel: "Canal {channel}",
    target_audience: "Audiencia",
    target_recipients: "Destinatarios",
    target_persistent: "Sin destino: va a todos.",
    target_custom: "{channel}: sin destino, envía a su propio destino.",
    audience_now: "Ahora: {names}",
    audience_nobody: "Ahora: nadie",
    recipients_count: "{n} elegidos",
    result: "Resultado",
    recipient: "Destinatario",
    channel: "Canal",
    all_recipients: "todos",
    nobody: "nadie",
    held_summary: "Retenido en cada canal para el resumen de {policy}.",
    held_until: "retenido hasta {when}",
    note_quiet: "en silencio",
    via: "Alternativa {policy}",
    summary: "Resumen",
    policies_applied: "Políticas que se aplican",
    none_applied: "No se aplica ninguna política.",
    later: "Pasos posteriores",
    none_later: "Ningún paso posterior.",
    later_escalation: "Escalado {policy}: tras {n} min si nadie confirma, también por {channels}.",
    later_reminder: "Recordatorio {policy}: cada {n} min, como máximo {m} veces{channels}.",
    later_away: "Presencia {policy}: retenido hasta que las personas estén donde espera{wait}.",
    later_fallback: "Alternativa {policy}: si {when}, se envía por {channels} en su lugar.",
    later_summarize_every: "Resumen {policy}: un resumen {n} min después del primer mensaje retenido.",
    later_summarize_at: "Resumen {policy}: un resumen cada día a las {time}.",
    later_only: ", solo por {channels}",
    later_wait: ", como máximo {n} min",
    when_no_audience: "la audiencia está vacía",
    when_failed: "la entrega falla",
    when_both: "la audiencia está vacía o la entrega falla",
    yaml: "La llamada en YAML",
    copy: "Copiar llamada",
    copied: "Copiado.",
    copy_failed: "No se puede copiar aquí. Selecciona el texto.",
    send: "Enviar prueba",
    yaml_in: "Probar una llamada pegada",
    yaml_in_hint: "Pega un paso de acción o solo sus datos. Las plantillas como {{ trigger.entity_id }} se renderizan con los valores de ejemplo de abajo, como hace Home Assistant antes de llamar a la acción, y el plan muestra qué pasaría ahora. El plan no envía nada.",
    yaml_vars: "Valores de ejemplo (YAML, opcional)",
    yaml_vars_hint: "Las variables que pueden usar las plantillas, por ejemplo trigger con entity_id y to_state.",
    plan_pasted: "Mostrar el plan",
    send_pasted: "Enviar la prueba",
    rendered: "La llamada tras renderizar las plantillas",
    push_level: "nivel push {level}",
    send_hint: "Envía un mensaje real con la marca: el título empieza por Test, la etiqueta es test y termina a los 10 minutos si no indicas una duración. Se aplican las políticas.",
    sent: "Enviado {id}: {summary}",
    what_happened: "Qué pasó",
    outcome_waiting: "Esperando la entrega…",
    outcome_none: "Aún no se registró ninguna entrega. Abre el registro de mensajes para ver la traza.",
    log_hint: "Una entrega fallida también se escribe en el registro de Home Assistant (Ajustes > Sistema > Registros, busca heads_up).",
    clear: "Borrar el mensaje de prueba",
    cleared: "Borrado.",
    preview_failed: "La vista previa no está disponible: {text}",
    send_failed: "Falló el envío: {text}",
    valid: "La llamada es válida.",
    problems: { progress_both: "Elige para la barra una entidad o un valor fijo, no ambos.", message_required: "Introduce un mensaje.", channels_required: "Elige al menos un canal.", target_required: "{channel} necesita un destino.", target_exclusive: "{channel}: indica una audiencia o destinatarios." },
    tag_hint: "Un rótulo para el mensaje, por ejemplo water o laundry. Las políticas pueden aplicarse a ciertas etiquetas, una tarjeta puede mostrar solo avisos con una etiqueta, y al borrar se pueden quitar todos los mensajes con una etiqueta. Déjalo vacío para ninguna. Esta etiqueta decide qué políticas aplica la vista previa; el mensaje de prueba siempre recibe la etiqueta test.",
    behaviour_none: "Aquí no se aplica nada: el correo y la voz no se pueden retirar, descartar ni posponer.",
    behaviour_some: "El correo y la voz ignoran estas opciones; los demás canales las usan.",
    behaviour: "Comportamiento",
    dismiss_label: "El cierre se aplica a",
    snooze_label: "Posponer se aplica a",
    who_default: "Valor por defecto de los ajustes",
    who_off: "Nadie",
    who_user: "Solo esa persona",
    who_everyone: "Todos",
    behaviour_hint: "Estas opciones valen para el envío real. La tabla de resultados no cambia con ellas.",
    pinned_hint: "Nadie puede cerrarlo. Termina por su tiempo límite, su condición o una acción de borrado; el mensaje de prueba termina igualmente a los 10 minutos.",
    ack_title: "Confirmación",
    ack_yes: "Alguien tiene que confirmarlo: {policies} escalan o repiten el mensaje hasta entonces. Los push reciben un botón Confirmar y la tarjeta muestra uno.",
    ack_no: "Nada espera una confirmación, porque no se aplica ninguna política de escalado ni de recordatorio. Confirmar no es un ajuste de la llamada: añade una política de escalado o de recordatorio para esta gravedad y etiqueta, o elige una en Política.",
  },
};

const SEVERITIES = ["passive", "info", "warning", "critical"];
const SNOOZE_MINUTES = [5, 15, 30, 60, 120, 240, 480, 1440];
const CHANNELS = ["banner", "push", "popup", "speak", "persistent", "mail", "inbox"];
const NEEDS_TARGET = ["push", "popup", "speak", "mail", "inbox"];
// A channel of the user's own with one destination takes no target; one with a destination for
// each person (`personal`) takes people like push does (D-301, D-304).
const isCustom = (channel) => String(channel).startsWith("custom_");
const noTarget = (channel, personal = []) => channel === "persistent" || (isCustom(channel) && !personal.includes(channel));

export function fill(template, params) {
  return Object.entries(params).reduce((text, [key, value]) => text.replace(`{${key}}`, value ?? ""), template);
}

export function blankValues() {
  return {
    title: "", message: "", tts_message: "", volume: "", mail_subject: "", mail_body: "", severity: "info", tag: "", channels: ["banner"], policy: [], match_automatic: true, dismiss: "", snooze: "",
    icon: "", image: "", color: "", subtitle: "", icon_url: "", progress_entity: "", progress_value: "", progress_min: "", progress_max: "", progress_interval: "", progress_auto: true,
    timeout: "", snooze_minutes: [], snooze_custom: false, actions: [], tap_action: null, tap_problem: "",
    // Keys of a call the form has no field for (for example `condition`); kept and sent as they are.
    extra: {},
  };
}

// Entity ID of an audience by the key the form stores ("admins", the id of an own audience) and by
// its name. The form holds keys, the call needs the sensor's entity ID.
export function audienceIds(data) {
  const byName = Object.fromEntries((data?.audiences || []).filter((a) => a.entity_id).map((a) => [a.name, a.entity_id]));
  const ids = { ...byName };
  for (const choice of data?.choices?.audience_choices || []) if (byName[choice.name]) ids[choice.id] = byName[choice.name];
  return ids;
}

const VOLUME_STEPS = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100];

// The `notify` call the values describe: only what is set, targets only for the chosen channels.
export function buildCall(values, ids = {}) {
  const data = { message: String(values.message).trim(), severity: values.severity, channels: [...values.channels] };
  if (String(values.title).trim()) data.title = String(values.title).trim();
  if (values.channels.includes("speak") && String(values.tts_message).trim()) data.tts_message = String(values.tts_message).trim();
  const percent = Number.parseFloat(String(values.volume ?? "").replace(",", "."));
  if (values.channels.includes("speak") && Number.isFinite(percent)) data.volume = Math.min(Math.max(percent, 0), 100) / 100;
  if (values.channels.includes("mail") && String(values.mail_subject || "").trim()) data.mail_subject = String(values.mail_subject).trim();
  if (values.channels.includes("mail") && String(values.mail_body || "").trim()) data.mail_body = String(values.mail_body).trim();
  if (String(values.tag).trim()) data.tag = String(values.tag).trim();
  // The default (automatic policies apply) is left out of the YAML; one manual policy is a string.
  if (values.match_automatic === false) data.match_policies_automatically = false;
  // A call names a policy and an audience by the entity ID of its switch or sensor (D-198).
  const policy = (values.policy || []).map((name) => ids.policies?.[name] ?? name);
  if (policy.length) data.policy = policy.length === 1 ? policy[0] : [...policy];
  // Only what differs from the defaults, so the YAML stays short; snoozing means nothing for a
  // message nobody can dismiss.
  if (values.dismiss) data.dismiss = values.dismiss;
  if (values.snooze && values.dismiss !== "off") data.snooze = values.snooze;
  for (const key of ["icon", "image", "color", "subtitle", "icon_url"]) if (String(values[key] || "").trim()) data[key] = String(values[key]).trim();
  const fixed = String(values.progress_value ?? "").trim();
  if (String(values.progress_entity || "").trim() || fixed !== "") {
    // A fixed value replaces the entity (D-263).
    data.progress = fixed !== "" && !Number.isNaN(Number(fixed)) ? { value: Number(fixed) } : { entity_id: String(values.progress_entity).trim() };
    for (const key of ["min", "max"]) {
      const raw = String(values[`progress_${key}`] ?? "").trim();
      if (raw !== "" && !Number.isNaN(Number(raw))) data.progress[key] = Number(raw);
    }
    if (data.progress.entity_id) {
      const every = String(values.progress_interval ?? "").trim();
      if (every !== "" && !Number.isNaN(Number(every))) data.progress.interval = Number(every);
      if (values.progress_auto === false) data.progress.auto_update = false;
    }
  }
  const minutes = Number.parseFloat(String(values.timeout ?? "").replace(",", "."));
  if (Number.isFinite(minutes) && minutes > 0) data.timeout = { minutes };
  if ((values.snooze_minutes || []).length) data.snooze_options = values.snooze_minutes.map((m) => ({ minutes: Number(m) }));
  if (values.snooze_custom) data.snooze_custom = true;
  const buttons = (values.actions || []).filter((b) => String(b.label || "").trim());
  if (buttons.length) {
    data.actions = buttons.map((b) => {
      const out = { key: b.key, label: String(b.label).trim() };
      for (const flag of ["dismiss", "destructive", "require_auth"]) if (b[flag]) out[flag] = true;
      if (b.action) out.action = b.action;
      return out;
    });
  }
  if (values.tap_action) data.tap_action = values.tap_action;
  Object.assign(data, values.extra || {});
  const targets = {};
  for (const channel of values.channels) {
    if (noTarget(channel, ids.personal)) continue;
    const audience = values[`${channel}_audience`];
    const recipients = values[`${channel}_recipients`] || [];
    if (audience && channel !== "speak") targets[channel] = { audience: ids.audiences?.[audience] ?? audience };
    else if (recipients.length) targets[channel] = { recipients: [...recipients] };
  }
  // The same people on every channel that takes people become one `audience` or `recipients`
  // field; speech has its own `speakers`. A banner without a target is open to everyone, so it
  // blocks the short form when the others have one.
  const people = values.channels.filter((c) => c !== "speak" && !noTarget(c, ids.personal));
  const first = targets[people[0]];
  const shared = first && people.every((c) => JSON.stringify(targets[c]) === JSON.stringify(first));
  if (shared) {
    Object.assign(data, first);
    if (targets.speak) data.speakers = targets.speak.recipients;
  } else {
    if (Object.keys(targets).length) data.to = targets;
  }
  return data;
}

const MARKER_KEYS = ["id", "dry_run"];

// Minutes of a duration as the call may write it: seconds, or a dict with hours, minutes, seconds.
function minutesOf(value) {
  if (value === undefined || value === null || value === "") return "";
  if (typeof value === "number") return String(Math.round((value / 60) * 100) / 100);
  if (typeof value === "string") {
    const parts = value.split(":").map(Number);
    if (parts.length === 3 && parts.every(Number.isFinite)) return String(parts[0] * 60 + parts[1] + parts[2] / 60);
    return "";
  }
  const total = (Number(value.days) || 0) * 1440 + (Number(value.hours) || 0) * 60 + (Number(value.minutes) || 0) + (Number(value.seconds) || 0) / 60;
  return total > 0 ? String(Math.round(total * 100) / 100) : "";
}

const invert = (map) => Object.fromEntries(Object.entries(map || {}).map(([name, id]) => [id, name]));

// The form values of a call in YAML (the reverse of buildCall). What the form has no field for goes
// to `extra`, so switching between the editors loses nothing.
export function fromCall(call, ids = {}) {
  const values = blankValues();
  const used = new Set(MARKER_KEYS);
  const take = (key) => {
    used.add(key);
    return call[key];
  };
  const str = (key) => {
    const v = take(key);
    return v === undefined || v === null ? "" : String(v);
  };
  for (const key of ["message", "title", "tag", "tts_message", "mail_subject", "mail_body", "icon", "image", "subtitle", "icon_url"]) values[key] = str(key);
  const severity = take("severity");
  values.severity = SEVERITIES.includes(severity) ? severity : severity === "success" ? "passive" : "info";
  const color = take("color");
  values.color = Array.isArray(color) && color.length === 3 ? `#${color.map((n) => Number(n).toString(16).padStart(2, "0")).join("")}` : color ? String(color) : "";
  const volume = take("volume");
  if (volume !== undefined && volume !== null && Number.isFinite(Number(volume))) values.volume = String(Math.round(Number(volume) * 100));
  const progress = take("progress");
  if (progress && typeof progress === "object") {
    values.progress_entity = String(progress.entity_id ?? "");
    values.progress_value = progress.value === undefined ? "" : String(progress.value);
    values.progress_min = progress.min === undefined ? "" : String(progress.min);
    values.progress_max = progress.max === undefined ? "" : String(progress.max);
    values.progress_interval = progress.interval === undefined ? "" : String(progress.interval);
    values.progress_auto = progress.auto_update !== false;
  }
  values.timeout = minutesOf(take("timeout"));
  const options = take("snooze_options");
  if (Array.isArray(options)) values.snooze_minutes = options.map(minutesOf).filter(Boolean);
  values.snooze_custom = Boolean(take("snooze_custom"));
  const actions = take("actions");
  if (Array.isArray(actions)) values.actions = actions.map((a) => ({ ...a }));
  const tap = take("tap_action");
  values.tap_action = tap && typeof tap === "object" ? { ...tap } : null;
  for (const key of ["dismiss", "snooze"]) {
    const v = take(key);
    values[key] = v === false ? "off" : v ? String(v) : "";
  }
  values.match_automatic = take("match_policies_automatically") !== false;
  const policies = invert(ids.policies);
  const policy = take("policy");
  values.policy = (Array.isArray(policy) ? policy : policy ? [policy] : []).map((p) => policies[p] ?? p);
  const channels = take("channels");
  values.channels = (Array.isArray(channels) ? channels : channels ? [channels] : []).filter((c) => CHANNELS.includes(c) || isCustom(c));
  // Who gets it: the shared `audience` or `recipients` go to every channel that takes people,
  // `speakers` to speech, and `to` sets a channel by itself.
  const audiences = invert(ids.audiences);
  const audience = take("audience");
  const recipients = take("recipients");
  const speakers = take("speakers");
  const to = take("to") || {};
  const people = values.channels.filter((c) => c !== "speak" && !noTarget(c, ids.personal));
  for (const channel of people) {
    if (audience) values[`${channel}_audience`] = audiences[audience] ?? audience;
    else if (recipients) values[`${channel}_recipients`] = [...recipients];
  }
  if (speakers) values.speak_recipients = [...speakers];
  for (const [channel, target] of Object.entries(to)) {
    if (target.audience) values[`${channel}_audience`] = audiences[target.audience] ?? target.audience;
    else if (target.recipients) values[`${channel}_recipients`] = [...target.recipients];
  }
  values.extra = Object.fromEntries(Object.entries(call).filter(([key]) => !used.has(key)));
  return values;
}

// Problems as a list of { code, channel? }; empty means the call is valid.
export function validate(values, personal = []) {
  const found = [];
  if (!String(values.message).trim()) found.push({ code: "message_required" });
  if (values.channels.length === 0) found.push({ code: "channels_required" });
  for (const channel of values.channels.filter((c) => NEEDS_TARGET.includes(c) || personal.includes(c))) {
    const audience = values[`${channel}_audience`];
    const recipients = values[`${channel}_recipients`] || [];
    if (!audience && recipients.length === 0) found.push({ code: "target_required", channel });
    else if (audience && recipients.length > 0) found.push({ code: "target_exclusive", channel });
  }
  for (const b of values.actions || []) if (!String(b.label || "").trim()) found.push({ code: "label_required" });
  if ((values.actions || []).some((b) => b.dismiss) && values.dismiss === "off") found.push({ code: "dismiss_needs_dismissible" });
  if (values.tap_problem) found.push({ code: values.tap_problem });
  if (String(values.progress_entity || "").trim() && String(values.progress_value ?? "").trim() !== "") found.push({ code: "progress_both" });
  const banner = values.banner_audience && (values.banner_recipients || []).length > 0;
  if (values.channels.includes("banner") && banner) found.push({ code: "target_exclusive", channel: "banner" });
  return found;
}

// Whether anything waits for an acknowledgement, in words. Acknowledging has no field of its own:
// it matters when an escalation or a reminder applies.
export function ackText(policies, t) {
  return policies?.length ? fill(t.ack_yes, { policies: policies.join(", ") }) : t.ack_no;
}

export function callYaml(values, toYaml, ids = {}) {
  return toYaml({ action: "heads_up.notify", data: buildCall(values, ids) });
}

// "push: 2 sent, 1 skipped" for each channel, in the order the channels appear.
export function summaryLine(rows, s) {
  const order = [];
  const counts = {};
  for (const row of rows) {
    if (row.via || !row.channel) continue;
    if (!counts[row.channel]) {
      counts[row.channel] = {};
      order.push(row.channel);
    }
    counts[row.channel][row.result] = (counts[row.channel][row.result] || 0) + 1;
  }
  return order
    .map((channel) => {
      const parts = ["sent", "held", "skipped", "failed"].filter((k) => counts[channel][k]).map((k) => `${counts[channel][k]} ${s.result[k] || k}`);
      return `${s.channel[channel] || channel}: ${parts.join(", ")}`;
    })
    .join("; ");
}

// The trace entries that are real delivery results of a message, banner included, without
// housekeeping such as a clear.
export function outcomeRows(entries, channels) {
  return (entries || []).filter((e) => channels.includes(e.channel) && ["sent", "failed", "skipped", "held"].includes(e.result));
}

// True once every channel the call named has a result.
export function outcomeDone(entries, channels) {
  const rows = outcomeRows(entries, channels);
  return channels.every((c) => rows.some((r) => r.channel === c));
}

// "Speak: 1 sent, 1 skipped" from the counts of the `notify` response, in the order the call named.
export function plannedLine(counts, s) {
  return Object.entries(counts || {})
    .map(([channel, c]) => {
      const parts = ["sent", "held", "skipped", "failed"].filter((k) => c[k]).map((k) => `${c[k]} ${s.result[k] || k}`);
      return `${s.channel[channel] || channel}: ${parts.join(", ") || "0"}`;
    })
    .join("; ");
}

export function laterText(step, t, s) {
  const channels = (step.channels || []).map((c) => s.channel[c] || c).join(", ");
  const only = channels ? fill(t.later_only, { channels }) : "";
  switch (step.type) {
    case "escalation":
      return fill(t.later_escalation, { policy: step.policy, n: step.after_minutes, channels });
    case "reminder":
      return fill(t.later_reminder, { policy: step.policy, n: step.every_minutes, m: step.max_count, channels: only });
    case "presence":
    case "away":
      return fill(t.later_away, { policy: step.policy, wait: step.max_wait > 0 ? fill(t.later_wait, { n: step.max_wait }) : "" });
    case "fallback":
      return fill(t.later_fallback, { policy: step.policy, when: t[`when_${step.when}`], channels });
    default:
      return step.summary_at
        ? fill(t.later_summarize_at, { policy: step.policy, time: String(step.summary_at).slice(0, 5) })
        : fill(t.later_summarize_every, { policy: step.policy, n: step.summary_every });
  }
}

// Mail and speech cannot be taken back, dismissed or snoozed: "behaviour_none" when the call has
// nothing else, "behaviour_some" when other channels still use the choices, otherwise null.
export function behaviourUnused(channels) {
  const quiet = (channels || []).filter((c) => c === "mail" || c === "speak" || isCustom(c));
  if (quiet.length === 0) return null;
  return quiet.length === (channels || []).length ? "behaviour_none" : "behaviour_some";
}

function el(tag, props = {}, children = []) {
  const created = document.createElement(tag);
  Object.assign(created, props);
  for (const child of children) created.append(child);
  return created;
}

// Who a result row is for: the person (with the device on push), the people a banner is limited to,
// or everyone.
export function rowRecipient(row, result, choices, t) {
  if (row.recipient === "mail:global") return "Global address"; // the name a call uses for it
  const personName = (id) => choices.persons.find((p) => p.id === id)?.name ?? id;
  if (row.recipient.startsWith("device:")) {
    const device = choices.registrations.find((r) => `device:${r.id}` === row.recipient)?.name;
    const who = row.person ? personName(row.person) : "";
    return [who, device].filter(Boolean).join(" · ") || row.recipient;
  }
  if (row.recipient) return row.person ? personName(row.person) : (choices.persons.find((p) => p.id === row.recipient)?.name ?? row.recipient);
  if (row.channel === "banner") {
    if (row.result === "skipped") return t.nobody;
    const people = result.banner_people || [];
    return people.length ? people.map(personName).join(", ") : t.all_recipients;
  }
  return t.all_recipients;
}

export function mount(container, ctx) {
  const { t, s, ui, fmt } = ctx;
  let hass = ctx.hass;
  let data = null; // panel_config
  const values = blankValues();
  let result = null; // the preview
  let notice = "";
  let timer = null;
  let testId = null;
  let outcome = null; // the trace rows of the real send, filled in when they arrive
  let waiting = false;
  const root = el("div", { className: "hu-page" });
  container.append(root);

  const channelLabel = (c) => s.channel[c] || c;
  // Name to entity ID of every audience and policy: the call and its YAML use the IDs.
  const entityIds = () => ({
    audiences: audienceIds(data),
    policies: Object.fromEntries((data?.policies || []).filter((p) => p.entity_id).map((p) => [p.name, p.entity_id])),
    personal: ctx.personalChannels || [],
  });

  // Which sections are open stays as the user left it when the page is drawn again.
  const open = { content: true, look: false, buttons: false, behaviour: false, call: true, who: true };
  let mode = "visual"; // or "yaml"
  const section = (key, title, children) => {
    const fold = ui.fold(title, el("div", { className: "stack" }, children), open[key]);
    fold.addEventListener("toggle", () => { open[key] = fold.open; });
    return fold;
  };

  function header() {
    const seg = el("div", { className: "seg", role: "group" });
    seg.setAttribute("aria-label", t.mode_label);
    for (const [key, label] of [["visual", t.mode_visual], ["yaml", t.mode_yaml]]) {
      const button = el("button", { type: "button", textContent: label });
      button.setAttribute("aria-pressed", String(mode === key));
      button.addEventListener("click", () => switchMode(key));
      seg.append(button);
    }
    return el("div", { className: "hu-head" }, [el("h1", { textContent: t.title }), seg]);
  }

  async function switchMode(next) {
    if (next === mode) return;
    if (next === "yaml") {
      pasted.yaml = callYaml(values, ui.toYaml, entityIds());
      pasted.result = null;
      pasted.error = "";
      pasted.notice = "";
      mode = "yaml";
      render();
      return;
    }
    try {
      const reply = await hass.callWS({ type: "heads_up/hub_parse_yaml", yaml: pasted.yaml });
      Object.assign(values, fromCall(reply.call, entityIds()));
      mode = "visual";
      render();
      runPreview();
    } catch (err) {
      pasted.error = err?.message || String(err?.code || "error");
      root.querySelector("section.hu-pasted")?.replaceWith(pastedNode());
    }
  }

  function render() {
    ui.lockHeight(root);
    root.replaceChildren(el("style", { textContent: ui.BASE_CSS }), header());
    root.append(el("div", { className: "hint", textContent: mode === "yaml" ? t.yaml_in_hint : t.intro }));
    if (mode === "yaml") {
      root.append(pastedNode());
      return;
    }
    const change = () => schedule();
    const text = (key, label, extra = {}) => ui.field(label, ui.textInput(values[key], (v) => { values[key] = v; change(); }, { style: "max-width:100%", ...extra }));
    const speak = values.channels.includes("speak");
    const mail = values.channels.includes("mail");

    const content = [text("title", t.f_title), text("message", t.f_message)];
    if (speak) content.push(text("tts_message", t.f_tts));
    if (speak) content.push(ui.field(t.f_volume, ui.selectInput([{ value: "", label: t.volume_unchanged }, ...VOLUME_STEPS.map((n) => ({ value: String(n), label: `${n} %` }))], String(values.volume || ""), (v) => { values.volume = v; change(); })));
    if (mail) content.push(text("mail_subject", t.f_mail_subject), text("mail_body", t.f_mail_body));

    const look = [
      text("subtitle", t.f_subtitle),
      text("icon", t.f_icon),
      ui.field(t.f_color, ui.colorInput(values.color, (v) => { values.color = v; change(); }, { placeholder: "#03a9f4", "aria-label": t.f_color })),
      text("icon_url", t.f_icon_url),
      text("image", t.f_image),
    ];
    look.push(ui.field(t.f_progress, ui.selectInput([{ value: "", label: s.common.none }, ...ui.numericEntityOptions(hass.states, values.progress_entity)], values.progress_entity, (v) => { values.progress_entity = v; change(); })));
    look.push(
      text("progress_value", t.f_progress_value, { placeholder: "45" }),
      text("progress_min", t.f_progress_min, { placeholder: "0" }),
      text("progress_max", t.f_progress_max, { placeholder: "100" }),
      text("progress_interval", t.f_progress_interval, { placeholder: "5" }),
      ui.checkbox(t.f_progress_auto, values.progress_auto, (on) => { values.progress_auto = on; change(); }),
    );

    const buttons = [
      el("datalist", { id: "hu-entities" }, Object.keys(hass.states || {}).sort().map((id) => el("option", { value: id }))),
      ui.buttonsEditor(s, values.actions, (list) => { values.actions = list; change(); }, { listId: "hu-entities" }),
      el("h3", { className: "sec", textContent: s.buttons.tap }),
      el("div", { className: "hint", textContent: s.buttons.tap_hint }),
      ui.actionEditor(s, values.tap_action, (action, problem) => { values.tap_action = action; values.tap_problem = problem; change(); }, { listId: "hu-entities" }),
    ];

    const whoCan = [{ value: "", label: t.who_default }, { value: "off", label: t.who_off }, { value: "user", label: t.who_user }, { value: "everyone", label: t.who_everyone }];
    const behaviour = [ui.field(t.dismiss_label, ui.selectInput(whoCan, values.dismiss, (v) => { values.dismiss = v; render(); schedule(); }))];
    if (values.dismiss !== "off") {
      behaviour.push(ui.field(t.snooze_label, ui.selectInput(whoCan, values.snooze, (v) => { values.snooze = v; change(); })));
      behaviour.push(ui.chips(t.f_snooze_minutes, SNOOZE_MINUTES.map((m) => ({ value: String(m), label: String(m) })), values.snooze_minutes, (list) => { values.snooze_minutes = list; change(); }));
      behaviour.push(ui.checkbox(t.f_snooze_custom, values.snooze_custom, (on) => { values.snooze_custom = on; change(); }));
    } else {
      behaviour.push(el("div", { className: "hint", textContent: t.pinned_hint }));
    }
    behaviour.push(ui.field(t.f_timeout, ui.numberInput(values.timeout, (v) => { values.timeout = Number.isNaN(v) ? "" : String(v); change(); }, { min: 0, step: "any" }), t.timeout_hint));
    behaviour.push(el("div", { className: "hint", textContent: t.behaviour_hint }));
    const unused = behaviourUnused(values.channels);
    if (unused) behaviour.push(el("div", { className: "hint", textContent: t[unused] }));

    const call = [
      ui.field(t.severity, ui.selectInput(SEVERITIES.map((k) => ({ value: k, label: s.severity[k] })), values.severity, (v) => { values.severity = v; change(); })),
      ui.chips(t.channels, [...CHANNELS, ...Object.keys(ctx.customChannels || {})].map((c) => ({ value: c, label: channelLabel(c) })), values.channels, (list) => { values.channels = list; render(); schedule(); }),
      ui.field(t.tag, ui.textInput(values.tag, (v) => { values.tag = v; change(); }), t.tag_hint),
      ui.checkbox(t.match_automatic, values.match_automatic, (on) => { values.match_automatic = on; change(); }),
      el("div", { className: "hint", textContent: t.match_automatic_hint }),
      ui.multiSelect(t.policy, data.policies.map((p) => ({ value: p.name, label: p.name })), values.policy, (list) => { values.policy = list; change(); }, t.policy_none),
    ];

    const who = [];
    const labels = { audience: t.target_audience, recipients: t.target_recipients, persistent: t.target_persistent };
    for (const channel of values.channels) {
      if (isCustom(channel) && noTarget(channel, ctx.personalChannels)) {
        who.push(el("div", { className: "hint", textContent: fill(t.target_custom, { channel: channelLabel(channel) }) }));
        continue;
      }
      who.push(ui.targetBlock(channel, values, data.choices, { ...labels, channel: fill(t.target_channel, { channel: channelLabel(channel) }) }, (mode2) => { if (mode2) render(); schedule(); }));
      const chosen = values[`${channel}_audience`];
      const audience = data.audiences.find((a) => a.name === (data.choices.audience_choices || []).find((c) => c.id === chosen)?.name);
      if (audience) {
        const names = audience.members.map((m) => data.choices.persons.find((p) => p.id === m)?.name ?? m);
        who.push(el("div", { className: "hint", textContent: names.length ? fill(t.audience_now, { names: names.join(", ") }) : t.audience_nobody }));
      }
      if (channel === "banner") who.push(el("div", { className: "hint", textContent: t.banner_hint }));
    }

    const extraKeys = Object.keys(values.extra || {});
    if (extraKeys.length) root.append(el("div", { className: "hint", textContent: fill(t.extra_hint, { keys: extraKeys.join(", ") }) }));
    root.append(
      section("content", t.content, content),
      section("call", t.call, call),
      section("who", t.who, who),
      section("look", t.look, look),
      section("buttons", `${s.buttons.title} · ${s.buttons.tap}`, buttons),
      section("behaviour", t.behaviour, behaviour),
      resultNode(),
      yamlNode(),
    );
  }

  function resultNode() {
    const box = el("section", { className: "hu-result" }, [el("h2", { textContent: t.result })]);
    const problems = validate(values, ctx.personalChannels);
    if (problems.length) {
      box.append(el("div", { className: "hint problems", textContent: problems.map((p) => fill(s.buttons.problems[p.code] || t.problems[p.code], { channel: p.channel ? channelLabel(p.channel) : "" })).join(" ") }));
      return box;
    }
    if (!result) {
      box.append(el("div", { className: "hint", textContent: "…" }));
      return box;
    }
    if (result.error) {
      box.append(el("div", { className: "hint problems", textContent: fill(t.preview_failed, { text: result.error }) }));
      return box;
    }
    box.append(...planBody(result));
    return box;
  }

  // The table, summary and timing of a plan; shared by the form and the pasted call.
  function planBody(res) {
    const nodes = [];
    if (res.held_for_summary) nodes.push(el("div", { className: "hint", textContent: fill(t.held_summary, { policy: res.held_for_summary }) }));
    const head = el("tr", {}, [t.recipient, t.channel, t.result].map((text) => el("th", { textContent: text })));
    const now = Date.now();
    const rows = res.rows.map((row) => {
      const recipient = rowRecipient(row, res, data.choices, t);
      const via = row.via ? `${fill(t.via, { policy: row.via })} · ` : "";
      const words = [s.result[row.result] || row.result];
      if (row.result === "held" && row.until) words[0] = fill(t.held_until, { when: fmt.inTime(row.until, now, s) });
      if (row.push_level) words.push(fill(t.push_level, { level: row.push_level }));
      if (row.reason && row.reason !== "summarize") words.push(fmt.reasonText(row.reason, s));
      if (row.note === "quiet") words.push(t.note_quiet);
      const to = row.address ? `${recipient} (${row.address})` : recipient;
      return el("tr", {}, [el("td", { textContent: via + to }), el("td", { textContent: row.channel ? channelLabel(row.channel) : "" }), el("td", { textContent: words.filter(Boolean).join(" · ") })]);
    });
    nodes.push(el("table", {}, [el("thead", {}, [head]), el("tbody", {}, rows)]));
    nodes.push(el("h2", { textContent: t.summary, style: "margin-top:12px" }), el("div", { textContent: summaryLine(res.rows, s) }));
    nodes.push(el("h2", { textContent: t.policies_applied, style: "margin-top:12px" }));
    nodes.push(el("div", { textContent: res.policies.length ? res.policies.map((p) => p.name).join(", ") : t.none_applied }));
    nodes.push(el("h2", { textContent: t.ack_title, style: "margin-top:12px" }));
    nodes.push(el("div", { textContent: ackText(res.acknowledge, t) }));
    nodes.push(el("h2", { textContent: t.later, style: "margin-top:12px" }));
    nodes.push(res.later.length ? el("ul", {}, res.later.map((step) => el("li", { textContent: laterText(step, t, s) }))) : el("div", { textContent: t.none_later }));
    return nodes;
  }

  function outcomeNode() {
    const box = el("div", {}, [el("h2", { textContent: t.what_happened, style: "margin-top:12px" })]);
    if (outcome.length === 0) {
      box.append(el("div", { className: "hint", textContent: waiting ? t.outcome_waiting : t.outcome_none }));
      return box;
    }
    const head = el("tr", {}, [t.recipient, t.channel, t.result].map((text) => el("th", { textContent: text })));
    const rows = outcome.map((entry) => {
      const words = [s.result[entry.result] || entry.result];
      if (entry.reason) words.push(fmt.reasonText(entry.reason, s));
      const who = rowRecipient({ recipient: entry.recipient || "", channel: entry.channel, result: entry.result }, result || {}, data.choices, t);
      return el("tr", {}, [el("td", { textContent: who }), el("td", { textContent: channelLabel(entry.channel) }), el("td", { textContent: words.filter(Boolean).join(" · ") })]);
    });
    box.append(el("table", {}, [el("thead", {}, [head]), el("tbody", {}, rows)]));
    for (const code of new Set(outcome.map((entry) => entry.reason))) {
      if (fmt.reasonHint(code, s)) box.append(el("div", { className: "hint", textContent: fmt.reasonHint(code, s) }));
    }
    if (outcome.some((entry) => entry.result === "failed")) box.append(el("div", { className: "hint problems", textContent: t.log_hint }));
    return box;
  }

  function yamlNode() {
    const box = el("section", { className: "hu-yaml" }, [el("h2", { textContent: t.send_title })]);
    const valid = validate(values, ctx.personalChannels).length === 0;
    const copy = el("button", { type: "button", textContent: t.copy });
    const status = el("span", { className: "hint", style: "margin-left:8px" });
    status.setAttribute("role", "status");
    status.setAttribute("aria-live", "polite");
    copy.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(callYaml(values, ui.toYaml, entityIds()));
        status.textContent = t.copied;
      } catch (err) {
        status.textContent = t.copy_failed;
      }
    });
    const send = el("button", { type: "button", className: "primary", textContent: t.send, disabled: !valid || !result || Boolean(result.error) });
    send.addEventListener("click", sendTest);
    const row = el("div", { className: "row" }, [copy, send, status]);
    box.append(row, el("div", { className: "hint", textContent: t.send_hint }));
    if (notice) box.append(el("div", { className: "hint", textContent: notice }));
    if (outcome !== null) box.append(outcomeNode());
    if (testId) {
      const clear = el("button", { type: "button", textContent: t.clear });
      clear.addEventListener("click", clearTest);
      box.append(clear);
    }
    box.append(ui.fold(t.yaml, el("pre", { textContent: callYaml(values, ui.toYaml, entityIds()) })));
    return box;
  }

  // A pasted call: templates are rendered on the server with the sample values (D-194).
  const pasted = { yaml: "", vars: "", result: null, error: "", notice: "" };

  function pastedNode() {
    const box = el("section", { className: "hu-pasted" });
    const area = (key, rows) => {
      const node = el("textarea", { rows, value: pasted[key], spellcheck: false, style: "width:100%;box-sizing:border-box;font-family:monospace" });
      node.addEventListener("input", () => { pasted[key] = node.value; });
      return node;
    };
    box.append(ui.field(t.yaml, area("yaml", 18)));
    box.append(ui.field(t.yaml_vars, area("vars", 4), t.yaml_vars_hint));
    const plan = el("button", { type: "button", textContent: t.plan_pasted });
    plan.addEventListener("click", () => runPasted("heads_up/hub_plan_yaml"));
    const send = el("button", { type: "button", className: "primary", textContent: t.send_pasted });
    send.addEventListener("click", () => runPasted("heads_up/hub_test_send_yaml"));
    box.append(el("div", { className: "row" }, [plan, send]));
    if (pasted.error) box.append(el("div", { className: "hint problems", textContent: fill(t.preview_failed, { text: pasted.error }) }));
    if (pasted.notice) box.append(el("div", { className: "hint", textContent: pasted.notice }));
    if (pasted.result) {
      box.append(el("h2", { textContent: t.rendered, style: "margin-top:12px" }), ui.yamlBlock(ui.toYaml({ action: "heads_up.notify", data: pasted.result.call }), s.common));
      box.append(...planBody(pasted.result));
    }
    return box;
  }

  async function runPasted(command) {
    pasted.error = "";
    pasted.notice = "";
    try {
      const reply = await hass.callWS({ type: command, yaml: pasted.yaml, variables: pasted.vars });
      if (command === "heads_up/hub_plan_yaml") {
        pasted.result = reply;
      } else {
        pasted.notice = fill(t.sent, { id: reply.id, summary: plannedLine(reply.channels, s) });
        testId = reply.id;
      }
    } catch (err) {
      pasted.result = null;
      pasted.error = err?.message || String(err?.code || "error");
    }
    root.querySelector("section.hu-pasted")?.replaceWith(pastedNode());
  }

  function schedule() {
    clearTimeout(timer);
    result = null;
    notice = "";
    timer = setTimeout(runPreview, 400);
    // The call and the result are redrawn as the preview arrives; the form stays as it is.
    repaintResult();
  }

  function repaintResult() {
    // Found by class, not by position: a section added to the form must not shift what is replaced.
    const resultBox = root.querySelector("section.hu-result");
    const yamlBox = root.querySelector("section.hu-yaml");
    if (!resultBox || !yamlBox) return;
    resultBox.replaceWith(resultNode());
    yamlBox.replaceWith(yamlNode());
  }

  async function runPreview() {
    if (validate(values, ctx.personalChannels).length) {
      repaintResult();
      return;
    }
    try {
      result = await hass.callWS({ type: "heads_up/hub_plan", ...buildCall(values, entityIds()) });
    } catch (err) {
      result = { error: err?.message || String(err?.code || "error") };
    }
    repaintResult();
  }

  async function sendTest() {
    try {
      const response = await hass.callWS({ type: "heads_up/hub_test_send", ...buildCall(values, entityIds()) });
      testId = response.id;
      notice = fill(t.sent, { id: response.id, summary: plannedLine(response.channels, s) });
      outcome = [];
      waiting = true;
      repaintResult();
      await collectOutcome(response.id, [...values.channels]);
    } catch (err) {
      notice = fill(t.send_failed, { text: err?.message || "" });
    }
    repaintResult();
  }

  // The delivery runs after the call returns, so the real results come from the trace a moment later.
  async function collectOutcome(id, channels) {
    for (let attempt = 0; attempt < 8; attempt += 1) {
      try {
        const trace = await hass.callWS({ type: "heads_up/panel_trace", message_id: id });
        outcome = outcomeRows(trace.entries, channels);
        if (outcomeDone(trace.entries, channels)) break;
      } catch (err) {
        break;
      }
      await new Promise((resolve) => setTimeout(resolve, 600));
    }
    waiting = false;
    repaintResult();
  }

  async function clearTest() {
    try {
      await hass.callWS({ type: "heads_up/admin_clear", banner_id: testId });
      notice = t.cleared;
      testId = null;
      outcome = null;
    } catch (err) {
      notice = fill(t.send_failed, { text: err?.message || "" });
    }
    repaintResult();
  }

  async function load() {
    data = await hass.callWS({ type: "heads_up/panel_config" });
    render();
    runPreview();
  }

  root.append(el("div", { textContent: "…" }));
  load().catch(() => root.replaceChildren(el("div", { textContent: "…" })));
  return {
    setHass(value) {
      hass = value;
    },
    destroy() {
      clearTimeout(timer);
      root.remove();
    },
  };
}
