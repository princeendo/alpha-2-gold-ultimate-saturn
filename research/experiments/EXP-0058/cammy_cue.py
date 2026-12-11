"""Cammy's arcade theme for the Gen Music option's Arcade setting (CAM-023).

The source is X-Men vs. Street Fighter QSound cue 1C (EXP-0057), recorded
by stock MAME 0.289 from the user's own ``xmvsfu``/``xmvsf`` sets with
``EXP-0057/sweep.sh DIR 100 1C`` (deterministic: two renders hash alike).
EXP-0006's renderer cuts it the way it cuts Gen's cue.
"""

WAV_HASH = "82475eaac4ab60689f6fc443a6cc99e24a07bee36027dcf9d3ba293ad8879dd3"
ONSET = 737_433  # first sample past |8| after the cue write at 15.09 s
INTRO_BLOCKS = 127  # 8.128 s; the seam matches the next pass within 0.995
BODY_BLOCKS = 1_057  # the period below is exactly 1,057 blocks at 32 kHz
PERIOD = 3_247_104  # 67.648 s at 48 kHz
CUE = (WAV_HASH, ONSET, INTRO_BLOCKS, BODY_BLOCKS, PERIOD)
GAIN_DB = 12.10  # BS.1770 body loudness up to Saturn S3C1; peaks limited
TEMPLATES = ("S3C0.MUS;1", "S3C1.MUS;1")  # ISO identifiers
NAMES = ("S3E0.MUS", "S3E1.MUS")
