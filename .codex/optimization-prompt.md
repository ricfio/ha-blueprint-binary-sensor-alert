# Prompt per l'ottimizzazione del blueprint

Agisci come sviluppatore esperto di Home Assistant e migliora il blueprint
`blueprints/automation/binary-sensor-alert.yaml` in modo incrementale, sicuro e
compatibile con le automazioni esistenti.

## Obiettivi prioritari

1. Gestisci esplicitamente gli stati `unavailable` e `unknown`, evitando
   notifiche o cancellazioni inattese.
2. Rendi terminabile il ciclo di notifiche ripetute: non deve rimanere attivo
   indefinitamente se il trigger di recupero non arriva.
3. Genera un `notification_tag` distinto per ogni entità quando sono selezionate
   più entità, evitando sovrascritture o cancellazioni incrociate.
4. Gestisci il caso in cui nessuna entità sia più nello stato problematico,
   evitando un nome vuoto nella notifica.
5. Valuta una modalità configurabile per i gruppi: notifica aggregata oppure
   notifica separata per entità.

## Miglioramenti funzionali

- Aggiungi un'opzione per inviare una sola notifica per ogni episodio, anche in
  presenza di retrigger.
- Valida le durate e gestisci configurazioni nulle o troppo brevi in modo
  sicuro.
- Separa la notifica di problema dalla notifica di ripristino, consentendo di
  inviare un messaggio di recovery invece di limitarsi a cancellare la
  notifica precedente.
- Permetti di includere nel messaggio predefinito lo stato, l'area e l'ora
  dell'ultimo cambiamento dell'entità.
- Documenta chiaramente che i servizi `notify.mobile_app_*` dipendono dal nome
  del dispositivo Companion App.

## Qualità e compatibilità

- Mantieni input e comportamento esistenti quando non è indispensabile
  modificarli; considera i nomi degli input una API pubblica.
- Usa YAML Home Assistant valido, due spazi di indentazione e sintassi
  supportata dalla versione minima dichiarata.
- Non aggiungere `source_url`, credenziali, entity ID personali o configurazioni
  specifiche dell'installazione.
- Mantieni descrizioni e README in inglese e aggiorna la documentazione quando
  cambia il comportamento.
- Aggiungi o esegui controlli statici/lint YAML e verifica almeno questi casi:
  entità multiple, episodi simultanei, riavvio di Home Assistant, entità non
  disponibili, ripetizione attiva e recupero ritardato.
- Controlla che ogni input dichiarato sia usato intenzionalmente e che ogni
  riferimento `!input` sia dichiarato.
- Mantieni esplicito il comportamento di concorrenza (`mode`, `max`,
  `max_exceeded`) e assicurati che delay, wait e loop abbiano sempre un'uscita
  sensata.

## Modalità di lavoro

Prima analizza il blueprint e descrivi i problemi individuati. Poi proponi una
modifica minima per ciascun problema, indicando eventuali cambiamenti
incompatibili. Applica solo modifiche motivate, aggiorna README e CHANGELOG se
necessario, quindi verifica YAML, diff e comportamento risultante. Non eseguire
un bump di versione se non viene richiesto esplicitamente.
