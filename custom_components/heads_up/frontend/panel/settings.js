// Heads Up panel: Settings page (D-117, D-122). Loaded by the shell when the page is opened.
// The entries come from the server in the order of the integration's options screen; the wording
// is the same as in strings.json and a test compares the two.

export const STRINGS = {
  en: {
    title: "Settings",
    welcome: "Introduction",
    welcome_button: "Restart introduction",
    welcome_hint: "The introduction is a short tour: what Heads Up does, then channels, audiences and policies. Its last step offers four default policies; switching one on adds only the policies that are missing and changes nothing you have.",
    history: "Activity history",
    history_hint: "The Overview's Activity card counts messages by day for the last 24 months. It stores counts per rule, policy and person: no titles, texts or addresses. The Message Log and the last actions are saved too, for the number of days set below. They include the text of each message.",
    history_info: "{days} days, from {first} to {last}, about {size}.",
    history_empty: "No history is stored yet.",
    history_clear: "Clear history",
    history_confirm: "Delete the whole history, including the Message Log and the last actions? Messages that still show stay. This cannot be undone.",
    history_cleared: "The history was cleared.",
    history_failed: "Could not clear the history: {error}",
    save: "Save",
    saved: "Saved.",
    valid: "No problems.",
    range: "{field} must be between {min} and {max}.",
    failed: "Could not save. Try again.",
    loading: "Loading…",
    load_failed: "The settings could not be loaded.",
    names: {"sidebar": "Sidebar panel", "dismiss": "Messages › Dismiss settings", "snooze": "Messages › Snooze settings", "snooze_banner": "Messages › Snooze settings › Banners", "snooze_push": "Messages › Snooze settings › Push & Popup", "presence": "Presence", "limits": "Limits", "history": "History", "identity": "Identity"},
    desc: {"dismiss": "These settings apply to the banner, the push and the popup of a message.", "snooze": "Whether a message can be snoozed and for whom. Applies to the banner, the push and the popup.", "snooze_banner": "The banner card offers a menu with these snooze times.", "snooze_push": "The push and the popup have one Snooze button with one snooze time."},
    label: {"max_banners": "Maximum number of stored messages", "evict": "Evict the oldest lowest-severity message when full", "default_dismiss_scope": "Default dismiss scope", "default_timeout": "Default timeout", "default_snoozable": "Messages can be snoozed by default", "default_snooze_scope": "Default snooze scope", "default_snooze_options": "Snooze choices on the banner", "quick_snooze_minutes": "Snooze time on push and popup (minutes)", "disable_ended_buttons": "Disable message buttons once the message has ended", "presence_debounce_seconds": "Presence delay (seconds)", "show_panel": "Show Heads Up in the sidebar", "dedupe_seconds": "Seconds in which identical updates are ignored", "trace_entries": "Trace entries kept", "recent_messages": "Recent messages kept", "history_days": "Keep history for (days)", "install_token": "Install token"},
    hint: {"max_banners": "1–200. How many messages from action calls can exist at once, on any channel; watch rules do not count. It protects Home Assistant's storage and timers, not the phones or the card (the card has its own max_items). Critical messages are never evicted.", "evict": "When off, creating a message beyond the maximum fails with an error. An evicted message ends on every channel.", "default_dismiss_scope": "Used when an action call sets no dismiss_scope. user: closing hides the message only for that person, on the banner, the push and the popup. global: closing ends it for everyone.", "default_timeout": "Used when an action call sets no timeout. The message ends on every channel after this time. Warning: if you clear this field, messages without their own timeout stay until they are dismissed or cleared.", "default_snoozable": "Used when an action call sets no snoozable. Adds a Snooze button to the banner, the push and the popup. Messages that are not dismissible are never snoozable.", "default_snooze_scope": "Used when an action call sets no snooze_scope. user: a snooze hides the message only for that person. global: for everyone. Applies to the banner, the push and the popup.", "default_snooze_options": "Used when an action call sets no snooze_options. The banner offers all choices. The push and the popup use the snooze time below. Leave empty for 15 minutes, 1 hour and 4 hours.", "quick_snooze_minutes": "1–1440. The Snooze button of the push and of the popup snoozes for this time. The banner has its own choices above.", "disable_ended_buttons": "A press of the message's own buttons is ignored after the message was dismissed, acknowledged or its condition turned false, on the banner, the push and the popup. Dismiss, Snooze and Acknowledge are not affected. Off: presses are accepted until the message is removed.", "presence_debounce_seconds": "A person must stay in or out of a zone this long before \"Last to leave\" and \"First home\" change and a Presence policy releases what it holds. 0 reacts at once.", "show_panel": "Only administrators see the entry. It appears and disappears at once when you save.\n\nWithout the panel you cannot use:\n- Test send\n- the Message Log with the delivery trace of each message\n- the Overview with Needs attention\n- the introduction that creates the default policies\n- the Channels settings (push levels, popup styles, mail)\n- the Help pages\n\nAudiences, recipients, policies, watch rules and the other settings stay available under Devices & services.", "dedupe_seconds": "0–3600. An update with the same content is not sent again within this time. 0: off.", "trace_entries": "50–5000. The delivery trace: why each message did or did not arrive. Also the length of the last actions on the Overview. Both are kept across restarts.", "recent_messages": "10–1000. The messages listed in the Message Log. The list is kept across restarts.", "history_days": "1–365. Messages that ended and entries of the last actions are deleted after this time. A message that still shows stays listed. The text of each message is stored in Home Assistant's storage and in its backups.", "install_token": "Part of every push tag, so two Home Assistant servers never clear each other's pushes. Read only."},
    scope: {"user": "Per user", "global": "Everyone"},
    minutes: {"5": "5 minutes", "15": "15 minutes", "30": "30 minutes", "60": "1 hour", "120": "2 hours", "240": "4 hours", "480": "8 hours", "1440": "24 hours"},
    units: {"days": "Days", "hours": "Hours", "minutes": "Minutes", "seconds": "Seconds"},
  },
  de: {
    title: "Einstellungen",
    welcome: "Einführung",
    welcome_button: "Einführung neu starten",
    welcome_hint: "Die Einführung ist eine kurze Tour: was Heads Up kann, dann Kanäle, Zielgruppen und Richtlinien. Der letzte Schritt bietet vier Standardrichtlinien an; wer eine einschaltet, fügt nur fehlende Richtlinien hinzu und ändert nichts, was du hast.",
    history: "Aktivitätsverlauf",
    history_hint: "Die Aktivitätskarte der Übersicht zählt Meldungen pro Tag für die letzten 24 Monate. Gespeichert werden Zahlen pro Regel, Richtlinie und Person: keine Titel, Texte oder Adressen. Auch das Meldungsprotokoll und die letzten Aktionen werden gespeichert, für die unten eingestellten Tage. Sie enthalten den Text jeder Meldung.",
    history_info: "{days} Tage, von {first} bis {last}, etwa {size}.",
    history_empty: "Es ist noch kein Verlauf gespeichert.",
    history_clear: "Verlauf löschen",
    history_confirm: "Den ganzen Verlauf löschen, auch das Meldungsprotokoll und die letzten Aktionen? Meldungen, die noch angezeigt werden, bleiben. Das lässt sich nicht rückgängig machen.",
    history_cleared: "Der Verlauf wurde gelöscht.",
    history_failed: "Der Verlauf konnte nicht gelöscht werden: {error}",
    save: "Speichern",
    saved: "Gespeichert.",
    valid: "Keine Probleme.",
    range: "{field} muss zwischen {min} und {max} liegen.",
    failed: "Speichern fehlgeschlagen. Versuche es erneut.",
    loading: "Lädt…",
    load_failed: "Die Einstellungen konnten nicht geladen werden.",
    names: {"sidebar": "Seitenleisten-Panel", "dismiss": "Meldungen › Einstellungen zum Schließen", "snooze": "Meldungen › Einstellungen zum Zurückstellen", "snooze_banner": "Meldungen › Einstellungen zum Zurückstellen › Banner", "snooze_push": "Meldungen › Einstellungen zum Zurückstellen › Push & Popup", "presence": "Anwesenheit", "limits": "Grenzen", "history": "Verlauf", "identity": "Kennung"},
    desc: {"dismiss": "Diese Einstellungen gelten für Banner, Push und Popup einer Meldung.", "snooze": "Ob eine Meldung zurückgestellt werden kann und für wen. Gilt für Banner, Push und Popup.", "snooze_banner": "Die Banner-Karte bietet ein Menü mit diesen Zeiten an.", "snooze_push": "Push und Popup haben eine Schaltfläche Zurückstellen mit einer Zeit."},
    label: {"max_banners": "Maximale Anzahl gespeicherter Meldungen", "evict": "Älteste Meldung mit der niedrigsten Dringlichkeit entfernen, wenn voll", "default_dismiss_scope": "Standard-Bereich beim Schließen", "default_timeout": "Standard-Zeitlimit", "default_snoozable": "Meldungen sind standardmäßig zurückstellbar", "default_snooze_scope": "Standard-Bereich beim Zurückstellen", "default_snooze_options": "Auswahl beim Zurückstellen im Banner", "quick_snooze_minutes": "Zurückstellzeit bei Push und Popup (Minuten)", "disable_ended_buttons": "Meldungs-Schaltflächen sperren, sobald die Meldung beendet ist", "presence_debounce_seconds": "Anwesenheitsverzögerung (Sekunden)", "show_panel": "Heads Up in der Seitenleiste anzeigen", "dedupe_seconds": "Sekunden, in denen gleiche Aktualisierungen ignoriert werden", "trace_entries": "Gespeicherte Protokolleinträge", "recent_messages": "Gespeicherte letzte Meldungen", "history_days": "Verlauf behalten (Tage)", "install_token": "Installations-Token"},
    hint: {"max_banners": "1–200. Wie viele Meldungen aus Aktionsaufrufen gleichzeitig bestehen können, auf jedem Kanal; Überwachungsregeln zählen nicht. Es schützt Speicher und Timer von Home Assistant, nicht die Telefone oder die Karte (die Karte hat ihr eigenes max_items). Kritische Meldungen werden nie entfernt.", "evict": "Wenn aus, schlägt das Erstellen einer Meldung über dem Maximum mit einem Fehler fehl. Eine entfernte Meldung endet auf jedem Kanal.", "default_dismiss_scope": "Gilt, wenn ein Aktionsaufruf kein dismiss_scope angibt. user: Schließen verbirgt die Meldung nur für diese Person, im Banner, im Push und im Popup. global: Schließen beendet sie für alle.", "default_timeout": "Gilt, wenn ein Aktionsaufruf kein timeout angibt. Die Meldung endet nach dieser Zeit auf jedem Kanal. Achtung: Wenn du dieses Feld leerst, bleiben Meldungen ohne eigenes Zeitlimit, bis sie geschlossen oder entfernt werden.", "default_snoozable": "Gilt, wenn ein Aktionsaufruf kein snoozable angibt. Fügt dem Banner, dem Push und dem Popup eine Schaltfläche Zurückstellen hinzu. Meldungen, die nicht schließbar sind, sind nie zurückstellbar.", "default_snooze_scope": "Gilt, wenn ein Aktionsaufruf kein snooze_scope angibt. user: Zurückstellen verbirgt die Meldung nur für diese Person. global: für alle. Gilt für Banner, Push und Popup.", "default_snooze_options": "Gilt, wenn ein Aktionsaufruf kein snooze_options angibt. Der Banner bietet alle Möglichkeiten an. Push und Popup nutzen die Zeit darunter. Leer lassen für 15 Minuten, 1 Stunde und 4 Stunden.", "quick_snooze_minutes": "1–1440. Die Schaltfläche Zurückstellen von Push und Popup stellt für diese Zeit zurück. Der Banner hat oben seine eigene Auswahl.", "disable_ended_buttons": "Ein Tastendruck auf die eigenen Schaltflächen der Meldung wird ignoriert, wenn die Meldung geschlossen oder bestätigt wurde oder ihre Bedingung nicht mehr erfüllt ist, im Banner, im Push und im Popup. Schließen, Zurückstellen und Bestätigen sind nicht betroffen. Aus: Tastendrücke gelten, bis die Meldung entfernt wird.", "presence_debounce_seconds": "Eine Person muss so lange in oder außerhalb einer Zone bleiben, bevor sich \"Last to leave\" und \"First home\" ändern und eine Anwesenheitsrichtlinie freigibt, was sie zurückhält. 0 reagiert sofort.", "show_panel": "Nur Administratoren sehen den Eintrag. Er erscheint und verschwindet sofort beim Speichern.\n\nOhne das Panel kannst du nicht nutzen:\n- Testsenden\n- das Meldungsprotokoll mit dem Ablauf jeder Meldung\n- die Übersicht mit Braucht Aufmerksamkeit\n- die Einführung mit den Standardrichtlinien\n- die Kanal-Einstellungen (Push-Stufen, Popup-Stile, Mail)\n- die Hilfe-Seiten\n\nZielgruppen, Empfänger, Richtlinien, Überwachungsregeln und die übrigen Einstellungen bleiben unter Geräte & Dienste verfügbar.", "dedupe_seconds": "0–3600. Eine Aktualisierung mit gleichem Inhalt wird in dieser Zeit nicht erneut gesendet. 0: aus.", "trace_entries": "50–5000. Die Zustellspur: warum jede Meldung ankam oder nicht. Auch die Länge der letzten Aktionen in der Übersicht. Beides bleibt über Neustarts erhalten.", "recent_messages": "10–1000. Die Meldungen im Meldungsprotokoll. Die Liste bleibt über Neustarts erhalten.", "history_days": "1–365. Beendete Meldungen und Einträge der letzten Aktionen werden nach dieser Zeit gelöscht. Eine Meldung, die noch angezeigt wird, bleibt in der Liste. Der Text jeder Meldung liegt im Speicher von Home Assistant und in dessen Sicherungen.", "install_token": "Teil jedes Push-Tags, damit zwei Home-Assistant-Server die Pushes des anderen nie löschen. Nur lesbar."},
    scope: {"user": "Pro Benutzer", "global": "Alle"},
    minutes: {"5": "5 Minuten", "15": "15 Minuten", "30": "30 Minuten", "60": "1 Stunde", "120": "2 Stunden", "240": "4 Stunden", "480": "8 Stunden", "1440": "24 Stunden"},
    units: {"days": "Tage", "hours": "Stunden", "minutes": "Minuten", "seconds": "Sekunden"},
  },
  fr: {
    title: "Réglages",
    welcome: "Introduction",
    welcome_button: "Relancer l'introduction",
    welcome_hint: "L'introduction est une courte visite : ce que fait Heads Up, puis les canaux, les audiences et les politiques. Sa dernière étape propose quatre politiques par défaut ; en activer une n'ajoute que les politiques manquantes et ne change rien de ce que vous avez.",
    history: "Historique d'activité",
    history_hint: "La carte Activité de la vue d'ensemble compte les messages par jour sur les 24 derniers mois. Seuls des chiffres par règle, politique et personne sont stockés : ni titres, ni textes, ni adresses. Le journal des messages et les dernières actions sont aussi enregistrés, pour le nombre de jours réglé ci-dessous. Ils contiennent le texte de chaque message.",
    history_info: "{days} jours, du {first} au {last}, environ {size}.",
    history_empty: "Aucun historique n'est encore stocké.",
    history_clear: "Effacer l'historique",
    history_confirm: "Supprimer tout l'historique, y compris le journal des messages et les dernières actions ? Les messages encore affichés restent. Cette action est irréversible.",
    history_cleared: "L'historique a été effacé.",
    history_failed: "Impossible d'effacer l'historique : {error}",
    save: "Enregistrer",
    saved: "Enregistré.",
    valid: "Aucun problème.",
    range: "{field} doit être entre {min} et {max}.",
    failed: "Enregistrement impossible. Réessayez.",
    loading: "Chargement…",
    load_failed: "Les réglages n'ont pas pu être chargés.",
    names: {"sidebar": "Panneau de la barre latérale", "dismiss": "Messages › Réglages de fermeture", "snooze": "Messages › Réglages du report", "snooze_banner": "Messages › Réglages du report › Bannières", "snooze_push": "Messages › Réglages du report › Push et popup", "presence": "Présence", "limits": "Limites", "history": "Historique", "identity": "Identité"},
    desc: {"dismiss": "Ces réglages valent pour la bannière, le push et le popup d'un message.", "snooze": "Si un message peut être reporté, et pour qui. Valable pour la bannière, le push et le popup.", "snooze_banner": "La carte bannière propose un menu avec ces durées.", "snooze_push": "Le push et le popup ont un bouton Reporter avec une seule durée."},
    label: {"max_banners": "Nombre maximal de messages conservés", "evict": "Supprimer le plus ancien message de moindre gravité quand la limite est atteinte", "default_dismiss_scope": "Portée de fermeture par défaut", "default_timeout": "Délai d'expiration par défaut", "default_snoozable": "Les messages peuvent être reportés par défaut", "default_snooze_scope": "Portée du report par défaut", "default_snooze_options": "Durées de report sur la bannière", "quick_snooze_minutes": "Durée de report sur le push et le popup (minutes)", "disable_ended_buttons": "Désactiver les boutons du message une fois celui-ci terminé", "presence_debounce_seconds": "Délai de présence (secondes)", "show_panel": "Afficher Heads Up dans la barre latérale", "dedupe_seconds": "Secondes pendant lesquelles les mises à jour identiques sont ignorées", "trace_entries": "Entrées de trace conservées", "recent_messages": "Messages récents conservés", "history_days": "Conserver l'historique (jours)", "install_token": "Jeton d'installation"},
    hint: {"max_banners": "1–200. Combien de messages d'appels d'action peuvent exister en même temps, sur tout canal ; les règles de surveillance ne comptent pas. Cela protège le stockage et les minuteries de Home Assistant, pas les téléphones ni la carte (la carte a son propre max_items). Les messages critiques ne sont jamais supprimés.", "evict": "Désactivé : créer un message au-delà du maximum échoue avec une erreur. Un message supprimé se termine sur tous les canaux.", "default_dismiss_scope": "Utilisé quand l'appel d'action ne définit pas dismiss_scope. user : fermer ne masque le message que pour cette personne, sur la bannière, le push et le popup. global : fermer le termine pour tout le monde.", "default_timeout": "Utilisé quand l'appel d'action ne définit pas timeout. Le message se termine sur tous les canaux après ce délai. Attention : si vous videz ce champ, les messages sans délai propre restent jusqu'à leur fermeture ou suppression.", "default_snoozable": "Utilisé quand l'appel d'action ne définit pas snoozable. Ajoute un bouton Reporter à la bannière, au push et au popup. Les messages non fermables ne sont jamais reportables.", "default_snooze_scope": "Utilisé quand l'appel d'action ne définit pas snooze_scope. user : un report ne masque le message que pour cette personne. global : pour tout le monde. Valable pour la bannière, le push et le popup.", "default_snooze_options": "Utilisé quand l'appel d'action ne définit pas snooze_options. La bannière propose toutes les durées. Le push et le popup utilisent la durée ci-dessous. Laisser vide pour 15 minutes, 1 heure et 4 heures.", "quick_snooze_minutes": "1–1440. Le bouton Reporter du push et du popup reporte pour cette durée. La bannière a ses propres durées ci-dessus.", "disable_ended_buttons": "Un appui sur les boutons propres du message est ignoré après que le message a été fermé, confirmé ou que sa condition n'est plus vraie, sur la bannière, le push et le popup. Fermer, Reporter et Confirmer ne sont pas concernés. Désactivé : les appuis sont acceptés jusqu'à la suppression du message.", "presence_debounce_seconds": "Une personne doit rester dans ou hors d'une zone ce temps avant que « Last to leave » et « First home » changent et qu'une politique de présence libère ce qu'elle retient. 0 réagit tout de suite.", "show_panel": "Seuls les administrateurs voient l'entrée. Elle apparaît et disparaît tout de suite à l'enregistrement.\n\nSans le panneau, vous ne pouvez pas utiliser :\n- Envoi de test\n- le journal des messages avec la trace de chaque message\n- la vue d'ensemble avec À surveiller\n- l'introduction qui crée les politiques par défaut\n- les réglages des canaux (niveaux de push, styles de popup, mail)\n- les pages d'aide\n\nLes audiences, destinataires, politiques, règles de surveillance et les autres réglages restent disponibles sous Appareils et services.", "dedupe_seconds": "0–3600. Une mise à jour au contenu identique n'est pas renvoyée pendant ce délai. 0 : désactivé.", "trace_entries": "50–5000. La trace de distribution : pourquoi chaque message est arrivé ou non. Aussi la longueur des dernières actions de la vue d'ensemble. Les deux sont conservés après un redémarrage.", "recent_messages": "10–1000. Les messages listés dans le journal des messages. La liste est conservée après un redémarrage.", "history_days": "1–365. Les messages terminés et les entrées des dernières actions sont supprimés après ce délai. Un message encore affiché reste dans la liste. Le texte de chaque message est stocké dans le stockage de Home Assistant et dans ses sauvegardes.", "install_token": "Fait partie de chaque étiquette de push, pour que deux serveurs Home Assistant n'effacent jamais les push de l'autre. Lecture seule."},
    scope: {"user": "Par utilisateur", "global": "Tout le monde"},
    minutes: {"5": "5 minutes", "15": "15 minutes", "30": "30 minutes", "60": "1 heure", "120": "2 heures", "240": "4 heures", "480": "8 heures", "1440": "24 heures"},
    units: {"days": "Jours", "hours": "Heures", "minutes": "Minutes", "seconds": "Secondes"},
  },
  es: {
    title: "Ajustes",
    welcome: "Introducción",
    welcome_button: "Reiniciar la introducción",
    welcome_hint: "La introducción es un recorrido corto: qué hace Heads Up, luego canales, audiencias y políticas. Su último paso ofrece cuatro políticas por defecto; activar una solo añade las políticas que faltan y no cambia nada de lo que tienes.",
    history: "Historial de actividad",
    history_hint: "La tarjeta Actividad del resumen cuenta los mensajes por día de los últimos 24 meses. Solo guarda cifras por regla, política y persona: ni títulos, ni textos, ni direcciones. El registro de mensajes y las últimas acciones también se guardan, durante los días indicados abajo. Incluyen el texto de cada mensaje.",
    history_info: "{days} días, del {first} al {last}, unos {size}.",
    history_empty: "Aún no hay historial guardado.",
    history_clear: "Borrar el historial",
    history_confirm: "¿Borrar todo el historial, incluidos el registro de mensajes y las últimas acciones? Los mensajes que aún se muestran se quedan. No se puede deshacer.",
    history_cleared: "Se borró el historial.",
    history_failed: "No se pudo borrar el historial: {error}",
    save: "Guardar",
    saved: "Guardado.",
    valid: "Sin problemas.",
    range: "{field} debe estar entre {min} y {max}.",
    failed: "No se pudo guardar. Inténtalo de nuevo.",
    loading: "Cargando…",
    load_failed: "No se pudieron cargar los ajustes.",
    names: {"sidebar": "Panel de la barra lateral", "dismiss": "Mensajes › Ajustes de cierre", "snooze": "Mensajes › Ajustes de posposición", "snooze_banner": "Mensajes › Ajustes de posposición › Avisos", "snooze_push": "Mensajes › Ajustes de posposición › Push y ventana emergente", "presence": "Presencia", "limits": "Límites", "history": "Historial", "identity": "Identidad"},
    desc: {"dismiss": "Estos ajustes valen para el aviso, el push y la ventana emergente de un mensaje.", "snooze": "Si un mensaje se puede posponer y para quién. Vale para el aviso, el push y la ventana emergente.", "snooze_banner": "La tarjeta de avisos ofrece un menú con estos tiempos.", "snooze_push": "El push y la ventana emergente tienen un botón Posponer con un solo tiempo."},
    label: {"max_banners": "Número máximo de mensajes guardados", "evict": "Eliminar el mensaje más antiguo de menor gravedad cuando se llena", "default_dismiss_scope": "Ámbito de cierre predeterminado", "default_timeout": "Tiempo de caducidad predeterminado", "default_snoozable": "Los mensajes se pueden posponer de forma predeterminada", "default_snooze_scope": "Ámbito de posposición predeterminado", "default_snooze_options": "Opciones de posposición en el aviso", "quick_snooze_minutes": "Tiempo de posposición en push y ventana emergente (minutos)", "disable_ended_buttons": "Desactivar los botones del mensaje cuando haya terminado", "presence_debounce_seconds": "Retraso de presencia (segundos)", "show_panel": "Mostrar Heads Up en la barra lateral", "dedupe_seconds": "Segundos en que se ignoran las actualizaciones idénticas", "trace_entries": "Entradas de traza guardadas", "recent_messages": "Mensajes recientes guardados", "history_days": "Conservar el historial (días)", "install_token": "Token de instalación"},
    hint: {"max_banners": "1–200. Cuántos mensajes de llamadas a la acción pueden existir a la vez, en cualquier canal; las reglas de vigilancia no cuentan. Protege el almacenamiento y los temporizadores de Home Assistant, no los teléfonos ni la tarjeta (la tarjeta tiene su propio max_items). Los mensajes críticos nunca se eliminan.", "evict": "Si está desactivado, crear un mensaje por encima del máximo falla con un error. Un mensaje eliminado termina en todos los canales.", "default_dismiss_scope": "Se usa cuando la llamada a la acción no define dismiss_scope. user: cerrar oculta el mensaje solo a esa persona, en el aviso, el push y la ventana emergente. global: cerrar lo termina para todos.", "default_timeout": "Se usa cuando la llamada a la acción no define timeout. El mensaje termina en todos los canales tras este tiempo. Atención: si vacías este campo, los mensajes sin tiempo propio permanecen hasta que se cierran o se eliminan.", "default_snoozable": "Se usa cuando la llamada a la acción no define snoozable. Añade un botón Posponer al aviso, al push y a la ventana emergente. Los mensajes que no se pueden cerrar nunca se pueden posponer.", "default_snooze_scope": "Se usa cuando la llamada a la acción no define snooze_scope. user: posponer oculta el mensaje solo a esa persona. global: a todos. Vale para el aviso, el push y la ventana emergente.", "default_snooze_options": "Se usa cuando la llamada a la acción no define snooze_options. El aviso ofrece todas las opciones. El push y la ventana emergente usan el tiempo de abajo. Déjalo vacío para 15 minutos, 1 hora y 4 horas.", "quick_snooze_minutes": "1–1440. El botón Posponer del push y de la ventana emergente pospone durante este tiempo. El aviso tiene sus propias opciones arriba.", "disable_ended_buttons": "Se ignora una pulsación en los botones propios del mensaje después de que el mensaje se descarte, se confirme o su condición deje de cumplirse, en el aviso, el push y la ventana emergente. Descartar, Posponer y Confirmar no se ven afectados. Desactivado: se aceptan pulsaciones hasta que se elimine el mensaje.", "presence_debounce_seconds": "Una persona debe estar dentro o fuera de una zona este tiempo antes de que cambien \"Last to leave\" y \"First home\" y una política de presencia libere lo que retiene. 0 reacciona al instante.", "show_panel": "Solo los administradores ven la entrada. Aparece y desaparece al guardar.\n\nSin el panel no puedes usar:\n- Envío de prueba\n- el registro de mensajes con el rastro de cada mensaje\n- el resumen con Requiere atención\n- la introducción que crea las políticas por defecto\n- los ajustes de canales (niveles de push, estilos de ventana, correo)\n- las páginas de ayuda\n\nLas audiencias, destinatarios, políticas, reglas de vigilancia y los demás ajustes siguen disponibles en Dispositivos y servicios.", "dedupe_seconds": "0–3600. Una actualización con el mismo contenido no se reenvía durante este tiempo. 0: desactivado.", "trace_entries": "50–5000. La traza de entrega: por qué cada mensaje llegó o no. También la longitud de las últimas acciones del resumen. Ambos se conservan tras reiniciar.", "recent_messages": "10–1000. Los mensajes del registro de mensajes. La lista se conserva tras reiniciar.", "history_days": "1–365. Los mensajes terminados y las entradas de las últimas acciones se borran pasado este tiempo. Un mensaje que aún se muestra sigue en la lista. El texto de cada mensaje se guarda en el almacenamiento de Home Assistant y en sus copias de seguridad.", "install_token": "Parte de cada etiqueta de push, para que dos servidores de Home Assistant nunca borren los push del otro. Solo lectura."},
    scope: {"user": "Por usuario", "global": "Todos"},
    minutes: {"5": "5 minutos", "15": "15 minutos", "30": "30 minutos", "60": "1 hora", "120": "2 horas", "240": "4 horas", "480": "8 horas", "1440": "24 horas"},
    units: {"days": "Días", "hours": "Horas", "minutes": "Minutos", "seconds": "Segundos"},
  },
};

// Ranges of the numbers and the duration, from the layout the server sends: { key: [min, max] }.
// Sections the Channels page shows on its Banner, Push and Popup rows; Home Assistant's own
// options form still lists them.
export const ON_CHANNELS = ["snooze_banner", "snooze_push"];

export function rangesOf(layout) {
  const ranges = {};
  for (const section of layout) for (const entry of section.entries) if (entry.range) ranges[entry.key] = entry.range;
  return ranges;
}

// Problems of a set of values, as { key, min, max } for the page to word. Empty means valid.
export function problems(values, ranges) {
  const found = [];
  for (const [key, [min, max]] of Object.entries(ranges)) {
    const value = values[key];
    if (!Number.isInteger(value) || value < min || value > max) found.push({ key, min, max });
  }
  return found;
}

const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

// What differs from the saved values: only those keys are sent.
export function changes(values, saved) {
  const out = {};
  for (const key of Object.keys(saved)) if (!same(values[key], saved[key])) out[key] = values[key];
  return out;
}

export function fill(template, params) {
  return Object.entries(params).reduce((text, [key, value]) => text.replace(`{${key}}`, value), template);
}

// A duration in seconds as days, hours, minutes and seconds, and back (the form of the options screen).
export function splitDuration(seconds) {
  const total = Number.isInteger(seconds) && seconds > 0 ? seconds : 0;
  return { days: Math.floor(total / 86400), hours: Math.floor((total % 86400) / 3600), minutes: Math.floor((total % 3600) / 60), seconds: total % 60 };
}

export function joinDuration(parts) {
  const n = (v) => (Number.isInteger(v) && v > 0 ? v : 0);
  return n(parts.days) * 86400 + n(parts.hours) * 3600 + n(parts.minutes) * 60 + n(parts.seconds);
}

// A section name can be a path ("Messages › Snooze settings › Banners"): the first part is a heading
// over the sections that share it, the rest is the title of the card. The options screen of Home
// Assistant has no nesting, so it shows the whole path as the name of its section.
export const PATH_SEPARATOR = " › ";

export function headingOf(name) {
  const parts = name.split(PATH_SEPARATOR);
  return parts.length > 1 ? { group: parts[0], title: parts.slice(1).join(PATH_SEPARATOR) } : { group: null, title: name };
}

// The entries of every section in the order the server sends, with their texts: the same list the
// integration's options screen shows (D-122).
export function entriesOf(layout, t) {
  return layout.map((section) => ({
    name: t.names[section.name],
    desc: t.desc?.[section.name] ?? "",
    entries: section.entries.map((entry) => ({ ...entry, label: t.label[entry.key], hint: t.hint[entry.key] })),
  }));
}

// The size in a unit a person reads: "420 KB", "5.1 MB".
export function sizeText(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

export function historyLine(info, t) {
  if (!info || !info.days) return t.history_empty;
  return t.history_info.replace("{days}", info.days).replace("{first}", info.first).replace("{last}", info.last).replace("{size}", sizeText(info.bytes));
}

function el(tag, props = {}, children = []) {
  const created = document.createElement(tag);
  Object.assign(created, props);
  for (const child of children) created.append(child);
  return created;
}

const CSS = `
.hu-settings section { background: var(--card-background-color); border-radius: 12px; padding: 16px; margin-bottom: 16px; box-shadow: var(--ha-card-box-shadow, none); border: 1px solid var(--divider-color); }
.hu-settings h2 { font-size: 16px; margin: 0 0 8px; }
.hu-settings h2.group { font-size: 18px; margin: 24px 0 8px; }
.hu-settings h3 { font-size: 15px; margin: 0 0 8px; }
.hu-settings .rich p { margin: 0 0 6px; }
.hu-settings .rich ul { margin: 0 0 6px; padding-left: 20px; list-style: disc; }
.hu-settings .rich li { margin: 2px 0; padding: 0; }
.hu-settings .hint { color: var(--secondary-text-color); font-size: 13px; margin: 2px 0 8px; }
.hu-settings label.field { display: flex; align-items: center; gap: 10px; min-height: 48px; }
.hu-settings label.num { display: flex; flex-direction: column; gap: 4px; margin-bottom: 8px; }
.hu-settings input[type=number], .hu-settings input[type=text] { min-height: 40px; padding: 0 8px; border-radius: 6px; border: 1px solid var(--divider-color);
  background: var(--secondary-background-color); color: var(--primary-text-color); font: inherit; max-width: 200px; }
.hu-settings select { min-height: 40px; padding: 0 8px; border-radius: 6px; border: 1px solid var(--divider-color); background: var(--secondary-background-color); color: var(--primary-text-color); font: inherit; max-width: 320px; }
.hu-settings input[type=checkbox] { width: 24px; height: 24px; }
.hu-settings fieldset { border: 1px solid var(--divider-color); border-radius: 8px; margin: 0 0 4px; padding: 4px 12px 8px; }
.hu-settings legend { padding: 0 6px; color: var(--secondary-text-color); font-size: 13px; }
.hu-settings .row { display: flex; gap: 12px; flex-wrap: wrap; }
.hu-settings button { min-height: 48px; padding: 0 16px; border-radius: 8px; border: 1px solid var(--divider-color); background: transparent; color: var(--primary-text-color); font: inherit; cursor: pointer; }
.hu-settings button.primary { background: var(--primary-color); color: var(--text-primary-color, #fff); border-color: transparent; }
.hu-settings button:disabled { opacity: .5; cursor: default; }
.hu-settings button:focus-visible, .hu-settings input:focus-visible { outline: 3px solid var(--primary-color); outline-offset: 2px; }
.hu-settings table { width: 100%; border-collapse: collapse; }
.hu-settings th, .hu-settings td { text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--divider-color); }
.hu-settings .problems { color: var(--error-color); }
.hu-settings .ok { color: var(--success-color); }
`;

export function mount(container, ctx) {
  const t = ctx.t;
  let hass = ctx.hass;
  let data = null;
  let values = {};
  let message = "";
  const root = el("div", { className: "hu-settings" });
  root.append(el("style", { textContent: CSS }), el("div", { textContent: t.loading }));
  container.append(root);

  const call = (payload) => hass.callWS(payload);
  const touched = () => {
    message = "";
    paintStatus();
  };

  function control(entry) {
    const { key, kind } = entry;
    const hint = ctx.ui.richNode(entry.hint, { className: "hint" });
    if (kind === "bool") {
      const input = el("input", { type: "checkbox", checked: Boolean(values[key]) });
      input.addEventListener("change", () => {
        values[key] = input.checked;
        touched();
      });
      return [el("label", { className: "field" }, [input, el("span", { textContent: entry.label })]), hint];
    }
    if (kind === "int") {
      const [min, max] = entry.range;
      const input = el("input", { type: "number", value: String(values[key] ?? ""), min, max, step: 1 });
      input.addEventListener("input", () => {
        values[key] = input.value === "" ? NaN : Number(input.value);
        touched();
      });
      return [el("label", { className: "num" }, [el("span", { textContent: entry.label }), input]), hint];
    }
    if (kind === "choice") {
      const select = el("select", {});
      for (const c of entry.choices) select.append(el("option", { value: c, textContent: t.scope[c], selected: values[key] === c }));
      select.addEventListener("change", () => {
        values[key] = select.value;
        touched();
      });
      return [el("label", { className: "num" }, [el("span", { textContent: entry.label }), select]), hint];
    }
    if (kind === "duration") {
      const parts = splitDuration(values[key]);
      const row = el("div", { className: "row" });
      for (const unit of ["days", "hours", "minutes", "seconds"]) {
        const input = el("input", { type: "number", value: String(parts[unit]), min: 0, step: 1 });
        input.setAttribute("aria-label", `${entry.label}: ${t.units[unit]}`);
        input.addEventListener("input", () => {
          parts[unit] = input.value === "" ? 0 : Number(input.value);
          values[key] = joinDuration(parts);
          touched();
        });
        row.append(el("label", { className: "num" }, [el("span", { textContent: t.units[unit] }), input]));
      }
      return [el("fieldset", {}, [el("legend", { textContent: entry.label }), row]), hint];
    }
    // minutes: the snooze choices, one checkbox each
    const box = el("fieldset", {}, [el("legend", { textContent: entry.label })]);
    for (const minutes of entry.choices) {
      const input = el("input", { type: "checkbox", checked: values[key].includes(minutes) });
      input.addEventListener("change", () => {
        const set = new Set(values[key]);
        if (input.checked) set.add(minutes);
        else set.delete(minutes);
        values[key] = [...set].sort((a, b) => a - b);
        touched();
      });
      box.append(el("label", { className: "field" }, [input, el("span", { textContent: t.minutes[String(minutes)] })]));
    }
    return [box, hint];
  }

  function render() {
    ctx.ui?.lockHeight(root);
    root.replaceChildren(el("style", { textContent: CSS }));
    root.append(el("h1", { textContent: t.title, style: "font-size:22px;margin:0 0 16px" }));
    // Every block of settings sits under a heading of its own, so a card never looks like it belongs to
    // the heading above it. A card of a path ("Messages › Snooze settings") has a smaller title of its own.
    const group = (title) => root.append(el("h2", { className: "group", textContent: title }));
    const section = (title, children, level = "h2") => {
      const box = el("section", {}, [...(title ? [el(level, { textContent: title })] : []), ...children]);
      root.append(box);
      return box;
    };

    const welcomeButton = el("button", { type: "button", textContent: t.welcome_button });
    welcomeButton.addEventListener("click", () => ctx.openWelcome());
    group(t.welcome);
    section(null, [welcomeButton, el("div", { className: "hint", textContent: t.welcome_hint })]);

    // The activity history: what is stored, and a button that deletes it after a confirmation.
    const historyInfo = el("div", { className: "hint" });
    const historyMessage = el("div", { className: "hint", role: "status" });
    const clearHistory = el("button", { type: "button", textContent: t.history_clear });
    const showHistory = (info) => {
      historyInfo.textContent = historyLine(info, t);
    };
    hass
      .callWS({ type: "heads_up/panel_stats", period: "week" })
      .then((result) => showHistory(result.info))
      .catch(() => showHistory(null));
    clearHistory.addEventListener("click", async () => {
      if (!window.confirm(t.history_confirm)) return;
      try {
        showHistory(await hass.callWS({ type: "heads_up/stats_clear" }));
        historyMessage.textContent = t.history_cleared;
      } catch (err) {
        historyMessage.textContent = t.history_failed.replace("{error}", (err && err.message) || String(err));
      }
    });
    group(t.history);
    section(null, [el("div", { className: "hint", textContent: t.history_hint }), historyInfo, clearHistory, historyMessage]);

    let shown = null;
    for (const block of entriesOf(data.layout.filter((section) => !ON_CHANNELS.includes(section.name)), t)) {
      const { group: top, title } = headingOf(block.name);
      if (!top || top !== shown) group(top || title);
      shown = top;
      const intro = block.desc ? [el("div", { className: "hint", textContent: block.desc })] : [];
      section(top ? title : null, [...intro, ...block.entries.flatMap(control)], "h3");
    }

    const token = el("input", { type: "text", value: data.install_token, readOnly: true });
    token.setAttribute("aria-label", t.label.install_token);
    group(t.names.identity);
    section(null, [
      el("label", { className: "num" }, [el("span", { textContent: t.label.install_token }), token]),
      el("div", { className: "hint", textContent: t.hint.install_token }),
    ]);

    const save = el("button", { type: "button", className: "primary", textContent: t.save });
    save.addEventListener("click", saveSettings);
    const status = el("div", { className: "hint" });
    status.setAttribute("role", "status");
    status.setAttribute("aria-live", "polite");
    root.append(save, status);
    root._save = save;
    root._status = status;
    paintStatus();
  }

  function paintStatus() {
    const found = problems(values, rangesOf(data.layout));
    const dirty = Object.keys(changes(values, data.options)).length > 0;
    root._save.disabled = found.length > 0 || !dirty;
    root._status.className = found.length ? "hint problems" : "hint ok";
    root._status.textContent = found.length
      ? found.map((p) => fill(t.range, { field: t.label[p.key], min: p.min, max: p.max })).join(" ")
      : message || (dirty ? t.valid : "");
  }

  async function saveSettings() {
    try {
      const result = await call({ type: "heads_up/settings_set", ...changes(values, data.options) });
      data.options = result.options;
      values = structuredClone(result.options);
      message = t.saved;
      await load(false);
    } catch (err) {
      message = t.failed;
      paintStatus();
    }
  }

  async function load(initial) {
    try {
      const keep = initial ? null : values;
      data = await call({ type: "heads_up/settings_get" });
      values = keep ? { ...structuredClone(data.options), ...keep } : structuredClone(data.options);
      render();
    } catch (err) {
      root.replaceChildren(el("div", { textContent: t.load_failed }));
    }
  }

  load(true);
  return {
    setHass(value) {
      hass = value;
    },
    destroy() {
      root.remove();
    },
  };
}

// The text-to-speech entities of the instance, plus the stored one when it no longer exists.
