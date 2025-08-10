## civicclerk-scraper

Scripted downloader for government meeting documents using `civic-scraper`.

### What this does
- Reads a config file (`config.json`) with:
  - `url`: A page for the target agency. For CivicPlus, this can be an agency page that links to AgendaCenter, e.g. `https://www.northcastleny.com/129/Agendas-Minutes`. The script will auto-resolve the AgendaCenter URL (`/AgendaCenter`).
  - `out`: Output directory for downloads and metadata (default: `data`).
- Accepts `--start-date` and `--end-date` (YYYY-MM-DD).
- Uses `civic-scraper` to fetch metadata and download documents into `out/assets`, and writes a timestamped metadata CSV to `out/metadata`.

### Requirements
- Python 3.9+
- `civic-scraper` (installed via `pip`)

### Setup
1. Create and activate a virtual environment (optional):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Configuration
Edit `config.json`:
```json
{
  "url": "https://www.northcastleny.com/129/Agendas-Minutes",
  "out": "data"
}
```

Notes:
- CivicPlus: The script will follow links on the configured page to find `/AgendaCenter` and use the CivicPlus scraper, which supports date filtering natively.
- CivicClerk: If the configured URL contains `civicclerk.com`, the script will use the CivicClerk scraper. That scraper does not accept date filters, so the script will scrape metadata, filter by date, and then download matching assets.

### Usage
Run with dates only; config supplies URL and output:
```bash
python scrape_civicclerk.py \
  --start-date 2024-01-01 \
  --end-date 2024-01-31
```

Optional flags:
- `--config path/to/config.json` (default: `config.json`)
- `--no-metadata` to skip writing the metadata CSV

### Output
- Downloads saved to `data/assets/`
- Metadata CSV saved to `data/metadata/`
- Cached HTML/artifacts saved under `data/artifacts/` (managed by `civic-scraper`)

### Prepare to push to GitHub
This repo includes:
- `scrape_civicclerk.py` – main script
- `config.json` – configuration
- `requirements.txt` – dependencies
- `.gitignore` – ignore common build and virtualenv artifacts

Initialize Git and push:
```bash
git init
git add .
git commit -m "Add civic-scraper script with config-based URL/output and README"
git branch -M main
git remote add origin <your-github-repo-url>
git push -u origin main
```

### References
- civic-scraper usage: https://civic-scraper.readthedocs.io/en/latest/usage.html
- North Castle Agendas & Minutes: https://www.northcastleny.com/129/Agendas-Minutes


