# Meme Generator 🐳

Preprosta spletna aplikacija za izdelavo memov, razvita in zagnana v **Docker** okolju.

- **Jezik:** Python 3.12
- **Ogrodje:** Flask
- **Knjižnica za slike:** Pillow

## Kaj aplikacija dela

1. Uporabnik prek HTML obrazca naloži sliko in vpiše zgornji ter spodnji tekst.
2. Flask sprejme datoteko (`POST /generate`, `multipart/form-data`).
3. Pillow sliko odpre, po potrebi pomanjša na širino 800 px, tekst pretvori v velike črke, ga prelomi v vrstice, prilagodi velikost pisave in ga nariše z belo barvo in črno obrobo (klasičen meme format).
4. Generirana slika (PNG) se vrne in prikaže v brskalniku, z gumbom za prenos.

Na vrhu strani je modra pasica, ki pokaže, da aplikacija teče v Docker kontejnerju (prikaže tudi hostname = ID kontejnerja).

## Zagon z Dockerjem

```bash
docker build -t meme-generator .
docker run -p 5000:5000 meme-generator
```

Aplikacija je dosegljiva na <http://localhost:5000>.

Preverjanje, da kontejner teče:

```bash
docker ps
```

## Zagon z Docker Compose

```bash
docker compose up --build
```

## Struktura projekta

```
.
├── app.py                 # Flask aplikacija + obdelava slike s Pillow
├── templates/             # HTML predloge (obrazec, rezultat)
├── static/style.css       # stili
├── fonts/                 # pisava za tekst na memu (DejaVu Sans Bold)
├── requirements.txt       # Python odvisnosti
├── Dockerfile
├── docker-compose.yml
└── .github/workflows/docker-build.yml   # CI: ob pushu zgradi in preizkusi Docker sliko
```

## GitHub Actions

Workflow `docker-build.yml` se zažene ob vsakem pushu na `main`: zgradi Docker sliko, zažene kontejner in preveri, da endpoint `/health` odgovori.
