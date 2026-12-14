# Samsung ExLink Raw

A small Home Assistant integration that sends allow-listed raw Samsung ExLink
(RS-232) frames through the core **Samsung TV via ExLink** (`samsung_exlink`)
connection. It borrows that connection (same write lock and ACK handling), so the
serial port is never opened twice.

Actions:

- `exlink_raw.set_brightness` (`value` 0-50): Samsung's Picture > Brightness frame
  `08 22 0B 01 00 <value> <checksum>`.
- `exlink_raw.send_raw` (`cmd1`, `cmd2`, `cmd3`, `value`): any frame on the allow list
  in `const.py`.

Both return `{response, ack}` when called with a response variable.

Only frames in `ALLOWED` (`const.py`) can be sent. Samsung's sheet also lists reset,
white balance and factory frames; they are left off on purpose.

Install: add this repository to HACS as a custom integration, download, restart, then
add **Samsung ExLink Raw** under Settings > Devices & services.
