# Campus Queue — synthetic practice submission

A small in-memory campus service-desk queue API used to practice evaluation.
This is not a real hackathon entry, validated product or scored benchmark.

Intended users: students waiting at a service desk and the desk operator.
Claim: remotely requesting a ticket could reduce physical waiting. No user study
or measured impact has been supplied; judges should treat that as unverified.

## Interface

- GET /health returns a health status.
- POST /tickets creates an in-memory ticket from a JSON name field.
- GET /tickets lists the queue.
- DELETE /tickets/N removes a ticket, if present.

Run `python server.py` in your own isolated test environment. It listens only on
127.0.0.1:8080. The evaluator does not run this program automatically.

Known limitations: no authentication, no persistent storage, no duplicate request
protection and no accessibility-tested frontend. There is no observed live pitch.

