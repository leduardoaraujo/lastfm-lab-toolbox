# lastfm-data-lab

datamining toolkit for lastfm api

## structure

```
src/lastfm_data_lab/  # modules
scripts/              # entrypoints
```

## setup

```bash
python -m venv .venv
.venv\Scripts\activate  # windows
source .venv/bin/activate  # unix
pip install -r requirements.txt
```

copy `.env.example` to `.env` and set credentials

## usage

### cli scripts

```bash
python scripts/lastfm_mood.py --user USERNAME --limit 50
python scripts/lastfm_mood.py --csv scrobbles.csv --limit 250
python scripts/lastfm_top_genres.py
python scripts/lastfm_bulk_scrobbler.py
```

### jupyter notebooks

```bash
jupyter notebook notebooks/
```

- `01-basic-api.ipynb` - basic api operations
- `02-user-analysis.ipynb` - user data analysis
- `03-mood-analysis.ipynb` - mood detection from tags

## api credentials

get your api credentials at https://www.last.fm/api/account/create

## notes

- bulk scrobbles: timestamps > 2 weeks old may be rejected by lastfm
- rate limiting: 0.2s delay between requests (default)
