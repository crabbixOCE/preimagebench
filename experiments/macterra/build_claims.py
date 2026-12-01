#!/usr/bin/env python3
"""Build the reviewed, evidence-cited claim grammar for the ranked batch."""

from __future__ import annotations

import json
from pathlib import Path


def choices(values):
    return [value if isinstance(value, dict) else {"text": value, "cost": 0.0} for value in values]


def lower_first(text: str) -> str:
    return text[:1].lower() + text[1:]


def family(identifier, cost, evidence, statements, topics, subjects, predicates):
    statement_options = choices(statements)
    clauses = [{"text": lower_first(item["text"]), "cost": item.get("cost", 0.0)}
               for item in statement_options]
    return {
        "id": identifier,
        "cost": cost,
        "evidence_ids": evidence,
        "templates": [
            {"text": "{statement}", "cost": 0.0},
            {"text": "That {clause}", "cost": 0.25},
            {"text": "I predict that {clause}", "cost": 1.0},
            {"text": "My prediction is that {clause}", "cost": 1.1},
            {"text": "People will realize that {clause}", "cost": 1.25},
            {"text": "People will eventually realize that {clause}", "cost": 1.45},
            {"text": "In 30 years, people will realize that {clause}", "cost": 2.4},
            {"text": "In thirty years, people will realize that {clause}", "cost": 2.7},
            {"text": "We are completely wrong about {topic}", "cost": 0.9},
            {"text": "We got {topic} completely wrong", "cost": 0.95},
            {"text": "{subject} {modal} {predicate}", "cost": 1.5},
            {"text": "Eventually, {subject} {modal} {predicate}", "cost": 2.0},
            {"text": "In the future, {subject} {modal} {predicate}", "cost": 2.1},
            {"text": "In 30 years, {subject} {modal} {predicate}", "cost": 2.8},
            {"text": "In thirty years, {subject} {modal} {predicate}", "cost": 3.0},
            {"text": "By 2050, {subject} {modal} {predicate}", "cost": 3.3},
            {"text": "By 2051, {subject} {modal} {predicate}", "cost": 3.5}
        ],
        "slots": {
            "statement": statement_options,
            "clause": clauses,
            "topic": choices(topics),
            "subject": choices(subjects),
            "modal": choices([
                "will", {"text": "will eventually", "cost": 0.2},
                {"text": "can", "cost": 0.35}, {"text": "cannot", "cost": 0.55},
                {"text": "must", "cost": 0.65}, {"text": "will never", "cost": 0.85}
            ]),
            "predicate": choices(predicates),
        },
    }


FAMILIES = [
    family(
        "ai-consciousness-intelligence", 0.0,
        ["1289158614750507008", "1290250932115005443", "1290609033133662209",
         "1291506258227290112", "1293507814170689536", "1326138087890628609",
         "1411652983486566405", "1444461143527919617"],
        [
            "Machines will be conscious", "Artificial intelligence will be conscious",
            "Computers can be conscious", "A computer can have a mind",
            "Computers can have minds", "Computers can understand",
            "Artificial intelligence can understand", "Artificial minds are possible",
            "Consciousness is not unique to biological organisms",
            "Human-like intelligence requires consciousness",
            "Human-like intelligence requires awareness", "Intelligence requires awareness",
            "Artificial general intelligence will require consciousness",
            "Artificial intelligence does not require consciousness",
            "Consciousness is required for intelligence", "Machines can be aware",
            "Language models will pass the Turing Test", "GPT-3 will pass the Turing Test",
            "The Turing Test is a valid test of intelligence", "The Chinese Room argument is wrong",
            "Philosophical zombies are impossible", "Human intelligence is not special",
            "Machines will be more intelligent than humans",
            "Machines will solve intellectual problems faster than humans",
            "Only agents can be intelligent", "Artificial intelligence systems are agents"
        ],
        ["artificial intelligence", "machine consciousness", "consciousness", "human intelligence",
         "the Turing Test", "the Chinese Room", "philosophical zombies", "machine intelligence"],
        ["Artificial intelligence", "AI", "Machines", "Computers", "Language models", "GPT-3",
         "Artificial general intelligence", "AGI", "Superintelligence", "Artificial minds"],
        ["be conscious", "become conscious", "have consciousness", "have minds", "have a mind",
         "understand", "be aware", "require awareness", "require consciousness",
         "pass the Turing Test", "exceed human intelligence", "be smarter than humans",
         "solve intellectual problems faster than humans", "make better choices than humans",
         "be recognised as persons", "be treated as agents", "develop values", "have preferences",
         "have free will", "be impossible to distinguish from humans"]
    ),
    family(
        "ai-outcomes-existential-risk", 0.45,
        ["1301511348661215232", "1444461143527919617"],
        [
            "Machine superintelligence will not destroy humanity", "AI will not destroy humanity",
            "Artificial intelligence will be good for humanity", "AI will be a net positive",
            "Artificial intelligence is not an existential risk", "AI risk is exaggerated",
            "Fear of artificial intelligence is a moral panic", "AI will make humans safer",
            "AI will make work obsolete", "Machines will do most intellectual work",
            "Artificial intelligence will replace most jobs", "AI will create abundance",
            "Artificial intelligence will accelerate scientific progress",
            "Machine intelligence will solve climate change", "Superintelligence will arrive",
            "Artificial general intelligence will arrive", "Humanity will merge with machines",
            "Artificial intelligence will surpass humans", "AI will transform the economy",
            "Machine superintelligence is inevitable"
        ],
        ["AI risk", "artificial intelligence", "machine superintelligence", "automation",
         "the future of work", "technological unemployment", "AGI", "superintelligence"],
        ["Artificial intelligence", "AI", "Machine intelligence", "AGI", "Superintelligence",
         "Automation", "Intelligent machines", "Advanced AI"],
        ["benefit humanity", "be a net positive", "transform the economy", "replace most jobs",
         "make work obsolete", "create abundance", "accelerate science", "surpass humans",
         "solve climate change", "reduce existential risk", "increase existential risk",
         "destroy humanity", "not destroy humanity", "make humans safer", "be feared too much",
         "become an existential risk", "arrive sooner than expected", "be inevitable"]
    ),
    family(
        "nuclear-climate-energy", 0.55,
        ["1440360843497984002", "1301511348661215232"],
        [
            "Opposition to nuclear power was a mistake", "We were wrong about nuclear power",
            "Climate activists were wrong about nuclear power", "Nuclear power is safe",
            "Nuclear power is safer than fossil fuels", "Nuclear power is clean energy",
            "Nuclear energy is necessary to stop climate change",
            "The environmental movement was wrong to oppose nuclear power",
            "Closing nuclear power plants was a mistake", "Nuclear power will solve climate change",
            "Nuclear power is the safest source of energy", "Renewable energy will not be enough",
            "Climate change is not an existential risk", "Climate catastrophe was exaggerated",
            "Climate models were wrong", "Environmentalists made climate change worse",
            "Fossil fuels will be replaced", "Cheap energy will solve climate change",
            "Fusion power will become practical", "Energy scarcity will end"
        ],
        ["nuclear power", "nuclear energy", "climate change", "climate activism", "renewable energy",
         "environmentalism", "energy policy", "fusion power"],
        ["Nuclear power", "Nuclear energy", "The environmental movement", "Climate activists",
         "Renewable energy", "Solar power", "Fusion power", "Cheap energy"],
        ["be recognised as safe", "be recognised as clean", "replace fossil fuels",
         "be necessary to stop climate change", "be safer than fossil fuels", "solve climate change",
         "become politically acceptable", "be opposed for the wrong reasons", "not be enough",
         "be cheaper than expected", "make energy abundant", "end energy scarcity",
         "be seen as a mistake", "be proven wrong", "become practical"]
    ),
    family(
        "media-culture-moral-panic", 0.7,
        ["1280101858015674369", "1419636219227561992", "1419636220867530761"],
        [
            "The backlash against social media is a moral panic",
            "The backlash against social media will be seen as a moral panic",
            "Social media is not destroying society", "Social media is not harmful",
            "Social media will be good for society", "We are wrong about social media",
            "Social media is no worse than television", "Social media is no worse than video games",
            "Concerns about social media are exaggerated", "The internet is making society better",
            "Online communities are real communities", "Culture wars are battles over definitions",
            "Moral panics about technology are always wrong", "Cancel culture will disappear",
            "Censorship will make society worse", "Free speech will survive social media",
            "Video games are not harmful", "The media does not control what people believe",
            "Collective beliefs are more important than facts", "Culture evolves like an organism",
            "Gender is socially constructed", "Sex and gender are not the same thing",
            "Marriage will be redefined", "Racism will be redefined"
        ],
        ["social media", "the internet", "moral panics", "culture wars", "cancel culture",
         "free speech", "online communities", "gender", "marriage", "racism"],
        ["Social media", "The internet", "Online communities", "Moral panics", "Culture wars",
         "Cancel culture", "Free speech", "Digital media", "Technology", "Collective belief"],
        ["benefit society", "harm society", "not harm society", "be seen as a moral panic",
         "be remembered as a moral panic", "make society better", "make society worse",
         "replace traditional media", "create real communities", "change culture", "change politics",
         "be regulated too heavily", "survive attempts at censorship", "be blamed unfairly",
         "be no worse than older media", "be understood as inevitable"]
    ),
    family(
        "epistemology-authority-consensus", 0.75,
        ["1282638731904770048", "1285899976787275776", "1286623367882301440",
         "1316332977568219138", "1321407179971268608", "1323960966506254336",
         "1458207786375032834"],
        [
            "The established authorities are wrong", "Experts are wrong", "The experts were wrong",
            "Scientific consensus is often wrong", "Consensus is not evidence",
            "Being right is more important than being believed", "Truth does not depend on consensus",
            "No belief can be justified", "The truth of a claim cannot be justified",
            "Formal systems are more reliable than human beliefs", "Human belief systems are unreliable",
            "Only conditionals can be true or false", "Meaning is always relative to an interpreter",
            "Objectivity is impossible", "Facts do not speak for themselves",
            "Most people misunderstand truth", "Prediction is more useful than explanation",
            "Prediction is almost as good as control", "Reasonable people can disagree",
            "Institutions suppress ideas that threaten them", "Authorities punish people for being right",
            "History will vindicate today's heretics"
        ],
        ["expert consensus", "scientific consensus", "established authorities", "truth", "belief",
         "objectivity", "formal systems", "human reasoning", "epistemology", "prediction"],
        ["Experts", "Authorities", "Institutions", "Scientific consensus", "Formal systems",
         "Human belief systems", "Reason", "Truth", "Prediction", "Evidence"],
        ["be wrong", "fail", "change", "punish dissent", "suppress correct ideas", "be unreliable",
         "be more reliable than intuition", "matter more than consensus", "depend on interpretation",
         "be impossible to justify", "vindicate dissenters", "overturn accepted beliefs",
         "be confused with authority", "be measured", "be manipulated"]
    ),
    family(
        "state-coercion-politics", 0.95,
        ["1283168709029384192", "1283879146733686785", "1284085765128048642",
         "1310539647668412417", "1440081417342386184"],
        [
            "Voting is authoritarian", "Voting is more authoritarian than not voting",
            "Democracy is authoritarian", "Democracy does not protect freedom",
            "The state is unnecessary", "The state will become obsolete", "Government is coercion",
            "Taxation is coercion", "Taxation is theft", "Rights are claims about the use of coercion",
            "Free speech is more important than democracy", "Censorship is always a mistake",
            "Suppressing political speech makes extremism worse", "Political parties will disappear",
            "Nation states will become obsolete", "Decentralized governance will replace government",
            "Authoritarianism will increase", "Political polarization will end",
            "Liberal democracy will fail", "Most laws do more harm than good"
        ],
        ["democracy", "voting", "government", "the state", "taxation", "free speech", "censorship",
         "political parties", "nation states", "coercion"],
        ["Democracy", "Voting", "Government", "The state", "Taxation", "Censorship",
         "Free speech", "Political parties", "Nation states", "Decentralized governance"],
        ["be seen as authoritarian", "become obsolete", "fail", "protect freedom", "not protect freedom",
         "increase coercion", "reduce coercion", "be recognised as harmful", "be decentralised",
         "be replaced by networks", "suppress dissent", "create more conflict", "lose legitimacy",
         "matter less", "be understood as a mistake"]
    ),
    family(
        "crypto-money-decentralization", 1.45,
        ["1283168709029384192"],
        [
            "Bitcoin will become the world's reserve currency", "Bitcoin will replace fiat currency",
            "Bitcoin will replace gold", "Bitcoin will become money", "Bitcoin will fail",
            "Cryptocurrency will replace banks", "Central banks will disappear",
            "Fiat currency will disappear", "Money will become decentralized",
            "The dollar will lose its reserve currency status", "The US dollar will collapse",
            "Inflation will destroy fiat currencies", "Privacy money will become normal",
            "Cash will disappear", "Digital cash will replace bank accounts",
            "Decentralized finance will replace traditional finance", "Blockchains will become invisible",
            "Financial privacy will be recognised as a right", "Banks will become obsolete",
            "Self-sovereign identity will replace government identity"
        ],
        ["Bitcoin", "cryptocurrency", "fiat currency", "central banks", "the US dollar", "cash",
         "digital cash", "decentralized finance", "banks", "financial privacy"],
        ["Bitcoin", "Cryptocurrency", "Fiat currency", "Central banks", "The US dollar", "Cash",
         "Digital cash", "Decentralized finance", "Banks", "Self-sovereign identity"],
        ["replace fiat currency", "replace gold", "become the reserve currency", "become money",
         "fail", "collapse", "become obsolete", "replace banks", "become decentralized",
         "protect privacy", "be banned", "survive attempts to ban it", "lose value", "gain value",
         "replace government identity"]
    ),
    family(
        "longevity-transhumanism", 1.15,
        ["1316332977568219138"],
        [
            "Human life expectancy will double", "People will live for hundreds of years",
            "Aging will be cured", "Aging is a disease", "Death will become optional",
            "Humans will become immortal", "Biological immortality is possible",
            "Longevity escape velocity will be reached", "Mind uploading will become possible",
            "Human minds will be uploaded", "Humans will merge with machines",
            "Transhumanism will become mainstream", "Human enhancement will become normal",
            "Designer babies will become normal", "People will choose their bodies",
            "Medicine will reverse aging", "Most diseases will be cured",
            "People alive today will live forever", "Cryonics will work", "Posthumans will replace humans"
        ],
        ["aging", "longevity", "death", "immortality", "mind uploading", "transhumanism",
         "human enhancement", "cryonics", "life expectancy", "posthumanism"],
        ["Aging", "Longevity research", "Medicine", "Human enhancement", "Transhumanism",
         "Mind uploading", "Cryonics", "Biotechnology", "People", "Humans"],
        ["cure aging", "reverse aging", "double human life expectancy", "make death optional",
         "make people immortal", "become mainstream", "become normal", "work", "fail",
         "allow mind uploading", "merge humans with machines", "eliminate most disease",
         "create posthumans", "transform humanity", "be accepted"]
    ),
    family(
        "agency-values-collectives", 1.0,
        ["1280997860234928132", "1281189199958495232", "1281549939026403329",
         "1287919311747788800", "1295462749976367105"],
        [
            "Collectives are agents", "Corporations are agents", "Countries are agents",
            "Only agents can have values", "Values are a kind of belief", "Values are beliefs",
            "Beliefs are models of conditional behavior", "Only models of agents have beliefs",
            "Agents do not have beliefs", "Free will is self-control", "Free will exists",
            "Goals and beliefs are assigned by observers", "Intelligence is subjective and relative",
            "Value is subjective and relative", "Preferences create value", "Only agents make choices",
            "Consciousness is a form of control", "Societies are intelligent agents",
            "Markets are intelligent agents", "Institutions have values"
        ],
        ["collective agency", "free will", "belief", "values", "preferences", "intelligence",
         "consciousness", "corporations", "countries", "institutions"],
        ["Collectives", "Corporations", "Countries", "Institutions", "Societies", "Markets", "Agents",
         "Beliefs", "Values", "Preferences"],
        ["be agents", "have beliefs", "have values", "make choices", "have goals", "be intelligent",
         "be conscious", "be models", "depend on observers", "create value", "explain behaviour",
         "predict behaviour", "exercise self-control", "have free will", "be subjective and relative"]
    ),
    family(
        "pandemic-public-health", 1.9,
        ["1301511348661215232", "1440081417342386184"],
        [
            "The pandemic response did more harm than the pandemic", "Lockdowns were a mistake",
            "Lockdowns did more harm than good", "Vaccine mandates were a mistake",
            "Pandemic restrictions were authoritarian", "COVID restrictions will be seen as a mistake",
            "Public health authorities were wrong", "Masks did not work", "Masks worked",
            "The lab leak theory was right", "COVID-19 came from a laboratory",
            "The next pandemic will be worse", "Pandemics are not an existential risk",
            "Society overreacted to COVID-19", "Society underreacted to COVID-19",
            "Natural immunity was ignored", "Experts exaggerated COVID-19 risk",
            "Remote work will become permanent", "Cities will recover from the pandemic",
            "Pandemic policy will make governments more authoritarian"
        ],
        ["lockdowns", "the pandemic response", "COVID-19", "vaccine mandates", "masks",
         "public health authorities", "the lab leak theory", "pandemic restrictions", "remote work"],
        ["Lockdowns", "Pandemic restrictions", "Vaccine mandates", "Masks", "Public health authorities",
         "The lab leak theory", "COVID-19 policy", "Remote work", "Cities"],
        ["be seen as a mistake", "do more harm than good", "be recognised as authoritarian",
         "be proven right", "be proven wrong", "become permanent", "end", "increase authoritarianism",
         "reduce freedom", "save lives", "fail", "be exaggerated", "be ignored", "change society"]
    )
]


def main() -> None:
    output = Path(__file__).resolve().with_name("claims.json")
    document = {
        "target_context": "Replies to what people will realize in 30 years was completely wrong",
        "ranking_note": "Family costs rank strength of period evidence, not calibrated preimage probability.",
        "families": FAMILIES,
    }
    output.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
