"""Build data/mfr_sr28_mapping.csv: the MyFoodRepo classes that cover 90% of ground-truth food pixels (ranks 1-263 by
area in the evaluation crop) matched to USDA SR28 entries (post hoc).

The mapping itself is the dict M below (label -> (NDB number, match quality, note)). Descriptions and kcal per 100 g
are read from the SR28 files ABBREV.txt (field 3, Energ_Kcal) and FOOD_DES.txt (field 2), never typed by hand.

    python tools/mfr_sr28_mapping.py [out.csv]          # default out.csv: ./mfr_sr28_mapping.csv

With SR28_DIR set to a folder holding ABBREV.txt and FOOD_DES.txt of SR28 (USDA, Sept 2015), these are read;
otherwise data/sr28_energy.csv, an extract of the same two fields, is used. Rules: food as eaten (pasta, rice and
potatoes cooked, "steamed" as boiled without salt, drinks as drunk); the most generic entry where several fit;
composite dishes an SR28 prepared, fast-food or restaurant entry where one exists, otherwise the closest analogue,
marked weak.
"""
import csv, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(os.environ.get("SR28_DIR", os.path.join(ROOT, "data", "sr28")), "")
CLASSES = os.path.join(ROOT, "data", "myfoodrepo", "mfr_classes_by_area.csv")
OUT = sys.argv[1] if len(sys.argv) > 1 else "mfr_sr28_mapping.csv"
N_RANKS = 263

E, C, W = 'exact', 'close', 'weak'

M = {

362: ('14411', E, 'drinking tap water, 0 kcal'),
363: ('14555', C, 'generic bottled water (SR28 has no generic mineral water; branded Gerolsteiner 14082 also 0 kcal)'),
467: ('14411', C, 'water; the small amount of lemon juice (09152, 22 kcal) is negligible'),
347: ('14209', E, 'brewed coffee, as drunk'),
346: ('14210', E, 'espresso, restaurant-prepared'),
351: ('14210', C, 'ristretto = short espresso; espresso entry used'),
350: ('14179', W, 'no coffee-with-milk entry; milk-based ready-to-drink coffee (sweetened) used; brewed coffee 14209 = 1 kcal would underestimate'),
345: ('14179', W, 'no cappuccino entry; milk-based ready-to-drink coffee (sweetened) used as closest coffee+milk beverage'),
344: ('14355', C, 'generic tea mapped to brewed black tea'),
353: ('14355', E, 'brewed black tea'),
352: ('14278', E, 'brewed green tea'),
358: ('14381', E, 'brewed herb tea (other than chamomile)'),
359: ('14381', C, 'peppermint tea = herb tea, brewed'),
342: ('14199', C, 'ready-to-drink black tea, lemon, sweetened (iced tea)'),
343: ('14269', C, 'fruit-punch drink from frozen concentrate, prepared with water (diluted syrup analogue)'),
453: ('14150', W, 'no glucose/OGTT drink entry; sugar-sweetened orange soft drink used as closest sugar beverage'),
365: ('14010', W, 'generic "cocktail" has no SR28 entry; daiquiri (rum, lime, sugar) prepared from recipe used as representative mixed drink'),
370: ('14096', E, 'red table wine'),
371: ('14106', E, 'white table wine'),
369: ('14253', E, 'rose wine'),
372: ('14003', E, 'regular beer, all'),
141: ('01077', C, 'whole milk 3.25% (Swiss whole milk 3.5%)'),
142: ('01289', C, 'only plain kefir entry is branded lowfat (LIFEWAY)'),
338: ('09209', E, 'orange juice, chilled (incl. from concentrate), as typically bought'),
336: ('09016', E, 'apple juice, bottled, unsweetened'),
143: ('12118', C, 'coconut milk, canned'),

41:  ('11253', E, 'green leaf lettuce, raw'),
40:  ('11959', E, 'arugula (rocket), raw'),
42:  ('11253', C, "no lamb's lettuce (corn salad) entry; green leaf lettuce, raw"),
37:  ('11253', C, 'chopped mixed salad without dressing; leaf lettuce raw used (no tossed-salad entry in SR28)'),
52:  ('11529', E, 'red ripe tomato, raw'),
57:  ('11124', E, 'carrot, raw'),
2:   ('11125', E, 'carrot, boiled, without salt (steamed)'),
35:  ('11584', C, 'mixed vegetables, frozen, boiled, without salt'),
34:  ('11584', C, 'generic vegetables -> mixed vegetables, boiled, without salt'),
51:  ('11821', E, 'red sweet pepper, raw'),
48:  ('11205', E, 'cucumber with peel, raw'),
60:  ('11091', C, 'broccoli, boiled, without salt (normally eaten cooked)'),
77:  ('11957', C, 'fennel bulb, raw (no cooked fennel entry in SR28)'),
53:  ('11478', C, 'zucchini, boiled, without salt (normally eaten cooked)'),
59:  ('11136', C, 'cauliflower, boiled, without salt'),
44:  ('11210', C, 'eggplant, boiled, without salt'),
46:  ('11053', C, 'green snap beans, boiled, without salt'),
76:  ('11283', C, 'onion, boiled, without salt (onions in plated meals are mostly cooked; raw 11282 = 40)'),
1:   ('11081', E, 'beets, boiled, drained (steamed, no salt)'),
68:  ('11261', C, 'white mushrooms, boiled, without salt (normally eaten cooked)'),
69:  ('11261', C, 'white mushrooms, boiled, without salt (normally eaten cooked)'),
74:  ('11247', C, 'leeks, boiled, without salt'),
38:  ('11458', C, 'spinach, boiled, without salt'),
64:  ('11099', C, 'Brussels sprouts, boiled, without salt'),
39:  ('11151', E, 'witloof chicory, raw'),
80:  ('11012', C, 'asparagus, boiled'),
81:  ('11012', C, 'SR28 has no white-asparagus entry; green asparagus, boiled'),
50:  ('11423', C, 'pumpkin, boiled, without salt'),
26:  ('11508', C, 'sweet potato, baked in skin, without salt'),
54:  ('11429', E, 'radishes, raw'),
47:  ('11937', E, 'dill pickles (pickled cucumber)'),
61:  ('11120', C, 'Chinese cabbage (pe-tsai), boiled, without salt'),
65:  ('11113', C, 'red cabbage, boiled, without salt'),
78:  ('11148', C, 'Swiss chard, boiled, without salt'),
62:  ('11242', C, 'kohlrabi, boiled, without salt'),
71:  ('11168', C, 'sweet yellow corn, boiled, without salt'),
63:  ('11967', C, 'no romanesco entry; green cauliflower, cooked, no salt'),
66:  ('11439', E, 'sauerkraut, canned'),
140: ('09193', E, 'ripe olives, canned'),
36:  ('11584', W, 'no ratatouille entry; mixed vegetables, boiled (cooking oil not included)'),
448: ('11210', W, 'no eggplant-caviar/baba ghanoush entry; eggplant, boiled (oil not included)'),
392: ('09037', C, 'no guacamole entry; avocado, raw (main ingredient)'),

91:  ('09003', E, 'apple, raw, with skin'),
94:  ('09040', E, 'banana, raw'),
99:  ('09316', E, 'strawberries, raw'),
103: ('09050', E, 'blueberries, raw'),
112: ('09200', E, 'orange, raw'),
45:  ('09037', E, 'avocado, raw'),
96:  ('09252', E, 'pear, raw'),
115: ('09132', E, 'grapes, raw'),
107: ('09148', E, 'kiwifruit, green, raw'),
110: ('09181', C, 'sugar melon -> cantaloupe, raw'),
108: ('09218', E, 'tangerine (mandarin), raw'),
114: ('09279', E, 'plums, raw'),
12:  ('09326', E, 'watermelon, raw'),
104: ('09302', E, 'raspberries, raw'),
93:  ('09021', E, 'apricots, raw'),
105: ('09263', E, 'Japanese persimmon (kaki), raw'),
109: ('09176', E, 'mango, raw'),
101: ('09103', C, 'fruit salad; SR28 has only canned fruit salad, juice pack used (no syrup)'),
111: ('09191', E, 'nectarine, raw'),
106: ('09070', E, 'sweet cherries, raw'),
113: ('09236', E, 'yellow peach, raw'),
17:  ('09019', E, 'applesauce, canned, unsweetened'),
95:  ('09316', C, 'generic berries -> strawberries, raw (most consumed berry)'),
92:  ('09286', E, 'pomegranate, raw'),
474: ('09094', E, 'figs, dried, uncooked'),
102: ('09111', E, 'grapefruit, raw, all types'),
132: ('12104', E, 'coconut meat, raw'),

135: ('12135', C, 'mixed nuts, dry roasted, with peanuts, no salt'),
126: ('12061', E, 'almonds'),
129: ('12087', E, 'cashew nuts, raw'),
128: ('12155', E, 'English walnuts'),
131: ('12120', E, 'hazelnuts'),
130: ('16390', C, 'peanuts, dry-roasted, without salt (as typically eaten)'),
465: ('12195', E, 'almond butter, plain'),
88:  ('16057', E, 'chickpeas, boiled, without salt'),
89:  ('16070', E, 'lentils, boiled, without salt'),
463: ('16070', C, 'green lentils -> lentils, boiled, without salt'),
435: ('16158', E, 'hummus, commercial'),
284: ('16426', C, 'tofu, raw, firm, calcium sulfate (standard firm tofu; nigari-firm 16126 = 78, regular 16427 = 76)'),
414: ('16138', E, 'falafel'),

184: ('20045', E, 'white long-grain rice, cooked'),
185: ('20045', C, 'basmati -> white long-grain rice, cooked'),
187: ('20037', E, 'brown long-grain rice, cooked'),
445: ('20053', W, 'no risotto entry; white short-grain rice, cooked (butter/broth not included)'),
183: ('20137', E, 'quinoa, cooked'),
180: ('20029', E, 'couscous, cooked'),
178: ('20134', E, 'rice noodles, cooked'),
182: ('08164', C, 'polenta -> yellow corn grits, cooked with water, no salt'),
177: ('08120', E, 'rolled oats, dry (eaten as flakes)'),
198: ('20121', E, 'pasta, cooked, enriched, without salt'),
190: ('20121', E, 'pasta, cooked, enriched, without salt'),
196: ('20121', E, 'pasta, cooked, enriched, without salt'),
199: ('20121', E, 'pasta, cooked, enriched, without salt'),
193: ('20121', E, 'pasta, cooked, enriched, without salt'),
192: ('20121', E, 'pasta, cooked, enriched, without salt'),
195: ('20110', C, 'noodles -> egg noodles, cooked'),
201: ('20125', E, 'whole-wheat pasta, cooked'),
189: ('20110', C, 'no Spaetzle entry; egg noodles, cooked (same egg-flour dough, boiled)'),
197: ('36055', W, 'no plain stuffed-ravioli entry; restaurant cheese ravioli with marinara sauce'),
239: ('08286', C, 'only muesli entry is branded (KELLOGG MUESLIX), dry'),
238: ('08037', C, 'crunchy muesli -> granola, homemade'),
460: ('21463', W, 'no Birchermuesli entry; lowfat yogurt parfait with fruit and granola (same yogurt+fruit+oat components; contains added sugar)'),

29:  ('11367', C, 'potatoes boiled without skin, no salt (steamed)'),
30:  ('21138', E, 'fast-food french fries, fried in vegetable oil'),
27:  ('11410', C, 'country fries -> potato wedges, frozen (USDA Commodity)'),
498: ('11674', E, 'baked potato, flesh and skin, no salt'),
429: ('11934', E, 'mashed potatoes, home-prepared, whole milk and butter'),
458: ('11373', E, 'potatoes au gratin, home recipe with butter'),
21:  ('11414', C, 'potato salad, home-prepared (mayonnaise-type dressing)'),

221: ('18069', E, 'white bread, commercially prepared'),
204: ('18069', C, 'generic bread -> white bread'),
220: ('18075', E, 'whole-wheat bread'),
214: ('18075', E, 'whole-wheat bread'),
209: ('28397', C, 'grain bread -> multi-grain bread'),
205: ('28397', C, '5-grain bread -> multi-grain bread'),
208: ('18064', C, 'half-white bread -> "Bread, wheat" (blend of white and whole flour)'),
231: ('18027', C, 'braided butter loaf (Zopf) -> egg bread'),
226: ('18027', C, 'white bread with butter, eggs and milk (Zopf-type) -> egg bread'),
222: ('28348', C, 'brioche -> sweet dinner rolls'),
218: ('18070', E, 'white bread, toasted'),
219: ('18076', E, 'whole-wheat bread, toasted'),
215: ('18029', E, 'French/vienna bread (includes sourdough)'),
203: ('18029', E, 'French/vienna bread'),
217: ('18033', C, 'Ticino bread (white Italian-style loaf) -> Italian bread'),
211: ('18033', C, 'olive bread -> Italian bread (olives not included)'),
207: ('18047', C, 'fruit bread -> raisin bread'),
223: ('18353', C, 'white roll with large void (Buerli) -> hard roll'),
225: ('28348', W, 'no chocolate-chip roll entry; sweet dinner roll (chocolate not included)'),
212: ('18041', E, 'pita, white'),
227: ('18973', E, 'focaccia, plain'),
464: ('28307', E, 'naan, plain'),
461: ('18364', C, 'fajita bread -> flour tortilla, refrigerated'),
230: ('43109', C, 'lye pretzel -> soft pretzel'),
228: ('18239', E, 'butter croissant'),
329: ('18239', C, 'no chocolate croissant entry; butter croissant'),
233: ('18079', E, 'dry bread crumbs, plain'),
234: ('19816', C, 'rice waffles -> plain brown rice cakes, unsalted'),
418: ('18229', C, 'crackers, standard snack-type'),

322: ('18101', C, 'chocolate cake without frosting'),
326: ('18096', C, 'Black Forest cake -> chocolate cake with chocolate frosting (cream/cherry layers differ)'),
318: ('18121', C, 'lemon cake (loaf) -> pound cake'),
317: ('18120', C, 'oblong (loaf) cake -> butter pound cake'),
325: ('18141', W, 'no prepared carrot cake entry; yellow cake with vanilla frosting'),
490: ('18019', C, 'banana cake -> banana bread'),
323: ('18274', C, 'muffin -> blueberry muffin, commercially prepared (only commercial muffin entry)'),
315: ('18301', E, 'apple pie, commercially prepared'),
327: ('18301', C, 'generic fruit tart -> apple pie'),
447: ('18323', C, 'apricot tart -> peach pie (stone fruit pie)'),
457: ('18323', C, 'plum tart -> peach pie (stone fruit pie)'),
171: ('18147', W, 'no tiramisu entry; cheesecake (cream-cheese dessert on biscuit base)'),
434: ('18293', E, 'pancakes, plain, from recipe'),
319: ('18293', C, 'no crepe entry; pancakes, plain, from recipe'),
175: ('19095', E, 'vanilla ice cream'),

304: ('19905', E, 'dark chocolate, NFS'),
305: ('19120', E, 'milk chocolate'),
487: ('19132', C, 'milk chocolate with almonds (no hazelnut version)'),
311: ('19141', E, "M&M's milk chocolate candies"),
299: ('19138', C, 'praline (filled chocolate) -> chocolate truffles'),
331: ('18155', C, 'biscuits -> butter cookies'),
330: ('18155', C, 'cookies -> butter cookies'),
335: ('18159', C, 'chocolate cookies -> chocolate chip cookies, commercial'),
300: ('19297', E, 'jams and preserves'),
301: ('19296', E, 'honey'),
310: ('19125', E, 'chocolate-flavored hazelnut spread'),
420: ('19411', E, 'potato chips, plain, salted'),
421: ('19807', E, 'popcorn, oil-popped, salt added'),

294: ('01129', C, 'egg, hard-boiled (cooked as served; raw 01123 = 143)'),
450: ('01132', E, 'scrambled egg'),
296: ('01145', E, 'butter, without salt (Swiss butter is unsalted; salted 01001 also 717)'),
159: ('01009', C, 'generic cheese -> cheddar (SR28 has no NFS cheese)'),
158: ('01040', C, 'hard cheese -> Swiss (Emmental-type) cheese'),
156: ('01022', C, 'semi-hard cheese -> gouda'),
155: ('01023', E, 'gruyere'),
161: ('01033', E, 'parmesan, hard'),
163: ('01041', C, 'no raclette entry; tilsit (semi-hard washed-rind cow cheese)'),
168: ('01006', C, 'soft cheese -> brie'),
154: ('01017', C, 'fresh cheese -> cream cheese'),
160: ('01026', E, 'mozzarella, whole milk'),
152: ('01019', E, 'feta'),
146: ('01012', E, 'cottage cheese, creamed'),
153: ('06930', W, 'no fondue entry; cheese sauce, ready-to-serve (wine/kirsch not included)'),
488: ('01116', E, 'plain whole-milk yogurt'),
471: ('01293', E, 'Greek yogurt, plain, whole milk'),

256: ('05009', C, 'chicken, meat and skin, roasted'),
257: ('05064', C, 'chicken breast, meat only, roasted'),
260: ('05078', C, 'chicken leg, meat and skin, roasted'),
259: ('05063', C, 'chicken strips -> breast meat only, fried'),
246: ('13451', E, 'top sirloin steak, lean and fat, 0" trim, all grades, broiled'),
248: ('23570', C, 'minced beef, 85% lean, pan-browned crumbles'),
244: ('13361', C, 'beef composite of retail cuts, lean and fat, 0" trim, all grades, cooked'),
278: ('10862', E, 'bacon, pan-fried'),
274: ('10141', C, 'raw (dry-cured) ham -> country-style cured ham, lean, raw'),
273: ('07029', C, 'cooked ham -> sliced ham, regular (~11% fat)'),
272: ('07029', C, 'ham -> sliced ham, regular (~11% fat)'),
267: ('13350', C, 'dried meat (Buendnerfleisch) -> dried cured beef'),
270: ('07072', E, 'dry/hard salami, pork and beef'),
269: ('07090', W, 'heterogeneous charcuterie class; luncheon sausage, pork and beef used as representative'),
281: ('07055', C, 'meat terrine/pate -> liver pate, not specified'),
261: ('07013', C, 'frying sausage -> pork bratwurst, cooked'),
427: ('17096', W, 'no cordon bleu entry; breaded pan-fried veal leg (ham/cheese filling not included, veal not pork)'),
285: ('15016', C, 'generic fish -> Atlantic cod, cooked, dry heat'),
287: ('15237', E, 'Atlantic salmon, farmed, cooked, dry heat'),
446: ('15077', E, 'smoked chinook salmon'),
289: ('15121', C, 'tuna -> light tuna canned in water, drained (most common form)'),
290: ('15151', E, 'shrimp, cooked, moist heat'),
293: ('15027', E, 'fish sticks, frozen, prepared'),

430: ('21299', C, 'Margherita -> pizza chain cheese pizza, regular crust'),
15:  ('21304', C, 'vegetable pizza -> pizza chain meat and vegetable pizza, regular crust (no meatless vegetable pizza entry)'),
14:  ('21302', C, 'ham pizza -> pizza chain pepperoni pizza, regular crust'),
478: ('21301', W, 'no tarte flambee entry; pizza chain cheese pizza, thin crust'),
428: ('22977', C, 'meat lasagna, frozen, prepared'),
476: ('22956', E, 'vegetable lasagna, frozen, baked'),
426: ('21108', C, 'hamburger, single regular patty, with condiments'),
483: ('21109', W, 'veggie-burger sandwich: no entry; hamburger with condiments and vegetables (meat patty instead of substitute)'),
432: ('20053', W, 'no sushi entry; white short-grain rice, cooked (fish/nori not included)'),
422: ('22537', W, 'no croque monsieur entry; ham and cheese stuffed sandwich (HOT POCKETS, branded)'),
436: ('11529', W, 'no Greek-salad entry; tomato, raw (dominant ingredient by mass; feta, olives, oil not included)'),
441: ('01026', W, 'no Caprese entry; mozzarella, whole milk (energy-carrying component; tomato and oil not included)'),
19:  ('18317', W, 'no quiche entry; egg custard pie (pastry + egg custard; sweet, no spinach)'),
425: ('18317', W, 'no savoury vegetable tart entry; egg custard pie (pastry + egg custard)'),
423: ('22955', C, 'spring roll -> vegetable egg rolls, frozen, prepared'),
456: ('22989', W, 'no generic chicken curry entry; branded frozen red curry chicken entree (KASHI)'),
406: ('06468', C, 'vegetable soup -> vegetarian vegetable soup, prepared with water'),
411: ('06559', C, 'tomato soup, canned, prepared with water'),
407: ('06201', C, 'cream of vegetable soup -> cream of asparagus, prepared with milk'),
409: ('06201', W, 'no pumpkin soup entry; cream of asparagus soup, prepared with milk'),

385: ('06931', C, 'tomato sauce -> pasta sauce, spaghetti/marinara'),
384: ('06931', W, 'no Bolognese (meat sauce) entry; marinara pasta sauce (meat not included)'),
393: ('04025', E, 'mayonnaise, regular'),
389: ('04120', E, 'French dressing, commercial, regular'),
388: ('04135', C, 'balsamic dressing -> vinegar and oil dressing, home recipe'),
387: ('04114', C, 'generic salad dressing -> Italian dressing, commercial, regular'),
381: ('06166', C, 'cream sauce -> white sauce, homemade, medium'),
378: ('06618', W, 'no curry sauce entry; coconut-peanut sauce (coconut, water, sugar, peanuts)'),
374: ('06116', W, 'generic savoury sauce -> beef gravy, canned, ready-to-serve'),
}

def load_sr28():
    kc, des = {}, {}
    if not os.path.exists(D + 'ABBREV.txt'):
        for r in csv.DictReader(open(os.path.join(ROOT, "data", "sr28_energy.csv"), encoding="utf-8")):
            k = f"{int(r['ndb']):05d}"; kc[k] = float(r['kcal_per_100g']); des[k] = r['description']
        return kc, des
    for l in open(D + 'ABBREV.txt', encoding='latin-1'):
        f = l.rstrip('\r\n').split('^')
        kc[f[0].strip('~')] = float(f[3])
    for l in open(D + 'FOOD_DES.txt', encoding='latin-1'):
        f = l.rstrip('\r\n').split('^')
        des[f[0].strip('~')] = f[2].strip('~')
    return kc, des

def main():
    kc, des = load_sr28()
    rows = [r for r in csv.DictReader(open(CLASSES)) if int(r['rank']) <= N_RANKS]
    assert len(rows) == N_RANKS
    labels = {int(r['label']) for r in rows}
    missing = labels - set(M)
    extra = set(M) - labels
    if missing or extra:
        sys.exit(f'mapping mismatch: missing={sorted(missing)} extra={sorted(extra)}')
    out = []
    for r in rows:
        ndb, q, note = M[int(r['label'])]
        assert ndb in des and ndb in kc, ndb
        assert q in (E, C, W)
        out.append({
            'rank': r['rank'], 'label': r['label'], 'name_readable': r['name_readable'].strip(),
            'is_drink': r['is_drink'], 'gt_pixels': r['gt_pixels'], 'cum_share': r['cum_share'],
            'old_kcal': r['kcal_per_100g'], 'sr28_ndb_number': ndb,
            'sr28_description': des[ndb], 'sr28_kcal': f'{kc[ndb]:g}',
            'match_quality': q, 'note': note})
    with open(OUT, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader(); w.writerows(out)
    print(f'wrote {len(out)} rows to {OUT}')

if __name__ == '__main__':
    main()
