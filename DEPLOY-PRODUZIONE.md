# Deploy in produzione su `games.ladamastanca.it`

Procedura per pubblicare Papparapa su un sottodominio di `ladamastanca.it`,
sullo **stesso server Hetzner** che ospita già il sito della Dama Stanca,
senza che il sito principale lo linki o lo esponga.

Il documento [DEPLOY.md](DEPLOY.md) descrive il bootstrap iniziale su
`sslip.io` con Apache: questa procedura lo sostituisce per la produzione.

## Parametri

| Parametro | Valore |
|---|---|
| Hostname pubblico | `games.ladamastanca.it` |
| IPv4 server | `167.233.230.86` |
| IPv6 server | `2a01:4f8:c012:17a9::` |
| DNS autoritativo | OVH (`ns106.ovh.net`, `dns106.ovh.net`) |
| Reverse proxy | **Caddy in un container Docker** (`dama-caddy-1`, `caddy:2-alpine`), pubblica le porte 80/443 e serve il sito Next.js della Dama Stanca |
| Progetto compose | `dama`, in `/srv/dama/deploy` |
| Caddyfile | `/srv/dama/deploy/Caddyfile` (bind mount su `/etc/caddy/Caddyfile`) |
| Utente applicativo | `bor` |
| Path progetto | `/home/bor/git/Papparapa` |
| Servizio app | `papparapa.service` (systemd, **sull'host**, non in Docker) |
| Bind app | `172.17.0.1:8000` (gateway `docker0`, vedi sotto) |

## Perché un sottodominio e non `ladamastanca.it/games`

Il frontend usa percorsi **assoluti** dalla radice: `/css/style.css` e
`/js/app.js` in [frontend/index.html](frontend/index.html), `fetch("/api…")`
in [frontend/js/api.js](frontend/js/api.js). Montare l'app sotto `/games`
richiederebbe di riscrivere tutti quei percorsi (o di iniettare un
`<base href>` e un prefisso API configurabile): lavoro di codice, non di
infrastruttura.

Con un sottodominio l'app resta servita dalla radice, il proxy è qualche riga
di configurazione e i cookie/localStorage sono isolati da quelli del sito
principale. È anche la soluzione **più separata**: `/games` vive dentro il
sito, un sottodominio no.

## La rete: perché `127.0.0.1` non basta

Caddy gira in un container. Dentro il container `127.0.0.1` è il container
stesso, non l'host: con `reverse_proxy 127.0.0.1:8000` Caddy interroga sé
stesso, non trova niente e risponde **502**. È lo stato in cui si trova
`https://167-233-230-86.sslip.io` oggi, con l'app perfettamente funzionante.

La soluzione è far parlare i due lati sull'interfaccia bridge di Docker:

- uvicorn ascolta su `172.17.0.1:8000`, cioè il gateway `docker0`. È un
  indirizzo privato dell'host, raggiungibile dai container e dall'host, **non
  instradabile da internet**: l'app resta non esposta direttamente come lo
  era su `127.0.0.1`;
- il container Caddy risolve `host.docker.internal` grazie a
  `extra_hosts: host-gateway` e fa `reverse_proxy host.docker.internal:8000`.

L'alternativa `--host 0.0.0.0` va evitata: aprirebbe la 8000 su tutte le
interfacce, inclusa quella pubblica, lasciando la sicurezza in mano al solo
firewall.

## 0. Ricognizione sul server

Da una sessione root. Serve individuare il container Caddy, dove vive il suo
`Caddyfile` (di norma un bind mount da una directory di compose sull'host) e
se i certificati sono su un volume persistente:

```bash
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}'
```

```bash
for c in $(docker ps -q); do echo "== $(docker inspect -f '{{.Name}} [{{.Config.Image}}]' $c)"; docker inspect -f '{{range .Mounts}}  mount {{.Source}} -> {{.Destination}}{{println}}{{end}}' $c; done
```

```bash
ip -4 addr show docker0 | grep inet
```

```bash
ufw status verbose
```

Esito della ricognizione su questo server:

- lo stack della Dama Stanca è il progetto compose `dama` in
  `/srv/dama/deploy`: `dama-caddy-1` (unico container con porte pubblicate),
  `dama-frontend-1`, `dama-backend-1`, `dama-db-1`;
- il `Caddyfile` è montato da `/srv/dama/deploy/Caddyfile`: si modifica
  sull'host, non dentro il container;
- `/data` del container Caddy è il volume `dama_caddy_data`, quindi i
  certificati **sopravvivono** alla ricreazione del container: nessun rischio
  di riemissioni ripetute e di rate limit Let's Encrypt;
- `docker0` è `172.17.0.1/16`, l'indirizzo usato nel resto del documento.

## 1. Record DNS su OVH

Pannello [OVH Manager](https://www.ovh.com/manager/) → **Domìni** →
`ladamastanca.it` → **Zona DNS** → *Aggiungi una voce*:

| Campo | Valore |
|---|---|
| Tipo | `A` |
| Sottodominio | `games` |
| TTL | default |
| Target | `167.233.230.86` |

Ripeti con tipo `AAAA` e target `2a01:4f8:c012:17a9::`, così il sottodominio
è raggiungibile in IPv6 come l'apex e `www`.

Nessuna voce va aggiunta al sito Next.js: il record DNS non rende il
sottodominio visibile da `ladamastanca.it`.

## 2. Verifica della propagazione

Da locale, prima di andare avanti (Caddy non riesce a emettere il
certificato finché il nome non risolve):

```bash
dig +short games.ladamastanca.it A
```

Deve rispondere `167.233.230.86`. Su Windows/PowerShell:
`Resolve-DnsName games.ladamastanca.it`.

## 3. Servizio systemd dell'app

Due modifiche allo unit esistente:

- `--host 172.17.0.1` al posto di `127.0.0.1`, per essere raggiungibile dal
  container Caddy;
- `After=docker.service`, perché l'interfaccia `docker0` deve esistere prima
  che uvicorn provi a legarsi al suo indirizzo, altrimenti al reboot il
  servizio parte in errore.

E l'aggiornamento di `PAPPARAPA_APP_BASE_URL`: i link nelle email di verifica
e reset password sono costruiti da quella variabile, se resta puntata a
`sslip.io` gli utenti ricevono link sbagliati.

```bash
cp /etc/systemd/system/papparapa.service /root/papparapa.service.bak
```

```bash
cat > /etc/systemd/system/papparapa.service << 'EOF'
[Unit]
Description=Papparapa FastAPI app
After=network-online.target docker.service
Wants=network-online.target

[Service]
Type=simple
User=bor
Group=bor
WorkingDirectory=/home/bor/git/Papparapa/backend
Environment=PAPPARAPA_SECRET_KEY=<riprendilo-dal-file-di-backup>
Environment=PAPPARAPA_APP_BASE_URL=https://games.ladamastanca.it
# Senza le variabili PAPPARAPA_SMTP_* le email di verifica/reset vengono solo
# loggate, non inviate: vedi DEPLOY.md, sezione "Email".
ExecStart=/home/bor/git/Papparapa/backend/.venv/bin/uvicorn app.main:app --host 172.17.0.1 --port 8000 --workers 1
Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF
```

**Riprendi `PAPPARAPA_SECRET_KEY` (e le eventuali `PAPPARAPA_SMTP_*`) dal
backup**: rigenerarla invalida tutti i token di sessione e i link di verifica
già inviati.

```bash
chmod 600 /etc/systemd/system/papparapa.service && systemctl daemon-reload && systemctl restart papparapa
```

`--workers 1` è intenzionale: il DB è SQLite, più worker in scrittura
concorrente danno "database is locked".

`ufw` su questo server è **attivo** con `deny (incoming)` di default: il
traffico dai container verso la 8000 dell'host viene scartato finché non lo
si autorizza. La regola va scritta sulla **sorgente**, non sull'interfaccia:
i container della Dama Stanca stanno su una rete di compose (`br-…`), non su
`docker0`, quindi un `allow in on docker0` non li coprirebbe.

```bash
ufw allow from 172.16.0.0/12 to any port 8000 proto tcp comment 'papparapa da container docker'
```

`172.16.0.0/12` è l'intervallo da cui Docker pesca le sottoreti bridge:
copre anche le reti ricreate con un indirizzamento diverso. È un intervallo
privato non instradabile da internet, quindi la 8000 resta chiusa
dall'esterno. Volendo stringere ancora, si può sostituire con la sottorete
esatta letta da `docker network inspect dama_default`, al prezzo di dover
rimettere mano alla regola se quella rete viene ricreata.

Verifica dall'host — questo passo deve essere verde **prima** di toccare
Caddy:

```bash
curl -fsS http://172.17.0.1:8000/api/health
```

Deve stampare `{"status":"ok"}`. In caso di errore:
`journalctl -u papparapa -n 50 --no-pager`.

### 3.1 Allineare il codice al repository

Da verificare prima di collaudare qualsiasi cosa: il checkout sul server può
essere fermo a una revisione vecchia, e i sintomi sono sottili — l'app
risponde, ma le API si comportano in modo diverso da quello che dice il
codice che hai sott'occhio.

```bash
sudo -u bor git -C /home/bor/git/Papparapa status --short --branch
```

Il pull va fatto come utente `bor`, proprietario del checkout: `git` da root
su una directory altrui si rifiuta di lavorare ("dubious ownership").

```bash
sudo -u bor git -C /home/bor/git/Papparapa pull --ff-only
```

**Le dipendenze vanno reinstallate dopo ogni pull**: `requirements.txt`
cresce insieme al codice — `email-validator`, per dire, è arrivato con la
registrazione via email, e senza di lui l'app non parte nemmeno.

```bash
sudo -u bor /home/bor/git/Papparapa/backend/.venv/bin/pip install -q -r /home/bor/git/Papparapa/backend/requirements.txt
```

```bash
systemctl restart papparapa
```

Le migrazioni dello schema SQLite sono automatiche all'avvio
([backend/app/database.py](backend/app/database.py), `ensure_schema`): le
colonne mancanti vengono aggiunte in posto e gli account creati prima della
verifica email vengono considerati già verificati. Comunque, prima di un
aggiornamento che tocca lo schema, una copia del file conviene:

```bash
sudo -u bor cp /home/bor/git/Papparapa/backend/papparapa.db /home/bor/papparapa-$(date +%Y%m%d-%H%M%S).db
```

### 3.2 SMTP: senza, la registrazione non funziona

Va deciso prima di dare l'indirizzo a qualcuno. Papparapa non ha una
registrazione con password diretta: si inserisce l'email, arriva un link, e
solo da lì si imposta la password ([backend/app/routers/auth.py](backend/app/routers/auth.py)).
Senza `PAPPARAPA_SMTP_*` quel link viene solo **scritto nei log**
(`journalctl -u papparapa -f`), non spedito: nessun utente riesce a creare un
account, e chi dimentica la password resta fuori.

Le credenziali SMTP dello stack Dama Stanca sono già sul server, in
`/srv/dama/deploy/.env`, e si riusano qui: il provider serve solo per
**spedire**, quindi lo stesso account regge entrambe le applicazioni senza
interferenze.

**Vincolo:** [backend/app/mailer.py](backend/app/mailer.py) apre la
connessione con `smtplib.SMTP` e `starttls()`, cioè parla solo **STARTTLS**
(porta 587, o 25). Con un provider su porta 465 — SSL implicito, che
richiederebbe `smtplib.SMTP_SSL` — la spedizione fallisce. Da controllare
prima di tutto il resto:

```bash
grep -E '^(SMTP_(HOST|PORT|USER)|EMAIL_FROM)=' /srv/dama/deploy/.env
```

Se `SMTP_PORT` è 465, o si passa alla 587 (quasi tutti i provider la
offrono), o va esteso `mailer.py` per gestire l'SSL implicito.

Le credenziali si travasano con `sed`, senza mai passare dallo schermo o
dalla cronologia della shell:

```bash
sed -n 's/^SMTP_\(HOST\|PORT\|USER\|PASSWORD\)=/PAPPARAPA_SMTP_\1=/p' /srv/dama/deploy/.env > /etc/papparapa-smtp.env
```

```bash
chmod 600 /etc/papparapa-smtp.env
```

Poi va aggiunto a mano il mittente (`nano /etc/papparapa-smtp.env`), usando
l'indirizzo letto in `EMAIL_FROM`: deve restare uno che il server SMTP è
autorizzato a usare, altrimenti le email vengono rifiutate o finiscono nello
spam. Cambia solo il nome visualizzato.

```
PAPPARAPA_SMTP_FROM=Papparapa <indirizzo-di-EMAIL_FROM>
```

Il file si aggancia allo unit con un drop-in, così i segreti restano in un
file solo e `papparapa.service` non va riscritto:

```bash
mkdir -p /etc/systemd/system/papparapa.service.d && printf '[Service]\nEnvironmentFile=/etc/papparapa-smtp.env\n' > /etc/systemd/system/papparapa.service.d/smtp.conf
```

```bash
systemctl daemon-reload && systemctl restart papparapa
```

Prova end-to-end, con un indirizzo **non ancora registrato** (su un account
già verificato l'endpoint risponde 409 e non spedisce niente):

```bash
curl -sS -X POST http://172.17.0.1:8000/api/auth/register -H 'Content-Type: application/json' -d '{"email":"tuo.indirizzo@example.com"}'
```

Attesi: `202` con il messaggio "Controlla la tua email…", l'email davvero
recapitata, e il link dentro che punta a `https://games.ladamastanca.it`. Un
`500` significa SMTP rifiutato: il motivo è in
`journalctl -u papparapa -n 30 --no-pager`.

Le risposte a queste email arrivano nella casella della Dama Stanca. Sono
messaggi transazionali a cui non si risponde, ma se dà fastidio basta un
indirizzo dedicato sullo stesso dominio.

## 4. Configurazione di Caddy

Si lavora in `/srv/dama/deploy`, in due tempi: prima si apre la strada di
rete verso l'host e la si collauda, poi si pubblica il sito. Così, quando
Caddy chiede il certificato, l'upstream dietro c'è già.

### 4.1 Rendere l'host raggiungibile dal container

In `/srv/dama/deploy/docker-compose.yml`, dentro il servizio `caddy` — allo
stesso livello di `image:` e `environment:`, quattro spazi di indentazione:

```yaml
    extra_hosts:
      - "host.docker.internal:host-gateway"
```

`extra_hosts` è una proprietà di **creazione** del container: non basta un
reload, il container va ricreato. L'interruzione è di pochi secondi ma tocca
anche il sito principale, quindi scegli il momento.

```bash
cd /srv/dama/deploy && docker compose config --quiet && docker compose up -d caddy
```

Collaudo del percorso di rete, dall'interno del container:

```bash
docker compose exec caddy wget -qO- http://host.docker.internal:8000/api/health
```

Deve stampare `{"status":"ok"}`. Se va in timeout, il problema è la regola
`ufw` del passo 3 o il bind di uvicorn: risolvilo qui, prima di andare
avanti.

### 4.2 Pubblicare il sottodominio

In fondo a `/srv/dama/deploy/Caddyfile`, **senza toccare i blocchi
esistenti** del sito Dama Stanca. Il file usa `{$DOMAIN}` dall'ambiente del
container (valorizzato da `deploy/.env`), quindi anche il sottodominio si
scrive così invece di ripetere il nome per esteso:

```
# Papparapa: app separata, servita da un processo systemd sull'host, non da
# un container di questo stack. Nessun link dal sito la raggiunge.
games.{$DOMAIN} {
	encode zstd gzip

	header {
		Strict-Transport-Security "max-age=31536000; includeSubDomains"
		X-Content-Type-Options "nosniff"
		X-Frame-Options "SAMEORIGIN"
		Referrer-Policy "strict-origin-when-cross-origin"
		-Server
		# Fuori dai motori di ricerca: noindex è più forte di un
		# Disallow in robots.txt, che impedisce la scansione ma non
		# l'indicizzazione.
		X-Robots-Tag "noindex, nofollow, noarchive"
	}

	# host.docker.internal è l'host: l'app ascolta lì, non in questa rete.
	reverse_proxy host.docker.internal:8000
}
```

Valida e ricarica a caldo — nessuna ricreazione, nessuna interruzione per il
sito principale:

```bash
docker compose exec caddy caddy validate --config /etc/caddy/Caddyfile
```

```bash
docker compose exec caddy caddy reload --config /etc/caddy/Caddyfile
```

```bash
docker compose logs --tail 50 caddy
```

Nei log deve comparire `certificate obtained successfully` per
`games.ladamastanca.it`: Caddy richiede da solo il certificato Let's Encrypt
quando vede il nuovo blocco. Nessun certbot, nessun rinnovo da gestire.

> L'apex pubblica `Strict-Transport-Security: … includeSubDomains`, quindi i
> browser che hanno già visitato `ladamastanca.it` **pretendono** HTTPS
> valido sul sottodominio: non è possibile provarlo in HTTP semplice, e un
> certificato mancante dà un errore non aggirabile.

Nel Caddyfile non esiste alcun blocco per l'hostname `sslip.io` di
[DEPLOY.md](DEPLOY.md): quell'indirizzo non è mai stato servito da questo
proxy e non va ripristinato. Da qui in avanti l'unico hostname dell'app è il
sottodominio.

## 5. Tenerlo invisibile dal sito principale

Cosa garantisce l'isolamento:

- **nessun link** dal sito Next.js (niente voci di menu, footer, redirect);
- **nessuna voce** in `sitemap.xml` del sito principale;
- `X-Robots-Tag: noindex, nofollow, noarchive` dal passo 4 tiene l'app fuori
  da Google e dagli altri motori;
- cookie e `localStorage` sono per-origine: la sessione Papparapa non è
  visibile al sito principale e viceversa.

Va detto chiaramente: il sottodominio resta **pubblicamente raggiungibile** e
comparirà nei log di Certificate Transparency (cercabili su `crt.sh`), che
sono pubblici per costruzione. "Non visibile dal sito" significa *non
linkato e non indicizzato*, non *segreto*.

Se serve riservatezza vera, aggiungi un livello di autenticazione al blocco
Caddy — con `basic_auth` davanti alla login applicativa:

```
	basic_auth {
		famiglia <hash-generato-con-caddy-hash-password>
	}
```

L'hash si genera con `docker compose exec caddy caddy hash-password`. In
alternativa, una allowlist di IP con il matcher `remote_ip`.

## 6. Verifica finale

Da un client esterno (non dal server):

```bash
curl -sS -o /dev/null -w '%{http_code} %{ssl_verify_result}\n' https://games.ladamastanca.it/
```

```bash
curl -sS https://games.ladamastanca.it/api/health
```

```bash
curl -sSI https://games.ladamastanca.it/ | grep -i x-robots-tag
```

Attesi: `200 0`, `{"status":"ok"}`, l'header `noindex`. Poi apri il sito da
browser e smartphone, registra un account di prova e controlla che il link
nell'email di verifica punti a `https://games.ladamastanca.it/?action=verify…`.

Controlla infine che il sito principale non abbia avuto regressioni dopo la
ricreazione del container:

```bash
curl -sS -o /dev/null -w '%{http_code}\n' https://ladamastanca.it/
```

## 7. Aggiornamenti successivi

Da utente `bor`, sul server:

```bash
/home/bor/git/Papparapa/deploy.sh
```

Lo script fa `git pull`, aggiorna le dipendenze, copia il DB SQLite in
`~/papparapa-backups/`, riavvia il servizio e verifica l'health check
(vedi [deploy.sh](deploy.sh)). Non tocca Caddy: il proxy non ha bisogno di
sapere nulla dei rilasci applicativi.

Lo script arriva sul server con il primo `git pull` che porta il ramo in cui
è stato aggiunto: fino ad allora i passaggi del punto 3.1 si eseguono a mano.

Il database vive in `backend/papparapa.db`, file singolo non versionato: va
incluso nei backup del server, i backup dello script coprono solo il
rollback immediato di un deploy andato male.
