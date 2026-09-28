"""The published scoring keys of the IPIP Big-Five Factor Markers (https://ipip.ori.org/newBigFive5broadKey.htm),
as + / - per statement of this dataset. Used only to check the LLM's readings; no hypothesis uses them.
In this dataset EST statements are worded mostly as neuroticism; EST2 and EST4 are the reverse-keyed ones."""
MINUS = {'EXT2', 'EXT4', 'EXT6', 'EXT8', 'EXT10',
         'EST2', 'EST4',
         'AGR1', 'AGR3', 'AGR5', 'AGR7',
         'CSN2', 'CSN4', 'CSN6', 'CSN8',
         'OPN2', 'OPN4', 'OPN6'}


def key_relation(a, b):
    """opposite-of / same-meaning-as by the keys when a and b are in the same trait; None otherwise."""
    if a[:3] != b[:3]:
        return None
    return 'opposite-of' if (a in MINUS) != (b in MINUS) else 'same-meaning-as'
