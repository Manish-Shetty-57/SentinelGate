# SentinelGate
A distributed API gateway and rate limiter built with FastAPI, `httpx`, and Redis Lua scripts.

## Features (Work in Progress)
- Async reverse proxy forwarding requests to upstream services
- Atomic Redis Lua rate limiting (Fixed Window & Token Bucket)