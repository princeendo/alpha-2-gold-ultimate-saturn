"""Linn's theme: the music of the arcade's first stage (LIN-007, EXP-0133).

The recording is ``cue.sh FOLDER 260 07`` in stock MAME 0.289, twice alike. Its loop
starts 8.5 s in; of the places after that, block 297 fits the next pass best (0.9998
over 50 ms either way). EXP-0006's renderer cuts it as it does Cammy's (EXP-0058).
"""

WAV_HASH = "49e4b49676a2485b014b56be8117b7aa2f73085cbcb37e42d899d6ecda731811"
ONSET = 483_641
INTRO_BLOCKS = 297
BODY_BLOCKS = 1_652  # the period is a quarter of a block shorter
PERIOD = 5_074_176  # 105.712 s at 48 kHz
SOURCE = (WAV_HASH, ONSET, INTRO_BLOCKS, BODY_BLOCKS, PERIOD)
GAIN_DB = 9.58  # BS.1770: the body as loud as S3C1, -13.58 LKFS
ASKED, CUE = 0x3C, 0x3F  # the last cue the game takes, and the files' number
NAMES = ("S3F0.MUS", "S3F1.MUS")
TEMPLATES = ("S3C0.MUS;1", "S3C1.MUS;1")
