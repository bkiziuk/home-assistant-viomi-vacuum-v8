Previous version by Diogo Caseca

# Home Assistant support for Viomi Vacuum V8 (STYJ02YM)

This is for Viomi Vacuum V8 (STYJ02YM) (apparently EU version) with 3.5.3_0017 firmware.

_Original code by [@KrzysztofHajdamowicz](https://github.com/KrzysztofHajdamowicz/home-assistant-vacuum-styj02ym) and [@nqkdev](https://github.com/nqkdev/home-assistant-vacuum-styj02ym)._

Based on the version by [@diogocaseca](https://github.com/diogocaseca/home-assistant-viomi-vacuum-v8)

## Install and usage
- Install it with [HACS](https://hacs.xyz/)

### Configure from UI
1. Go to `Settings` -> `Devices & Services` -> `Add Integration`.
2. Search for `Viomi Vacuum V8`.
3. Enter `host`, `token` and optional `name`.

### To get working segments detection
In Xiaomi Home app create two disabled **00:00** schedules:
1. one selecting all rooms except one
2. the other selecting only the omitted room

Every clean-area segment label shows its ID, for both auto-discovered and
manually configured segments, e.g. `Kitchen (ID: 13)`. 

If the vacuum cleaner discovers new segment, the Xiaomi Home app will ask if the map should be replaced.
Replacing the map means that the segments naming and ids will change, so the assignment in HA will need to be reconfigured.

To schedule cleaning for a segment, call the integration service:

```yaml
action: viomi_vacuum_v8.clean_segment
target:
  entity_id: vacuum.viomi_vacuum_v8
data:
  segments: [12]
```

Services described in the `services.yaml`.
