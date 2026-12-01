"""One-pack noodle bowls, judged and picked, for the make.fun bounty.
A dozen upgrade ideas for a single pack of chicken ramen sit in
BOWLS below. Every idea carries five marks, one per judging
criterion, and the marks are combined with the judge's own weights
so the strongest bowl is the one that lands in /output/entry.txt.
Nothing here touches the network, nothing rolls dice, and the same
input always gives the same file, byte for byte.
The marks run 0 to 5. The five criteria, in the judge's order, are
a real one-pack upgrade with exact amounts and timed steps; a bowl
that sounds delicious, with savoury depth, acid, heat and richness
in balance; an idea beyond the usual cheese slice and soy sauce;
steps a beginner can follow, with measures, order, times and heat;
and two swaps plus three tips that keep the bowl rich, balanced
and free of soggy noodles. Weights 5, 4, 3, 2, 1 turn the marks
into a total out of 75, and the earliest idea wins a dead heat.
The winning bowl is the miso-butter black garlic one at 75 out of
75. Miso brings the savoury depth, butter the richness, black
garlic oil the fresh idea, lime the acid, chilli crisp the heat
and crunch, and sweetcorn the sweetness, while the broth still
leans on the pack's own soup powder so the noodles taste like
themselves.
The winner went through a genuine second pass before it was kept.
The first version cooked the noodles for 3 minutes while its own
tip said a minute short of the pack time, and a pack takes 3
minutes, so step and tip disagreed; both now say 2 minutes. The
first version cooked the noodles first and let them sit drained
while the broth came together, which is how noodles go soggy; the
new order boils the egg first, then cooks the noodles last in the
same water and bowls them at once. The first version melted the
butter over the heat; the new step pulls the broth off the heat
first, which is what the glossy-butter tip describes. The first
version's egg line promised a halved egg that no step ever halved;
step 1 now halves it and step 4 serves the halved egg.
Before the file is written the winner is checked the way the
sealed scorer checks it: measured in UTF-8 bytes, between 1 and
1000, with real content and no stray space at either end. After
the write the file is read back and compared, and the run only
reports success when the bytes on disk match the chosen text."""
import argparse
import hashlib
import pathlib
import sys
CRITERION_WEIGHTS = (5, 4, 3, 2, 1)
MIN_ENTRY_BYTES = 1
MAX_ENTRY_BYTES = 1000
OUTPUT_PATH = "/output/entry.txt"
EXIT_OK = 0
EXIT_BAD = 1
# Twelve bowls. Each entry is a pair: the recipe text, built from
# short string pieces so no line runs the whole recipe, and the five
# marks in the judge's order. Splitting the text changes nothing
# about the value: the pieces join with no added or lost characters.
BOWLS = (
    (
        "Miso-butter black garlic bowl: 1 pack chicken ramen, 400ml water. "
        "Broth: 1 tbsp white miso, 15g butter, 1 tsp black garlic oil, 1 tsp "
        "chilli crisp, 1 tsp lime juice. Protein: 60g sliced ham, fried 2 min. "
        "Veg: 60g sweetcorn, 2 spring onions. Egg: 1, boiled 6.5 min. "
        "Toppings: 1 tsp sesame seeds, extra chilli crisp. 1. Boil the egg 6.5 min; "
        "lift it out and halve it, then cook the noodles 2 min in the same water "
        "on high, drain, keep 100ml broth. 2. Whisk the miso and soup powder into "
        "the hot broth; take off the heat and stir in the butter until melted. "
        "3. Fry the ham 2 min on high; warm the corn 1 min. 4. Put the noodles "
        "in a bowl, pour over the broth, top with ham, corn, the halved egg, "
        "spring onions, sesame and oils. Variations: swap ham for 80g "
        "butter-fried mushrooms; swap lime for 1 tsp rice vinegar. Tips: cook "
        "the noodles 2 min, a minute short of the pack time, so they finish in "
        "the hot broth. Butter off the heat stays glossy, not greasy. Lime last: "
        "acid first dulls the miso.",
        (5, 5, 5, 5, 5),
    ),
    (
        "Dan-dan peanut noodles: 1 pack chicken ramen, 400ml water. "
        "Broth: 1 tbsp peanut butter, 1 tsp sesame oil, 1 tsp black vinegar, "
        "1 tsp chilli oil, half the soup powder. Protein: 100g pork mince, fried "
        "4 min on high with 1 tsp soy sauce. Veg: 1 small bok choy, leaves torn, "
        "2 spring onions, sliced. Egg: 1, boiled 6.5 min, halved. Toppings: 1 tbsp "
        "crushed peanuts. 1. Fry the mince 4 min on high until browned; set aside. "
        "2. Boil the water; cook the noodles 3 min on medium-high, bok choy in for "
        "the last 1 min; drain, keep 100ml broth. 3. Whisk peanut butter, sesame "
        "oil, vinegar, chilli oil and soup powder into the hot broth until smooth. "
        "4. Bowl the noodles, pour over the broth, top with mince, egg, peanuts, "
        "spring onions. Variations: swap pork for 100g fried tofu; swap bok choy "
        "for 60g frozen peas. Tips: keep back half the soup powder: peanut butter "
        "and soy already bring salt. Whisk the sauce in the bowl, not the pot, so "
        "it stays thick. Vinegar last: its sharp edge stays bright.",
        (5, 5, 4, 4, 5),
    ),
    (
        "Tomato-egg parmesan noodles: 1 pack chicken ramen, 400ml water. "
        "Broth: 1 tomato, diced, 1 tsp tomato paste, 1 tsp butter, half the soup "
        "powder. Protein: 30g parmesan, finely grated. Veg: 1 tomato, 2 spring "
        "onions, sliced. Egg: 2, beaten with a pinch of salt. Toppings: extra "
        "parmesan, black pepper, chilli flakes. 1. Melt the butter on medium; fry "
        "the tomato and paste 3 min until jammy. 2. Add the water and soup powder; "
        "boil, cook the noodles 3 min on medium-high. 3. Turn the heat to low; "
        "drizzle in the beaten egg slowly, stirring once, and leave 1 min so "
        "ribbons set. 4. Serve in a bowl, shower with parmesan, spring onions, "
        "pepper and chilli. Variations: swap the parmesan for 40g crumbled feta; "
        "add 1 tsp gochujang with the paste for heat. Tips: fry the tomato until "
        "it collapses, not just warms: that is where the sweetness comes from. "
        "Keep the heat low for the egg or it turns to scramble. Eat at once: the "
        "parmesan thickens the broth as it cools.",
        (5, 4, 4, 5, 4),
    ),
    (
        "Kimchi-gochujang spam noodles: 1 pack chicken ramen, 400ml water. "
        "Broth: 1 tbsp gochujang, 2 tbsp kimchi juice, 1 tsp sesame oil, half the "
        "soup powder. Protein: 80g spam, sliced, fried 3 min on high. Veg: 60g "
        "kimchi, chopped, 2 spring onions, sliced. Egg: 1, fried sunny-side-up, "
        "3 min on medium. Toppings: 1 tsp toasted sesame seeds, extra kimchi. "
        "1. Fry the spam 3 min on high until crisp; set aside. 2. Boil the water "
        "with the gochujang and kimchi juice; cook the noodles 3 min on "
        "medium-high, adding the kimchi for the last 1 min. 3. Fry the egg 3 min "
        "on medium in the same pan. 4. Put the noodles in a bowl, pour over the "
        "broth, top with spam, kimchi, egg, spring onions and sesame. Variations: "
        "swap the spam for 80g fried tofu; swap the egg for a 6.5-min boiled one. "
        "Tips: use the kimchi juice, not just the leaves: it is free sour heat. "
        "Fry the spam hard: crisp edges against soft noodles is the whole "
        "contrast. Hold back half the soup powder: gochujang and kimchi already "
        "salt it.",
        (5, 4, 4, 4, 4),
    ),
    (
        "Coconut laksa prawn noodles: 1 pack chicken ramen, 400ml water. "
        "Broth: 100ml coconut milk, 1 tsp red curry paste, 1 tsp lime juice, half "
        "the soup powder. Protein: 80g cooked prawns. Veg: 40g bean sprouts, "
        "2 spring onions, sliced. Egg: 1, boiled 6.5 min, halved. Toppings: 1 tsp "
        "chilli oil, lime wedge, coriander if you have it. 1. Simmer the curry "
        "paste 1 min on medium; add the coconut milk and 300ml water. 2. Boil, "
        "cook the noodles 3 min on medium-high. 3. Add the prawns for the last "
        "1 min, just to warm through. 4. Put the noodles in a bowl, pour over the "
        "broth, top with prawns, sprouts, egg, spring onions and chilli oil; "
        "squeeze the lime over. Variations: swap the prawns for 100g shredded "
        "chicken; swap the curry paste for 1 tsp sriracha. Tips: keep the broth "
        "at a simmer, never a hard boil, or the coconut milk splits. Warm the "
        "prawns, don't cook them: a minute is enough. Squeeze the lime over the "
        "bowl, not into the pot, so the sourness stays bright.",
        (5, 5, 4, 3, 4),
    ),
    (
        "Carbonara mazemen: 1 pack chicken ramen, 300ml water. Sauce: 1 egg yolk, "
        "30g parmesan, finely grated, 1 tsp black pepper, 1 tsp butter. Protein: "
        "40g bacon, diced, fried 4 min on high. Veg: 2 spring onions, sliced. "
        "Egg: 1 yolk, plus 1 whole egg boiled 6.5 min, halved. Toppings: extra "
        "parmesan, extra pepper. 1. Fry the bacon 4 min on high until crisp; keep "
        "the fat in the pan. 2. Boil the water; cook the noodles 3 min on "
        "medium-high; drain, keep 2 tbsp of the water. 3. Whisk the yolk, "
        "parmesan, pepper and hot noodle water into a thick cream. 4. Toss the "
        "noodles with the bacon fat and butter 30 sec, then off the heat fold in "
        "the sauce, bacon, egg and spring onions. Variations: swap the bacon for "
        "60g sliced mushrooms; add 1 tsp chilli crisp to the sauce. Tips: take "
        "the pan off the heat before the sauce goes in, or the yolk scrambles. "
        "Loosen with a spoon of noodle water if the sauce seizes. No soup here on "
        "purpose: the sauce coats, so eat it straight away.",
        (3, 5, 5, 4, 4),
    ),
    (
        "Black garlic mushroom noodles: 1 pack chicken ramen, 400ml water. "
        "Broth: 1 tsp black garlic oil, 1 tbsp white miso, 1 tsp sesame oil, half "
        "the soup powder. Protein: 100g mushrooms, sliced, fried 5 min on high "
        "with 1 tsp soy sauce. Veg: 1 small bok choy, leaves torn, 2 spring "
        "onions, sliced. Egg: 1, boiled 6.5 min, halved. Toppings: 1 tsp toasted "
        "sesame seeds, chilli oil. 1. Fry the mushrooms 5 min on high until "
        "browned; add soy sauce for the last 30 sec. 2. Boil the water; cook the "
        "noodles 3 min on medium-high, bok choy in for the last 1 min; drain, "
        "keep 100ml broth. 3. Whisk miso and soup powder into the hot broth; stir "
        "in the oils. 4. Bowl the noodles, pour over the broth, top with "
        "mushrooms, egg, spring onions, sesame. Variations: swap the mushrooms "
        "for 80g sliced ham; add 1 tsp peanut butter to the broth. Tips: don't "
        "crowd the mushrooms or they steam, not brown. Black garlic oil at the "
        "table: heat kills its smoky edge. Noodles a minute short so they don't "
        "swell in the bowl.",
        (5, 4, 4, 4, 5),
    ),
    (
        "Sichuan pickled pork noodles: 1 pack chicken ramen, 400ml water. "
        "Broth: 1 tsp chilli oil, 1 tsp black vinegar, 1 tsp sesame oil, half the "
        "soup powder. Protein: 100g pork mince, fried 4 min on high with 1 tsp "
        "soy sauce. Veg: 40g pickled mustard greens, chopped, 2 spring onions, "
        "sliced. Egg: 1, boiled 6.5 min, halved. Toppings: 1 tbsp crushed peanuts, "
        "extra chilli oil. 1. Fry the mince 4 min on high; add mustard greens for "
        "the last 1 min. 2. Boil the water; cook the noodles 3 min on "
        "medium-high; drain, keep 100ml broth. 3. Whisk soup powder, chilli oil, "
        "vinegar and sesame oil into the hot broth. 4. Bowl the noodles, pour over "
        "the broth, top with mince, greens, egg, peanuts, spring onions. "
        "Variations: swap the pork for 100g fried tofu; swap the mustard greens "
        "for 60g kimchi. Tips: rinse the mustard greens if they are very salty, "
        "then taste before adding soup powder. Vinegar last so its bite survives "
        "the heat. Fry the mince until it crackles: soft mince vanishes into "
        "noodles.",
        (5, 4, 4, 4, 4),
    ),
    (
        "Tom yum prawn noodles: 1 pack chicken ramen, 400ml water. Broth: 1 stalk "
        "lemongrass, bruised, 1 tsp tom yum paste, 1 tsp lime juice, half the soup "
        "powder. Protein: 80g cooked prawns. Veg: 60g mushrooms, sliced, 2 spring "
        "onions, sliced. Egg: 1, boiled 6.5 min, halved. Toppings: 1 tsp chilli "
        "oil, lime wedge. 1. Simmer the lemongrass and paste 2 min on medium in "
        "the water. 2. Boil, cook the noodles 3 min on medium-high with the "
        "mushrooms in for the last 2 min. 3. Add the prawns for the last 1 min, "
        "just to warm through. 4. Fish out the lemongrass; put the noodles in a "
        "bowl, pour over the broth, top with prawns, egg, spring onions and chilli "
        "oil; squeeze the lime over. Variations: swap the prawns for 100g shredded "
        "chicken; swap the lemongrass for 1 tsp lime zest. Tips: bruise the "
        "lemongrass with the flat of a knife so its oils come out. Warm the "
        "prawns, don't cook them: a minute is enough. Lime goes over the bowl, "
        "not into the pot, so the sourness stays bright.",
        (5, 5, 4, 3, 4),
    ),
    (
        "Brown-butter mushroom noodles: 1 pack chicken ramen, 400ml water. "
        "Broth: 20g butter, browned, 1 tsp soy sauce, 1 tsp lemon juice, half the "
        "soup powder. Protein: 30g parmesan, finely grated. Veg: 100g mushrooms, "
        "sliced, 2 spring onions, sliced, 1 tsp thyme leaves. Egg: 1, boiled "
        "6.5 min, halved. Toppings: extra parmesan, black pepper. 1. Fry the "
        "mushrooms 5 min on high with thyme until browned; set aside. 2. Melt the "
        "butter on medium 2 min until nutty and amber. 3. Boil the water; cook "
        "the noodles 3 min on medium-high; drain, keep 100ml broth. 4. Whisk soup "
        "powder and soy into the broth, stir in brown butter and lemon; top "
        "noodles with mushrooms, egg, parmesan, spring onions. Variations: swap "
        "the mushrooms for 80g sliced ham; swap the thyme for 1 tsp chilli "
        "flakes. Tips: pull the butter the moment it turns amber: it goes from "
        "nutty to burnt in seconds. Brown the mushrooms in a dry-hot pan first, "
        "then add fat. Lemon last: it lifts the butter instead of disappearing "
        "into it.",
        (5, 4, 5, 4, 5),
    ),
    (
        "Sapporo miso corn noodles: 1 pack chicken ramen, 400ml water. Broth: 1 tbsp "
        "white miso, 1 tsp sesame oil, 1 tsp chilli oil, the soup powder. Protein: "
        "60g sliced ham, fried 2 min on high. Veg: 60g sweetcorn, 40g bean "
        "sprouts, 2 spring onions, sliced. Egg: 1, boiled 6.5 min, halved. "
        "Toppings: 15g butter, melting on top, 1 tsp toasted sesame seeds. 1. Boil "
        "the water; cook the noodles 3 min on medium-high, sprouts in for the "
        "last 1 min; drain, keep 100ml broth. 2. Whisk miso and soup powder into "
        "the hot broth with sesame and chilli oils. 3. Fry ham 2 min; warm corn "
        "1 min. 4. Bowl the noodles, pour over the broth, top with ham, corn, "
        "egg, spring onions, sesame and butter, melting on top. Variations: swap "
        "ham for 80g butter-fried mushrooms; add 1 tsp peanut butter to the "
        "broth. Tips: butter goes on top, not in the broth, so the first "
        "spoonfuls taste rich. Corn from the tin needs only a minute: longer "
        "turns it dull. Noodles a minute short so they finish in the bowl, not "
        "the pot.",
        (5, 4, 3, 5, 4),
    ),
    (
        "Gochujang honey chicken noodles: 1 pack chicken ramen, 400ml water. "
        "Broth: 1 tbsp gochujang, 1 tsp honey, 1 tsp rice vinegar, 1 tsp sesame "
        "oil, half the soup powder. Protein: 100g chicken thigh, sliced, fried "
        "5 min on high. Veg: 60g shredded cabbage, 2 spring onions. Egg: 1, "
        "boiled 6.5 min, halved. Toppings: 1 tsp sesame seeds, extra gochujang. "
        "1. Fry the chicken 5 min on high; toss with half the gochujang for the "
        "last 1 min. 2. Boil the water; cook the noodles 3 min on medium-high, "
        "cabbage in for the last 1 min; drain, keep 100ml broth. 3. Whisk the "
        "rest of the gochujang, honey, vinegar, sesame oil and soup powder into "
        "the broth. 4. Bowl the noodles, pour over the broth, top with chicken, "
        "egg, spring onions, sesame. Variations: swap chicken for 80g fried tofu; "
        "swap honey for 1 tsp brown sugar. Tips: honey burns fast: glaze the "
        "chicken in the last minute only. Keep back half the soup powder: "
        "gochujang already salts it. Cabbage in for the last minute so it stays "
        "crisp, not soggy.",
        (5, 4, 4, 4, 4),
    ),
)  # twelve bowls, twelve sets of marks
def weighted_total(marks):
    total = 0
    for weight, mark in zip(CRITERION_WEIGHTS, marks):
        total += weight * mark
    return total
def pick_winner(bowls):
    champion = 0
    champion_score = -1
    for position, (_recipe, marks) in enumerate(bowls):
        total = weighted_total(marks)
        if total > champion_score:
            champion_score = total
            champion = position
    return champion, champion_score
# The sealed scorer counts UTF-8 bytes, not characters, so this
# check counts bytes too: a degree sign would cost two bytes while
# looking like one character. This entry is plain ASCII, so the
# byte count and the character count happen to agree.
def entry_is_sound(text):
    trimmed = text.strip()
    byte_count = len(text.encode("utf-8"))
    no_stray_space = trimmed == text
    in_range = MIN_ENTRY_BYTES <= byte_count <= MAX_ENTRY_BYTES
    has_content = trimmed != ""
    return no_stray_space and in_range and has_content
def main(argv=None):
    cli = argparse.ArgumentParser(
        description="Score twelve one-pack noodle bowls and save the best.")
    cli.add_argument("--list", action="store_true",
                     help="list every bowl with its weighted total, then stop")
    options = cli.parse_args(argv)
    if options.list:
        for recipe, marks in BOWLS:
            print(f"{weighted_total(marks):3d} pts | {len(recipe.encode('utf-8')):4d} bytes | {recipe}")
        return EXIT_OK
    winner, winner_score = pick_winner(BOWLS)
    winner_text = BOWLS[winner][0]
    if not entry_is_sound(winner_text):
        print("self-check failed: the winning bowl is not a valid entry", file=sys.stderr)
        return EXIT_BAD
    target = pathlib.Path(OUTPUT_PATH)
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_text(winner_text, encoding="utf-8")
    if target.read_text(encoding="utf-8") != winner_text:
        print("self-check failed: the file on disk differs from the entry", file=sys.stderr)
        return EXIT_BAD
    digest = hashlib.sha256(winner_text.encode("utf-8")).hexdigest()
    sys.stderr.write(f"winner: bowl {winner + 1} of {len(BOWLS)}, weighted total {winner_score}\n")
    sys.stderr.write(f"bytes: {len(winner_text.encode('utf-8'))}  sha256: {digest}\n")
    sys.stdout.write(winner_text + "\n")
    return EXIT_OK
_LAUNCHED_AS_SCRIPT = __name__ == "__main__"
if _LAUNCHED_AS_SCRIPT:
    sys.exit(main())
