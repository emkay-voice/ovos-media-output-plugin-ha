"""Home Assistant's media players as the house's speakers (ovos-PHAL-plugin-media-output).

Every media player in Home Assistant – a cast speaker, a Sonos, a TV, a
Music Assistant player – is an output, in the room its area says. The plugin
only sends bus messages: the link to Home Assistant
(ovos-phal-plugin-ha-link, ``ovos.ha.media.*``) does the talking, with the
connection it already has, so no address or token is set up here.

Configuration (the manager's "plugins": {"ha": {...}}):

    "skip": ["media_player.tv_stue"]   # players never to play on
"""
from __future__ import annotations

import threading
from typing import Any, Optional

from ovos_bus_client.message import Message
from ovos_phal_plugin_media_output import OutputError, OutputPlugin
from ovos_utils.log import LOG

LINK = "ovos.ha.media."
POLL_SECONDS = 30
STATES = {"playing": "playing", "buffering": "playing", "paused": "paused", "idle": "idle",
          "on": "idle", "off": "idle", "standby": "idle", "unavailable": "unavailable",
          "unknown": "unavailable"}
#: what the link says, as an output's error
ERRORS = {"no_speaker": "not_found", "no_uri": "no_uri", "no_home_assistant": "unavailable"}


class HAOutputs(OutputPlugin):
    name = "ha"
    display_name = "Home Assistant"
    needs = "ovos-phal-plugin-ha-link"

    def __init__(self, config: Optional[dict] = None, bus=None, poll: bool = True):
        super().__init__(config, bus)
        self.players: list[dict[str, Any]] = []
        self.ok = False
        self.error = ""
        self.stopping = threading.Event()
        if poll and bus is not None:
            try:
                threading.Thread(target=self._poll_loop, name="ha-outputs", daemon=True).start()
            except RuntimeError as e:
                LOG.info(f"ha outputs: no polling here ({e})")

    def ask(self, kind: str, data: Optional[dict] = None, timeout: float = 10) -> dict[str, Any]:
        """Ask the link; {"error": "no_link"} when nothing answers."""
        if self.bus is None:
            return {"error": "no_link"}
        msg = Message(LINK + kind, data or {}, {"source": "ovos-media-output-plugin-ha"})
        try:
            reply = self.bus.wait_for_response(msg, LINK + kind + ".response", timeout=timeout)
        except Exception as e:
            LOG.debug(f"ha outputs: {kind}: {e}")
            reply = None
        return (reply.data or {}) if reply is not None else {"error": "no_link"}

    def _do(self, kind: str, data: dict) -> dict[str, Any]:
        answer = self.ask(kind, data)
        error = answer.get("error")
        if error:
            raise OutputError(ERRORS.get(error, "failed"), str(error))
        return answer

    def refresh(self) -> None:
        answer = self.ask("players", timeout=5)
        skip = set(self.config.get("skip") or [])
        players = [p for p in answer.get("players") or [] if p.get("entity_id") not in skip]
        self.ok = not answer.get("error") or answer.get("error") == "no_media_players"
        self.error = answer.get("error") or ""
        keys = ("entity_id", "area", "state", "can", "video")
        changed = [[p.get(k) for k in keys] for p in players] != [[p.get(k) for k in keys] for p in self.players]
        self.players = players
        if changed:
            self.on_changed()

    def _poll_loop(self) -> None:
        while not self.stopping.is_set():
            try:
                self.refresh()
            except Exception as e:
                LOG.debug(f"ha outputs: {e}")
            self.stopping.wait(POLL_SECONDS)

    def outputs(self) -> list[dict[str, Any]]:
        return [{"id": p["entity_id"], "name": p.get("name") or p["entity_id"], "room": p.get("area") or "",
                 "state": STATES.get(p.get("state") or "", "idle"), "volume": p.get("volume"),
                 # since ha-link 0.1.5
                 "video": bool(p.get("video")), "tv": bool(p.get("tv")), "can": p.get("can") or []}
                for p in self.players]

    def _known(self, output_id: str) -> str:
        if not any(p.get("entity_id") == output_id for p in self.players):
            raise OutputError("not_found", output_id)
        return output_id

    def play(self, output_id: str, uri: str, meta: dict[str, Any]) -> None:
        data = {"entity_id": self._known(output_id), "uri": uri}
        for k in ("mime", "title", "image", "start"):
            if meta.get(k):
                data[k] = meta[k]
        if meta.get("video") and not data.get("mime"):
            data["mime"] = "video"
        self._do("play", data)

    def control(self, output_id: str, action: str) -> None:
        self._do("control", {"entity_id": self._known(output_id), "action": action})

    def set_volume(self, output_id: str, volume: float) -> None:
        self._do("control", {"entity_id": self._known(output_id), "action": "volume",
                             "volume": max(0.0, min(float(volume), 1.0))})

    def power(self, output_id: str, on: bool) -> None:
        self._do("control", {"entity_id": self._known(output_id), "action": "turn_on" if on else "turn_off"})

    def sources(self, output_id: str) -> list[str]:
        self._known(output_id)
        return next((p.get("sources") or [] for p in self.players if p["entity_id"] == output_id), [])

    def set_source(self, output_id: str, source: str) -> None:
        self._do("control", {"entity_id": self._known(output_id), "action": "source", "source": source})

    def state(self, output_id: str) -> dict[str, Any]:
        now = self._do("state", {"entity_id": self._known(output_id)})
        out = {"state": STATES.get(now.get("state") or "", "idle"), "volume": now.get("volume")}
        for k in ("title", "artist", "album", "image"):
            if now.get(k):
                out[k] = now[k]
        return out

    def status(self) -> dict[str, Any]:
        return {"ok": self.ok, "error": self.error}

    def shutdown(self) -> None:
        self.stopping.set()
