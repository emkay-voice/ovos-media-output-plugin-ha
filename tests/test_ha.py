import pytest
from ovos_bus_client.message import Message

from ovos_media_output_plugin_ha import HAOutputs
from ovos_phal_plugin_media_output import OutputError


class Bus:
    """The link's answers to ovos.ha.media.*, and what it was asked."""

    def __init__(self, link=True):
        self.asked = []
        self.link = link
        self.players = [
            {"entity_id": "media_player.stue", "name": "Stue Sonos", "area": "Stue", "state": "paused",
             "volume": 0.3},
            {"entity_id": "media_player.tv", "name": "TV", "area": "Stue", "state": "off"},
            {"entity_id": "media_player.kontor", "name": "Kontor", "area": "", "state": "unavailable"},
        ]

    def wait_for_response(self, msg, reply_type, timeout=10):
        self.asked.append((msg.msg_type, msg.data))
        if not self.link:
            return None
        kind = msg.msg_type.rsplit(".", 1)[-1]
        if kind == "players":
            data = {"available": True, "players": self.players}
        elif kind == "play" and not msg.data["uri"].startswith("http"):
            data = {"error": "no_uri"}
        elif kind == "state":
            data = {"state": "playing", "title": "Kvinde min", "volume": 0.5}
        else:
            data = {"ok": True}
        return Message(reply_type, data)


def test_players_are_outputs_in_their_areas():
    plugin = HAOutputs({"skip": ["media_player.tv"]}, Bus(), poll=False)
    changed = []
    plugin.on_changed = lambda: changed.append(1)
    plugin.refresh()
    assert plugin.outputs() == [
        {"id": "media_player.stue", "name": "Stue Sonos", "room": "Stue", "state": "paused", "volume": 0.3, "video": False, "tv": False, "can": []},
        {"id": "media_player.kontor", "name": "Kontor", "room": "", "state": "unavailable", "volume": None, "video": False, "tv": False, "can": []}]
    assert changed and plugin.status()["ok"]


def test_play_control_state_through_the_link():
    bus = Bus()
    plugin = HAOutputs({}, bus, poll=False)
    plugin.refresh()
    plugin.play("media_player.stue", "http://10.0.0.5:8395/a.mp3", {"title": "Kvinde min", "duration": 3})
    assert bus.asked[-1] == ("ovos.ha.media.play", {"entity_id": "media_player.stue",
                                                    "uri": "http://10.0.0.5:8395/a.mp3", "title": "Kvinde min"})
    plugin.set_volume("media_player.stue", 1.4)
    assert bus.asked[-1][1] == {"entity_id": "media_player.stue", "action": "volume", "volume": 1.0}
    assert plugin.state("media_player.stue") == {"state": "playing", "volume": 0.5, "title": "Kvinde min"}
    with pytest.raises(OutputError) as e:
        plugin.play("media_player.stue", "file:///x", {})
    assert e.value.code == "no_uri"
    with pytest.raises(OutputError) as e:
        plugin.control("media_player.unknown", "pause")
    assert e.value.code == "not_found"


def test_no_link():
    plugin = HAOutputs({}, Bus(link=False), poll=False)
    plugin.refresh()
    assert plugin.outputs() == [] and plugin.status() == {"ok": False, "error": "no_link"}


def test_a_television():
    bus = Bus()
    bus.players[1].update(tv=True, video=True, can=["power", "source"], sources=["HDMI 1", "Netflix"])
    plugin = HAOutputs({}, bus, poll=False)
    plugin.refresh()
    tv = "media_player.tv"
    assert next(o for o in plugin.outputs() if o["id"] == tv)["can"] == ["power", "source"] and plugin.sources(tv) == ["HDMI 1", "Netflix"]
    plugin.power(tv, True)
    plugin.set_source(tv, "HDMI 1")
    plugin.play(tv, "http://x/a.mp4", {"video": True, "start": 9})
    assert [d for k, d in bus.asked if not k.endswith("players")] == [
        {"entity_id": tv, "action": "turn_on"}, {"entity_id": tv, "action": "source", "source": "HDMI 1"},
        {"entity_id": tv, "uri": "http://x/a.mp4", "start": 9, "mime": "video"}]
