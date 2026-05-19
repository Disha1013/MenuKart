"""50 curated Indian recipes.

Schema per recipe:
    name, slug, cuisine, description, calories, prep, cook, tags, ingredients[(name, qty_per_4_servings)]

Quantities are in the unit declared in scripts/seed_data/ingredients.py
(grams for solids, ml for liquids, piece for countables).
"""

RECIPES = [
    # ===================== NORTH INDIAN =====================
    {
        "name": "Chicken Biryani", "slug": "chicken-biryani", "cuisine": "north-indian",
        "description": "Aromatic basmati rice layered with marinated chicken and whole spices.",
        "calories": 620, "prep": 20, "cook": 45, "tags": ["halal"],
        "ingredients": [
            ("Basmati Rice", 250), ("Chicken", 200), ("Onion", 100), ("Tomato", 75),
            ("Ghee", 30), ("Biryani Masala", 15), ("Yogurt", 80), ("Mint Leaves", 10),
            ("Coriander Leaves", 10), ("Ginger", 10), ("Garlic", 10), ("Bay Leaf", 1),
            ("Saffron", 0.2), ("Salt", 5),
        ],
    },
    {
        "name": "Paneer Butter Masala", "slug": "paneer-butter-masala", "cuisine": "north-indian",
        "description": "Cubes of paneer in a creamy tomato-cashew gravy enriched with butter.",
        "calories": 480, "prep": 15, "cook": 25, "tags": ["veg"],
        "ingredients": [
            ("Paneer", 300), ("Tomato", 400), ("Onion", 100), ("Butter", 40),
            ("Cream", 80), ("Cashews", 30), ("Ginger", 10), ("Garlic", 10),
            ("Garam Masala", 5), ("Red Chili Powder", 5), ("Kasuri Methi", 3), ("Salt", 5),
        ],
    },
    {
        "name": "Dal Makhani", "slug": "dal-makhani", "cuisine": "north-indian",
        "description": "Slow-cooked black urad dal and kidney beans with butter and cream.",
        "calories": 410, "prep": 480, "cook": 60, "tags": ["veg"],
        "ingredients": [
            ("Urad Dal", 150), ("Rajma (Kidney Beans)", 50), ("Tomato", 200),
            ("Onion", 80), ("Butter", 40), ("Cream", 60), ("Ginger", 10),
            ("Garlic", 10), ("Garam Masala", 5), ("Red Chili Powder", 5), ("Salt", 5),
        ],
    },
    {
        "name": "Rajma Chawal", "slug": "rajma-chawal", "cuisine": "north-indian",
        "description": "Kidney bean curry served with steamed rice — Punjabi comfort food.",
        "calories": 520, "prep": 360, "cook": 45, "tags": ["veg"],
        "ingredients": [
            ("Rajma (Kidney Beans)", 200), ("Basmati Rice", 200), ("Tomato", 250),
            ("Onion", 100), ("Ginger", 10), ("Garlic", 10), ("Garam Masala", 5),
            ("Cumin Powder", 5), ("Red Chili Powder", 5), ("Sunflower Oil", 30), ("Salt", 5),
        ],
    },
    {
        "name": "Aloo Gobi", "slug": "aloo-gobi", "cuisine": "north-indian",
        "description": "Dry curry of potato and cauliflower with turmeric and cumin.",
        "calories": 280, "prep": 10, "cook": 25, "tags": ["veg", "vegan", "jain"],
        "ingredients": [
            ("Potato", 300), ("Cauliflower", 400), ("Onion", 100), ("Tomato", 150),
            ("Turmeric Powder", 3), ("Cumin Seeds", 3), ("Red Chili Powder", 5),
            ("Coriander Powder", 5), ("Sunflower Oil", 30), ("Salt", 5),
        ],
    },
    {
        "name": "Chana Masala", "slug": "chana-masala", "cuisine": "north-indian",
        "description": "Spiced chickpea curry in a tangy onion-tomato gravy.",
        "calories": 380, "prep": 480, "cook": 35, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Chickpeas (Kabuli)", 200), ("Tomato", 250), ("Onion", 150),
            ("Ginger", 10), ("Garlic", 10), ("Garam Masala", 5),
            ("Chaat Masala", 3), ("Sunflower Oil", 30), ("Salt", 5),
        ],
    },
    {
        "name": "Butter Chicken", "slug": "butter-chicken", "cuisine": "north-indian",
        "description": "Tandoor-style chicken in a velvety tomato-butter cream sauce.",
        "calories": 590, "prep": 60, "cook": 30, "tags": ["halal"],
        "ingredients": [
            ("Chicken", 600), ("Tomato", 400), ("Butter", 60), ("Cream", 100),
            ("Yogurt", 100), ("Cashews", 30), ("Garam Masala", 5),
            ("Red Chili Powder", 5), ("Kasuri Methi", 3), ("Ginger", 10), ("Garlic", 10), ("Salt", 5),
        ],
    },
    {
        "name": "Palak Paneer", "slug": "palak-paneer", "cuisine": "north-indian",
        "description": "Paneer cubes simmered in a spinach gravy with garam masala.",
        "calories": 360, "prep": 15, "cook": 25, "tags": ["veg"],
        "ingredients": [
            ("Paneer", 250), ("Spinach", 500), ("Onion", 80), ("Tomato", 100),
            ("Cream", 40), ("Garam Masala", 5), ("Cumin Seeds", 3),
            ("Ginger", 10), ("Garlic", 10), ("Sunflower Oil", 30), ("Salt", 5),
        ],
    },
    {
        "name": "Bhindi Masala", "slug": "bhindi-masala", "cuisine": "north-indian",
        "description": "Stir-fried okra with onions, tomatoes and dry spices.",
        "calories": 240, "prep": 10, "cook": 20, "tags": ["veg", "vegan", "jain"],
        "ingredients": [
            ("Bhindi (Okra)", 400), ("Onion", 150), ("Tomato", 100),
            ("Turmeric Powder", 3), ("Coriander Powder", 5),
            ("Red Chili Powder", 5), ("Sunflower Oil", 40), ("Salt", 5),
        ],
    },
    {
        "name": "Aloo Paratha", "slug": "aloo-paratha", "cuisine": "north-indian",
        "description": "Whole-wheat flatbread stuffed with spiced mashed potato.",
        "calories": 350, "prep": 20, "cook": 20, "tags": ["veg"],
        "ingredients": [
            ("Wheat Flour (Atta)", 300), ("Potato", 400), ("Ghee", 40),
            ("Green Chili", 5), ("Coriander Leaves", 10), ("Garam Masala", 3),
            ("Cumin Powder", 3), ("Salt", 5),
        ],
    },

    # ===================== SOUTH INDIAN =====================
    {
        "name": "Masala Dosa", "slug": "masala-dosa", "cuisine": "south-indian",
        "description": "Crispy fermented crepe filled with spiced potato.",
        "calories": 320, "prep": 600, "cook": 30, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Idli Rice", 200), ("Urad Dal", 100), ("Potato", 400),
            ("Onion", 100), ("Mustard Seeds", 3), ("Curry Leaves", 5),
            ("Turmeric Powder", 3), ("Coconut Oil", 30), ("Salt", 5),
        ],
    },
    {
        "name": "Idli Sambar", "slug": "idli-sambar", "cuisine": "south-indian",
        "description": "Steamed rice cakes paired with tangy lentil-vegetable stew.",
        "calories": 340, "prep": 600, "cook": 30, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Idli Rice", 250), ("Urad Dal", 100), ("Toor Dal", 150),
            ("Tamarind", 15), ("Sambar Powder", 15), ("Drumstick", 100),
            ("Tomato", 100), ("Mustard Seeds", 3), ("Curry Leaves", 5), ("Salt", 5),
        ],
    },
    {
        "name": "Medu Vada", "slug": "medu-vada", "cuisine": "south-indian",
        "description": "Crispy savoury doughnuts made from spiced urad dal batter.",
        "calories": 280, "prep": 30, "cook": 20, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Urad Dal", 200), ("Green Chili", 5), ("Ginger", 5),
            ("Curry Leaves", 5), ("Black Pepper", 2), ("Coconut Oil", 200), ("Salt", 5),
        ],
    },
    {
        "name": "Rasam", "slug": "rasam", "cuisine": "south-indian",
        "description": "Light tamarind-tomato broth tempered with cumin and curry leaves.",
        "calories": 110, "prep": 10, "cook": 20, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Toor Dal", 50), ("Tomato", 300), ("Tamarind", 15),
            ("Rasam Powder", 15), ("Curry Leaves", 5), ("Coriander Leaves", 10),
            ("Mustard Seeds", 3), ("Cumin Seeds", 3), ("Hing (Asafoetida)", 1), ("Salt", 5),
        ],
    },
    {
        "name": "Coconut Chutney", "slug": "coconut-chutney", "cuisine": "south-indian",
        "description": "Fresh coconut and roasted dal chutney with curry leaf tempering.",
        "calories": 150, "prep": 5, "cook": 5, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Coconut (Grated)", 200), ("Urad Dal", 30), ("Green Chili", 5),
            ("Curry Leaves", 5), ("Mustard Seeds", 3), ("Coconut Oil", 15), ("Salt", 3),
        ],
    },
    {
        "name": "Vegetable Sambar", "slug": "vegetable-sambar", "cuisine": "south-indian",
        "description": "Toor dal stew with mixed vegetables and sambar masala.",
        "calories": 220, "prep": 10, "cook": 30, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Toor Dal", 200), ("Carrot", 100), ("Drumstick", 100), ("Brinjal (Eggplant)", 100),
            ("Tamarind", 15), ("Sambar Powder", 15), ("Curry Leaves", 5),
            ("Mustard Seeds", 3), ("Coconut Oil", 15), ("Salt", 5),
        ],
    },
    {
        "name": "Tomato Rice", "slug": "tomato-rice", "cuisine": "south-indian",
        "description": "Spiced rice cooked with tomatoes and a tempering of mustard seeds.",
        "calories": 380, "prep": 10, "cook": 25, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Sona Masoori Rice", 250), ("Tomato", 300), ("Onion", 100),
            ("Mustard Seeds", 3), ("Curry Leaves", 5), ("Red Chili Powder", 5),
            ("Turmeric Powder", 2), ("Coconut Oil", 30), ("Salt", 5),
        ],
    },
    {
        "name": "Curd Rice", "slug": "curd-rice", "cuisine": "south-indian",
        "description": "Cooling yogurt rice tempered with mustard, ginger and curry leaves.",
        "calories": 290, "prep": 5, "cook": 20, "tags": ["veg"],
        "ingredients": [
            ("Sona Masoori Rice", 250), ("Yogurt", 400), ("Ginger", 10),
            ("Green Chili", 5), ("Mustard Seeds", 3), ("Curry Leaves", 5),
            ("Coriander Leaves", 5), ("Salt", 3),
        ],
    },
    {
        "name": "Hyderabadi Mutton Biryani", "slug": "hyderabadi-mutton-biryani", "cuisine": "south-indian",
        "description": "Dum-cooked mutton biryani with saffron, mint and fried onions.",
        "calories": 720, "prep": 90, "cook": 90, "tags": ["halal"],
        "ingredients": [
            ("Basmati Rice", 300), ("Mutton", 500), ("Yogurt", 200), ("Onion", 200),
            ("Ghee", 60), ("Biryani Masala", 20), ("Saffron", 0.3),
            ("Mint Leaves", 15), ("Coriander Leaves", 15), ("Ginger", 15),
            ("Garlic", 15), ("Bay Leaf", 2), ("Salt", 8),
        ],
    },
    {
        "name": "Mysore Pak", "slug": "mysore-pak", "cuisine": "south-indian",
        "description": "Rich besan-ghee fudge from Karnataka.",
        "calories": 480, "prep": 5, "cook": 25, "tags": ["veg"],
        "ingredients": [("Besan (Gram Flour)", 200), ("Ghee", 250), ("Sugar", 250), ("Cardamom (Green)", 2)],
    },

    # ===================== BENGALI =====================
    {
        "name": "Macher Jhol", "slug": "macher-jhol", "cuisine": "bengali",
        "description": "Light Bengali fish curry with potatoes and nigella spices.",
        "calories": 320, "prep": 15, "cook": 30, "tags": [],
        "ingredients": [
            ("Fish", 500), ("Potato", 200), ("Tomato", 150), ("Onion", 80),
            ("Turmeric Powder", 5), ("Mustard Oil", 40), ("Ginger", 10),
            ("Green Chili", 5), ("Coriander Leaves", 10), ("Salt", 5),
        ],
    },
    {
        "name": "Chicken Kosha", "slug": "chicken-kosha", "cuisine": "bengali",
        "description": "Slow-cooked Bengali chicken curry with deep onion-spice gravy.",
        "calories": 540, "prep": 20, "cook": 45, "tags": ["halal"],
        "ingredients": [
            ("Chicken", 700), ("Onion", 300), ("Tomato", 150), ("Yogurt", 100),
            ("Mustard Oil", 50), ("Garam Masala", 5), ("Turmeric Powder", 3),
            ("Red Chili Powder", 5), ("Ginger", 15), ("Garlic", 15), ("Salt", 6),
        ],
    },
    {
        "name": "Cholar Dal", "slug": "cholar-dal", "cuisine": "bengali",
        "description": "Sweet-savoury chana dal with coconut, raisins and ghee.",
        "calories": 360, "prep": 10, "cook": 35, "tags": ["veg"],
        "ingredients": [
            ("Chana Dal", 250), ("Coconut (Grated)", 50), ("Raisins", 20),
            ("Ghee", 30), ("Bay Leaf", 1), ("Cumin Seeds", 3),
            ("Cinnamon Stick", 2), ("Cardamom (Green)", 2), ("Sugar", 15), ("Salt", 5),
        ],
    },
    {
        "name": "Mishti Doi", "slug": "mishti-doi", "cuisine": "bengali",
        "description": "Sweetened, caramelised yogurt set in earthen pots.",
        "calories": 250, "prep": 10, "cook": 480, "tags": ["veg"],
        "ingredients": [("Milk", 1000), ("Yogurt", 100), ("Jaggery", 150)],
    },

    # ===================== GUJARATI =====================
    {
        "name": "Dhokla", "slug": "dhokla", "cuisine": "gujarati",
        "description": "Steamed savoury cake of fermented besan, tempered with mustard.",
        "calories": 220, "prep": 240, "cook": 25, "tags": ["veg"],
        "ingredients": [
            ("Besan (Gram Flour)", 250), ("Yogurt", 150), ("Mustard Seeds", 3),
            ("Curry Leaves", 5), ("Green Chili", 5), ("Sugar", 15),
            ("Sunflower Oil", 20), ("Salt", 5),
        ],
    },
    {
        "name": "Khandvi", "slug": "khandvi", "cuisine": "gujarati",
        "description": "Soft besan-yogurt rolls tempered with mustard seeds and curry leaves.",
        "calories": 200, "prep": 15, "cook": 20, "tags": ["veg"],
        "ingredients": [
            ("Besan (Gram Flour)", 150), ("Yogurt", 300), ("Turmeric Powder", 2),
            ("Mustard Seeds", 3), ("Curry Leaves", 5), ("Coconut (Grated)", 20),
            ("Sunflower Oil", 15), ("Salt", 4),
        ],
    },
    {
        "name": "Undhiyu", "slug": "undhiyu", "cuisine": "gujarati",
        "description": "Mixed winter vegetable casserole from Surat with methi muthia.",
        "calories": 420, "prep": 30, "cook": 60, "tags": ["veg"],
        "ingredients": [
            ("Potato", 200), ("Brinjal (Eggplant)", 200), ("Green Peas", 100),
            ("Bottle Gourd (Lauki)", 200), ("Methi (Fenugreek)", 50),
            ("Besan (Gram Flour)", 80), ("Coconut (Grated)", 50),
            ("Sunflower Oil", 60), ("Salt", 6), ("Green Chili", 5),
        ],
    },
    {
        "name": "Thepla", "slug": "thepla", "cuisine": "gujarati",
        "description": "Soft methi-spiced whole-wheat flatbreads, great for travel.",
        "calories": 200, "prep": 15, "cook": 20, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Wheat Flour (Atta)", 300), ("Methi (Fenugreek)", 100), ("Yogurt", 80),
            ("Turmeric Powder", 2), ("Red Chili Powder", 3), ("Sunflower Oil", 30), ("Salt", 4),
        ],
    },

    # ===================== MAHARASHTRIAN =====================
    {
        "name": "Pav Bhaji", "slug": "pav-bhaji", "cuisine": "maharashtrian",
        "description": "Mashed vegetable curry served with buttered pav bread.",
        "calories": 510, "prep": 20, "cook": 30, "tags": ["veg"],
        "ingredients": [
            ("Potato", 300), ("Cauliflower", 200), ("Green Peas", 100),
            ("Tomato", 300), ("Onion", 150), ("Butter", 60),
            ("Pav Bhaji Masala", 15), ("Pav Bread", 8), ("Lemon", 1), ("Salt", 5),
        ],
    },
    {
        "name": "Misal Pav", "slug": "misal-pav", "cuisine": "maharashtrian",
        "description": "Spicy sprouted-bean curry topped with sev, onion and pav.",
        "calories": 540, "prep": 20, "cook": 40, "tags": ["veg"],
        "ingredients": [
            ("Black Chana", 200), ("Onion", 100), ("Tomato", 150),
            ("Pav Bhaji Masala", 10), ("Sev", 50), ("Pav Bread", 8),
            ("Lemon", 1), ("Coriander Leaves", 10), ("Sunflower Oil", 30), ("Salt", 5),
        ],
    },
    {
        "name": "Sabudana Khichdi", "slug": "sabudana-khichdi", "cuisine": "maharashtrian",
        "description": "Fasting-friendly tapioca pearls with peanuts and potatoes.",
        "calories": 380, "prep": 240, "cook": 15, "tags": ["veg", "jain"],
        "ingredients": [
            ("Poha (Flattened Rice)", 200), ("Potato", 200), ("Cashews", 40),
            ("Cumin Seeds", 3), ("Green Chili", 5), ("Coriander Leaves", 10),
            ("Ghee", 30), ("Salt", 4),
        ],
    },

    # ===================== PUNJABI =====================
    {
        "name": "Sarson Ka Saag", "slug": "sarson-ka-saag", "cuisine": "punjabi",
        "description": "Slow-cooked mustard greens with spinach and ghee.",
        "calories": 320, "prep": 20, "cook": 60, "tags": ["veg"],
        "ingredients": [
            ("Spinach", 400), ("Methi (Fenugreek)", 100), ("Onion", 100),
            ("Tomato", 100), ("Ghee", 50), ("Ginger", 15), ("Garlic", 15),
            ("Salt", 5),
        ],
    },
    {
        "name": "Makki di Roti", "slug": "makki-di-roti", "cuisine": "punjabi",
        "description": "Yellow cornmeal flatbreads, the partner to sarson ka saag.",
        "calories": 260, "prep": 15, "cook": 20, "tags": ["veg"],
        "ingredients": [("Makki Atta (Cornmeal)", 200), ("Ghee", 40), ("Salt", 3)],
    },
    {
        "name": "Amritsari Chole", "slug": "amritsari-chole", "cuisine": "punjabi",
        "description": "Dark, spicy chickpea curry with whole spices and tea-infused colour.",
        "calories": 420, "prep": 480, "cook": 50, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Chickpeas (Kabuli)", 250), ("Onion", 150), ("Tomato", 200),
            ("Ginger", 15), ("Garlic", 15), ("Garam Masala", 6),
            ("Chaat Masala", 3), ("Sunflower Oil", 40), ("Salt", 5),
        ],
    },
    {
        "name": "Sweet Lassi", "slug": "sweet-lassi", "cuisine": "punjabi",
        "description": "Cooling yogurt drink sweetened with sugar and cardamom.",
        "calories": 240, "prep": 5, "cook": 0, "tags": ["veg"],
        "ingredients": [("Yogurt", 600), ("Milk", 200), ("Sugar", 60), ("Cardamom (Green)", 2)],
    },

    # ===================== SNACKS / CHAAT =====================
    {
        "name": "Pani Puri", "slug": "pani-puri", "cuisine": "snack",
        "description": "Crisp puri shells stuffed with potato, chickpeas and tangy mint water.",
        "calories": 230, "prep": 20, "cook": 0, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Puri Shells", 24), ("Potato", 200), ("Chickpeas (Kabuli)", 100),
            ("Mint Leaves", 30), ("Coriander Leaves", 20), ("Tamarind", 30),
            ("Chaat Masala", 5), ("Lemon", 1), ("Salt", 5),
        ],
    },
    {
        "name": "Bhel Puri", "slug": "bhel-puri", "cuisine": "snack",
        "description": "Mumbai street-style puffed rice salad with tamarind chutney.",
        "calories": 260, "prep": 10, "cook": 0, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Poha (Flattened Rice)", 200), ("Sev", 50), ("Onion", 80),
            ("Tomato", 80), ("Coriander Leaves", 15), ("Tamarind", 30),
            ("Chaat Masala", 5), ("Lemon", 1), ("Salt", 4),
        ],
    },
    {
        "name": "Samosa", "slug": "samosa", "cuisine": "snack",
        "description": "Crisp pastry parcels filled with spiced potato and peas.",
        "calories": 270, "prep": 30, "cook": 30, "tags": ["veg"],
        "ingredients": [
            ("Maida (All-purpose)", 250), ("Potato", 300), ("Green Peas", 100),
            ("Cumin Seeds", 3), ("Garam Masala", 5), ("Green Chili", 5),
            ("Sunflower Oil", 300), ("Salt", 5),
        ],
    },
    {
        "name": "Aloo Tikki", "slug": "aloo-tikki", "cuisine": "snack",
        "description": "Pan-fried spiced potato patties.",
        "calories": 220, "prep": 15, "cook": 20, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Potato", 500), ("Coriander Leaves", 10), ("Green Chili", 5),
            ("Chaat Masala", 3), ("Cumin Powder", 3), ("Sunflower Oil", 40), ("Salt", 5),
        ],
    },
    {
        "name": "Vada Pav", "slug": "vada-pav", "cuisine": "snack",
        "description": "Mumbai burger — spiced potato fritter in pav bread with chutneys.",
        "calories": 380, "prep": 20, "cook": 25, "tags": ["veg"],
        "ingredients": [
            ("Potato", 400), ("Besan (Gram Flour)", 150), ("Pav Bread", 4),
            ("Mustard Seeds", 3), ("Curry Leaves", 5), ("Green Chili", 5),
            ("Sunflower Oil", 200), ("Salt", 4),
        ],
    },

    # ===================== SWEETS =====================
    {
        "name": "Gulab Jamun", "slug": "gulab-jamun", "cuisine": "sweet",
        "description": "Fried milk-solid balls soaked in cardamom-rose sugar syrup.",
        "calories": 380, "prep": 20, "cook": 30, "tags": ["veg"],
        "ingredients": [
            ("Khoya (Mawa)", 250), ("Maida (All-purpose)", 30), ("Sugar", 400),
            ("Cardamom (Green)", 2), ("Ghee", 200),
        ],
    },
    {
        "name": "Kheer", "slug": "kheer", "cuisine": "sweet",
        "description": "Slow-cooked rice pudding with milk, sugar, cardamom and nuts.",
        "calories": 320, "prep": 5, "cook": 45, "tags": ["veg"],
        "ingredients": [
            ("Basmati Rice", 100), ("Milk", 1000), ("Sugar", 120),
            ("Cardamom (Green)", 2), ("Cashews", 20), ("Raisins", 20),
        ],
    },
    {
        "name": "Carrot Halwa", "slug": "carrot-halwa", "cuisine": "sweet",
        "description": "Grated carrots cooked in milk and ghee with cardamom and nuts.",
        "calories": 360, "prep": 10, "cook": 45, "tags": ["veg"],
        "ingredients": [
            ("Carrot", 600), ("Milk", 500), ("Sugar", 150), ("Ghee", 60),
            ("Cardamom (Green)", 2), ("Cashews", 30), ("Almonds", 30),
        ],
    },

    # ===================== BREAKFAST =====================
    {
        "name": "Upma", "slug": "upma", "cuisine": "south-indian",
        "description": "Savoury semolina porridge with vegetables and tempering.",
        "calories": 280, "prep": 5, "cook": 15, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Rava (Semolina)", 200), ("Onion", 100), ("Carrot", 80),
            ("Green Peas", 50), ("Mustard Seeds", 3), ("Curry Leaves", 5),
            ("Urad Dal", 10), ("Coconut Oil", 25), ("Salt", 4),
        ],
    },
    {
        "name": "Poha", "slug": "poha", "cuisine": "maharashtrian",
        "description": "Flattened rice tempered with mustard, turmeric and peanuts.",
        "calories": 260, "prep": 5, "cook": 15, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Poha (Flattened Rice)", 250), ("Onion", 100), ("Potato", 100),
            ("Mustard Seeds", 3), ("Curry Leaves", 5), ("Turmeric Powder", 2),
            ("Lemon", 1), ("Sunflower Oil", 25), ("Salt", 4),
        ],
    },
    {
        "name": "Vermicelli Upma", "slug": "vermicelli-upma", "cuisine": "south-indian",
        "description": "Roasted vermicelli with vegetables and a curry-leaf tempering.",
        "calories": 290, "prep": 5, "cook": 15, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Vermicelli", 200), ("Onion", 80), ("Carrot", 80),
            ("Green Peas", 50), ("Mustard Seeds", 3), ("Curry Leaves", 5),
            ("Coconut Oil", 25), ("Salt", 4),
        ],
    },
    {
        "name": "Anda Bhurji", "slug": "anda-bhurji", "cuisine": "north-indian",
        "description": "Indian-style spiced scrambled eggs with onions and tomatoes.",
        "calories": 320, "prep": 5, "cook": 15, "tags": ["halal"],
        "ingredients": [
            ("Egg", 6), ("Onion", 150), ("Tomato", 100),
            ("Green Chili", 5), ("Turmeric Powder", 2), ("Garam Masala", 3),
            ("Coriander Leaves", 10), ("Butter", 30), ("Salt", 4),
        ],
    },
    {
        "name": "Veg Pulao", "slug": "veg-pulao", "cuisine": "north-indian",
        "description": "Fragrant basmati rice cooked with mixed vegetables and whole spices.",
        "calories": 410, "prep": 15, "cook": 30, "tags": ["veg", "vegan", "jain"],
        "ingredients": [
            ("Basmati Rice", 250), ("Carrot", 100), ("Green Peas", 100),
            ("Onion", 100), ("Bay Leaf", 1), ("Cinnamon Stick", 2),
            ("Cardamom (Green)", 2), ("Cloves", 1), ("Ghee", 30), ("Salt", 5),
        ],
    },
    {
        "name": "Chicken Curry", "slug": "chicken-curry", "cuisine": "north-indian",
        "description": "Home-style chicken curry with onion-tomato masala.",
        "calories": 480, "prep": 15, "cook": 35, "tags": ["halal"],
        "ingredients": [
            ("Chicken", 700), ("Onion", 200), ("Tomato", 200),
            ("Yogurt", 80), ("Ginger", 15), ("Garlic", 15),
            ("Garam Masala", 5), ("Red Chili Powder", 5), ("Turmeric Powder", 3),
            ("Sunflower Oil", 40), ("Coriander Leaves", 10), ("Salt", 5),
        ],
    },
    {
        "name": "Fish Curry (Coconut)", "slug": "fish-curry-coconut", "cuisine": "south-indian",
        "description": "Kerala-style fish curry simmered in coconut milk with curry leaves.",
        "calories": 360, "prep": 15, "cook": 25, "tags": [],
        "ingredients": [
            ("Fish", 500), ("Coconut Milk", 300), ("Onion", 100),
            ("Tomato", 100), ("Tamarind", 10), ("Turmeric Powder", 3),
            ("Red Chili Powder", 5), ("Curry Leaves", 5), ("Coconut Oil", 30),
            ("Ginger", 10), ("Salt", 5),
        ],
    },
    {
        "name": "Prawn Masala", "slug": "prawn-masala", "cuisine": "south-indian",
        "description": "Quick prawn stir-fry in a spicy tomato-onion masala.",
        "calories": 340, "prep": 15, "cook": 20, "tags": [],
        "ingredients": [
            ("Prawns", 400), ("Onion", 150), ("Tomato", 150),
            ("Ginger", 10), ("Garlic", 10), ("Red Chili Powder", 5),
            ("Coriander Powder", 5), ("Garam Masala", 3), ("Coconut Oil", 30),
            ("Curry Leaves", 5), ("Salt", 5),
        ],
    },
    {
        "name": "Egg Curry", "slug": "egg-curry", "cuisine": "north-indian",
        "description": "Hard-boiled eggs simmered in a spiced onion-tomato gravy.",
        "calories": 380, "prep": 10, "cook": 25, "tags": ["halal"],
        "ingredients": [
            ("Egg", 6), ("Onion", 150), ("Tomato", 200),
            ("Ginger", 10), ("Garlic", 10), ("Garam Masala", 5),
            ("Turmeric Powder", 3), ("Red Chili Powder", 5),
            ("Sunflower Oil", 30), ("Salt", 5),
        ],
    },
    {
        "name": "Cabbage Sabzi", "slug": "cabbage-sabzi", "cuisine": "north-indian",
        "description": "Quick stir-fried cabbage with cumin, turmeric and green peas.",
        "calories": 180, "prep": 10, "cook": 15, "tags": ["veg", "vegan", "jain"],
        "ingredients": [
            ("Cabbage", 500), ("Green Peas", 100), ("Cumin Seeds", 3),
            ("Turmeric Powder", 2), ("Green Chili", 5),
            ("Sunflower Oil", 25), ("Salt", 4),
        ],
    },
    {
        "name": "Capsicum Masala", "slug": "capsicum-masala", "cuisine": "north-indian",
        "description": "Capsicum cubes tossed with besan and aromatic spices.",
        "calories": 220, "prep": 10, "cook": 15, "tags": ["veg", "vegan"],
        "ingredients": [
            ("Capsicum", 400), ("Besan (Gram Flour)", 50), ("Onion", 100),
            ("Turmeric Powder", 2), ("Coriander Powder", 5),
            ("Red Chili Powder", 5), ("Sunflower Oil", 30), ("Salt", 4),
        ],
    },
]
