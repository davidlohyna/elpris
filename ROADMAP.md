# Roadmap

Goal: show Tibber electricity prices on a Waveshare 2.66" (G) e-paper panel, driven by a XIAO ESP32-C3 and built with `arduino-cli`.

## Stage 0: Get the sketch running
- [x] Sketch compiles with `arduino-cli`
- [x] Upload and serial monitor work
- [x] Waveshare demo image draws on the panel

## Stage 1: Decide where the "smarts" live
- [x] **Memory:** the API response is about 10 KB, which the C3 parses easily alongside TLS. The display needs only the price per slot plus a start time (a few hundred bytes), small enough to keep in RTC memory across deep sleep.
- [x] **Credentials:** stored on the device. Tibber uses OAuth with a rotating refresh token, so the device saves each new refresh token to flash and has its own login rather than sharing one with other clients.
- [x] **HTTPS:** the device verifies servers with the esp32 core's built-in Mozilla CA bundle, so it keeps working if Tibber changes certificate provider.
- [x] **Architecture:** the device fetches directly from Tibber. Learning embedded HTTPS and JSON is part of the goal, and no extra hardware is needed. A small home server could take over fetching later; only the fetch step would change.

## Stage 2: Networking on the device
- [x] Secrets in a git-ignored `secrets.h`, with `secrets.example.h` as a template
- [ ] Connect to WiFi with a timeout; report IP and signal strength
- [ ] Refresh the access token and keep the newest refresh token in flash
- [ ] HTTPS GET to the prices API
- **Check:** raw response length printed over Serial

## Stage 3: Parse the JSON
- [ ] Parse the response with ArduinoJson, keeping only the fields the display needs
- [ ] Reduce timestamps to what the display shows
- **Check:** one `time: price` line per slot on Serial

## Stage 4: Turn numbers into pixels
- [ ] Choose a drawing approach (own pixel buffer or a graphics library)
- [ ] Design the layout (bars, current price, colour meaning)
- **Check:** a hardcoded shape in the right place and colour
- [ ] Render real price data

## Stage 5: Make it run on its own
- [ ] Refresh schedule based on when Tibber publishes the next day's prices
- [ ] Deep sleep between updates (the panel keeps its image without power)
- [ ] A clear screen state when WiFi or the API fails
- **Check:** runs unattended for a day or more
