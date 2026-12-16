"""Mobile prefixes and the operator each block was originally allocated to.

Keys omit the leading zero. Some blocks are split at the fifth digit, so the
lookup in core.py always tries the longest key first.
"""

_ALLOCATIONS = {
    "MTN": "703 704 706 707 803 806 810 813 814 816 903 906 913 916 7025 7026",
    "Airtel": "701 708 802 808 812 901 902 904 907 911 912",
    "Glo": "705 805 807 811 815 905 915",
    "T2 (9mobile)": "809 817 818 908 909",
    "Smile": "7020",
    "ntel": "804",
}

PREFIXES = {p: operator for operator, ps in _ALLOCATIONS.items() for p in ps.split()}
