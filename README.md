![ESPWatchOS logo](esp_watchos_LOGO_klein.png)

> **Archived (2026-12-03): development continues in [KaliberOS](https://github.com/UniqueDroid/KaliberOS).**
> KaliberOS runs on the same board (Waveshare ESP32-C6-Touch-AMOLED-2.06) with an LVGL interface in the
> openWatchOS look, JS apps and the system services this project had. Where each part of ESPWatchOS went
> (alarm, timer, weather, RTC, WiFi manager, settings web server, network tools) is listed in KaliberOS's
> `docs/concept/unification.md`, section 7. This repository stays readable as a reference.

# ESPWatchOS

A custom smartwatch OS for the [Waveshare ESP32-C6-Touch-AMOLED-2.06](https://www.waveshare.com/wiki/ESP32-C6-Touch-AMOLED-2.06) (ESP32-C6, 2.06" 410x502 AMOLED touch display, QSPI, dual digital mics). Built on [ESP-Brookesia](https://github.com/espressif/esp-brookesia) for the phone-style launcher/app-lifecycle framework and [LVGL](https://lvgl.io/) for the UI.

## Layout

- `main/` - boot sequence, power/boot button handling, status bar clock/WiFi icon updates, AOD (always-on-display) handling.
- `components/system/` - shared OS services, each its own component: `alarm_shared`, `display_shared`, `homescreen_shared`, `os_fs` (LittleFS layout), `rtc_shared`, `timer_shared`, `webserver_shared` (WiFi settings UI, served from the watch itself), `wifi_shared` (WiFi scan/connect, reused by several apps below).
- `components/apps/` - independent apps, each a separate component launched from the home screen.
- `components/system/brookesia_core/` - vendored ESP-Brookesia framework source.
- `Schematic/` - board schematic (from Waveshare).

Both `components/apps` and `components/system` are wired in via `EXTRA_COMPONENT_DIRS` in the root `CMakeLists.txt` - any new component dropped in either directory is picked up automatically.

## Apps

| App | What it does |
| --- | --- |
| Watchface | Default home screen clock face |
| WiFi Connect | Scan and join a WiFi network |
| WiFi Analyzer | Live signal strength / channel view for nearby APs |
| Signal Tracker | Tracks a chosen AP's signal over time |
| Network Scanner | Finds devices on the local network via mDNS |
| Port Checker | Checks a host for open common ports |
| Timer | Countdown timer |
| Flappy | A Flappy Bird clone |
| Settings | Device settings |

## Adding a new app

Add a new component under `components/apps/`, subclass `esp_brookesia::systems::phone::App` (see any existing app for the `run`/`back`/`pause`/`resume`/`close` lifecycle), and register it with `ESP_UTILS_REGISTER_PLUGIN_WITH_CONSTRUCTOR` - apps self-register at startup, so nothing else needs editing to wire it into the launcher.

## Security notes

- WiFi credentials are AES-128-CTR encrypted (`wifi_shared`) with a key derived from the device's own MAC address before being written to LittleFS - this keeps the password out of a plaintext file a casual look at the filesystem would see, but does not withstand an attacker who also has this source code, since the key is fully derivable from a MAC address readable via the same physical/USB access that would expose the file. True protection against that threat model needs flash encryption, a one-way per-device provisioning step this project doesn't do.
- The settings webserver (`webserver_shared`) requires HTTP Basic Auth (`admin` + an 8-character password generated on first use, shown on the watch under Settings -> Server).

## Building

Requires ESP-IDF (`CONFIG_IDF_TARGET=esp32c6`, see `sdkconfig.defaults`). Standard ESP-IDF workflow:

```sh
idf.py build
idf.py -p <PORT> flash monitor
```

The root `CMakeLists.txt` links `esp_driver_i2c` into the `waveshare/pcf85063a` component. That component only requires `driver`, which no longer provides `driver/i2c_master.h` in ESP-IDF 6.0 and 6.1, so without this the build fails in `pcf85063a.c`.

### PlatformIO

`platformio.ini` builds the same project with PlatformIO's ESP-IDF framework:

```sh
pio run
pio run -t upload
```

`pio_whole_archive.py` re-adds the `--whole-archive` link flags that PlatformIO's ESP-IDF builder drops for components registered with `WHOLE_ARCHIVE`. Without it the apps in `components/apps/` are discarded at link time and only the watchface appears.

## License

Apache 2.0, see `LICENSE`. Built on Espressif's ESP-Brookesia and LVGL, and Waveshare's board support package.
