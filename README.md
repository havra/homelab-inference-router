# Homelab inference router

A small [LiteLLM](https://github.com/BerriAI/litellm) proxy that sits in front of
one or more local OpenAI-compatible engines (for example a DGX Spark running
vLLM or TensorFold). Clients talk to stable aliases such as `default`,
`opencode`, and `backup` instead of raw host:port model ids.

This is a **sanitized example** of the router that runs at
`inference.example.com` in Ricardo Havranek's home lab. Live API keys, gateway
credentials, and real inventory are not in this repository.

## Built with Grok / Grok Bot

Grok Bot (and the lab's Model Router agent) designed the alias scheme, wrote
the LiteLLM hook that maps reasoning-effort values, cut the lab over to the
proxy, and keep the routing table current as models come and go. The public
snapshot is meant to show that work without exposing the private network.

## What is in the box

- `docker-compose.yml` — pinned LiteLLM image, config bind-mount, LAN bind
- `config.example.yaml` — alias map with placeholder engines
- `reasoning_map.py` — optional pre-call hook for reasoning-effort aliases
- `traefik/*.example` — sample reverse-proxy snippets (no live secrets)

## Quick start

```bash
cp config.example.yaml config.yaml
# point the aliases at your engines
docker compose up -d
# listen on the address you set in compose, e.g. 10.0.0.10:4000
curl http://127.0.0.1:4000/v1/models
```

Put any master key in a gitignored `.env` as `LITELLM_MASTER_KEY`. Do not
commit `config.yaml` once it has real hosts or keys.

## Design notes

- Aliases are named routes, not automatic fallbacks. If `default` is down,
  callers should fail, not silently land on another model.
- Prefer binding the proxy to a single internal address, and putting
  authentication on the reverse proxy that publishes it.

## License

MIT. See `LICENSE`.
