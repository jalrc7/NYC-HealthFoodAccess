import re
import pandas as pd
import numpy as np

# --------------------------------------------------
# 1. Clean store names / text fields
# --------------------------------------------------

def clean_text(value):
    """
    Cleans raw text so keyword matching is easier.
    Example:
    'TRADER JOE'S EAST INC.' -> 'trader joes east'
    """
    
    if pd.isna(value):
        return ""
    
    value = str(value).lower()
    
    # Normalize common symbols
    value = value.replace("&", " and ")
    
    # Remove legal/business suffixes
    value = re.sub(
        r"\b(llc|inc|corp|corporation|co|company|ltd|limited|pllc|lp|llp|llc\.)\b",
        " ",
        value
    )
    
    # Remove punctuation/symbols
    value = re.sub(r"[^a-z0-9\s]", " ", value)
    
    # Remove extra spaces
    value = re.sub(r"\s+", " ", value).strip()
    
    return value


def contains_any(text, keywords):
    """
    Returns True if any keyword appears in the text.
    """
    return any(k in text for k in keywords)


# --------------------------------------------------
# 2. Keyword groups
# --------------------------------------------------

HEALTHY_CHAIN_GROCERY_KEYWORDS = [
    # Major grocery / supermarket chains
    "trader joe",
    "trader joes",
    "whole foods",
    "whole food",
    "aldi",
    "wegmans",
    "food bazaar",
    "key food",
    "keyfood",
    "ctown",
    "c town",
    "c-town",
    "associated",
    "met fresh",
    "metfresh",
    "met food",
    "metfood",
    "stop and shop",
    "shoprite",
    "shop rite",
    "western beef",
    "foodtown",
    "food town",
    "fine fare",
    "fairway",
    "gristedes",
    "dagostino",
    "d agostino",
    "pioneer",
    "pathmark",
    "bravo supermarket",
    "bravo market",
    "city fresh",
    "city acres",
    "urban market",
    "brooklyn harvest",
    "fresh direct",
    "freshdirect",
    "food universe",
    "checos food universe",
    "fresh n save",
    "fresh and save",
    "super foodtown",
    "ideal food basket",
    "ideal supermarket",
    "seasons",
    "costco",
    "bj wholesale",
    "bjs wholesale",
    "bj s wholesale",
    "target",
    "walmart",
    "food dynasty",
    "morton williams",
    "supermarke",
    "sprmrkt", 
    "superette",
    "lidl",
    "h mart",
    "hmart",
    "99 ranch",
    "netcost",
    "net cost",
    "shop fair",
    "trade fair",
    "super fresh",
    "superfresh",
    "food dynasty",
    "food dinasty",
    "morton williams",
    "brooklyn fare",
    "north shore farms",
    "westside market",
    "west side market",
    "citarella",
    "zabars",
    "zabar",
    "agata and valentina",
    "gourmet garage",
    "food cellar",
    "amish market",
    "dainobu",
    "sunrise mart",
    "katagiri",

]


HEALTHY_SUPERMARKET_KEYWORDS = [
    # Direct supermarket wording
    "supermarket",
    "super market",
    "super mart",
    "supermart",
    "super food",
    "food supermarket",
    "grocery supermarket",
    
    # Full grocery / market wording
    "grocery store",
    "grocery market",
    "food market",
    "foods market",
    "food martket",  # catches typo if present
    "marketplace",
    "market place",
    "food marketplace",
    "food emporium",
    "food center",
    "grocery center",
    "food plaza",
    "food universe",
    "food basket",
    "foodtown",
    "food town",
    "supermarke",
    "sprmrkt",
    "grcy",
    "groc"
    "grocery cntr",
    "fresh market",
    "fresh mkt",
    "fresh marketplace",
    "fresh food market",
    "quality fresh market",
    "knickerbocker fresh market",
    "full market",
    "urban market",
    "city market",
    "city fresh",

    "supermkt",
    "supermkts",
    "supermrkt",
    "supermrket",
    "supermarkt",
    "suprmkt",
    "sprmkt",
    "spmk",
    "spmkts",
    "supper market",
    "foodmarket",
    "foodmarkets",
    "fresh food mkt",
    "fresh food market",
]



HEALTHY_PRODUCE_KEYWORDS = [
    "produce",
    "fresh produce",
    "fruit",
    "fruits",
    "vegetable",
    "vegetables",
    "veggie",
    "veggies",
    "farmers market",
    "farmer market",
    "farm market",
    "green market",
    "greenmarket",
    "fruit market",
    "vegetable market",
    "fruit and vegetable",
    "fruits and vegetables",
    "fruteria",
    "verduleria",
]


HEALTHY_ORGANIC_NATURAL_KEYWORDS = [
    "organic market",
    "organic food",
    "organic foods",
    "natural market",
    "natural foods",
    "natural food",
    "health food",
    "health foods",
    "whole earth",
    "precycle",
]


LESS_HEALTHY_BODEGA_CONVENIENCE_KEYWORDS = [
    "deli",
    "deli grocery",
    "deli and grocery",
    "deli grocery store",
    "gourmet deli",
    "grmt deli",
    "grmt del",
    "bodega",
    "mini mart",
    "minimart",
    "mini market",
    "minimarket",
    "corner store",
    "corner market",
    "corner grocery",
    "convenience",
    "convenience store",
    "food mart",
    "express mart",
    "express market",
    "grab and go",
    "grab go",
    "grab n go",
    "newsstand",
    "news stand",
    "smoke",
    "smoke shop",
    "tobacco",
    "beer",
    "lotto",
    "gas",
     "7 eleven",
    "711",
    "seven eleven",
    "quick stop",
    "quickstop",
    "c store",
    "c-store",
    "convenient store",
    "conveneince store",
    "convience",
    "conv",
    "mini mkt",
    "mini mrkt",
    "mrkt",
    "daily mart",
    "family mart",
    "one stop",
    "corner shop",
    "stop n go",
    "xpress mart",
    "express food",
    "news",
    "news store",
    "hudson news",
    "gotham news",
    "newstand",
    "new stand",
    "gopuff",
"dashmart",
"amazon go",
"amazon fresh",
"prime now",
"goods mart",
"fd str",
"food store",
"convenient mart",
"convenience mart",
"super conv",

]


LESS_HEALTHY_DISCOUNT_KEYWORDS = [
    "dollar",
    "99 cent",
    "99 cents",
    "discount",
    "bargain",
    "deals",
    "deal",
    "dollar tree",
    "family dollar",
    "dollar general",
    "five below",
]


LESS_HEALTHY_PHARMACY_KEYWORDS = [
    "walgreens",
    "duane reade",
    "cvs",
    "rite aid",
    "pharmacy",
    "drug",
    "drugs",
    "duane read",
"chemists",
"chemist",
"rx",
]


LESS_HEALTHY_GAS_KEYWORDS = [
    "bp",
    "bolla",
    "mobil",
    "shell",
    "sunoco",
    "exxon",
    "citgo",
    "gas station",
    "gas mart",
    "speedway",
    "petroleum",
    "fuel",
    "service station",
    "auto center",
    "auto srvc",
    "amoco",
    "gulf",
    "rt fuel",
    "gasoline",
"gas and",
"fuel and",
"auto srvc",
"auto service",

]


LESS_HEALTHY_PREPARED_FOOD_KEYWORDS = [
    "pizza",
    "sushi",
    "kitchen",
    "bagel",
    "bagels",
    "bakery",
    "bakeshop",
    "coffee",
    "cafe",
    "juice",
    "juice bar",
    "restaurant",
    "grill",
    "fried chicken",
    "chicken",
    "burger",
    "taco",
    "diner",
    "donut",
    "donuts",
    "dunkin",
        "fastfood",
    "gyro",
    "wasabi",
    "sandwich",
    "sub",
    "chopped cheese",
    "snack",
    "snacks",
    "munchies",
    "bites",
    "sweet",
    "sweets",
    "treat",
    "treats",
    "candy",
    "chocolate",
    "chocolates",
    "chocolatier",
    "cake",
    "cupcake",
    "cheesecake",
    "pastry",
    "patisserie",
    "baker",
    "bakers",
    "bake shop",
    "bakehouse",
    "baking",
    "bread",
    "bagel",
    "donut",
    "doughnut",
    "tea",
    "coffee",
    "roaster",
    "smoothie",
    "juice",
    "salad bar",
    "catering",
    "caterer",
    "kitchen",
    "eatery",
    "cuisine",
    "crepes",
    "dumpling",
    "noodles",
    "ramen",
    "shawarma",
    "taqueria",
    "taco",
    "burger",
    "waffles",
    "ice cream",
    "frozen",
    "brewery",
    "brewing",
    "patisserie",
"boulangerie",
"croissant",
"cookie",
"cookies",
"confections",
"confectionary",
"macaroon",
"pretzel",
"pickles",
"cocktails",
"liquor",
"wine",

]


SPECIALTY_FOOD_KEYWORDS = [
    "butcher",
    "meat",
    "fish",
    "seafood",
    "cheese",
    "spice",
    "spices",
    "carniceria",
    "pescaderia",
    "panaderia",
    "tortilleria",
    "halal meat",
    "pork store",
    "coffee roaster",
    "tea",
    "wine",
    "liquor",
        "butchers",
    "butcher shop",
    "meats",
    "prime meat",
    "poultry",
    "live poultry",
    "fish market",
    "fish mkt",
    "fishmarket",
    "fishery",
    "sea world",
    "seafood market",
    "seafood",
    "caviar",
    "salumeria",
    "ravioli",
    "pasta",
    "mozzarella",
    "cheesemonger",
    "cheesemongers",
    "ginseng",
    "herbal",
    "herbals",
    "spice rack",
    "spices and",
    "tortilleria",
    "carniceria",
    "mkt",
"mt mkt",
"meat mkt",
"fsh",
"fish store",
"fish center",
"fish dept",
"sea prdce",
"seafd",
"pork",
"sausage",
"glatt meat",
"kosher meat",
"halal meat market",
"live poultry",
"poultry market",
"mariscos",
"fruteria",
"frutera",
"verdursa",
"verdura",
"vege",
]


# --------------------------------------------------
# 3. Store categorization
# --------------------------------------------------

def categorize_store(row):
    """
    Categorizes a store using DBA Name plus Operation Type and Establishment Type
    if those columns exist.
    """
    
    name = clean_text(row.get("DBA Name", ""))
    operation_type = clean_text(row.get("Operation Type", ""))
    
    
    text = f"{name} {operation_type} ".strip()
    
    # --------------------------------------------------
    # Less-healthy categories first
    # This prevents "Tony's Deli Grocery" from becoming healthy
    # just because it contains the word grocery.
    # --------------------------------------------------
    
    if contains_any(text, LESS_HEALTHY_GAS_KEYWORDS):
        return "Gas / Convenience"
    
    if contains_any(text, LESS_HEALTHY_PHARMACY_KEYWORDS):
        return "Pharmacy / Convenience"
    
    if contains_any(text, LESS_HEALTHY_DISCOUNT_KEYWORDS):
        return "Discount / Dollar Store"
    
    if contains_any(text, LESS_HEALTHY_PREPARED_FOOD_KEYWORDS):
        return "Prepared Food / Restaurant"
    
    if contains_any(text, LESS_HEALTHY_BODEGA_CONVENIENCE_KEYWORDS):
        return "Bodega / Deli / Convenience"
    
    # --------------------------------------------------
    # Healthy food retail categories
    # --------------------------------------------------
    
    if contains_any(text, HEALTHY_CHAIN_GROCERY_KEYWORDS):
        return "Healthy - Chain Grocery / Supermarket"
    
    if contains_any(text, HEALTHY_PRODUCE_KEYWORDS):
        return "Healthy - Produce Market"
    
    if contains_any(text, HEALTHY_SUPERMARKET_KEYWORDS):
        return "Healthy - Supermarket / Full Grocery"
    
    if contains_any(text, HEALTHY_ORGANIC_NATURAL_KEYWORDS):
        return "Healthy - Organic / Natural Market"
    
    # --------------------------------------------------
    # Ambiguous specialty food
    # I would not count this as healthy for mRFEI unless you manually review it.
    # --------------------------------------------------
    
    if contains_any(text, SPECIALTY_FOOD_KEYWORDS):
        return "Specialty Food / Manual Review"
    
    # --------------------------------------------------
    # Last-resort rule:
    # If the only clue is "market", keep it for review.
    # Many NYC bodegas use "market" even when they are not full grocery stores.
    # --------------------------------------------------
    
    if "market" in text or "grocery" in text or "foods" in text:
        return "Ambiguous Market / Manual Review"
    
    return "Other / Manual Review"


# --------------------------------------------------
# 4. Convert category into healthy vs less healthy boolean
# --------------------------------------------------

HEALTHY_CATEGORIES = [
    "Healthy - Chain Grocery / Supermarket",
    "Healthy - Produce Market",
    "Healthy - Supermarket / Full Grocery",
    "Healthy - Organic / Natural Market",
]

LESS_HEALTHY_CATEGORIES = [
    "Gas / Convenience",
    "Pharmacy / Convenience",
    "Discount / Dollar Store",
    "Prepared Food / Restaurant",
    "Bodega / Deli / Convenience",
]


def is_healthy_retailer(category):
    """
    Returns True for healthy food access retailers.
    Returns False for less healthy retailers.
    Returns NaN for manual review categories.
    """
    
    if category in HEALTHY_CATEGORIES:
        return True
    
    if category in LESS_HEALTHY_CATEGORIES:
        return False
    
    return np.nan


def food_access_class(category):
    """
    Makes the result easier to read in Tableau.
    """
    
    if category in HEALTHY_CATEGORIES:
        return "Healthy Food Retail"
    
    if category in LESS_HEALTHY_CATEGORIES:
        return "Less Healthy Food Retail"
    
    return "Manual Review"


def classification_confidence(category):
    """
    Adds rough confidence based on how specific the match is.
    """
    
    if category in [
        "Healthy - Chain Grocery / Supermarket",
        "Healthy - Produce Market",
        "Healthy - Supermarket / Full Grocery",
        "Gas / Convenience",
        "Pharmacy / Convenience",
        "Discount / Dollar Store",
    ]:
        return "High"
    
    if category in [
        "Healthy - Organic / Natural Market",
        "Bodega / Deli / Convenience",
        "Prepared Food / Restaurant",
    ]:
        return "Medium"
    
    return "Low"


# --------------------------------------------------
# 5. Apply to dataframe
# --------------------------------------------------

# Example:
# df = pd.read_csv("your_store_file.csv")

def add_store_classification_columns(df):
    df = df.copy()

    df["Clean Store Name"] = df["DBA Name"].apply(clean_text)

    df["Store Category"] = df.apply(categorize_store, axis=1)

    df["Is Healthy Retailer"] = df["Store Category"].apply(is_healthy_retailer)

    df["Food Access Class"] = df["Store Category"].apply(food_access_class)

    df["Classification Confidence"] = df["Store Category"].apply(classification_confidence)

    df["Healthy Retailer Flag"] = (df["Is Healthy Retailer"] == True).astype(int)

    df["Less Healthy Retailer Flag"] = (df["Is Healthy Retailer"] == False).astype(int)

    df["Needs Manual Review"] = df["Is Healthy Retailer"].isna()

    return df



