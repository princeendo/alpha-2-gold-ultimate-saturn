"""What each opponent says before a Dramatic Battle fight (DRA-011).

By fighter number. Each has three lines of up to 30 characters. ``#`` ends a text.
"""

LINES = {
    0x00: ("Two against one?", "Then I will learn twice", "as much from this fight."),
    0x01: ("A tag team, huh?", "Hope you two rehearsed,", "'cause I'm on fire today!"),
    0x02: ("Two souls, one grave.", "The Satsui no Hado", "makes no distinction."),
    0x03: ("Two hostiles in sight.", "Stand down now", "or I bring you both in."),
    0x04: ("Ganging up on a lady?", "Fine. My kicks are", "fast enough for two!"),
    0x05: ("Hah! You need a friend", "to face the true power", "of Muay Thai?"),
    0x06: ("Two warriors, one samurai!", "Bushido smiles upon me!", "BANZAI!"),
    0x07: (
        "Your numbers mean nothing.",
        "Bushin-ryu strikes",
        "from every side at once.",
    ),
    0x08: ("Two heads to crack?", "Must be my birthday!", "Who wants it first?"),
    0x09: ("The cards showed me", "two fates intertwined.", "Both of them end here."),
    0x0A: (
        "You bring me two bodies?",
        "How generous. Psycho Power",
        "will consume you both!",
    ),
    0x0B: ("Hide behind no one!", "A Tiger does not fear", "a pair of cubs."),
    0x0C: (
        "Hey, two on one's no fair!",
        "...For you, I mean!",
        "Saikyo-style is strongest!",
    ),
    0x0D: ("Wow, a team-up fight?!", "That is so cool!", "Okay, here I come!"),
    0x0E: (
        "Two recruits, no discipline!",
        "Your formation is a disgrace!",
        "Drill begins NOW!",
    ),
    0x0F: (
        "You share one purpose,",
        "yet do you share one mind?",
        "Let us meditate on it.",
    ),
    0x10: ("HA HA HA! Only two?", "My arms are big enough", "to crush you together!"),
    0x11: (
        "Two youngsters, eh?",
        "Good. One alone would not",
        "have been worth my while.",
    ),
}
