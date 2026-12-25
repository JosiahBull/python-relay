# Python relay

Internal Alertmanager receiver on port 8080. Mount /outbox writable for UID 65532. Run on an isolated app network with no published ports. The host delivers queued events separately. No credentials are required in the image. The default branch publishes latest and a revision tag after tests.
