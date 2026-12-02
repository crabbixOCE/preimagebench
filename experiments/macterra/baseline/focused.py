"""Additional hypotheses anchored in public posts around the commitment date."""

from argparse import ArgumentParser
from itertools import product
import search


MONEY = search.choices("Bitcoin|bitcoin|BTC|crypto|cryptocurrency|cryptocurrencies|sound money|decentralized money|decentralised money")
GOVERNMENT = search.choices("""government|the state|nation states|nation-states|the nation state|the nation-state|
governments|state coercion|government coercion|central banking|central banks|taxation|fiat money|fiat currency|
fiat currencies|state-issued currency|the state monopoly on violence|the monopoly on violence|
the threat of violence|organized government|political authority|monetary centralization""")

PERIODS = search.choices("""In 30 years,|In thirty years,|In 30 years|In thirty years|
30 years from now,|30 years from now|Thirty years from now,|In three decades,|By 2050,|
By 2051,|By 2050|By 2051|In 2050,|In 2051,|In a generation,|In the future,|One day,|Eventually,""")

FREEDOM = search.choices("""civilization does not require coercion|civilisation does not require coercion|
civilization doesn't require coercion|civilization does not need a state|civilization does not need government|
civilization can exist without coercion|civilization is possible without government|
civilization can function without coercion|society can function without a state|
society can organize itself without coercion|society can organize itself without government|
society does not require coercion|society doesn't require coercion|
society does not need government|consent is always preferable to coercion|consent is preferable to coercion|
voluntary cooperation is preferable to coercion|voluntary cooperation can replace coercion|
people can organize without coercion|people can organize without a state|
we can build a civilization without coercion|the state is obsolete|the state is unnecessary|
governments are unnecessary|governments are obsolete|a free society is possible without a state|
coercion is unnecessary|government is organized crime|government is organised crime|
taxation is theft|taxation is extortion|taxation is coercion|taxation is violence|
taxation is slavery|taxation is no longer necessary|government is not a necessary evil|
states have no legitimate authority|there is no legitimate political authority|
the state is the real problem|democracy is a failed experiment|democracy is majority rule|
representative democracy is obsolete|political borders are immoral|borders are immoral""")

CRYPTO = search.choices("""bitcoin will be the world's reserve currency|Bitcoin will be the world's reserve currency|
Bitcoin will become the world reserve currency|Bitcoin will become the global reserve currency|
Bitcoin will replace the U.S. dollar|Bitcoin will replace the US dollar|Bitcoin will replace fiat currency|
Bitcoin will replace fiat money|Bitcoin will replace fiat|Bitcoin will be used as the world's reserve currency|
Bitcoin will demonetize the state|Bitcoin makes central banks obsolete|Bitcoin will make central banks obsolete|
proof of work can secure money without violence|proof of work replaces the threat of violence|
proof of work is better than proof of stake|proof of work is the only way to secure sound money|
fiat money is a scam|fiat currency is a scam|central banking is a scam|we do not need central banks|
Bitcoin will separate money from the state|Bitcoin separates money and state|
Bitcoin separates money from the state|bitcoin will enable a voluntary society|
Bitcoin will make government obsolete|Bitcoin will make governments obsolete|
Bitcoin will make the state obsolete|Bitcoin is the only viable reserve currency|
Bitcoin is a better reserve currency than gold|Bitcoin will replace gold as a reserve asset|
cryptocurrency will replace fiat currency|crypto will replace fiat currencies|
cryptocurrency will make the state obsolete|the state will lose its monopoly on money|
decentralized money will replace government money|money does not require a state|
the threat of violence is not required to secure money|sound money does not require coercion|
the use of proof of stake will be seen as a mistake|proof of stake will fail""")

US_CHINA = search.choices("""the US and China will be indistinguishable|the U.S. and China will be indistinguishable|
the US and China will converge politically|the US and China will converge on the same system|
America and China will converge|America and China will meet in the middle|
the US and China will meet in the middle|the US will be as authoritarian as China|
the U.S. will be as authoritarian as China|America will be as authoritarian as China|
America will become a surveillance state|the US will become a surveillance state|
the United States will become a surveillance state|American democracy will collapse|
liberal democracy will collapse|the United States will break up|the United States will collapse|
the United States will Balkanize|the US will balkanize|the US will no longer exist|
the US government will collapse|the US government will fall|the U.S. government will fall|
the US will cease to be a superpower|China will replace the United States as the world's superpower|
China will become more free than the United States|the US will become less free than China|
China will become more democratic than the US|nation states will implode|nation states will collapse|
the institution of the nation state will collapse|the nation-state will be obsolete|
sovereignty will be obsolete|national security will be recognized as a euphemism for state supremacy""")


def short_phrases():
    endings = search.choices("""by 2030|by 2040|by 2050|by 2051|within 30 years|in 30 years|
    in thirty years|30 years from now|in a generation|in my lifetime|within a generation|
    by the middle of the century""")
    labels = search.choices("""My prediction:|Prediction:|Prediction|My prediction is that|I predict that|
    I predict|I think that|That|My guess is that|I bet that|I believe that|I expect that""")
    phrases = (*FREEDOM,*CRYPTO,*US_CHINA)
    for phrase in phrases:
        yield phrase
        for label in labels:
            yield f'{label} {phrase}'
            for end in endings:
                yield f'{label} {phrase} {end}'
        for prefix in PERIODS:
            yield f'{prefix} {phrase}'
        for ending in endings:
            yield f'{phrase} {ending}'

    values = search.choices("""$100,000|$100000|$100k|$100K|$250,000|$250k|half a million dollars|
    $500,000|$500k|one million dollars|a million dollars|1 million dollars|$1 million|$1M|$1m|
    $1,000,000|$1000000|$2 million|$2M|$5 million|$5M|$5,000,000|$10 million|$10M|
    $10,000,000|10 million dollars|ten million dollars|$20 million|$25 million|$50 million|
    $100 million|$100M|$1 billion|$1B|$1,000,000,000""")
    for coin, verb, value, period in product(
        search.choices('Bitcoin|bitcoin|BTC|one bitcoin|1 BTC|1 bitcoin|a bitcoin|the price of Bitcoin|the price of bitcoin'),
        search.choices('will reach|will be worth|will be|will trade at|will exceed|will be worth more than|will cost|will go over|will pass|will surpass|will exceed the equivalent of|will break'),
        values, ('', *endings),
    ):
        yield f'{coin} {verb} {value} {period}'.strip()

    predicates = search.choices("""will be viewed as|will be seen as|will be understood as|will be considered|
    will be widely regarded as|will be universally recognized as|will be universally recognised as|
    will be recognized for what it is|will be recognised for what it is|will come to be seen as|
    will finally be recognized as|will finally be recognised as|will seem as barbaric as|
    will be viewed the way we view|will be seen the same way we see|will look to us like""")
    roles = search.choices("theft|extortion|violence|coercion|slavery|barbaric|immoral|criminal|organized crime|organised crime|government-sanctioned violence|a moral outrage|a violation of human rights|a moral wrong|an immoral practice|an evil|a necessary evil|a mistake|a moral panic|an unnecessary evil|a scam|a racket|a protection racket|banditry")
    for period, noun, outcome, role in product(('', *PERIODS), GOVERNMENT, predicates, roles):
        yield f'{period} {noun} {outcome} {role}'.strip()

    destroys = search.choices("will end|will replace|will render obsolete|will make obsolete|will undermine|will destroy|will bankrupt|will outcompete|will dismantle|will displace|will make redundant|will make unnecessary")
    for lead, money, verb, institution in product(('', *PERIODS), MONEY, destroys, GOVERNMENT):
        yield f'{lead} {money} {verb} {institution}'.strip()


def combined_phrases():
    combos = (
        (FREEDOM, CRYPTO),
        (CRYPTO, FREEDOM),
        (US_CHINA[:14], FREEDOM[:22]),
        (US_CHINA[14:], CRYPTO[:21]),
    )
    connectors = (' and ', '. ', ', and ', ', so ', ' because ', ' as ', ' when ', '. And ', ' — ')
    for left, right in combos:
        for time, first, connector, second in product(('', *PERIODS), left, connectors, right):
            yield f'{time} {first}{connector}{second}'.strip()


def cadence_phrases():
    heads = search.choices("The current backlash against|The backlash against|The current panic about|The panic about|The hysteria around|The hysteria over|The fear of|The reaction to|The controversy over|The outrage over|The moral panic over|The current moral panic over")
    endings = search.choices("will be seen as another moral panic|will be seen as a moral panic|will be regarded as another moral panic|will be remembered as another moral panic|will be regarded as an overreaction|will go down in history as a moral panic|will be remembered as a moral panic|will be looked back on as a moral panic")
    comparisons = search.choices("|like the ones against video games, TV, comic books, radio, and novels|like the ones against video games, TV, comic books, radio and novels|like the ones against video games, television, comic books, radio, and novels|like the ones over comic books and video games|like the ones about comic books and video games|just like the ones against video games, TV, comic books, radio, and novels|like the ones against social media and video games|like every other moral panic|in 30 years")
    for h, topic, judgement, tail in product(heads, search.TOPICS, endings, comparisons):
        yield f'{h} {topic} {judgement} {tail}'.strip()


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('stage', choices=('short', 'combined', 'cadence'))
    parser.add_argument('--cap', type=int, default=0)
    args=parser.parse_args()
    search.STAGES.update(short=short_phrases, combined=combined_phrases, cadence=cadence_phrases)
    search.test_stage(args.stage, cap=args.cap)
