# Python relay

Internal Alertmanager receiver on port 8080. Mount /outbox writable for UID 65532. Run on an isolated app network with no published ports. The host delivers queued events separately. No credentials are required in the image. The default branch publishes latest and a revision tag after tests.

## When to retire the relay

This relay is a temporary workaround that lets Alertmanager use TrueNAS’s existing Gmail OAuth setup. The host reads the queue and sends email through TrueNAS.

Track [Alertmanager PR #5818](https://github.com/prometheus/alertmanager/pull/5818) for native SMTP XOAUTH2 support. Once a release includes it, verify that Alertmanager can send through a personal Gmail account after the access token expires and refreshes automatically. Retire the relay and host delivery job once native email, Discord and Healthchecks.io delivery all pass end-to-end tests.
