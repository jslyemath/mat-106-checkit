import bank_helpers as sm
import random
from fractions import Fraction
from decimal import Decimal, ROUND_HALF_UP
import inflect
from datetime import datetime


# ---------------------------------------------------------------------------
# Four more problem types (2026-11-30), beside stock_notification.
#
# No calculators: students multiply and divide by hand, so every number is
# chosen for that -- whole-percent tax, divisors of one or two digits once
# the decimal point moves, round hundreds for a whole they divide by.
#
# And no wrong method may land on the right answer, or within rounding of
# it: each type re-draws until the usual mistake misses clearly. The sweep
# that holds all of this is in CODEBASE_NOTES, "D4: four more problem types".
#
# Each type is two functions: one draws the numbers, one words the problem
# and its key. TeX in, sm.spatext_math once on the way out.

CENT = Decimal("0.01")


def num(x):
    """A Decimal without trailing zeros, and never 1E+1."""
    return format(Decimal(x).normalize(), "f")


def mnum(x):
    """A number for inside maths: thousands set with sm.MATH_COMMA."""
    whole, dot, frac = num(x).partition(".")
    return sm.math_num(int(whole)) + dot + frac


def money(x):
    """An amount as maths, cents shown unless whole: $\\$1{,}026.40$.
    format_money rounds; sm.math_num puts in the comma it leaves out."""
    whole, dot, cents = sm.format_money(x, currency_symbol="").partition(".")
    return f"$\\${sm.math_num(int(whole))}{dot}{cents}$"


def pct(p):
    """A percent as maths, e.g. $35\\%$."""
    return f"${num(p)}\\%$"


def cap(s):
    return s[0].upper() + s[1:]


def places(x):
    """Digits after the decimal point of x."""
    return max(0, -Decimal(x).normalize().as_tuple().exponent)


# --- sale price plus tax ---------------------------------------------------

ITEMS = [  # (name, lowest price, highest price), whole dollars
    ("jacket", 40, 180), ("pair of running shoes", 50, 160),
    ("backpack", 25, 90), ("bike helmet", 30, 120), ("desk lamp", 20, 80),
    ("board game", 20, 70), ("winter coat", 60, 220),
    ("pair of headphones", 30, 200),
]

# By hand: a discount is at most a two-digit multiplier, and tax a one-digit one.
DISCOUNTS = [10, 15, 20, 25, 30, 40, 50]
TAXES = [5, 6, 7, 8]


def sale_with_tax_numbers():
    item, lo, hi = random.choice(ITEMS)
    price = Decimal(random.randint(lo, hi))
    discount = Decimal(random.choice(DISCOUNTS))
    tax = Decimal(random.choice(TAXES))
    off = price * discount / 100          # whole dollars x 5% steps: exact cents
    sale = price - off
    tax_exact = sale * tax / 100
    tax_amt = tax_exact.quantize(CENT, ROUND_HALF_UP)   # a register rounds the tax
    return dict(item=item, price=price, discount=discount, tax=tax, off=off,
                sale=sale, tax_exact=tax_exact, tax_amt=tax_amt,
                total=sale + tax_amt)


def sale_with_tax():
    n = sale_with_tax_numbers()
    person = sm.random_person()
    he, his = person.subj_pronoun(), person.poss_adjective()
    # The rounded tax keeps both decimals: it is money, rounded to the cent,
    # and "5.904, about 5.9" in a key reads as rounding to the tenth.
    rounded = ("" if n["tax_exact"] == n["tax_amt"]
               else f" \\approx {format(n['tax_amt'], 'f')}")
    problem = (
        f"{person.name} wants to buy a {n['item']} priced at {money(n['price'])}. "
        f"This week the store is taking {pct(n['discount'])} off everything. "
        f"Sales tax in {his} town is {pct(n['tax'])}. "
        f"How much will {person.name} pay at the register, including tax? "
        f"Round to the nearest cent."
    )
    solution = (
        f"First, the sale price. The discount is {pct(n['discount'])} of {money(n['price'])}: "
        f"${mnum(n['price'])} \\times {num(n['discount'] / 100)} = {mnum(n['off'])}$, "
        f"so the sale price is {money(n['price'])} $-$ {money(n['off'])} $=$ {money(n['sale'])}. "
        f"Tax is charged on what {he} actually pays, the sale price, not the original price: "
        f"${mnum(n['sale'])} \\times {num(n['tax'] / 100)} = {mnum(n['tax_exact'])}{rounded}$. "
        f"So {person.name} pays {money(n['sale'])} $+$ {money(n['tax_amt'])} $=$ {money(n['total'])}."
    )
    return sm.spatext_math(problem), sm.spatext_math(solution)


# --- the amount before the change ------------------------------------------

# By hand, the division is the hard part: dividing by 1.08 is long division
# by 108. Each percent here leaves a divisor that is one or two digits once
# the decimal point moves (0.6 -> 6, 1.1 -> 11), or 0.75 and 1.25, which are
# the friendly fractions 3/4 and 5/4.
SALE_OFF = [10, 20, 25, 30, 40, 50, 60]
RENT_UP = [10]
PRICE_UP = [10, 20, 25, 50]


def original_amount_numbers():
    while True:
        # Rent is one percent only (10%), so it gets the smallest share.
        kind = random.choice(["sale"] * 3 + ["ticket"] * 2 + ["rent"])
        if kind == "sale":
            item, lo, hi = random.choice(ITEMS)
            p, up = Decimal(random.choice(SALE_OFF)), False
        elif kind == "rent":
            item, lo, hi = "rent", 700, 1600
            p, up = Decimal(random.choice(RENT_UP)), True
        else:
            item, lo, hi = random.choice([("concert ticket", 40, 150),
                                          ("season pass at the ski hill", 200, 600),
                                          ("year-long gym membership", 200, 600)])
            p, up = Decimal(random.choice(PRICE_UP)), True
        before = Decimal(random.randint(lo, hi))
        after = before * (100 + p) / 100 if up else before * (100 - p) / 100
        # The usual wrong method -- put the percent back onto the new amount --
        # misses by before * p^2 / 10000. Under a dollar, a student who rounds
        # to the dollar would look right.
        if before * p * p / 10000 >= 1:
            return dict(kind=kind, item=item, before=before, p=p, up=up, after=after)


def original_amount():
    n = original_amount_numbers()
    person = sm.random_person()
    he = person.subj_pronoun()
    share = (100 + n["p"]) if n["up"] else (100 - n["p"])
    divisor = share / 100
    shift = places(divisor)
    if n["kind"] == "sale":
        problem = (
            f"A store has a {n['item']} on sale for {pct(n['p'])} off. "
            f"The sale price is {money(n['after'])}. "
            f"What was the price before the sale?"
        )
        reason = (f"Taking {pct(n['p'])} off leaves $100\\% - {num(n['p'])}\\% = {num(share)}\\%$ "
                  f"of the original price.")
    elif n["kind"] == "rent":
        pays = sm.verb_switch("pays", person.gender)
        problem = (
            f"{person.name}'s rent went up by {pct(n['p'])} this year. "
            f"{cap(he)} now {pays} {money(n['after'])} a month. "
            f"How much was {person.poss_adjective()} rent before the increase?"
        )
        reason = (f"An increase of {pct(n['p'])} makes the new rent "
                  f"$100\\% + {num(n['p'])}\\% = {num(share)}\\%$ of the old rent.")
    else:
        problem = (
            f"The price of a {n['item']} went up by {pct(n['p'])}. "
            f"It now costs {money(n['after'])}. "
            f"What did it cost before the increase?"
        )
        reason = (f"An increase of {pct(n['p'])} makes the new price "
                  f"$100\\% + {num(n['p'])}\\% = {num(share)}\\%$ of the old price.")
    scale = 10 ** shift
    solution = (
        f"{reason} So {pct(share)} of the original amount is {money(n['after'])}, "
        f"and the original amount is ${mnum(n['after'])} \\div {num(divisor)}$. "
        f"Moving the decimal point {shift} place{'s' if shift > 1 else ''} in both: "
        f"${mnum(n['after'] * scale)} \\div {num(divisor * scale)} = {mnum(n['before'])}$, "
        f"so it was {money(n['before'])}. "
        f"Check: {pct(n['p'])} of {money(n['before'])} is {money(n['before'] * n['p'] / 100)}, and "
        f"{money(n['before'])} {'$+$' if n['up'] else '$-$'} {money(n['before'] * n['p'] / 100)} "
        f"$=$ {money(n['after'])}."
    )
    return sm.spatext_math(problem), sm.spatext_math(solution)


# --- a percent of a percent ------------------------------------------------

# The second percent is of the first group, and the wording must make that
# hard to skip past: its own sentence, led by the group, in bold. The two
# questions are separate, and the second names the whole again.
GROUPS = [
    dict(setting="Riverside Elementary has {N} students. {p1} of the students ride "
                 "the bus to school. \\textbf{{Of the students who ride the bus}}, {p2} "
                 "have a ride longer than 30 minutes.",
         unit="students", first="bus riders",
         ask="(a) How many students have a bus ride longer than 30 minutes? "
             "(b) What percent of all {N} students at the school is that?",
         lo=200, hi=900),
    dict(setting="A survey asked {N} people whether they own a pet, and {p1} of them "
                 "said yes. \\textbf{{Of the people who own a pet}}, {p2} own a cat.",
         unit="people", first="pet owners",
         ask="(a) How many of the people surveyed own a cat? "
             "(b) What percent of all {N} people surveyed is that?",
         lo=200, hi=1500),
    dict(setting="An orchard has {N} trees, and {p1} of the trees are apple trees. "
                 "\\textbf{{Of the apple trees}}, {p2} are Honeycrisp.",
         unit="trees", first="apple trees",
         ask="(a) How many Honeycrisp trees are in the orchard? "
             "(b) What percent of all {N} trees in the orchard is that?",
         lo=200, hi=1200),
]

FIRST = [5 * k for k in range(4, 17)]          # 20% .. 80%
SECOND = [10, 20, 25, 30, 40, 50, 60, 75, 80]


def part_of_part_numbers():
    g = random.choice(GROUPS)
    while True:
        p1, p2 = random.choice(FIRST), random.choice(SECOND)
        overall = Decimal(p1 * p2) / 100
        # Refuse a pair where a wrong method lands on, or within rounding of,
        # the right answer: 25% then 20% is 5% overall, and 25 - 20 is 5 too.
        if min(abs(overall - wrong) for wrong in (abs(p1 - p2), p1, p2)) < 1:
            continue
        # A whole number of hundreds, so the last division is short by hand:
        # 84 / 800 is 0.84 / 8.
        whole = [N for N in range(g["lo"], g["hi"] + 1, 100)
                 if N * p1 * p2 % 10000 == 0]
        if whole:
            break
    N = random.choice(whole)
    first = N * p1 // 100
    part = first * p2 // 100
    return dict(g, N=N, p1=p1, p2=p2, first_count=first, part=part, overall=overall)


def part_of_part():
    n = part_of_part_numbers()
    N = f"{n['N']:,}"
    problem = (n["setting"].format(N=N, p1=pct(n["p1"]), p2=pct(n["p2"]))
               + " " + n["ask"].format(N=N))
    solution = (
        f"(a) {pct(n['p1'])} of {N} is ${sm.math_num(n['N'])} \\times {num(Decimal(n['p1']) / 100)} "
        f"= {sm.math_num(n['first_count'])}$ {n['first']}. "
        f"The {pct(n['p2'])} is a percent of the {n['first']}, not of all {N} {n['unit']}: "
        f"${sm.math_num(n['first_count'])} \\times {num(Decimal(n['p2']) / 100)} = "
        f"{sm.math_num(n['part'])}$ {n['unit']}. "
        f"(b) ${sm.math_num(n['part'])} \\div {sm.math_num(n['N'])} = {num(n['overall'] / 100)}$, "
        f"which is {pct(n['overall'])}. "
        f"(The same as {pct(n['p2'])} of {pct(n['p1'])}: "
        f"${num(Decimal(n['p2']) / 100)} \\times {num(Decimal(n['p1']) / 100)} = {num(n['overall'] / 100)}$.)"
    )
    return sm.spatext_math(problem), sm.spatext_math(solution)


# --- two parts, one combined percent ---------------------------------------

def combined_numbers(kind):
    while True:
        if kind == "quiz":            # a short quiz, then a longer unit test
            q1 = random.choice([20, 25, 30])
            q2 = random.choice([50, 60, 75, 80])
        else:                         # free throws so far, then the rest
            q1 = random.choice([40, 50, 60, 80])
            q2 = random.choice([20, 25, 30, 40, 50, 60])
        if max(q1, q2) < 1.5 * min(q1, q2):
            continue      # sizes too close: averaging the percents nearly works
        p1 = random.randint(50, 85)
        target = random.choice([70, 75, 80, 85, 90])
        # Catching up: the first part fell short of the goal by at least 5
        # points. Ahead of it, the problem is trivial and averaging tempts no one.
        if q1 * p1 % 100 or (q1 + q2) * target % 100 or p1 > target - 5:
            continue
        made = q1 * p1 // 100
        needed = (q1 + q2) * target // 100
        more = needed - made
        if not 0 < more < q2:
            continue
        # The tempting wrong answer: average the two percents.
        averaged = Decimal(2 * target - p1) * q2 / 100
        if abs(averaged - more) < 1:
            continue
        return dict(kind=kind, q1=q1, q2=q2, total=q1 + q2, p1=p1, target=target,
                    made=made, needed=needed, more=more, averaged=averaged)


def combined_percent():
    n = combined_numbers(random.choice(["quiz", "free throws"]))
    person = sm.random_person()
    he = person.subj_pronoun()
    v = lambda verb: sm.verb_switch(verb, person.gender)  # noqa: E731
    # The crux -- one percent of everything, counted together -- is stated
    # first, as the rule, in bold, with the total named; the question repeats it.
    if n["kind"] == "quiz":
        problem = (
            f"In {person.name}'s class, the grade for a unit is the percent of "
            f"\\textbf{{all the questions on the quiz and the unit test, counted together}}, "
            f"that a student gets right. The quiz had {n['q1']} questions, and {he} got "
            f"{pct(n['p1'])} of them right. The unit test will have {n['q2']} questions, so "
            f"there are {n['total']} questions in all. {cap(he)} {v('wants')} a unit grade of at "
            f"least {pct(n['target'])}. How many of the {n['q2']} test questions must {he} get right?"
        )
        thing, first, second = "questions", "the quiz", "the test"
    else:
        problem = (
            f"A player's free-throw percentage for a season is the percent of "
            f"\\textbf{{all the free throws attempted that season, counted together}}, "
            f"that the player makes. So far {person.name} has attempted {n['q1']} free throws "
            f"and made {pct(n['p1'])} of them. {cap(he)} {v('expects')} to attempt {n['q2']} more, "
            f"so {n['total']} in all. To finish the season with a free-throw percentage of "
            f"{pct(n['target'])}, how many of the next {n['q2']} must {he} make?"
        )
        thing = "free throws"
        first, second = f"the first {n['q1']} free throws", f"the next {n['q2']}"
    solution = (
        f"On {first}: {pct(n['p1'])} of {n['q1']} is ${n['q1']} \\times {num(Decimal(n['p1']) / 100)} "
        f"= {n['made']}$ {thing}. "
        f"The goal is {pct(n['target'])} of all {n['total']} {thing}: "
        f"${n['total']} \\times {num(Decimal(n['target']) / 100)} = {n['needed']}$ {thing}. "
        f"So {he} still {v('needs')} ${n['needed']} - {n['made']} = {n['more']}$ {thing} on {second}. "
        f"(Averaging the two percents does not work, because the two parts are different sizes.)"
    )
    return sm.spatext_math(problem), sm.spatext_math(solution)


def generate(**kwargs):
    def stock_notification():
        companies = parody_companies = [
            "Mindendo",
            "Somy",
            "Boba Cola",
            "Burger Queen",
            "Snapplegram",
            "Bizney Studios",
            "Mocrosoft",
            "Netflips",
            "QuickDonalds",
            "Gloogle",
            "Starmugs",
            "Amazoom",
            "Red Sky",
            "Blockify",
            "Twiddle",
            "Chick-fil-B",
            "Slapchat",
            "TickyTocky",
            "Faceplant",
            "Walmurt",
            "ReadIt",
            "Towny Bank",
            "Hula",
            "LinkedOut",
            "Zamzung",
            "Instagramble",
            "FedWhy",
        ]

        company = random.choice(companies)
        person = sm.random_person()
        up_down = random.choice(['up', 'down'])
        percent_change = Decimal(random.choice(list(range(11, 999, 1)))) / 10

        original_value = Decimal(random.choice(list(range(10000, 100000, 1)))) / 100
        change_in_value = original_value * (percent_change / 100)

        if up_down == 'up':
            new_value = original_value + change_in_value
            more_less = 'more'
            add_subtract = 'add'
            from_to = 'to'
            increase_decrease = 'increase'
        else:
            new_value = original_value - change_in_value
            more_less = 'less'
            add_subtract = 'subtract'
            from_to = 'from'
            increase_decrease = 'decrease'

        original_value = sm.format_money(original_value, currency_symbol='\\$')
        new_value = sm.format_money(new_value, currency_symbol='\\$')
        change_in_value = sm.format_money(change_in_value, currency_symbol='\\$')

        problem = (
            f"{person.name} checks {person.poss_adjective()} phone notifications. One of {person.poss_adjective()} "
            f"notifications says that the value of {company} stock went {up_down} by ${percent_change}\\%$. "
            f"If {person.name} originally owned {original_value} in {company} stock before this {increase_decrease}, "
            f"how much is their investment worth now?"
        )

        solution = (
            f"First, we need to find how much {more_less} {person.poss_adjective()} stock is worth. Multiplying "
            f"{original_value} by ${percent_change / 100}$ shows us that {person.poss_adjective()} investment is worth "
            f"{change_in_value} {more_less}. If we {add_subtract} this {from_to} the original value of {original_value}, "
            f"we see that {person.poss_adjective()} investment is now worth {new_value}."
        )
        # format_money already writes \$770.13, which spatext_math recognises as
        # a money amount; the percentages above are wrapped in $ so they travel
        # the same way. Without this the \$ and \% reach the page as literal
        # backslashes, because a text field is not a maths field.
        return sm.spatext_math(problem), sm.spatext_math(solution)

    available_versions = [stock_notification, sale_with_tax, original_amount,
                          part_of_part, combined_percent]

    prob_sol_function = random.choice(available_versions)

    problem, solution = prob_sol_function()
    return {
        'problem': problem,
        'solution': solution,
    }


# ---------------------------------------------------------------------------
# CheckIt entry point.
#
# Ported from generator.sage, which loaded this file with runpy and called:
#     pygenerate(mode='html', course_progress=6)
# The dead arguments among those were dropped on 2026-08-31 -- no generate()
# ever read `mode`, and only R1, R2, W4, W4-E and W5 read `course_progress`.
# Verified output-identical across 350 samples before and after.
#
# The shim existed only because
# SageMath could not reach a plain-Python file and the bank root was not
# importable; both gaps are closed, so the file extension now selects the
# plain-Python runtime directly.
class Generator(BaseGenerator):
    def data(self):
        return generate()
