# CP062 — correct CP061 dialogue layout regression

CP061 screenshots showed native bubbles ignoring the synthetic PG boundaries
for sizing, concatenating text and overflowing below the frame. CP062 rebuilds
from CP060, retains approved fonts byte for byte, removes all 146 synthetic
page tags and leading blank rows, and reflows event/NPC dialogue at 296 native
advance pixels. Existing source page controls are retained; no new controls.
The dialogue maximum in this build is four actual rows. Fixed UI grids remain
untouched. Choice and opening subtitle corrections from CP061 are retained.

Validation: all 32,067 records decoded, typed CFG pointers/key/footer and
non-text metadata checked, 17,335 unselected payloads unchanged, fonts and
images identical. Runtime layout and real hardware remain unverified.
The owner will test in the existing isolated Azahar profile.

Copy these four scripts to the private integration root, run build, verify,
then package. Requires the same private CP060 inputs as INTEGRATION_061.