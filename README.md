# NSW Crime Statistics REST API

A Flask REST service over the NSW Bureau of Crime Statistics and Research
(BOCSAR) recorded-crime dataset. On first request for a local government
area (LGA) it downloads the BOCSAR spreadsheet, parses it with `xlrd`, and
caches the result in MongoDB; postcodes are resolved to LGAs via a separate
postcode-mapping collection. Responses are JSON or Atom XML depending on the
`Content-Type` header, and a small HTML client (`client.html`) is included.

## Endpoints

| Route | Method | Auth | Description |
|---|---|---|---|
| `/auth` | GET | — | Get a signed, expiring token for `admin`/`admin` or `guest`/`guest` |
| `/crime_stats?lgaName=...` or `?postcode=...` | POST | admin | Import crime stats for one or more LGAs/postcodes |
| `/crime_stats/<id>` | GET | any token | Fetch stats for an imported LGA |
| `/crime_collection` | GET | any token | List all imported LGAs |
| `/crime_stats/<id>` | DELETE | admin | Remove an LGA's stats |

Role-based access is enforced with decorators (`@admin_required`,
`@login_required`) verifying `itsdangerous` timed tokens from the
`AUTH_TOKEN` header.

## Run

```bash
pip install -r requirements.txt
export MONGODB_URI="mongodb://localhost:27017/crime_stats"   # optional; this is the default
export SECRET_KEY="some-random-string"
python app.py
```

## Background

Built for UNSW COMP9321 Data Services Engineering (2018), Python 3.6 era —
`werkzeug.contrib.atom` and the demo `admin`/`guest` accounts date from the
assignment spec.
