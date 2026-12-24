# DJ booking desk

A local, rules-based prototype for screening performance enquiries. The fictional calendar has an Amsterdam set that ends after midnight. Try a Berlin request and vary the travel buffer. The draft stays on screen for review. No calendar or email account is connected.

```bash
python -m pip install -r requirements-dev.txt
python -m streamlit run app.py
python -m pytest -q
```

```mermaid
flowchart LR
  Message --> Pending[Last unanswered enquiry]
  Pending --> Details[Labelled date, set, time zone, venue, fee]
  Details --> UTC[Resolve local clock to UTC]
  UTC --> Conflict[Overlap and travel buffer]
  Conflict --> Draft[Review draft]
```

Expect one labelled line per field, with an ISO date, 24-hour range, IANA time zone and venue. An earlier end time means next day. Missing data, repeated labels, long sets and daylight saving gaps or overlaps require review. The travel gap is user-supplied, not a route estimate. There is no automatic acceptance or free-form semantic parsing.

The test cases cover overnight sets, buffer boundaries, equivalent time zones, both clock changes, incomplete details and unanswered threads. Run in Docker with `docker build -t booking-desk .` and `docker run --rm -p 127.0.0.1:8501:8501 booking-desk`.
