# ovos-media-output-plugin-ha

Home Assistant's media players as the house's speakers, for
[ovos-PHAL-plugin-media-output](https://github.com/emkay-voice/ovos-PHAL-plugin-media-output):
"play Kim Larsen in the living room" on the Sonos, the TV or the Music
Assistant player Home Assistant has in its area "Stue".

```
pip install ovos-media-output-plugin-ha
```

**Alpha.** Needs [the link to Home Assistant](https://github.com/emkay-voice/ovos-phal-plugin-ha-link)
(0.1.1 or later), which does the talking with the connection it already has
(`ovos.ha.media.*`): no address or token is set up here, and only media
players are reached.

Each media player is an output, in the room its area says (or the one you
give it on the control panel's page "Speakers"). Home Assistant tells the
player to play the address (`media_player.play_media`), and the player
fetches it itself – so it must be one the player can reach.

A speaker Home Assistant has and that is also found as a Chromecast or a DLNA
renderer is there twice: give the one not to use no room.

## Configuration

In the manager's `plugins`:

```json
"plugins": {"ha": {"skip": ["media_player.tv_stue"]}}
```

## Part of Emkay

Built for [Emkay](https://github.com/emkay-voice/emkay) Home, as plain OVOS.
