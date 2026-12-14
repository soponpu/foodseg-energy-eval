"""Screen the per-gram values of the Nutrition5k ingredients against USDA SR28.

Every ingredient is matched to one SR28 record for the food as served. Matches were made
by name and all of them reviewed by hand; where the name match was not the food as served,
the chosen record is listed in REVIEWED below (None: no SR28 counterpart). Writes nutrition5k_sr28_screen.csv (to FOODSEG_OUT, default the working folder) with the SR28 value,
the ratio and a flag for values that differ from the SR28 entry for the food as served.
Usage: python tools/nutrition5k_sr28_screen.py <data folder>
"""
import re, sys, os
import numpy as np
import pandas as pd

REVIEWED = {
    "apple": 9003, "artichokes": 11007, "avocado": 9037, "bacon": 43378, "banana with peel": 9040,
    "bean(seed)": 16038, "bell peppers": 11821, "berries": 9050, "biscuits": 18016, "black beans": 16015,
    "bok choy": 11116, "brown sugar": 19334, "bulgur": 20013, "buttermilk": 1088, "caesar dressing": 43015,
    "caesar salad": None, "celery root": 11141, "chia seeds": 12006, "chicken apple sausage": None,
    "chicken salad": None, "chicken thighs": 5098, "chickpeas": 16057, "chilaquiles": None, "chili": 11819,
    "country rice": None, "cream": 1053, "egg whites": 1124, "figs": 9089, "fish": 15034, "fried rice": 36602,
    "garden salad": None, "grapes": 9132, "greek salad": None, "greek yogurt": 1256, "hash browns": 11370,
    "ice cream cones": 18271, "ketchup": 11935, "kimchi": 11118, "lemon": 9150, "mandarin oranges": 9218,
    "mayonnaise": 4025, "milk": 1080, "mozzarella cheese": 1028, "mushroom": 11260, "mustard": 2046,
    "oatmeal": 8121, "olives": 9193, "orange": 9200, "orange with peel": 9200, "pasta salad": None,
    "pepper": 11821, "pesto": 6626, "pickles": 11937, "pilaf": 32003, "potato chips": 19411,
    "pumpkin seeds": 12163, "roasted potatoes": 11361, "salmon": 15239, "salsa": 6164, "salt": 2047,
    "sandwiches": None, "sausage": 7089, "shallots": 11677, "shrimp": 15151, "sour cream": 1056,
    "squash": 11642, "sugar": 19335, "sun dried tomatoes": 11955, "sunflower seeds": 12536, "tatsoi": 11274,
    "toast": 18065, "tomatoes": 11529, "tuna salad": None, "vinaigrette": 4120, "vinegar": 2053,
    "walnuts": 12155, "snow peas": 11300, "wheat berry": None, "white beans": 16050, "white rice": 20045, "white wine": 14106,
    "wine": 14096, "yogurt": 1116,
    "bagels": 18001, "beef": 23568, "bread": 18069, "brownies": 18154, "chayote squash": 11150, "cheese": 1009,
    "cheese pizza": 21224, "pizza": 21224, "pepperoni pizza": 22903, "chicken": 5064, "cookies": 18159, "corn": 11168,
    "corn on the cob": 11168, "cottage cheese": 1012, "eggs": 1129, "flour": 20081, "frozen yogurt": 19293, "granola": 8037,
    "green onions": 11291, "kiwi": 9148, "lentils": 16070, "mixed greens": None, "parmesan cheese": 1032, "potatoes": 11352,
    "soy sauce": 16123, "spinach (cooked)": 11458, "steak": 23227, "syrup": 19353, "turnips": 11565, "vegetable oil": 4044,
    "almonds": 12061, "brown rice": 20037, "cherry tomatoes": 11529, "chicken breast": 5064, "cod": 15192,
    "couscous": 20029, "cucumbers": 11206, "goat cheese": 1159, "grilled chicken": 5009, "roast chicken": 5009,
    "ground turkey": 5666, "ham": 7029, "millet": 20032, "noodles": 20310, "nuts": 12135, "pasta": 20094,
    "pork": 10023, "quinoa": 20137, "rice noodles": 20134, "sweet potato": 11510, "tofu": 16427, "tortilla": 18363,
    "tuna": 15127, "turkey bacon": 7973, "wild rice": 20089, "fruit salad": 9104,
}
AS_SERVED_DIFFERENT = {"bulgur", "caesar dressing", "figs", "snow peas", "tomatoes", "bell peppers", "pepper",
                       "shallots", "kimchi", "pesto", "vinegar"}

def toks(s):
    out = []
    for w in re.findall(r"[a-z]+", s.lower().replace("-", " ")):
        if w in ("and", "with", "of", "the", "a", "in", "or", "fresh"):
            continue
        if len(w) > 3 and w.endswith("ies"): w = w[:-3] + "y"
        elif len(w) > 3 and w.endswith("oes"): w = w[:-2]
        elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"): w = w[:-1]
        out.append(w)
    return out

def auto_match(name, F):
    it = set(toks(name)); best = None
    skip = re.compile(r"(?i)baby|infant|fast food|restaurant|frozen|canned|dehydrated|imitation|reduced|substitute|mix,|powder|toddler|sweetened|drained")
    for f in F.itertuples():
        t0, ta = f.t0, f.tall
        if not (it & ta): continue
        sc = 3 * len(it & t0) + len(it & ta) - 0.3 * len(ta - it) - (3 if skip.search(f.description) else 0)
        if f.food_group in ("Vegetables", "Fruits", "Nuts and seeds") and re.search(r"\braw\b", f.description): sc += 1.5
        if best is None or sc > best[0]: best = (sc, f.ndb)
    return None if best is None else int(best[1])

def main(data, out_dir="."):
    N = pd.read_csv(os.path.join(data, "nutrition5k_ingredient_densities.csv"))
    F = pd.read_csv(os.path.join(data, "sr28_energy.csv"))
    F["t0"] = F.description.str.split(",").str[0].apply(lambda s: set(toks(s))); F["tall"] = F.description.apply(lambda s: set(toks(s)))
    kcal = dict(zip(F.ndb, F.kcal_per_100g)); desc = dict(zip(F.ndb, F.description)); rows = []
    for r in N.itertuples():
        if r.ingredient in REVIEWED: ndb, how = REVIEWED[r.ingredient], "reviewed"
        else: ndb, how = auto_match(r.ingredient, F), "name"
        sr = kcal.get(ndb, np.nan) if ndb is not None else np.nan
        rows.append(dict(ingredient=r.ingredient, n_dishes=r.n_dishes, kcal_nutrition5k=r.kcal_per_100g, sr28_ndb=ndb,
                         sr28_description=desc.get(ndb, "") if ndb is not None else "no SR28 counterpart", kcal_sr28=sr, match=how,
                         ratio=r.kcal_per_100g / sr if sr and sr > 0 else np.nan,
                         differs_as_served=r.ingredient in AS_SERVED_DIFFERENT))
    R = pd.DataFrame(rows); out = os.path.join(out_dir, "nutrition5k_sr28_screen.csv"); R.to_csv(out, index=False)
    m = R.sr28_ndb.notna() & (R.kcal_sr28 > 0)
    print(f"ingredients: {len(R)}  matched: {int(R.sr28_ndb.notna().sum())}  matched with nonzero SR28 energy: {int(m.sum())}")
    print(f"of these, within 3%: {int((m & (np.abs(R.ratio - 1) <= 0.03)).sum())}  within a factor of 4/3: {int((m & (R.ratio > 0.75) & (R.ratio < 4 / 3)).sum())}")
    print(f"differ as served: {int(R.differs_as_served.sum())}")
    print(R[R.differs_as_served][["ingredient", "n_dishes", "kcal_nutrition5k", "sr28_ndb", "kcal_sr28"]].to_string(index=False))
    print("written:", out)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("FOODSEG_DATA", "data"), os.environ.get("FOODSEG_OUT", "."))
