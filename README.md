# 🔗 Serverless URL Shortener — AWS

Ein vollständig serverloser URL-Shortener gebaut mit AWS Lambda, API Gateway und DynamoDB.

## Projektstruktur

```
url-shortener/
├── src/
│   └── handler.py        ← Lambda-Funktion (Python)
├── frontend/
│   └── index.html        ← Einfaches Web-Frontend
├── template.yaml         ← AWS SAM (Infrastruktur als Code)
└── README.md
```

---

## Schritt-für-Schritt Deployment

### 1. Voraussetzungen installieren

**AWS CLI** (falls noch nicht installiert):
```bash
# macOS
brew install awscli

# Windows → https://aws.amazon.com/cli/
```

**AWS SAM CLI:**
```bash
# macOS
brew install aws-sam-cli

# Windows → https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-sam-cli.html
```

**AWS Account konfigurieren:**
```bash
aws configure
# → AWS Access Key ID eingeben
# → AWS Secret Access Key eingeben
# → Region: eu-central-1 (Frankfurt)
# → Output format: json
```

> AWS Access Keys findest du in der AWS Console unter:
> IAM → Users → (dein User) → Security credentials → Create access key

---

### 2. Backend deployen

```bash
# Im Projektordner:
cd url-shortener

# Bauen (prüft dein Template und packt den Code)
sam build

# Interaktives Deployment (beim ersten Mal)
sam deploy --guided
```

Beim `--guided` Deployment wirst du gefragt:
- **Stack Name:** `url-shortener` (einfach Enter)
- **AWS Region:** `eu-central-1` (oder deine bevorzugte Region)
- **Confirm changes:** `Y`
- **Allow SAM CLI IAM role creation:** `Y`
- **Save arguments to samconfig.toml:** `Y`

Am Ende siehst du im Terminal unter **Outputs** deine API-URL, z.B.:
```
ApiUrl = https://abc123xyz.execute-api.eu-central-1.amazonaws.com/Prod
```

---

### 3. Frontend anpassen & deployen

Öffne `frontend/index.html` und ersetze in Zeile ~73:
```js
const API_BASE = "https://DEINE-API-ID.execute-api.eu-central-1.amazonaws.com/Prod";
//                        ↑ deine echte URL von Schritt 2 eintragen
```

**S3-Bucket für Frontend erstellen:**
```bash
# Bucket erstellen (Name muss weltweit einzigartig sein!)
aws s3 mb s3://mein-url-shortener-frontend --region eu-central-1

# Statisches Website-Hosting aktivieren
aws s3 website s3://mein-url-shortener-frontend \
  --index-document index.html

# HTML hochladen
aws s3 cp frontend/index.html s3://mein-url-shortener-frontend/ \
  --content-type "text/html"

# Öffentlichen Lesezugriff erlauben
aws s3api put-bucket-policy \
  --bucket mein-url-shortener-frontend \
  --policy '{
    "Version":"2012-10-17",
    "Statement":[{
      "Effect":"Allow",
      "Principal":"*",
      "Action":"s3:GetObject",
      "Resource":"arn:aws:s3:::mein-url-shortener-frontend/*"
    }]
  }'
```

Dein Frontend ist dann erreichbar unter:
```
http://mein-url-shortener-frontend.s3-website.eu-central-1.amazonaws.com
```

---

### 4. Testen

**Mit curl (Terminal):**
```bash
# URL kürzen
curl -X POST https://DEINE-API-URL/Prod/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.google.com/maps/sehr-lange-url"}'

# Gibt zurück:
# {"short_url": "https://DEINE-API-URL/Prod/abc123", "code": "abc123"}

# Redirect testen (folgt dem Redirect)
curl -L https://DEINE-API-URL/Prod/abc123
```

**Oder einfach im Browser:** das Frontend öffnen und ausprobieren.

---

### 5. Aufräumen (Kosten vermeiden)

```bash
# Backend löschen
sam delete --stack-name url-shortener

# S3-Bucket leeren und löschen
aws s3 rm s3://mein-url-shortener-frontend --recursive
aws s3 rb s3://mein-url-shortener-frontend
```

---

## Kosten

Für ein Bewerbungsprojekt mit wenig Traffic: **praktisch 0 €**

| Service | Free Tier |
|---|---|
| Lambda | 1 Mio. Aufrufe/Monat kostenlos |
| API Gateway | 1 Mio. Aufrufe/Monat kostenlos (12 Monate) |
| DynamoDB | 25 GB Speicher + 25 WCU/RCU kostenlos |
| S3 | 5 GB Speicher kostenlos (12 Monate) |

---

## Für den Lebenslauf

> **Serverless URL Shortener** | AWS, Python, IaC  
> Entwickelt einen vollständig serverlosen URL-Shortener mit AWS Lambda (Python 3.12), API Gateway und DynamoDB. Infrastruktur vollständig als Code mit AWS SAM definiert. Frontend statisch gehostet auf S3. Deployment vollautomatisch per CLI.
