# fly-log-shipper

see [README](https://github.com/superfly/fly-log-shipper) in the repository this was forked from for details.

This fork parses the logs of every Fly app in an org and sends them to
Grafana Cloud Loki in one JSON schema, whatever format each app writes.

## Pipeline

```
nats ─▶ fly_envelope ─▶ by_format ─┬─▶ parse_json ────────┐
                                   ├─▶ parse_logfmt ──────┤
                                   ├─▶ parse_spring ──────┤
                                   ├─▶ parse_nginx_error ─┼─▶ normalise ─▶ loki
                                   ├─▶ parse_access ──────┤
                                   └─▶ parse_text ────────┘
```

| File | Does |
|---|---|
| `vector-config/vector.toml` | NATS source, internal metrics, Prometheus exporter |
| `vector-config/transforms/00-envelope.toml` | Unwraps the Fly envelope, drops the shipper's own logs, strips ANSI codes, uses the app's timestamp, picks a format |
| `vector-config/transforms/10-parse-*.toml` | One parser per format: JSON, logfmt (slog, Supercronic, including JSON inside `msg=`), Spring console, nginx error, access log, plain text |
| `vector-config/transforms/90-normalise.toml` | Canonical level, drops debug, adds `service_name` and `org`, flattens app fields |
| `vector-config/sinks/loki.toml` | Labels and structured metadata |

The format is detected from the line's content, so a new app needs no
config change. JSON is checked first: an app that switches to JSON
logging is picked up automatically. If detection gets an app wrong, add
it to `overrides` in `00-envelope.toml`.

### Output

Each Loki line is flat JSON: `msg`, `level`, `logger` (when known), and the
app's own fields at the top level. An app field that clashes with a
reserved key is renamed `attr_<key>`.

- **Labels:** `service_name` (the Fly app name), `fly_app_name`,
  `fly_region`, `level`, `org` (the `ORG` env var).
- **Structured metadata:** `fly_app_instance`, `host`,
  `fly_process_group`, `fly_provider`, `log_format`.

`level` is one of `trace|debug|info|warn|error|fatal` and comes from the
app:

- JSON or logfmt `level` / `severity` / `lvl`;
- the level column of Spring and nginx lines;
- the HTTP status of access logs (5xx is error, 4xx is warn);
- a leading token in plain text (`DEBUG:`, `ERR`, `❌`, ...).

Fly's own level is only used when the app gives none, or when Fly says
error and the app says info.

`debug` and `trace` lines are dropped. Set `KEEP_DEBUG=true` on the
shipper to keep them.

```logql
{service_name="mediator-mgf", level="error"} | json | logger=~"simt_emlite.mediator.*"
sum by (service_name) (count_over_time({org="microgridfoundry", level=~"error|fatal"}[5m]))
{service_name="supabase-kong-mgf"} | json | http_status >= 500
{service_name="mediator-mgf"} | fly_app_instance="e2862912f96248"
```

## Tests

`tests/vector-tests.toml` holds one case per log shape seen in Loki. It is
generated: add a case to `tests/gen_tests.py`, then run
`python3 tests/gen_tests.py`. CI fails if the generated file is out of
date.

```sh
docker run --rm -v "$PWD":/src -e ACCESS_TOKEN=x -e GRAFANA_LOKI_PASSWORD=x \
  timberio/vector:0.56.0-debian test \
  /src/vector-config/vector.toml -C /src/vector-config/transforms \
  /src/vector-config/sinks/loki.toml /src/tests/vector-tests.toml
```

To debug a live shipper, run `vector tap` against the API on `:8686`.
There is no console sink.

## Launch

```sh
fly launch --config fly/fly-<org>.toml --org <org> --no-public-ips --no-deploy --name fly-log-shipper-<org>

# Use a read-only org token, never a personal `fly auth token`:
fly secrets --config fly/fly-<org>.toml set ACCESS_TOKEN="$(fly tokens create readonly <org> -n fly-log-shipper-<org> -x 8760h)"
# Grafana Cloud access policy token with logs:write (endpoint and user are in sinks/loki.toml):
fly secrets --config fly/fly-<org>.toml set GRAFANA_LOKI_PASSWORD=...

fly deploy --config fly/fly-<org>.toml
fly scale --config fly/fly-<org>.toml count 1
```

## Token expiry and alerting

The read-only tokens are created with `-x 8760h`, so they expire after a year.
If a token expires or is revoked, the shipper either crash-loops on a NATS
`Authorization Violation` or keeps running and ships nothing.

Grafana alerts "No logs from <org> log shipper" (simt-monitoring,
`infra/alerts-platform_log_shipping.tf`) fire to Discord when an org has sent
no lines to Loki for 15 minutes. To recover, set a new token with the
`fly secrets set` command above. If the machine has stopped, start it with
`fly machine start`.

If `GRAFANA_LOKI_PASSWORD` is unset, the start script drops the Loki sink
and the shipper sends nothing: check that `fly logs` shows
`Configured sinks:` followed by `loki`.

| Shipper | Org | Config | Token expires |
|---|---|---|---|
| `fly-log-shipper-mgf` | microgridfoundry | `fly/fly-mgf.toml` | 2027-12-05 |
| `fly-log-shipper-smop` | simtricity | `fly/fly-smop.toml` | 2027-12-06 |
