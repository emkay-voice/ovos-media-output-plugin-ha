# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-media-output-plugin-ha/main/icon.png' card_color='#18BCF2' width='50' height='50' style='vertical-align:bottom'/> ovos-media-output-plugin-ha

Home Assistant's media players as the house's speakers, for
[ovos-PHAL-plugin-media-output](https://github.com/emkay-voice/ovos-PHAL-plugin-media-output):
"play Kim Larsen in the living room" on the Sonos, the TV or the Music
Assistant player Home Assistant has in its area "Stue".

Made for [Emkay](https://emkay.ai) Home, works on any OpenVoiceOS with the speakers plugin and the link to Home Assistant.

```
pip install ovos-media-output-plugin-ha
```

**Alpha.** Needs [the link to Home Assistant](https://github.com/emkay-voice/ovos-phal-plugin-ha-link)
(0.1.5 or later), which does the talking with the connection it already has
(`ovos.ha.media.*`): no address or token is set up here, and only media
players are reached.

Each media player is an output, in the room its area says (or the one you
give it on the control panel's page "Speakers"). Home Assistant tells the
player to play the address (`media_player.play_media`), and the player
fetches it itself – so it must be one the player can reach.

A television is a screen too: it can be turned on and off, its input or app chosen, and be sent a picture where its
integration takes an address (Chromecast, Kodi, DLNA, Apple TV). A television is often two players in Home Assistant, one that turns
it on and one (Chromecast, DLNA) that shows the picture: give both the same area. This needs ha-link 0.1.5.

A speaker Home Assistant has and that is also found as a Chromecast or a DLNA
renderer is there twice: give the one not to use no room.

## Without the control panel

The settings are in `~/.config/mycroft/mycroft.conf`, under `PHAL` → `ovos-PHAL-plugin-media-output` → `plugins` → `ha`:

| Setting | Default | What it does |
|---|---|---|
| `skip` | `[]` | Home Assistant's speakers and screens to leave out |
| `enabled` | not set | Not set, it is on where [ovos-phal-plugin-ha-link](https://github.com/emkay-voice/ovos-phal-plugin-ha-link) is installed. `true` or `false` decides it |

For example, to leave out the TV in the living room:

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-media-output": {
      "plugins": {
        "ha": {
          "skip": [
            "media_player.tv_stue"
          ]
        }
      }
    }
  }
}
```

If `mycroft.conf` already has a `PHAL` part, put this inside it. Restart OpenVoiceOS afterwards.

## Questions and ideas

Ask, share an idea or show what you made in [Smart home](https://github.com/orgs/emkay-voice/discussions/categories/smart-home) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-media-output-plugin-ha/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.

The Home Assistant logo is a trademark of the Open Home Foundation. It is shown only to say what this plugin works with, taken from [Home Assistant's brands](https://github.com/home-assistant/brands); this plugin is not made or endorsed by them.
