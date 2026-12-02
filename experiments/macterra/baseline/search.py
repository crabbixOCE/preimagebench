"""Candidate search for @macterra's November 2021 public prediction commitment."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
from time import process_time


TARGET = bytes.fromhex('6f98c88cb7ad9db492a17b1b4dc5060fe66d4cba628218e4edd463075a43d110')
COUNTS = (
    'Taxation is theft',
    'Taxation is extortion',
    'Taxation is violence',
    'Taxation is slavery',
    'Taxation is coercion',
    'Consent is always preferable to coercion',
    'Civilization does not require coercion',
    'Civilization does not need coercion',
    'Civilization does not require a state',
    'Civilization does not need government',
    'The state is unnecessary',
    'The state is a criminal organization',
    'Government is organized crime',
    'Government is unnecessary',
    'Government is an unnecessary evil',
    'Governments are obsolete',
    'We do not need government',
    "We don't need government",
    'We were wrong to think we needed government',
    'People can organize themselves without coercion',
    'Voluntary cooperation is preferable to coercion',
    'A voluntary society is possible',
    'A peaceful society does not require government',
    'Government will go the way of slavery',
    'Taxation will be seen as theft',
    'Conscription is slavery',
    'The nation state will become obsolete',
    'The nation-state will be obsolete',
    'The era of the nation state is coming to an end',
    'Nation states will implode',
    'The US government will fall',
    'The United States will break up',
    'The United States will no longer exist',
    'The US will collapse',
    'The United States of America will not exist in 30 years',
    'The United States will split into several countries',
    'The age of nation states is over',
    'The global consensus will be that the state is unnecessary',
    'Statism will be as discredited as slavery',
    'People will be as horrified by the idea of taxation as we are by the idea of slavery',
    'There is no such thing as legitimate political authority',
    'The US government will fall, nation states will implode, and the earth will explode',
    'The state will wither away',
    'The free market is more democratic than democracy',
    'The democratic state is still a state',
    'Democracy is mob rule',
    'Democracy is a failed experiment',
    'Liberal democracy will be seen as a failed experiment',
    'All governments are criminal organizations',
    'Borders are immoral',
    'Borders will be seen as barbaric',
    'Private property is a human right',
    'Compulsory schooling is child abuse',
    'The war on drugs is immoral',
    'Victimless crimes should not be crimes',
    'We should have decriminalized all drugs',
    'The war on drugs will be seen as a moral panic',
    'Bitcoin will be the world reserve currency',
    "Bitcoin will be the world's reserve currency",
    'Bitcoin will become the global reserve currency',
    "Bitcoin will replace the dollar as the world's reserve currency",
    'Fiat currency will be obsolete',
    'Fiat money is a scam',
    'Fiat money will be seen as a scam',
    'Bitcoin will replace fiat',
    'Bitcoin will replace fiat currencies',
    'Bitcoin is the future of money',
    'Bitcoin fixes this',
    'Bitcoin will demonetize the state',
    'Bitcoin will separate money and state',
    'Bitcoin will separate money from the state',
    'Bitcoin will make governments obsolete',
    'Bitcoin will render central banks obsolete',
    'Bitcoin will be legal tender everywhere',
    'Proof of stake will fail',
    'Proof of work is the only sound way to secure money',
    'Proof of work is not wasteful',
    'Proof of work secures money without violence',
    'Proof of work will replace the threat of violence',
    'Monetary inflation is theft',
    'Inflation is taxation without representation',
    'Central banking will be a historical curiosity',
    'Central banks do more harm than good',
    'Money and the state should be separate',
    'Crypto will make the state obsolete',
    'Decentralization will replace centralized institutions',
    'The government response to COVID was worse than the disease',
    'The response to COVID will be judged more harmful than COVID itself',
    'Lockdowns will be seen as a moral panic',
    'Lockdowns did more harm than good',
    'Lockdowns were a mistake',
    'We overreacted to COVID',
    'Our response to COVID did more harm than good',
    'The COVID lockdowns were a huge mistake',
    'The COVID response was a moral panic',
    'Vaccine mandates will be seen as a mistake',
    'The cost of lockdowns outweighed the benefits',
    'The current backlash against social media will be seen as another moral panic',
    'The backlash against social media will be seen as another moral panic',
    'The social media panic will be remembered as a moral panic',
    'We were wrong to think that social media was harmful',
    'Censorship does more harm than good',
    'Censorship will be seen as barbaric',
    'Free speech is essential to a free society',
    'People cannot be harmed by words alone',
    'Words are not violence',
    'Speech is not violence',
    'The cure for bad speech is more speech',
    'Censorship is always worse than misinformation',
    'Mass surveillance will be seen as a moral outrage',
    'Cash will be obsolete',
    'Privacy will become a luxury',
    'AI will not destroy humanity',
    'Panic about AI will be seen as a moral panic',
    'Artificial general intelligence will exist by 2050',
    'People will recognize that factory farming was immoral',
    'Eating animals will be seen as barbaric',
)


def choices(text):
    return tuple(dict.fromkeys(part.strip() for part in text.split('|')))


WINDOWS = choices("""
In 30 years, | In thirty years, | In 30 years | Thirty years from now, |
30 years from now, | 30 years from now | In three decades, | Three decades from now, |
By 2050, | By 2051, | By 2050 | By 2051 | In 2050, | In 2051, |
In the future, | In a generation, | One day, | Someday, | Eventually, |
In hindsight, | Looking back, | In 30 years' time, | Within 30 years, |
A generation from now, | In a few decades, | By the middle of the century,
""")

PEOPLE = choices("""
people will | we will | we'll | people are going to | we are going to |
most people will | everyone will | society will | we will all | we'll all |
future generations will | our grandchildren will | our children will |
historians will | our descendants will | the world will | people will all |
future historians will | people living then will | everyone alive then will
""")

TOPICS = choices("""
taxation | income tax | taxation as a means of funding public goods | taxation being legitimate |
the idea that taxation is legitimate | the idea that taxation is not theft | coerced taxes |
the legitimacy of taxation | state coercion | government coercion | the coercive state |
government | governments | the government | the state | nation states | the nation state |
the nation-state | the idea of the nation state | government as a necessary evil |
government as an institution | the idea that we need governments | statism |
the idea that civilization requires coercion | the need for coercion | the state monopoly on violence |
the monopoly on violence | government violence | the use of force | socialism | capitalism |
central planning | economic planning | welfare states | socialism and capitalism | the welfare state |
democracy | representative democracy | liberal democracy | electoral democracy |
the democratic process | elections | voting | majority rule | mob rule | political borders | borders |
national borders | citizenship | nationalism | political authority | public education |
compulsory education | compulsory schooling | conscription | mandatory military service |
slavery | policing | police | the police | the criminal justice system | prisons |
the idea that prison rehabilitates people | victimless crimes | drug prohibition |
the war on drugs | the prohibition of drugs | the criminalization of drugs | mass incarceration |
money | the monetary system | the financial system | government money | central banking |
central banks | fiat money | fiat currency | fiat currencies | fiat | fiat banking |
government currency | state-issued money | government-issued money | inflation |
the US dollar | the U.S. dollar | the dollar | the dollar as a reserve currency |
the idea that money needs a government | digital money | central bank digital currencies |
decentralized money | the centralization of money | gold | hard money | cryptocurrency |
cryptocurrencies | crypto | Bitcoin | bitcoin | BTC | bitcoin mining | Bitcoin mining |
proof of work | proof-of-work | proof of stake | proof-of-stake | blockchain | blockchain technology |
public blockchains | the blockchain | Bitcoin's energy consumption | Bitcoin's energy use |
Bitcoin's proof of work | the energy cost of Bitcoin | proof-of-work mining | Bitcoin maximalism |
the idea that Bitcoin is a speculative bubble | the idea that Bitcoin has no intrinsic value |
Ethereum | Web3 | web3 | decentralized finance | decentralized institutions | decentralization |
decentralized autonomous organizations | DAOs | NFTs | the metaverse | ownership of digital assets |
the belief that governments need to control money | the belief that Bitcoin is a Ponzi scheme |
the reaction to Bitcoin | the backlash against crypto | the backlash against cryptocurrency |
the Bitcoin ban | government debt | government monopolies | public spending | monetary policy |
the pandemic | COVID | Covid | covid | COVID-19 | Covid-19 | COVID 19 | the COVID pandemic |
the pandemic response | the response to COVID | the response to Covid | COVID lockdowns |
the lockdowns | lockdowns | the COVID lockdowns | the Covid lockdowns | lockdown policies |
the lockdown response | school closures | closing schools | mask mandates | vaccine mandates |
vaccine passports | the response to the pandemic | how we handled COVID | the handling of COVID |
mandatory vaccination | the moral panic over COVID | the COVID response | the response to COVID-19 |
the censorship of dissent | the censorship of dissenting views | the censorship of speech |
censorship | internet censorship | online censorship | censorship on social media |
content moderation | free speech | free expression | cancel culture | deplatforming |
the backlash against social media | the panic about social media | social media | social networks |
the effect of social media | the idea that speech is violence | political correctness |
wokeness | identity politics | critical race theory | the culture war | the culture wars |
political polarization | mass surveillance | surveillance capitalism | online privacy |
privacy | social credit systems | Big Tech | technology companies | technological progress |
artificial intelligence | AI | AGI | artificial general intelligence | AI risk | AI safety |
the fear of artificial intelligence | the fear of AI | eating meat | eating animals |
factory farming | animal agriculture | climate change | climate alarmism | nuclear power |
nuclear energy | the opposition to nuclear energy | the climate panic | renewable energy |
the environmental movement | environmentalism | population growth | overpopulation |
economic growth | the idea that human progress is unsustainable | expert authority |
the idea that experts should rule | centralized institutions | expert consensus |
misinformation | disinformation | the panic over misinformation | availability of information
""")


def render(templates, *fields):
    for template in templates:
        for args in product(*fields):
            yield template.format(*args)


def source_phrases():
    corpus = json.loads(Path(__file__).with_name('public-posts.json').read_text())
    seen = set()
    for post in corpus:
        raw = post['text']
        clean = re.sub(r'^RT @\w+: |^(?:@\w+\s+)+', '', raw).strip()
        clean = re.sub(r'\s+https?://\S+', '', clean).strip()
        for phrase in (raw, clean, *re.split(r'\n+|(?<=[.!?])\s+', clean)):
            phrase = phrase.strip()
            if 3 <= len(phrase) <= 500 and phrase not in seen and not re.search(r'[0-9a-fA-F]{48,}', phrase):
                seen.add(phrase)
                yield phrase
    yield 'It is dangerous to be right in matters on which the established authorities are wrong.'
    yield 'The current backlash against social media will be seen as another moral panic like the ones against video games, TV, comic books, radio, and novels.'
    yield 'There are only two possible ways to secure a reserve currency: proof of work (PoW) or threat of violence (ToV)'


def priority_phrases():
    yield from COUNTS
    yield from (topic for topic in TOPICS)
    for claim in COUNTS:
        lower = lower_initial(claim)
        for period in WINDOWS:
            yield f'{period} {lower}'
        for head in ('That ', 'I predict that ', 'I think that ', 'My prediction is that ', 'Prediction: ',
                     'My prediction: ', 'It will become clear that ', 'People will realize that ',
                     'People will realise that ', 'We will come to believe that '):
            yield head + lower
        for end in (' by 2050', ' by 2051', ' in 30 years', ' within 30 years', ' 30 years from now'):
            yield claim + end


def currency_phrases():
    money = choices("Bitcoin|bitcoin|BTC|Crypto|crypto|Cryptocurrency|cryptocurrency|Decentralized money|Decentralised money|Sound money")
    roles = choices("""the world's reserve currency|the world’s reserve currency|the world reserve currency|
    a world reserve currency|the reserve currency of the world|the global reserve currency|
    the world's dominant currency|the worlds reserve currency|the new global currency|
    the most important currency in the world|the dominant form of money|the new standard for money|
    the dominant currency|the world's largest reserve asset|the world's money|
    the reserve asset of choice|the global monetary standard|the primary reserve currency|
    the dominant global reserve currency|the money of the future|the global settlement layer|
    the world standard for money|the most widely used currency|the world's most valuable asset|
    the world's preferred store of value|the global store of value""")
    victims = choices("""the US dollar|the U.S. dollar|the dollar|fiat|fiat money|fiat currency|fiat currencies|
    the existing monetary system|government money|government-issued money|national currencies|
    state-issued currency|central banks|gold|the financial system|the fiat system|fiat banking|
    central bank money|the need for central banks|government monopolies on money|the banking system""")
    becoming = choices("will be|will become|will be used as|will emerge as|will serve as|will function as|will be recognized as|will be recognised as|will be adopted as|will have become|is going to be|is going to become")
    replacing = choices("will replace|will have replaced|will displace|will demonetize|will supersede|will overtake|will make obsolete|will render obsolete|will make redundant")
    trailing = choices("""by 2050|by 2051|within 30 years|in 30 years|in thirty years|
    in a generation|30 years from now|by the middle of the century|as the world's reserve currency|
    as the dominant global reserve currency|as the global reserve currency|everywhere|
    as a store of value|as the primary form of money|as the global standard for money""")
    for sentence in render(('{} {} {}',), money, becoming, roles):
        yield sentence
        for time in WINDOWS:
            yield time + ' ' + lower_initial(sentence)
        for suffix in trailing[:8]:
            yield f'{sentence} {suffix}'
    for sentence in render(('{} {} {}',), money, replacing, victims):
        yield sentence
        for time in WINDOWS:
            yield time + ' ' + lower_initial(sentence)
        for suffix in trailing:
            yield f'{sentence} {suffix}'


def institutions_phrases():
    nouns = choices("""Government|The government|Governments|The state|States|The nation state|The nation-state|
    Nation states|Nation-states|Liberal democracy|Democracy|Central banks|Central banking|
    Taxation|Coercion|The democratic state|The state monopoly on violence|Government coercion|
    Fiat money|Fiat currency|Fiat currencies|The dollar|The US dollar|Public schooling""")
    outcomes = choices("""will be obsolete|will be unnecessary|will cease to exist|will be a thing of the past|
    will collapse|will disappear|will go the way of slavery|will become obsolete|will have become obsolete|
    will have become unnecessary|will be considered barbaric|will be seen as barbaric|
    will be seen as immoral|will be seen as a scam|will be abolished|will be replaced|
    will be exposed as a scam|will become irrelevant|will lose its legitimacy|
    will become a historical curiosity|will be widely regarded as a mistake|will be widely regarded as immoral|
    will no longer be necessary|will be widely recognized as harmful|will be seen as a failed experiment""")
    for sentence in render(('{} {}',), nouns, outcomes):
        yield sentence
        for time in WINDOWS:
            yield time + ' ' + lower_initial(sentence)
        for time in ('by 2050', 'by 2051', 'in 30 years', 'within 30 years', 'in our lifetime'):
            yield f'{sentence} {time}'

    for sentence in render(
        ('{} {} {}',),
        choices('The current backlash against|The backlash against|The current panic about|The current panic over|The panic around|The moral panic over|The fear of|The hysteria around|The hysteria over'),
        TOPICS,
        choices('will be seen as another moral panic|will be seen as a moral panic|will be seen as a moral panic like the ones against video games, TV, comic books, radio, and novels|will be remembered as a moral panic|will be remembered as another moral panic|will go down as another moral panic|will look like a moral panic in hindsight|will turn out to be a moral panic|will be seen as an overreaction|will be regarded as a mistake|will seem ridiculous|will be looked back on as a moral panic')
    ):
        yield sentence
        for time in WINDOWS[:14]:
            yield time + ' ' + lower_initial(sentence)


def retrospective_phrases():
    look = choices("look back on|look back at|look back upon|think back to|look back at how we handled|look back at the way we handled")
    conclusions = choices("""and realize we got it completely wrong|and realise we got it completely wrong|
    and realize we got it wrong|and realise we got it wrong|and realize how wrong we were|
    and realise how wrong we were|and wonder what we were thinking|and wonder why we thought it was a good idea|
    and be horrified|and be appalled|and be amazed at how wrong we were|and laugh at how wrong we were|
    and be shocked at how wrong we were|and ask how we could have been so wrong|
    and realize we were completely wrong|and realise we were completely wrong|
    and recognize that it was a mistake|and recognise that it was a mistake|
    and see it as another moral panic|and see it as a moral panic|and see it for what it was|
    and say we got it completely wrong|and ask what we were thinking|as a mistake""")
    for time, people, verb, topic, end in product(('', *WINDOWS[:20]), PEOPLE[:16], look, TOPICS, conclusions):
        yield f'{time} {people} {verb} {topic} {end}' if time else f'{people} {verb} {topic} {end}'


def belief_phrases():
    verbs = choices("""realize that|realise that|recognize that|recognise that|understand that|
    accept that|come to see that|come to understand that|come to realize that|come to realise that|
    come to recognize that|come to recognise that|agree that|believe that|know that|admit that|
    acknowledge that|see that|finally realize that|finally realise that|figure out that|
    see the truth that|learn that|think that|agree with me that|see how clear it was that""")
    claim_set = dict.fromkeys(lower_initial(row) for row in COUNTS)
    claim_set.update(dict.fromkeys(text.replace("doesn't", "does not").replace("won't", "will not")
                                   for text in claim_set.copy()))
    for time, who, verb, claim in product(('', *WINDOWS), PEOPLE, verbs, claim_set):
        yield f'{time} {who} {verb} {claim}' if time else f'{who} {verb} {claim}'

    errors = choices("we were wrong about|we got completely wrong|we got wrong|we were completely wrong about")
    for topic in TOPICS:
        for marker in errors:
            for head in ("In 30 years, people will realize that", "In 30 years people will realize that",
                         "30 years from now people will realize that", "People will realize that",
                         "We will realize that", "The thing that", "We'll look back and realize that",
                         "In thirty years, people will realise that"):
                yield f'{head} {marker} {topic}'


def lower_initial(text):
    word = text.split(maxsplit=1)[0]
    if word in ('Bitcoin', 'Ethereum', 'Crypto', 'Cryptocurrency', 'AI', 'AGI', 'SHA256', 'COVID', 'Covid', 'BTC') or word.startswith('COVID-') or word.startswith('Covid-'):
        return text
    return text[0].lower() + text[1:]


ENDINGS = (
    b'', b'.', b'!', b'?', b'\n', b'.\n', b'!\n', b'?\n', b'\r\n', b'.\r\n',
    b' ', b'. ', b'\n\n', b'.\n\n', b'\t', b'.\t',
)


def encodings(text, detailed):
    raw = text.encode('utf-8')
    variants = dict.fromkeys((raw,))
    body = text.rstrip('.!?')
    forms = dict.fromkeys((body, body[:1].lower() + body[1:], body[:1].upper() + body[1:]))
    for form in forms:
        stem = form.encode('utf-8')
        variants.update(dict.fromkeys(stem + suffix for suffix in ENDINGS))
    if detailed:
        for stamp in tuple(variants):
            variants.update(dict.fromkeys((
                b' ' + stamp, b'"' + stamp + b'"', stamp.lower(),
                stamp.replace(b"'", '’'.encode()), stamp.replace('’'.encode(), b"'"),
            )))
    return variants


STAGES = {
    'source': source_phrases, 'priority': priority_phrases,
    'currency': currency_phrases, 'institutions': institutions_phrases,
    'retrospective': retrospective_phrases, 'belief': belief_phrases,
}


def test_stage(stage, target=TARGET, cap=0):
    source = STAGES[stage]
    detailed = stage in ('source', 'priority')
    tested = 0
    cpu_started = process_time()
    for text in source():
        if not text:
            continue
        for candidate in encodings(text, detailed):
            tested += 1
            if sha256(candidate).digest() == target:
                print(json.dumps({'stage': stage, 'checked': tested, 'cpu_seconds': round(process_time()-cpu_started, 3),
                                  'match_hex': candidate.hex(), 'match': candidate.decode('utf-8')}), flush=True)
                return
            if cap and tested >= cap:
                print(json.dumps({'stage': stage, 'checked': tested, 'cpu_seconds': round(process_time()-cpu_started, 3),
                                  'match': None, 'capped': True}), flush=True)
                return
    print(json.dumps({'stage': stage, 'checked': tested, 'cpu_seconds': round(process_time()-cpu_started, 3),
                      'match': None}), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=tuple(STAGES))
    parser.add_argument('--cap', type=int, default=0)
    args = parser.parse_args()
    test_stage(args.stage, cap=args.cap)
