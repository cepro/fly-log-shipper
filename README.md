# fly-log-shipper

see [README](https://github.com/superfly/fly-log-shipper) in the repository this was forked from for details.

This fork adds some custom transformations to logs coming out of our fly apps to ensure all output logs are in a structured JSON format.

See our modified [vector.toml](https://github.com/cepro/fly-log-shipper/blob/main/vector-config/vector.toml) for details.

## Launch

```sh
fly launch --config fly/fly-<org>.toml --org <org> --no-public-ips --no-deploy --name fly-log-shipper-<org>

# Use a read-only org token, never a personal `fly auth token`:
fly secrets --config fly/fly-<org>.toml set ACCESS_TOKEN="$(fly tokens create readonly <org> -n fly-log-shipper-<org> -x 8760h)"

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

`fly-log-shipper-smop` (simtricity org) still runs upstream
`flyio/log-shipper:v0.0.8`, not this fork. Its token was replaced on
2026-12-06 and expires 2027-12-06.