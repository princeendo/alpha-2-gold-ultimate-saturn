# EXP-0020 — Stock sound option input and rendering

- Task `BGM-002`
- Status `DONE`
- Confidence `CONFIRMED` for the stock Options screen and its loaded overlay.

The stock title and mode screens lead to Option. The right column displays
SOUND, BGM TEST, a blank row, and BUTTON CONFIG. The native loader reads
the 4,932-byte `OPTION.Z` from LBA 3235 into `0x06066000`. A direct debugger
dump matched its original code and menu descriptors.

Use the pinned stock disc and EXP-0001 title checkpoint with the
unchanged EXP-0005 Mednafen 1.32.1 agent. In the muted dummy-video
replay load the stock title at 1,500 ms, press Start at 2,500 ms, press
Up at 3,800 and 4,200 ms, and press A at 5,300 ms. All presses last
120 ms. Capture screenshot 0002 at 9,400 ms. Set read-only breakpoints
at `0x060169FE` and `0x06016BF0` and dump work RAM H at the screenshot.

| Location | Observed data or code |
| --- | --- |
| `0x06066192` | Stock cursor range ends at index 12. |
| `0x06067304` | Thirteen option handlers, ending with Button Config. |
| `0x060670B0` | Matching table of highlight descriptors. |
| `0x060669BC` | Pointer to the stock BGM Test number renderer. |
| `0x060669C4` | Existing left and right selector for binary choices with a confirmation sound. |
| `0x06066DA7`, `0x06066DAF` | Existing ARCADE and SATURN text. |
| `0x0600BD00..0x0600BF10` | Candidate program span is all `FF` in stock Options. |

The render loop at `0x060667D8` draws the option labels and uses the
cursor descriptor to highlight one. Right-column labels use x=25,
with the final three occupied positions y=14, 17, and 23. The
unoccupied y=20 row supports a new option before Button Config.

The stock Gen filename generator starts at `0x0601A79C`. It formats
both stream names from the cue number. Its first three instructions
read one hexadecimal alphabet literal. The subsequent code needs that
same alphabet pointer. Match its native inputs before using a wrapper.

Private artifacts are under `local/evidence/EXP-0020/`.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `OPTION.Z` | 4932 | `a1b55d5f9fb797a8eed4567213b4725d6c18e204d51f0b1e3bea8e97a7d1b281` |
| `options-driver.j07ODg/agent/events.log` | 626 | `367678443ff399df799212059adb848cc1463ec1ee716d07f482a128668e48b7` |
| `options-driver.j07ODg/workramh.bin` | 1048576 | `45875d2119889d79a9fdd3a8870cd1259f942fa1cca2b5b5ac06daacc7a70c03` |
| `stock-options.Gy8tmO/` screenshot 0002 | 15204 | `07c4ccded319637d0700d44b263ae1c7a38feb2930ea4b8d3f79023c545d3f08` |
