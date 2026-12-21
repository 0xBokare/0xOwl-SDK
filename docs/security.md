# Security and authentication

Local Unix domain socket only. Both clients require an explicitly supplied absolute path and instance identifier. They check local socket/directory ownership and 0600/0700 modes and recheck identity after connecting; this is defense in depth, not authentication against same-account malware. Browser-side one-use pairing and explicit trusted approval establish the session.

Interactive default is metadata-only. Additional capabilities require explicit request and user approval. Pairing secrets are read without echo; programmatic providers are explicit. Never put credentials in argv, environment, shell history, logs, screenshots or source code. Provider callbacks must not persist credentials. Client secret fields are internal and omitted from ordinary representations; Python object introspection and process memory are not a protection boundary. No automatic secret discovery.

The SDK uses generated fixed schemas, never compiles schemas received from a peer. Malformed UTF-8, JSON, frames, responses, unexpected IDs, event sequence regressions and result shape failures close the connection. Pending requests settle and reusable tokens are discarded. Error messages are sourced from the pinned registry, not peer text. Bounded request and event queues, socket deadlines and per-session limits prevent unbounded client-side retention.

One in-flight browser operation per connection and target, limited control/cancel messages. Revocation, expiry, document changes and crashes invalidate authority. Cancellation does not roll back prior effects. No silent retries, renewal, raw eval, shell, generic Electron IPC, CDP, privileged filesystem, private tabs or cross-origin bypass. Browser review remains mandatory.

Residual risks: malicious same-account processes can inspect process memory, clipboard and trusted UI; visible page content may contain confidential information. Do not export data without authorization. Conditional events, abrupt termination and every native race need continued qualification. This is experimental, not independently security-audited.
