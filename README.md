# 🐄 Milk Price Sentinel - Automated B2B Monitoring

Un sistema di automazione in Python progettato per il monitoraggio in tempo reale del prezzo del latte spot. Il progetto nasce per supportare le decisioni aziendali nel settore lattiero-caseario, automatizzando l'estrazione dei dati e la notifica di variazioni critiche di mercato.

## Funzionalità
- **Web Scraping:** Estrazione automatizzata del prezzo da portali di settore tramite Python.
- **Data Storage:** Archiviazione storica dei prezzi in un database MySQL per analisi a lungo termine.
- **Real-time Alerting:** Sistema di notifiche desktop (Windows Toast) che avvisa l'utente se il prezzo scende sotto una soglia di sostenibilità prefissata.
- **Daily Automation:** Esecuzione programmata tramite script Batch e Utilità di Pianificazione di Windows.

## Tech Stack
- **Language:** Python 
- **Libraries:** Playwright (Web Scraping), MySQL-Connector (Database), Win10Toast (Notifications)
- **Database:** MySQL
- **IDE:** Cursor

## 📂 Struttura del Progetto
- `main.py`: Il cuore del sistema (estrazione, salvataggio e logica di notifica).
- `esegui_monitoraggio.bat`: Script per l'esecuzione automatizzata con un click.
- `venv/`: Ambiente virtuale per la gestione isolata delle dipendenze.
- `requirements.txt`: Elenco delle librerie necessarie per replicare il progetto.

## 💡 Background & Obiettivo
In un mercato agricolo caratterizzato da alta volatilità, il monitoraggio costante della quotazione (espressa in €/100L) è vitale. Questo strumento trasforma un processo manuale ripetitivo in un flusso di lavoro automatizzato, garantendo che i dati siano sempre aggiornati e pronti per l'analisi del margine operativo.

