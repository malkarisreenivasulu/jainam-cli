# Troubleshooting

| Symptom | Explanation / next step |
| --- | --- |
| Command not found | Activate the same virtual environment used for installation; try `python -m jainam_cli --help` |
| Python version rejected | Install Python 3.11+ and recreate the virtual environment |
| TUI needs a terminal | Do not pipe the workspace; use a data command with `--json` for scripts |
| Missing credentials | Set the documented environment variables; `.env` is not loaded automatically |
| doctor succeeds but profile fails | Presence is not validity. Renew the correct broker session and check account permissions |
| 401 or 403 | Broker rejected access; refresh externally, then retry the read manually |
| HTTP 429 | Wait for the broker rate-limit window; there is no automatic retry |
| Redirect or invalid JSON | Wrong service prefix, login page, expired session or changed API; verify the broker-issued URL |
| TLS or DNS failure | Check the issued hostname and local trust store; TLS verification cannot be disabled here |
| No result in Jainam search | Set the local JSON array file and verify its current contents and query |
| Quote/depth unavailable in Jainam CLI | ProTrade feed adapter is not implemented; do not substitute an XTS token |
| Data appears nested | Real broker payloads are preserved. Use `--json` and a source-specific selector |
| CSV has one nested cell | The broker returned an envelope/object; extract the desired row array using JSON tooling |
| Number shortcuts type into search | Expected while input is focused; leave the field or click a workspace tab |
| Demo search returns nothing | Search `DEMO`; no real master exists in demo fixtures |
| Data timestamp looks current but prices are old | `received_at` is local retrieval time; exchange freshness remains unverified |

When reporting an issue, include version, OS, Python version, command with credentials removed, expected behavior and sanitized error output. Prefer an offline demo reproduction. Do not attach sessions, `.env`, account exports or unsanitized screenshots. Known-key redaction is helpful but not a complete personal-data anonymizer.

A locally supplied Redis session loader may show a RESP3/HELLO fallback warning when its Redis server uses RESP2. Configure that loader with `protocol=2`; this is separate from the broker rejecting a session. The standalone CLI itself has no Redis dependency.
