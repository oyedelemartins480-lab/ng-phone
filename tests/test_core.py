import pytest

from ng_phone import InvalidNumber, find_all, is_valid, parse
from ng_phone.cli import main


@pytest.mark.parametrize("raw", [
    "08031234567", "0803 123 4567", "0803-123-4567", "8031234567", "+2348031234567",
    "2348031234567", "+234 803 123 4567", "+234 (0) 803 123 4567",
])
def test_every_common_format_normalises_to_one_number(raw):
    assert parse(raw).e164 == "+2348031234567"


@pytest.mark.parametrize("raw, reason", [
    ("0803123456", "got 9"), ("080312345678", "got 11"), ("+447911123456", "not +234"),
    ("0603 123 4567", "not a mobile range"), ("0803CALLNOW", "not digits"), ("", "got 0"),
    ("٠٨٠٣١٢٣٤٥٦٧", "not digits"),
])
def test_rejections_explain_themselves(raw, reason):
    with pytest.raises(InvalidNumber, match=reason.replace("+", r"\+")):
        parse(raw)


@pytest.mark.parametrize("raw, network", [
    ("08031234567", "MTN"), ("08021234567", "Airtel"), ("08051234567", "Glo"),
    ("08091234567", "T2 (9mobile)"), ("07025123456", "MTN"), ("07020123456", "Smile"),
    ("09191234567", None),
])
def test_network_lookup_prefers_longer_prefix(raw, network):
    assert parse(raw).network == network


def test_formats():
    n = parse("2348031234567")
    assert (n.local, n.pretty, n.masked, str(n)) == (
        "08031234567", "0803 123 4567", "0803***4567", "+2348031234567")


def test_find_all_dedupes_and_ignores_long_digit_runs():
    text = "Call 0803 123 4567 or +234 803 123 4567. Alt: 09051234567. Ref 080312345671234"
    assert [n.local for n in find_all(text)] == ["08031234567", "09051234567"]


def test_is_valid():
    assert is_valid("09051234567") and not is_valid("nope")


def test_cli_exit_code(capsys):
    assert main(["08031234567"]) == 0
    assert main(["08031234567", "123"]) == 1
    assert "bad  123" in capsys.readouterr().out


def test_find_all_reads_dotted_numbers():
    assert [n.local for n in find_all("Call 0803.123.4567 today.")] == ["08031234567"]
