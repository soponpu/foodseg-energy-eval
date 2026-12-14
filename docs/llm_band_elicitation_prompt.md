# Prompt used for the names-only band elicitation (notebook 31)

Model: Claude (Anthropic); one query, no tools, no access to the reference table. Output: data/llm_band_elicitation.csv. The same query was repeated in five further fresh sessions (data/llm_band_elicitation_repeats.csv); with the first, these are the six independent sessions of the article.

```
Task: act as a nutrition-literate annotator assigning rough energy information to food classes FROM THEIR NAMES ALONE. Do not open any files, do not search the web, do not use any tool. Answer from general knowledge only.

These are the 103 ingredient classes of a food image segmentation dataset (id:name). For each class, give (a) your rough estimate of energy density in kcal per 100 g of the food as typically served/eaten (cooked foods as cooked, drinks as drunk), rounded to a sensible value, and (b) an assignment to one of five ordered energy bands: 1 = very low (roughly <40 kcal/100g), 2 = low (40–100), 3 = medium (100–200), 4 = high (200–350), 5 = very high (>350). Do this quickly and independently per class, as a non-specialist practitioner would; do not agonize.

Classes:
1:candy; 2:egg tart; 3:french fries; 4:chocolate; 5:biscuit; 6:popcorn; 7:pudding; 8:ice cream; 9:cheese butter; 10:cake; 11:wine; 12:milkshake; 13:coffee; 14:juice; 15:milk; 16:tea; 17:almond; 18:red beans; 19:cashew; 20:dried cranberries; 21:soy; 22:walnut; 23:peanut; 24:egg; 25:apple; 26:date; 27:apricot; 28:avocado; 29:banana; 30:strawberry; 31:cherry; 32:blueberry; 33:raspberry; 34:mango; 35:olives; 36:peach; 37:lemon; 38:pear; 39:fig; 40:pineapple; 41:grape; 42:kiwi; 43:melon; 44:orange; 45:watermelon; 46:steak; 47:pork; 48:chicken duck; 49:sausage; 50:fried meat; 51:lamb; 52:sauce; 53:crab; 54:fish; 55:shellfish; 56:shrimp; 57:soup; 58:bread; 59:corn; 60:hamburg; 61:pizza; 62:hanamaki baozi; 63:wonton dumplings; 64:pasta; 65:noodles; 66:rice; 67:pie; 68:tofu; 69:eggplant; 70:potato; 71:garlic; 72:cauliflower; 73:tomato; 74:kelp; 75:seaweed; 76:spring onion; 77:rape; 78:ginger; 79:okra; 80:lettuce; 81:pumpkin; 82:cucumber; 83:white radish; 84:carrot; 85:asparagus; 86:bamboo shoots; 87:broccoli; 88:celery stick; 89:cilantro mint; 90:snow peas; 91:cabbage; 92:bean sprouts; 93:onion; 94:pepper; 95:green beans; 96:French beans; 97:king oyster mushroom; 98:shiitake; 99:enoki mushroom; 100:oyster mushroom; 101:white button mushroom; 102:salad; 103:other ingredients

Output ONLY a CSV block with header class_id,class_name,kcal_per_100g_guess,band5 and exactly 103 rows, nothing else.
```

The same prompt was given on 22 October 2026 to Gemini 3.1 Pro (Google) and to GPT-6 (OpenAI), each in one fresh session without tools; their answers are in data/llm_band_elicitation_other_models.csv (notebook 42).
