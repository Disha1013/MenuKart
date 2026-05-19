"""Master ingredient catalog — covers every ingredient used in the 50-recipe seed."""

# (name, category, unit, base_price_per_unit, allergens, is_perishable)
INGREDIENTS = [
    # ---- Grains & Flours ----
    ("Basmati Rice",        "grain",    "g",  "0.20", [],            False),
    ("Sona Masoori Rice",   "grain",    "g",  "0.12", [],            False),
    ("Idli Rice",           "grain",    "g",  "0.13", [],            False),
    ("Poha (Flattened Rice)","grain",   "g",  "0.18", [],            False),
    ("Wheat Flour (Atta)",  "grain",    "g",  "0.08", ["gluten"],    False),
    ("Maida (All-purpose)", "grain",    "g",  "0.10", ["gluten"],    False),
    ("Besan (Gram Flour)",  "grain",    "g",  "0.16", [],            False),
    ("Rava (Semolina)",     "grain",    "g",  "0.14", ["gluten"],    False),
    ("Vermicelli",          "grain",    "g",  "0.20", ["gluten"],    False),
    ("Makki Atta (Cornmeal)","grain",   "g",  "0.12", [],            False),

    # ---- Dals & Pulses ----
    ("Toor Dal",            "dal",      "g",  "0.22", [],            False),
    ("Moong Dal",           "dal",      "g",  "0.20", [],            False),
    ("Chana Dal",           "dal",      "g",  "0.18", [],            False),
    ("Urad Dal",            "dal",      "g",  "0.24", [],            False),
    ("Masoor Dal",          "dal",      "g",  "0.19", [],            False),
    ("Rajma (Kidney Beans)","dal",      "g",  "0.25", [],            False),
    ("Chickpeas (Kabuli)",  "dal",      "g",  "0.22", [],            False),
    ("Black Chana",         "dal",      "g",  "0.20", [],            False),

    # ---- Vegetables ----
    ("Onion",               "vegetable","g",  "0.06", [],            True),
    ("Tomato",              "vegetable","g",  "0.08", [],            True),
    ("Potato",              "vegetable","g",  "0.05", [],            True),
    ("Cauliflower",         "vegetable","g",  "0.07", [],            True),
    ("Spinach",             "vegetable","g",  "0.10", [],            True),
    ("Methi (Fenugreek)",   "vegetable","g",  "0.20", [],            True),
    ("Bhindi (Okra)",       "vegetable","g",  "0.12", [],            True),
    ("Brinjal (Eggplant)",  "vegetable","g",  "0.09", [],            True),
    ("Carrot",              "vegetable","g",  "0.10", [],            True),
    ("Green Peas",          "vegetable","g",  "0.18", [],            True),
    ("Cabbage",             "vegetable","g",  "0.06", [],            True),
    ("Bottle Gourd (Lauki)","vegetable","g",  "0.07", [],            True),
    ("Drumstick",           "vegetable","g",  "0.18", [],            True),
    ("Capsicum",            "vegetable","g",  "0.12", [],            True),
    ("Lemon",               "vegetable","piece","6.00",[],           True),

    # ---- Meat / Eggs ----
    ("Chicken",             "meat",     "g",  "0.35", [],            True),
    ("Mutton",              "meat",     "g",  "0.60", [],            True),
    ("Fish",                "meat",     "g",  "0.50", ["fish"],      True),
    ("Prawns",              "meat",     "g",  "0.70", ["shellfish"], True),
    ("Egg",                 "meat",     "piece","8.00",["egg"],      True),

    # ---- Dairy ----
    ("Milk",                "dairy",    "ml", "0.06", ["dairy"],     True),
    ("Yogurt",              "dairy",    "ml", "0.15", ["dairy"],     True),
    ("Paneer",              "dairy",    "g",  "0.45", ["dairy"],     True),
    ("Ghee",                "dairy",    "ml", "0.80", ["dairy"],     False),
    ("Butter",              "dairy",    "g",  "0.55", ["dairy"],     True),
    ("Cream",               "dairy",    "ml", "0.60", ["dairy"],     True),
    ("Khoya (Mawa)",        "dairy",    "g",  "0.70", ["dairy"],     True),
    ("Coconut Milk",        "dairy",    "ml", "0.25", [],            False),

    # ---- Spices & Masalas ----
    ("Salt",                "spice",    "g",  "0.02", [],            False),
    ("Turmeric Powder",     "spice",    "g",  "0.50", [],            False),
    ("Red Chili Powder",    "spice",    "g",  "0.60", [],            False),
    ("Coriander Powder",    "spice",    "g",  "0.45", [],            False),
    ("Cumin Powder",        "spice",    "g",  "0.65", [],            False),
    ("Garam Masala",        "spice",    "g",  "1.00", [],            False),
    ("Biryani Masala",      "spice",    "g",  "1.20", [],            False),
    ("Sambar Powder",       "spice",    "g",  "0.90", [],            False),
    ("Rasam Powder",        "spice",    "g",  "0.95", [],            False),
    ("Chaat Masala",        "spice",    "g",  "1.10", [],            False),
    ("Pav Bhaji Masala",    "spice",    "g",  "1.10", [],            False),
    ("Kasuri Methi",        "spice",    "g",  "1.50", [],            False),
    ("Mustard Seeds",       "spice",    "g",  "0.50", [],            False),
    ("Cumin Seeds",         "spice",    "g",  "0.55", [],            False),
    ("Hing (Asafoetida)",   "spice",    "g",  "5.00", [],            False),
    ("Bay Leaf",            "spice",    "g",  "1.20", [],            False),
    ("Cinnamon Stick",      "spice",    "g",  "2.00", [],            False),
    ("Cardamom (Green)",    "spice",    "g",  "8.00", [],            False),
    ("Cloves",              "spice",    "g",  "3.50", [],            False),
    ("Black Pepper",        "spice",    "g",  "2.50", [],            False),
    ("Tamarind",            "spice",    "g",  "0.40", [],            False),
    ("Saffron",             "spice",    "g",  "150.00",[],           False),
    ("Curry Leaves",        "garnish",  "g",  "0.50", [],            True),

    # ---- Aromatics & Garnish ----
    ("Garlic",              "aromatic", "g",  "0.30", [],            True),
    ("Ginger",              "aromatic", "g",  "0.25", [],            True),
    ("Green Chili",         "aromatic", "g",  "0.40", [],            True),
    ("Mint Leaves",         "garnish",  "g",  "0.40", [],            True),
    ("Coriander Leaves",    "garnish",  "g",  "0.30", [],            True),

    # ---- Oils & Fats ----
    ("Mustard Oil",         "oil",      "ml", "0.18", [],            False),
    ("Sunflower Oil",       "oil",      "ml", "0.15", [],            False),
    ("Coconut Oil",         "oil",      "ml", "0.30", [],            False),

    # ---- Sweets ----
    ("Sugar",               "sweetener","g",  "0.05", [],            False),
    ("Jaggery",             "sweetener","g",  "0.10", [],            False),
    ("Cashews",             "nut",      "g",  "1.20", ["tree-nut"],  False),
    ("Raisins",             "nut",      "g",  "0.80", [],            False),
    ("Almonds",             "nut",      "g",  "1.40", ["tree-nut"],  False),
    ("Pistachio",           "nut",      "g",  "1.80", ["tree-nut"],  False),
    ("Coconut (Grated)",    "nut",      "g",  "0.35", [],            False),

    # ---- Misc ----
    ("Pav Bread",           "bakery",   "piece","8.00",["gluten"],   True),
    ("Tortilla Chips",      "snack",    "g",  "0.50", ["gluten"],    False),
    ("Sev",                 "snack",    "g",  "0.40", [],            False),
    ("Puri Shells",         "snack",    "piece","4.00",["gluten"],   False),
]
