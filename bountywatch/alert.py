"""Alert delivery: console + optional webhook.

The webhook is the user's own endpoint (Telegram/Discord/Slack gateway or
any JSON receiver), configured via the BOUNTYWATCH_WEBHOOK_URL environment
variable. No third-party service is baked in.
"""

from __future__ import annotations

import json
import os
import urllib.request


def alert(name: str, message: str, material: bool) -> None:
    """Print an alert line; if a webhook is configured and the change is
    material, POST it there too."""
    tag = "MATERIAL" if material else "change"
    print(f"[bountywatch] {tag}: {name} — {message}")
    webhook = os.environ.get("BOUNTYWATCH_WEBHOOK_URL")
    if webhook and material:
        payload = json.dumps({"source": "bountywatch", "target": name,
                              "material": True, "message": message}).encode("utf-8")
        request = urllib.request.Request(
            webhook, data=payload, headers={"Content-Type": "application/json"})
        try:
            urllib.request.urlopen(request, timeout=10)
        except Exception as exc:  # webhook failure must not kill the run
            print(f"[bountywatch] webhook delivery failed: {exc}")
