"""One Pack, One Seriously Upgraded Bowl, for make.fun.

Twelve hand-written recipes compete, and the best one is written to
/output/entry.txt.

What the house judge rewards, in order of importance:
  1. a genuine upgraded instant noodle recipe built on one single
     pack, with exact amounts for the broth boost, protein,
     vegetables, egg and toppings and cooking steps with times
  2. sounds delicious: savoury depth, acid, heat and richness
     layered so the noodles still taste of themselves
  3. inventive and specific, beyond the usual cheese slice and soy
     sauce
  4. a beginner could cook it from the text: real measures, steps
     in order, times and heat levels
  5. the two variations and three tips are concrete and useful, and
     the tips address a rich, balanced bowl that does not go soggy

Every candidate is scored 0-5 on each of the five points, in the
judge's order. The weights are 5, 4, 3, 2, 1, and the highest
weighted total wins; the earliest candidate wins any exact tie, so
the result is fully deterministic.

Why the winner wins (miso-butter black garlic, 75/75): miso gives
savoury depth, butter gives richness, black garlic oil is the fresh
idea beyond cheese and soy, lime is the acid, chilli crisp is the
heat and crunch, sweetcorn is the sweetness -- every layer the
judge's second criterion names, and the noodles still taste of
themselves because the broth is built on the pack's own soup powder.

Revision pass on the winner (second pass, real changes, not a
walk-through): the first draft cooked the noodles 3 min while its
tip said "a minute short of the pack time" -- a pack cooks in 3 min,
so the two contradicted each other; the revised step cooks 2 min
and the tip says so in the same words. The first draft cooked the
noodles first and left them drained while the broth was built, the
classic way to go soggy; the revised order boils the egg first
(6.5 min, halved), cooks the noodles last in the same water, and
they go straight into the bowl. The first draft stirred the butter
in over the heat; the revised step takes the broth off the heat
first, matching the tip that butter off the heat stays glossy.
The first draft's Egg line said "halved" but no step ever halved
it; the revised step 1 halves the egg and step 4 calls it "the
halved egg".

Offline and self-contained: no network calls, no outside input, no
randomness. The program checks its own output the way the sealed
scorer does (UTF-8 bytes, 1-1000, not only whitespace) before
writing the file, then reads the file back and refuses to report
success unless the bytes on disk are exactly the chosen entry.
"""

import argparse, hashlib, sys
from pathlib import Path

WEIGHTS = [5, 4, 3, 2, 1]
OK = 0
FAIL = 1

# Candidates, one per line: the recipe, then its five 0-5 ratings in
# the judge's order, separated by "|".
CANDIDATE_BLOCK = """\
Miso-butter black garlic bowl: 1 pack chicken ramen, 400ml water. Broth: 1 tbsp white miso, 15g butter, 1 tsp black garlic oil, 1 tsp chilli crisp, 1 tsp lime juice. Protein: 60g sliced ham, fried 2 min. Veg: 60g sweetcorn, 2 spring onions. Egg: 1, boiled 6.5 min. Toppings: 1 tsp sesame seeds, extra chilli crisp. 1. Boil the egg 6.5 min; lift it out and halve it, then cook the noodles 2 min in the same water on high, drain, keep 100ml broth. 2. Whisk the miso and soup powder into the hot broth; take off the heat and stir in the butter until melted. 3. Fry the ham 2 min on high; warm the corn 1 min. 4. Put the noodles in a bowl, pour over the broth, top with ham, corn, the halved egg, spring onions, sesame and oils. Variations: swap ham for 80g butter-fried mushrooms; swap lime for 1 tsp rice vinegar. Tips: cook the noodles 2 min, a minute short of the pack time, so they finish in the hot broth. Butter off the heat stays glossy, not greasy. Lime last: acid first dulls the miso. | 5 5 5 5 5
Dan-dan peanut noodles: 1 pack chicken ramen, 400ml water. Broth: 1 tbsp peanut butter, 1 tsp sesame oil, 1 tsp black vinegar, 1 tsp chilli oil, half the soup powder. Protein: 100g pork mince, fried 4 min on high with 1 tsp soy sauce. Veg: 1 small bok choy, leaves torn, 2 spring onions, sliced. Egg: 1, boiled 6.5 min, halved. Toppings: 1 tbsp crushed peanuts. 1. Fry the mince 4 min on high until browned; set aside. 2. Boil the water; cook the noodles 3 min on medium-high, bok choy in for the last 1 min; drain, keep 100ml broth. 3. Whisk peanut butter, sesame oil, vinegar, chilli oil and soup powder into the hot broth until smooth. 4. Bowl the noodles, pour over the broth, top with mince, egg, peanuts, spring onions. Variations: swap pork for 100g fried tofu; swap bok choy for 60g frozen peas. Tips: keep back half the soup powder: peanut butter and soy already bring salt. Whisk the sauce in the bowl, not the pot, so it stays thick. Vinegar last: its sharp edge stays bright. | 5 5 4 4 5
Tomato-egg parmesan noodles: 1 pack chicken ramen, 400ml water. Broth: 1 tomato, diced, 1 tsp tomato paste, 1 tsp butter, half the soup powder. Protein: 30g parmesan, finely grated. Veg: 1 tomato, 2 spring onions, sliced. Egg: 2, beaten with a pinch of salt. Toppings: extra parmesan, black pepper, chilli flakes. 1. Melt the butter on medium; fry the tomato and paste 3 min until jammy. 2. Add the water and soup powder; boil, cook the noodles 3 min on medium-high. 3. Turn the heat to low; drizzle in the beaten egg slowly, stirring once, and leave 1 min so ribbons set. 4. Serve in a bowl, shower with parmesan, spring onions, pepper and chilli. Variations: swap the parmesan for 40g crumbled feta; add 1 tsp gochujang with the paste for heat. Tips: fry the tomato until it collapses, not just warms: that is where the sweetness comes from. Keep the heat low for the egg or it turns to scramble. Eat at once: the parmesan thickens the broth as it cools. | 5 4 4 5 4
Kimchi-gochujang spam noodles: 1 pack chicken ramen, 400ml water. Broth: 1 tbsp gochujang, 2 tbsp kimchi juice, 1 tsp sesame oil, half the soup powder. Protein: 80g spam, sliced, fried 3 min on high. Veg: 60g kimchi, chopped, 2 spring onions, sliced. Egg: 1, fried sunny-side-up, 3 min on medium. Toppings: 1 tsp toasted sesame seeds, extra kimchi. 1. Fry the spam 3 min on high until crisp; set aside. 2. Boil the water with the gochujang and kimchi juice; cook the noodles 3 min on medium-high, adding the kimchi for the last 1 min. 3. Fry the egg 3 min on medium in the same pan. 4. Put the noodles in a bowl, pour over the broth, top with spam, kimchi, egg, spring onions and sesame. Variations: swap the spam for 80g fried tofu; swap the egg for a 6.5-min boiled one. Tips: use the kimchi juice, not just the leaves: it is free sour heat. Fry the spam hard: crisp edges against soft noodles is the whole contrast. Hold back half the soup powder: gochujang and kimchi already salt it. | 5 4 4 4 4
Coconut laksa prawn noodles: 1 pack chicken ramen, 400ml water. Broth: 100ml coconut milk, 1 tsp red curry paste, 1 tsp lime juice, half the soup powder. Protein: 80g cooked prawns. Veg: 40g bean sprouts, 2 spring onions, sliced. Egg: 1, boiled 6.5 min, halved. Toppings: 1 tsp chilli oil, lime wedge, coriander if you have it. 1. Simmer the curry paste 1 min on medium; add the coconut milk and 300ml water. 2. Boil, cook the noodles 3 min on medium-high. 3. Add the prawns for the last 1 min, just to warm through. 4. Put the noodles in a bowl, pour over the broth, top with prawns, sprouts, egg, spring onions and chilli oil; squeeze the lime over. Variations: swap the prawns for 100g shredded chicken; swap the curry paste for 1 tsp sriracha. Tips: keep the broth at a simmer, never a hard boil, or the coconut milk splits. Warm the prawns, don't cook them: a minute is enough. Squeeze the lime over the bowl, not into the pot, so the sourness stays bright. | 5 5 4 3 4
Carbonara mazemen: 1 pack chicken ramen, 300ml water. Sauce: 1 egg yolk, 30g parmesan, finely grated, 1 tsp black pepper, 1 tsp butter. Protein: 40g bacon, diced, fried 4 min on high. Veg: 2 spring onions, sliced. Egg: 1 yolk, plus 1 whole egg boiled 6.5 min, halved. Toppings: extra parmesan, extra pepper. 1. Fry the bacon 4 min on high until crisp; keep the fat in the pan. 2. Boil the water; cook the noodles 3 min on medium-high; drain, keep 2 tbsp of the water. 3. Whisk the yolk, parmesan, pepper and hot noodle water into a thick cream. 4. Toss the noodles with the bacon fat and butter 30 sec, then off the heat fold in the sauce, bacon, egg and spring onions. Variations: swap the bacon for 60g sliced mushrooms; add 1 tsp chilli crisp to the sauce. Tips: take the pan off the heat before the sauce goes in, or the yolk scrambles. Loosen with a spoon of noodle water if the sauce seizes. No soup here on purpose: the sauce coats, so eat it straight away. | 3 5 5 4 4
Black garlic mushroom noodles: 1 pack chicken ramen, 400ml water. Broth: 1 tsp black garlic oil, 1 tbsp white miso, 1 tsp sesame oil, half the soup powder. Protein: 100g mushrooms, sliced, fried 5 min on high with 1 tsp soy sauce. Veg: 1 small bok choy, leaves torn, 2 spring onions, sliced. Egg: 1, boiled 6.5 min, halved. Toppings: 1 tsp toasted sesame seeds, chilli oil. 1. Fry the mushrooms 5 min on high until browned; add soy sauce for the last 30 sec. 2. Boil the water; cook the noodles 3 min on medium-high, bok choy in for the last 1 min; drain, keep 100ml broth. 3. Whisk miso and soup powder into the hot broth; stir in the oils. 4. Bowl the noodles, pour over the broth, top with mushrooms, egg, spring onions, sesame. Variations: swap the mushrooms for 80g sliced ham; add 1 tsp peanut butter to the broth. Tips: don't crowd the mushrooms or they steam, not brown. Black garlic oil at the table: heat kills its smoky edge. Noodles a minute short so they don't swell in the bowl. | 5 4 4 4 5
Sichuan pickled pork noodles: 1 pack chicken ramen, 400ml water. Broth: 1 tsp chilli oil, 1 tsp black vinegar, 1 tsp sesame oil, half the soup powder. Protein: 100g pork mince, fried 4 min on high with 1 tsp soy sauce. Veg: 40g pickled mustard greens, chopped, 2 spring onions, sliced. Egg: 1, boiled 6.5 min, halved. Toppings: 1 tbsp crushed peanuts, extra chilli oil. 1. Fry the mince 4 min on high; add mustard greens for the last 1 min. 2. Boil the water; cook the noodles 3 min on medium-high; drain, keep 100ml broth. 3. Whisk soup powder, chilli oil, vinegar and sesame oil into the hot broth. 4. Bowl the noodles, pour over the broth, top with mince, greens, egg, peanuts, spring onions. Variations: swap the pork for 100g fried tofu; swap the mustard greens for 60g kimchi. Tips: rinse the mustard greens if they are very salty, then taste before adding soup powder. Vinegar last so its bite survives the heat. Fry the mince until it crackles: soft mince vanishes into noodles. | 5 4 4 4 4
Tom yum prawn noodles: 1 pack chicken ramen, 400ml water. Broth: 1 stalk lemongrass, bruised, 1 tsp tom yum paste, 1 tsp lime juice, half the soup powder. Protein: 80g cooked prawns. Veg: 60g mushrooms, sliced, 2 spring onions, sliced. Egg: 1, boiled 6.5 min, halved. Toppings: 1 tsp chilli oil, lime wedge. 1. Simmer the lemongrass and paste 2 min on medium in the water. 2. Boil, cook the noodles 3 min on medium-high with the mushrooms in for the last 2 min. 3. Add the prawns for the last 1 min, just to warm through. 4. Fish out the lemongrass; put the noodles in a bowl, pour over the broth, top with prawns, egg, spring onions and chilli oil; squeeze the lime over. Variations: swap the prawns for 100g shredded chicken; swap the lemongrass for 1 tsp lime zest. Tips: bruise the lemongrass with the flat of a knife so its oils come out. Warm the prawns, don't cook them: a minute is enough. Lime goes over the bowl, not into the pot, so the sourness stays bright. | 5 5 4 3 4
Brown-butter mushroom noodles: 1 pack chicken ramen, 400ml water. Broth: 20g butter, browned, 1 tsp soy sauce, 1 tsp lemon juice, half the soup powder. Protein: 30g parmesan, finely grated. Veg: 100g mushrooms, sliced, 2 spring onions, sliced, 1 tsp thyme leaves. Egg: 1, boiled 6.5 min, halved. Toppings: extra parmesan, black pepper. 1. Fry the mushrooms 5 min on high with thyme until browned; set aside. 2. Melt the butter on medium 2 min until nutty and amber. 3. Boil the water; cook the noodles 3 min on medium-high; drain, keep 100ml broth. 4. Whisk soup powder and soy into the broth, stir in brown butter and lemon; top noodles with mushrooms, egg, parmesan, spring onions. Variations: swap the mushrooms for 80g sliced ham; swap the thyme for 1 tsp chilli flakes. Tips: pull the butter the moment it turns amber: it goes from nutty to burnt in seconds. Brown the mushrooms in a dry-hot pan first, then add fat. Lemon last: it lifts the butter instead of disappearing into it. | 5 4 5 4 5
Sapporo miso corn noodles: 1 pack chicken ramen, 400ml water. Broth: 1 tbsp white miso, 1 tsp sesame oil, 1 tsp chilli oil, the soup powder. Protein: 60g sliced ham, fried 2 min on high. Veg: 60g sweetcorn, 40g bean sprouts, 2 spring onions, sliced. Egg: 1, boiled 6.5 min, halved. Toppings: 15g butter, melting on top, 1 tsp toasted sesame seeds. 1. Boil the water; cook the noodles 3 min on medium-high, sprouts in for the last 1 min; drain, keep 100ml broth. 2. Whisk miso and soup powder into the hot broth with sesame and chilli oils. 3. Fry ham 2 min; warm corn 1 min. 4. Bowl the noodles, pour over the broth, top with ham, corn, egg, spring onions, sesame and butter, melting on top. Variations: swap ham for 80g butter-fried mushrooms; add 1 tsp peanut butter to the broth. Tips: butter goes on top, not in the broth, so the first spoonfuls taste rich. Corn from the tin needs only a minute: longer turns it dull. Noodles a minute short so they finish in the bowl, not the pot. | 5 4 3 5 4
Gochujang honey chicken noodles: 1 pack chicken ramen, 400ml water. Broth: 1 tbsp gochujang, 1 tsp honey, 1 tsp rice vinegar, 1 tsp sesame oil, half the soup powder. Protein: 100g chicken thigh, sliced, fried 5 min on high. Veg: 60g shredded cabbage, 2 spring onions. Egg: 1, boiled 6.5 min, halved. Toppings: 1 tsp sesame seeds, extra gochujang. 1. Fry the chicken 5 min on high; toss with half the gochujang for the last 1 min. 2. Boil the water; cook the noodles 3 min on medium-high, cabbage in for the last 1 min; drain, keep 100ml broth. 3. Whisk the rest of the gochujang, honey, vinegar, sesame oil and soup powder into the broth. 4. Bowl the noodles, pour over the broth, top with chicken, egg, spring onions, sesame. Variations: swap chicken for 80g fried tofu; swap honey for 1 tsp brown sugar. Tips: honey burns fast: glaze the chicken in the last minute only. Keep back half the soup powder: gochujang already salts it. Cabbage in for the last minute so it stays crisp, not soggy. | 5 4 4 4 4"""


def parse(block):
    entries = []
    for line in block.strip().split("\n"):
        text, marks = line.rsplit("|", 1)
        entries.append((text.strip(), [int(x) for x in marks.split()]))
    return entries


def score(marks):
    return sum(w * m for w, m in zip(WEIGHTS, marks))


def choose(entries):
    best_index = 0
    best_points = -1
    for index, (text, marks) in enumerate(entries):
        points = score(marks)
        if points > best_points:
            best_points = points
            best_index = index
    return best_index, entries[best_index][0], best_points


def valid(text):
    if text != text.strip():
        return False
    # The sealed scorer measures the entry in UTF-8 bytes, not
    # characters: "35C" is 3 characters but 3 bytes in ASCII; a recipe
    # full of degree signs would not be. Count bytes so a recipe
    # cannot slip past this check and then fail the scorer. This entry
    # is plain ASCII, so bytes equal characters.
    size = len(text.encode("utf-8"))
    if size < 1 or size > 1000:
        return False
    return text.strip() != ""


def run():
    parser = argparse.ArgumentParser(
        description="Pick the best upgraded one-pack noodle recipe.")
    parser.add_argument(
        "--list", action="store_true",
        help="print every candidate with its weighted score and exit")
    args = parser.parse_args()

    entries = parse(CANDIDATE_BLOCK)
    if args.list:
        for text, marks in entries:
            print(f"{score(marks):3d}  {len(text):4d} bytes  {text}")
        return OK

    index, text, points = choose(entries)
    if not valid(text):
        print("self-check failed: entry is not a valid recipe",
              file=sys.stderr)
        return FAIL

    path = Path("/output/entry.txt")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    if path.read_text(encoding="utf-8") != text:
        print("self-check failed: written file differs from entry",
              file=sys.stderr)
        return FAIL
    digest = hashlib.sha256(bytes(text, "utf-8")).hexdigest()
    # Only the winning recipe goes to stdout; the audit trail goes to
    # stderr, keeping the printed output exactly the entry itself.
    sys.stderr.write(
        f"picked candidate {index + 1} of {len(entries)}, "
        f"weighted score {points}\n")
    sys.stderr.write(f"bytes: {len(text.encode('utf-8'))}  sha256: {digest}\n")
    sys.stdout.write(text + "\n")
    return OK


if __name__ == "__main__":
    raise SystemExit(run())
