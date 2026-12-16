<p align="center"><img src="assets/banner.svg" alt="ng-phone" width="100%"></p>

[![CI](https://github.com/oyedelemartins480-lab/ng-phone/actions/workflows/ci.yml/badge.svg)](https://github.com/oyedelemartins480-lab/ng-phone/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/Python%203.10%2B-5eead4?style=flat&labelColor=0e131b) ![zero dependencies](https://img.shields.io/badge/zero%20dependencies-5eead4?style=flat&labelColor=0e131b) [![MIT](https://img.shields.io/badge/licence-MIT-8b98a9?style=flat)](LICENSE)

People type Nigerian numbers in every possible way: `0803 123 4567`, `+234 (0)803-123-4567`, `2348031234567`. They are all the same number, but your database sees three users.

`ng-phone` turns all of them into one clean value, tells you why a bad number is bad, and identifies the network from the prefix.

```console
$ ng-phone "0803 123 4567" "+234 (0) 905-123-4567" "07025123456" "0803123456"
ok   0803 123 4567             +2348031234567  MTN
ok   +234 (0) 905-123-4567     +2349051234567  Glo
ok   07025123456               +2347025123456  MTN
bad  0803123456                expected 10 digits after 0 or +234, got 9
```

## Install

```bash
pip install git+https://github.com/oyedelemartins480-lab/ng-phone
```

## Use it in Python

```python
from ng_phone import parse, is_valid, find_all

n = parse("+234 (0) 803 123 4567")
n.e164      # '+2348031234567'   store this one
n.local     # '08031234567'
n.pretty    # '0803 123 4567'    show this one
n.masked    # '0803***4567'      log this one
n.network   # 'MTN'

is_valid("0803123456")                       # False
find_all("Call 0803 123 4567 or 09051234567")  # two PhoneNumber objects
```

`parse` raises `InvalidNumber`, a `ValueError` whose message you can show directly to a user.

## Use it in the terminal

```console
$ echo "Reach me on 0803 123 4567, or 0905 123 4567 after 6pm" | ng-phone --extract
ok   08031234567               +2348031234567  MTN
ok   09051234567               +2349051234567  Glo

$ ng-phone 08021234567 --json
[
  {
    "input": "08021234567",
    "valid": true,
    "e164": "+2348021234567",
    "local": "08021234567",
    "network": "Airtel"
  }
]
```

It reads one number per line from stdin when you pass no arguments, and exits with status `1` if any number is invalid, so it works as a check in a script.

## Things worth knowing

**The network is a hint.** Number portability lets people keep their number when they change operator. A prefix tells you who the block was first allocated to. Don't route payments or airtime on it without confirming.

**Some blocks are split.** `0702` is shared: `07020` belongs to Smile and `07025` to MTN. The lookup tries the five-digit prefix before the four-digit one.

**Unknown prefixes are still valid.** New blocks get allocated over time, so `0919…` parses fine with `network = None` instead of being rejected.

**Mobile only.** Landlines are out of scope.

The prefix table lives in [`ng_phone/prefixes.py`](ng_phone/prefixes.py). It follows the [published allocations](https://en.wikipedia.org/wiki/Telephone_numbers_in_Nigeria); the NCC keeps the [official register](https://ncc.gov.ng/technology/standards/numbering). If a prefix is missing, adding it is a one-word pull request.

## Run the tests

```bash
git clone https://github.com/oyedelemartins480-lab/ng-phone && cd ng-phone
pip install -e . pytest
pytest
```

## Licence

MIT. See [LICENSE](LICENSE).

---

Built by [Martins Oyedele](https://wmars.live) in Lagos, Nigeria.
