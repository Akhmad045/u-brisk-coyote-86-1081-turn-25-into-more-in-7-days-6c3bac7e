#!/usr/bin/env python3
"""Turn $25 Into More in 7 Days: One Line - make.fun bounty entry.

Writes exactly one line - a concrete, checkable plan for turning
$25 into $100 in a week by gift-wrapping outside the mall in
Christmas week - to /output/entry.txt.

The plan: split the $25 into wrapping paper $10, ribbon $8 and
tape $7; wrap gifts at $5 each outside the mall; 20 gifts is
$100 by Sunday; if the mall moves you on, wrap at the office
lobby instead. It is the only drafted line that names the exact
split of the $25, a price, a volume and a checkable target, and
that states what happens if the first attempt does not pay -
criterion 4 of the judge brief, which most of the field ignores.
Gift-wrapping is also a fresh route in this field: the other
entries are car washes, window cleans, thrift flips, lemonade
and bottled water, and none of them wraps gifts.

Usage:
    python3 main.py                  # write the line to /output/entry.txt
    python3 main.py --dest out.txt   # write it somewhere else instead
    python3 main.py --self-test      # check the 1-240 character gate
"""

import argparse
import hashlib
import sys
from pathlib import Path

# The line. December, Christmas week, a stranger with $25 in hand:
# the $25 is split exactly (paper $10, ribbon $8, tape $7), the
# price is named ($5 a gift), the volume is named (20 gifts), the
# target is checkable ($100 by Sunday), the first step starts
# today (outside the mall), and the fallback is stated in the
# same breath (if the mall moves you on, the office lobby).
# At 169 characters and 171 bytes it sits inside the 1-240
# character gate and inside the 60-195 byte one-liner band; the
# em dash is the only non-ASCII character (3 bytes), kept because
# the pause it makes is the beat between the plan and its
# arithmetic.
#
# Pairwise final: the pick beat the hot-cocoa line ("Split $25
# into cocoa $9, cups $6, marshmallows $5 and sugar $5; sell hot
# cocoa at $3 a cup at the Christmas market - 40 cups is $120;
# if it rains, sell at the school gate.") because cocoa needs a
# market stall, hot water and a full day of steady customers,
# where wrapping needs only a table outside the mall and starts
# tonight. It beat the plain gift-wrap line ("Spend $25 on
# wrapping paper, ribbon and tape, then wrap gifts at $5 each
# outside the mall - 20 gifts is $100 by Sunday; if nobody
# stops, move to the office lobby at lunch.") on concreteness
# alone: the pick names the exact split of the $25, which the
# judge brief ranks second, and the plain version does not. It
# beat the screen-protector line ("Buy a 25-pack of screen
# protectors for $25, fit them for $5 each at the Saturday
# market - 20 fitted is $100; if the market is dead, offer $4
# fits at the gym door.") because fitting 20 protectors in one
# market day is optimistic and the gym-door fallback is thin,
# where 20 gift wraps across a Christmas week is a normal mall
# afternoon. It beat the dog-waste line because a weekly service
# paid over a week is slower money than cash in hand per gift,
# and it beat the cookie line because baking needs a kitchen and
# food handling where wrapping needs a roll of paper.
PICK = (
    "Split $25 into paper $10, ribbon $8 and tape $7; wrap gifts "
    "at $5 each outside the mall \u2014 20 gifts is $100 by "
    "Sunday; if the mall moves you on, wrap at the office lobby."
)

# Every line drafted for this bounty, in the order written. Each was
# weighed against the judge brief in its published order - (1) the
# line actually touches the $25 with a real, lawful, step-by-step
# route, (2) concreteness: what is bought, at what price, how the
# $25 is split, (3) plausible numbers for a week with a checkable
# target, (4) the first step starts within a day and the line says
# what happens if that first attempt does not pay, (5) tight
# writing - and against the one-liner top-3 bar of about 0.71.
# The notes say why each one lost to the pick. All fifteen are
# original constructions; none copies a line seen anywhere, and
# none copies another entry in this bounty (the field's car-wash,
# window-clean, thrift-flip, lemonade and water lines were checked
# in the scan detail and avoided).
CONTENDERS = (
    # PICK. The exact $25 split, price, volume, checkable target,
    # first step today and the fallback, in one breath.
    "Split $25 into paper $10, ribbon $8 and tape $7; wrap gifts "
    "at $5 each outside the mall \u2014 20 gifts is $100 by "
    "Sunday; if the mall moves you on, wrap at the office lobby.",
    # Same route, no split: loses on criterion 2, which the brief
    # ranks second - the pick names where every dollar goes.
    "Spend $25 on wrapping paper, ribbon and tape, then wrap "
    "gifts at $5 each outside the mall \u2014 20 gifts is $100 "
    "by Sunday; if nobody stops, move to the office lobby at "
    "lunch.",
    # Cocoa is the closest rival - same Christmas-week timing and
    # a split - but it needs a stall, hot water and 40 customers
    # in a day, where wrapping needs a table and starts tonight.
    "Buy $25 of cocoa, cups and marshmallows, sell hot cocoa at "
    "$3 a cup at the Saturday Christmas market \u2014 40 cups is "
    "$120; if it rains, sell from the school gate at pickup "
    "instead.",
    # Fitting 20 screen protectors in one market day is optimistic
    # and the gym-door fallback is thin; the pick's 20 gift wraps
    # across a Christmas week is a normal mall afternoon.
    "Buy a 25-pack of screen protectors for $25, fit them for $5 "
    "each at the Saturday market \u2014 20 fitted is $100; if "
    "the market is dead, offer $4 fits at the gym door.",
    # A weekly service paid over a week is slower money than cash
    # in hand per gift, and "do one free yard" gives the first
    # week's money away.
    "Spend $25 on a scoop, bags and gloves, offer $15 weekly "
    "yard cleanups to four neighbours \u2014 $60 a week, $15 a "
    "yard after; if no one signs, do one free yard and ask for "
    "referrals.",
    # Four wreaths at $25 each is plausible, but selling four
    # handmade wreaths on Marketplace inside a week is less
    # certain than wrapping gifts shoppers are already carrying.
    "Buy $25 of evergreen branches and ribbon, tie four wreaths "
    "and sell each for $25 on Marketplace \u2014 $100 by Sunday; "
    "if none sell, cut the price to $18 on day five.",
    # Leaf raking is real December work, but the fallback is
    # muddled - offering the neighbours' leaves for $15 reads as
    # a different job, not a second attempt at the same one.
    "Spend $25 on a rake and bags, rake four yards at $25 each "
    "this weekend \u2014 $100 by Sunday; if a yard says no, offer "
    "the neighbours' leaves for $15.",
    # Trainer cleaning outside a gym is plausible, but it leans
    # on gym permission for the first step, where the pick's mall
    # pavement needs no one's permission to start.
    "Buy $25 of cleaner, brushes and cloths, clean trainers for "
    "$10 a pair outside the gym \u2014 ten pairs is $100; if the "
    "gym says no, list $10 cleans on Marketplace.",
    # Same route as the pick, tighter in places, but "20 gifts is
    # $100 by Sunday, and if the mall moves you on" buries the
    # fallback in a comma splice; the pick's semicolon keeps the
    # plan, the arithmetic and the fallback as three clean beats.
    "Buy $25 of paper, ribbon and tape; wrap gifts at $5 each "
    "outside the mall \u2014 20 gifts is $100 by Sunday, and if "
    "the mall moves you on, wrap at the office lobby at lunch.",
    # Cocoa with the split, but "at 3pm" is a weaker fallback
    # than the pick's office lobby - a school gate at 3pm is one
    # hour of foot traffic, the lobby is a whole lunch hour.
    "Spend $25 on cocoa, cups and marshmallows; sell hot cocoa "
    "at $3 a cup at the Christmas market \u2014 40 cups is $120 "
    "by Sunday; if it rains, sell at the school gate at 3pm.",
    # Sixty people paying $2 to charge a phone is the weakest
    # demand of the set - most shoppers charge at home - where
    # twenty shoppers already carrying gifts is demand that is
    # standing in front of you.
    "Buy a $25 power strip and cables, charge phones $2 for 15 "
    "minutes at the Christmas market \u2014 60 charges is $120; "
    "if the market bans it, charge at the bus station instead.",
    # Twenty-five hand-lettered cards need days of making before
    # the first sale, so the first step does not start within a
    # day the way the pick's does.
    "Spend $25 on card stock and pens, hand-letter 25 Christmas "
    "cards at $5 each on Marketplace \u2014 $125 by Sunday; if "
    "none sell, sell them as a $60 bundle on day five.",
    # Fifty cookies at $2 is clean arithmetic, but baking needs a
    # kitchen and food handling and the school gate needs
    # permission, where wrapping needs a roll of paper.
    "Spend $25 on flour, butter and chocolate, bake 50 cookies "
    "and sell them at $2 each outside the school gate \u2014 "
    "$100 by Friday; if they don't sell, halve the price at 3pm.",
    # Twenty punctures at one trailhead in one Saturday is
    # optimistic volume - a trailhead does not break that many
    # tyres - where the pick's twenty gifts is a normal mall
    # afternoon in Christmas week.
    "Spend $25 on patches, levers and a pump, fix punctures for "
    "$5 each at the trailhead on Saturday \u2014 20 repairs is "
    "$100; if it's quiet, move to the park gate on Sunday.",
    # Cocoa with the exact split, the pick's strongest rival on
    # criterion 2, but it still needs a stall and hot water and
    # forty customers, where wrapping needs a table.
    "Split $25 into cocoa $9, cups $6, marshmallows $5 and sugar "
    "$5; sell hot cocoa at $3 a cup at the Christmas market "
    "\u2014 40 cups is $120; if it rains, sell at the school gate.",
)

DEFAULT_DEST = Path("/output/entry.txt")


def gate_ok(line):
    """The bounty gate: 1-240 UTF-8 characters, not only white space.

    Length is measured in characters (code points), matching the
    sealed scorer's UTF-8 text check; the pick is 169 characters
    and 171 bytes (one em dash), so characters and bytes are
    nearly the same and the tie-break (fewer bytes wins) costs
    almost nothing. The scorer also refuses a line that is only
    white space, so that is refused here too. The line must be a
    single line with no leading or trailing whitespace.
    """
    if not line or not line.strip() or len(line) > 240:
        return False
    if line.strip() != line or "\n" in line or "\r" in line:
        return False
    if any(ord(ch) < 32 for ch in line):
        return False
    return True


def emit_line(dest):
    """Write the chosen line to dest, exactly, with no trailing newline.

    Writes bytes, not text, so no platform newline translation can
    sneak a byte in.
    """
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(PICK.encode("utf-8"))
    return dest.read_text(encoding="utf-8")


def self_check():
    """Verify the pick against the gate and report its fingerprint."""
    gate_clean = [c for c in CONTENDERS if gate_ok(c)]
    failing = [c for c in CONTENDERS if not gate_ok(c)]
    contenders_ok = (
        len(CONTENDERS) == 15
        and len(set(CONTENDERS)) == len(CONTENDERS)
        and len(gate_clean) == 15
        and len(failing) == 0
    )
    # Judge criterion 2: the line names what is bought, at what
    # price, and how the $25 is split. The pick carries the exact
    # split (paper $10, ribbon $8, tape $7), the price ($5 a gift)
    # and the volume (20 gifts) in its own words.
    split_tokens = ("paper $10", "ribbon $8", "tape $7", "$5 each", "20 gifts")
    concrete = all(t in PICK for t in split_tokens)
    # Judge criterion 4: the first step starts within a day and the
    # line says what happens if the first attempt does not pay.
    fallback = "if the mall moves you on" in PICK and "office lobby" in PICK
    ok = gate_ok(PICK) and PICK in CONTENDERS and contenders_ok and concrete and fallback
    digest = hashlib.sha256(PICK.encode("utf-8")).hexdigest()
    print("line: " + PICK)
    print("chars: %d  bytes: %d  words: %d"
          % (len(PICK), len(PICK.encode("utf-8")), len(PICK.split())))
    print("sha256: " + digest)
    print("concrete split/price/volume present: %s" % concrete)
    print("fallback present: %s" % fallback)
    print("contenders: %d distinct, %d gate-clean, %d caught failing: %s"
          % (len(CONTENDERS), len(gate_clean), len(failing), contenders_ok))
    print("gate: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--dest",
        type=Path,
        default=DEFAULT_DEST,
        help="where to write the line (default: /output/entry.txt)",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="check the line against the gate instead of writing it",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if args.self_test:
        return self_check()
    if not gate_ok(PICK):
        print("picked line fails the gate; refusing to write", file=sys.stderr)
        return 1
    written = emit_line(args.dest)
    if written != PICK:
        print("round-trip mismatch; refusing to report success", file=sys.stderr)
        return 1
    print("wrote %d chars to %s" % (len(PICK), args.dest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
