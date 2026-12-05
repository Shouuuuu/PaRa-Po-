# PaRaPo! — Passenger Rate & Point-to-Point TODA Dispatch

A desktop dispatch and fare calculation app built for tricycle terminals in Cabanatuan City. I built this using Python, Tkinter, and SQLite to replace manual fare estimates and paper logbooks with actual road-distance routing and automated discount tracking.

## What It Does

- **Road-Based Fare Calculation:** Looks up destination landmarks in Cabanatuan via Nominatim and gets real driving distance through OSRM instead of rough straight-line guesses.
- **Cabanatuan Geofencing & Local Fallback:** Locks search results inside Cabanatuan City's coordinates so common barangay names don't pull up results from other provinces. Also includes hardcoded coordinates for busy local spots (like SM Cabanatuan, NEUST, and Public Market) so frequent trips load immediately.
- **Automatic Discounts:** Applies the 20% discount for Students, Senior Citizens, and PWDs based on the selected passenger type.
- **Driver Queue Tracking:** Keeps track of active tricycle body numbers and blocks duplicate or invalid dispatches (like setting the terminal itself as the destination).
- **Trip Logs & CSV Export:** Saves every dispatch into a local SQLite database with search filtering and one-click CSV export for daily terminal reports.

## Built With

- Python 3
- Tkinter (Desktop UI)
- SQLite3 (Local database)
- `requests` + Nominatim & OSRM APIs (Geocoding & routing)

## Folder Layout

```text
parapo-dispatch/
├── main.py              # Entry point
├── config.py            # API URLs, Cabanatuan bounding box, and fare rates
├── api_service.py       # Nominatim geocoding, OSRM distance, and offline landmarks
├── fare_engine.py       # Fare math and 20% discount logic
├── database.py          # SQLite setup, driver management, and trip history
├── exporter.py          # Daily CSV report generator
├── ui/                  # Tkinter windows and modals
└── requirements.txt
