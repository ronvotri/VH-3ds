# CP063 — separate nameplates from balloon dialogue

The owner reported the black Major Mango plaque covering the first dialogue
row. CP063 patches the shared `MakeMessageBalloonWin` function in both base
and update `seq/prog_common_0.03.16.xq`, retaining CP062 text/layout/fonts.

Top plaque: local18 - 20f -> local18 - 32f (12 px higher).
Native lower fallback: temp7 - 6f -> temp7 - -6f (12 px lower).
The lower fallback is retained for native arrow/edge placement decisions.
The whole plaque object moves, including its background and name lettering.
The common function is used by event/NPC/multiple balloon paths.

A scan of 460 base + 260 update XQ32 scripts found the two definitions.
Only those two float operands in each script are changed; function tables,
jump tables, instruction tables, all argument types and string tables retain
their exact uncompressed bytes. Each changed operand has one instruction use.
No script is recompiled. A fresh XtractQuery decompile differs at exactly the
two documented expressions per script. Script format reference:
https://github.com/onepiecefreak3/XtractQuery (6.0.3).

Every ARC0 payload was read back: only the one script per archive differs from
CP062. All XF fonts, text CFGs, images, title credit and code.ips are unchanged.
Runtime balloon display and real hardware remain unverified; the owner will
self-test. Do not claim screenshots of the affected scene were reproduced.

Run build_nameplate_063.py, then package_nameplate_063.py from the private
integration root with full-062 and tools-real. All original scripts, extracted
code, decompiled source and complete game archives stay local.