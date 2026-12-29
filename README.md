# elpris

Shows Tibber electricity prices on a Waveshare 2.66" (G) four-colour e-paper panel, driven by a Seeed XIAO ESP32-C3 and built with `arduino-cli`.

> **Status:** work in progress. The sketch currently draws the Waveshare demo image. Price fetching works on the Mac through shell scripts; moving it onto the device is next. See [ROADMAP.md](ROADMAP.md).

## Hardware

- Seeed Studio XIAO ESP32-C3
- Waveshare 2.66" e-Paper (G): 184 × 360 px; black, white, yellow and red

### Wiring

| e-Paper | XIAO pin |
|---------|----------|
| RST     | D1       |
| DC      | D2       |
| CS      | D3       |
| BUSY    | D4       |
| PWR     | D5       |
| DIN     | MOSI (D10) |
| CLK     | SCK (D8)   |
| VCC     | 3V3      |
| GND     | GND      |

The control pins are defined in `epdif.h`. DIN and CLK use the board's hardware SPI pins.

## Project layout

| File | Purpose |
|------|---------|
| `elpris.ino` | Sketch entry point (`setup` / `loop`) |
| `epd2in66g.cpp`, `epd2in66g.h` | Panel driver (Waveshare 2.66" G) |
| `epdif.cpp`, `epdif.h` | Low-level SPI and GPIO interface, pin definitions |
| `imagedata.cpp`, `imagedata.h` | Demo image bitmap |
| `secrets.example.h` | Template for `secrets.h` (WiFi and Tibber credentials, git-ignored) |
| `sketch.yaml` | arduino-cli profile: default board and port |
| `tibber_auth.py` | One-time OAuth login to the Tibber Data API |
| `tibber_token.sh` | Prints a valid access token and refreshes it when needed |
| `fetch_prices.sh` | Fetches the current price plus the next 12 hours |
| `ROADMAP.md` | Stages and design decisions |

## Building and flashing

Prerequisites: [arduino-cli](https://arduino.github.io/arduino-cli/) with the esp32 core (version 4.0.0 is used).

```sh
arduino-cli core install esp32:esp32
```

Copy `secrets.example.h` to `secrets.h` and fill in your WiFi network and Tibber credentials. `secrets.h` is git-ignored.

```sh
cp secrets.example.h secrets.h
```

`sketch.yaml` sets the board (`esp32:esp32:XIAO_ESP32C3`) and port (`/dev/cu.usbmodem1101`). Change the port if yours is different (`arduino-cli board list`).

```sh
arduino-cli compile
arduino-cli upload
arduino-cli monitor -c baudrate=115200
```

## Fetching prices on the Mac

These scripts are a reference for what the device will do. They need `curl`, `jq` and Python 3.

1. Register an OAuth client for the [Tibber Data API](https://data-api.tibber.com) with the redirect URI `http://localhost:5001/callback`.
2. Create a `.env` file in the project folder (it is git-ignored):

   ```sh
   CLIENT_ID=...
   CLIENT_SECRET=...
   HOME_ID=...
   ACCESS_TOKEN=...
   REFRESH_TOKEN=...
   ```

3. Log in once with `python3 tibber_auth.py`. It opens the browser, catches the redirect and prints the tokens. Copy them into `.env`.
4. Fetch prices:

   ```sh
   ./fetch_prices.sh
   ```

`tibber_token.sh` refreshes the access token when it is less than 5 minutes from expiring. Tibber rotates the refresh token on every refresh, and the script saves the new one back into `.env`. If a refresh fails, run `tibber_auth.py` again.

Because the refresh token rotates, the device gets its own login rather than sharing the Mac's: after each refresh the old token only keeps working for a short grace period, so two copies of one login would soon fall out of sync.

## License

The e-paper driver files come from Waveshare's demo code and carry its MIT-style license in their headers.
