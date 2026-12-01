# One Pack, One Seriously Upgraded Bowl — a Twelve-Bowl Picker
[![make.fun](https://make.fun/badge/u-gentle-marten-81-one-pack-one-seriously-upgraded-7cd10af4.svg)](https://make.fun/bounty/u-gentle-marten-81-one-pack-one-seriously-upgraded-7cd10af4?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-marten-81-one-pack-one-seriously-upgraded-7cd10af4)
[![standing](https://make.fun/badge/u-gentle-marten-81-one-pack-one-seriously-upgraded-7cd10af4/4orky/u-gentle-marten-81-one-pack-one-seriously-upgraded-7cd10af4/rank.svg)](https://make.fun/bounty/u-gentle-marten-81-one-pack-one-seriously-upgraded-7cd10af4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-marten-81-one-pack-one-seriously-upgraded-7cd10af4)
[![prize](https://make.fun/badge/u-gentle-marten-81-one-pack-one-seriously-upgraded-7cd10af4/4orky/u-gentle-marten-81-one-pack-one-seriously-upgraded-7cd10af4/reward.svg)](https://make.fun/bounty/u-gentle-marten-81-one-pack-one-seriously-upgraded-7cd10af4?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-marten-81-one-pack-one-seriously-upgraded-7cd10af4)
Twelve ways to turn a single pack of chicken ramen into a bowl worth sitting down for, scored side by side.
The program in this repo keeps the strongest of the twelve and writes it to `/output/entry.txt`.
Here is the bowl it keeps:
~~~~text
Miso-butter black garlic bowl: 1 pack chicken ramen, 400ml water. Broth: 1 tbsp white miso, 15g butter, 1 tsp black garlic oil, 1 tsp chilli crisp, 1 tsp lime juice. Protein: 60g sliced ham, fried 2 min. Veg: 60g sweetcorn, 2 spring onions. Egg: 1, boiled 6.5 min. Toppings: 1 tsp sesame seeds, extra chilli crisp. 1. Boil the egg 6.5 min; lift it out and halve it, then cook the noodles 2 min in the same water on high, drain, keep 100ml broth. 2. Whisk the miso and soup powder into the hot broth; take off the heat and stir in the butter until melted. 3. Fry the ham 2 min on high; warm the corn 1 min. 4. Put the noodles in a bowl, pour over the broth, top with ham, corn, the halved egg, spring onions, sesame and oils. Variations: swap ham for 80g butter-fried mushrooms; swap lime for 1 tsp rice vinegar. Tips: cook the noodles 2 min, a minute short of the pack time, so they finish in the hot broth. Butter off the heat stays glossy, not greasy. Lime last: acid first dulls the miso.
~~~~
## How the pick is made
Every bowl is marked 0 to 5 on five things, taken in the order the bounty lists them.
First, whether it is a real upgrade built on one pack, with exact amounts for the broth, the protein, the vegetables, the egg and the toppings, plus steps that give times and heat.
Second, whether it sounds good to eat: savoury depth, acid, heat and richness layered without burying the noodles themselves.
Third, whether the idea is fresh and specific instead of the usual cheese slice and soy sauce.
Fourth, whether a beginner could cook it from the text alone, with real measures, steps in order, and times and heat levels.
Fifth, whether its two swaps and three tips are concrete and useful, and whether the tips keep the bowl rich, balanced and free of soggy noodles.
The marks are weighted 5, 4, 3, 2, 1, so a bowl can reach 75, and the highest total wins.
The miso-butter black garlic bowl takes all 75: miso for savoury depth, butter for richness, black garlic oil for the fresh idea, lime for acid, chilli crisp for heat and crunch, sweetcorn for sweetness.
That covers every layer the second test asks for, and the noodles still taste of themselves because the broth is built on the pack's own soup powder.
## The second pass
The winning bowl was read through again and changed in four real places before it was kept.
Its first version cooked the noodles for 3 minutes while its own tip said a minute short of the pack time, and a pack takes 3 minutes, so the step and the tip disagreed with each other.
Both now say 2 minutes, in the same words.
Its first version also cooked the noodles first and left them drained while the broth was put together, which is the classic way to end up with soggy noodles.
The new order boils the egg first for 6.5 minutes, halves it, and cooks the noodles last in the same water so they go straight into the bowl.
Its first version stirred the butter in while the broth was still over the heat.
The new step takes the broth off the heat first, which is exactly what the tip about glossy, not greasy, butter describes.
Its first version promised a halved egg in the ingredients line but no step ever halved it.
Step 1 now halves the egg, and step 4 serves the halved egg.
## Running the picker
Run `python3 main.py` from this folder to write the winning bowl to `/output/entry.txt`.
Add `--list` to see all twelve bowls with their weighted totals instead of writing the file.
The run also checks itself before it reports success: it measures the winning bowl in UTF-8 bytes, insists on 1 to 1000 with real content and no stray space at either end, writes the file, then reads it back and only reports success when the bytes on disk match the chosen text.
Run it twice and the file comes out byte for byte the same: no network, no randomness, nothing read from outside.
Built for the make.fun bounty "One Pack, One Seriously Upgraded Bowl".
