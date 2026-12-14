"""Constants for Samsung ExLink Raw."""

DOMAIN = "exlink_raw"
EXLINK_DOMAIN = "samsung_exlink"

ACK = bytes([0x03, 0x0C, 0xF1])

# Only these frames may be sent: (cmd1, cmd2, cmd3) -> allowed value range.
# Keep this list short on purpose. Samsung's sheet also has reset, white
# balance and factory frames that must never be sent by mistake.
ALLOWED: dict[tuple[int, int, int], tuple[int, int]] = {
    (0x0B, 0x01, 0x00): (0, 50),  # Picture > Brightness ("Backlight" on older sets)
}
BRIGHTNESS = (0x0B, 0x01, 0x00)
