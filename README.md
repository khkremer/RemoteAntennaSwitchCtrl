# Remote Antenna Switch Controller

A CircuitPython firmware for controlling a remote antenna switch via USB serial commands or a physical pushbutton. Designed for amateur radio operators who need to switch between multiple antennas programmatically or manually.

## Hardware

- **Microcontroller:** Raspberry Pi Pico (or any CircuitPython-compatible board with the same pinout)
- **Relay outputs:** 3 antenna relays
- **Input:** Momentary pushbutton

### Pin Assignments

| Function   | GPIO Pin |
|------------|----------|
| Antenna 1  | GP11     |
| Antenna 2  | GP13     |
| Antenna 3  | GP14     |
| Button     | GP16     |
| LED        | onboard  |

The button input uses an internal pull-down resistor; connect the button between GP16 and 3.3V.

## Installation

1. Install [CircuitPython](https://circuitpython.org/downloads) on your board.
2. Copy `boot.py` and `code.py` to the root of the `CIRCUITPY` drive.
3. Copy the `lib/` folder (containing `adafruit_debouncer.mpy` and `adafruit_ticks.mpy`) to the `CIRCUITPY` drive.
4. The board will restart automatically and the firmware will begin running.

## Usage

### Physical Button

Pressing the button cycles through antennas in order (1 → 2 → 3 → All off → 1). The board powers up with Antenna 1 selected.

### USB Serial Control

The firmware exposes a USB CDC data serial port (in addition to the console port). Connect to it with any serial terminal at any baud rate.

Commands are single-character opcodes optionally followed by a numeric argument:

| Command | Description                                    | Example |
|---------|------------------------------------------------|---------|
| `S<n>`  | Select antenna `n` (1–3)                       | `S2`    |
| `A<n>`  | Set antenna `n` (alias for `S`)                | `A1`    |
| `Q`     | Query current relay states (returns JSON)      | `Q`     |

Commands are terminated by the next non-digit character (including the next command letter). Sending `S2Q` selects antenna 2 and then queries status.

#### Query Response

The `Q` command returns a JSON object over the serial data port:

```json
{"ant1": false, "ant2": true, "ant3": false}
```

Each key reflects the current output state of the corresponding relay (`true` = active).

## Dependencies

- [Adafruit CircuitPython Debouncer](https://github.com/adafruit/Adafruit_CircuitPython_Debouncer) — button debouncing
- [Adafruit CircuitPython Ticks](https://github.com/adafruit/Adafruit_CircuitPython_Ticks) — timing utilities (dependency of Debouncer)

Pre-compiled `.mpy` files for both libraries are included in the `lib/` directory.
