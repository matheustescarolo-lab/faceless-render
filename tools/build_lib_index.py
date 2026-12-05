"""Une los meta.json de assets/lib/*/ en assets/lib/index.json con grupos (car, tree, dog...) y hace hojas de contacto.
Uso: python tools/build_lib_index.py <dir_lib> [<dir_thumbs>]"""
import json
import re
import sys
from pathlib import Path

LIB = Path(sys.argv[1])
THUMBS = Path(sys.argv[2]) if len(sys.argv) > 2 else None

# grupo -> palabras (en el nombre del modelo o del paquete). Orden = prioridad.
GROUPS = {
    "astronaut": ["astronaut", "spacesuit"], "alien": ["alien", "ufo"], "robot": ["robot", "mech", "droid"],
    "skeleton": ["skeleton"], "zombie": ["zombie"], "knight": ["knight", "paladin", "barbarian", "warrior"],
    "wizard": ["wizard", "mage", "witch"], "chef": ["chef", "cook"], "doctor": ["doctor", "nurse"],
    "person": ["man", "woman", "male", "female", "character", "adventurer", "casual", "worker", "farmer", "suit", "kid",
               "people", "person", "human", "businessman", "rogue", "ranger", "pirate_captain", "survivor", "soldier"],
    "dog": ["dog", "husky", "shiba", "puppy", "corgi", "pug"], "cat": ["cat", "kitty"], "horse": ["horse", "pony"],
    "cow": ["cow", "bull", "ox"], "pig": ["pig"], "sheep": ["sheep", "ram"], "chicken": ["chicken", "hen", "rooster", "chick"],
    "duck": ["duck"], "bird": ["bird", "eagle", "parrot", "pigeon", "crow", "seagull", "owl", "flamingo", "hawk", "sparrow"],
    "penguin": ["penguin"], "shark": ["shark"], "whale": ["whale", "orca"], "dolphin": ["dolphin"],
    "fish": ["fish", "koi", "tuna", "salmon", "clownfish", "goldfish", "anglerfish"], "octopus": ["octopus", "squid"],
    "fox": ["fox"], "wolf": ["wolf"], "deer": ["deer", "stag", "elk", "moose"], "bear": ["bear", "panda"], "monkey": ["monkey", "ape", "gorilla"],
    "rabbit": ["rabbit", "bunny"], "frog": ["frog", "toad"], "snake": ["snake"], "spider": ["spider"], "bee": ["bee", "wasp"],
    "elephant": ["elephant"], "giraffe": ["giraffe"], "lion": ["lion"], "tiger": ["tiger"], "zebra": ["zebra"], "alpaca": ["alpaca", "llama"],
    "dinosaur": ["dino", "rex", "raptor", "stego", "trice", "velociraptor", "apatosaurus", "parasaurolophus"], "dragon": ["dragon"],
    "ambulance": ["ambulance"], "firetruck": ["firetruck", "fire_truck"], "police_car": ["police"], "taxi": ["taxi"],
    "bus": ["bus"], "truck": ["truck", "lorry", "pickup", "delivery"], "tractor": ["tractor"], "race_car": ["race", "formula", "kart", "f1"],
    "car": ["car", "sedan", "hatchback", "suv", "coupe", "convertible", "sports", "stationwagon", "van", "muscle", "jeep"],
    "train": ["train", "locomotive", "wagon", "tram", "railcar"], "helicopter": ["helicopter", "heli"],
    "plane": ["plane", "airplane", "jet", "aircraft", "biplane", "airliner"], "rocket": ["rocket", "missile_launcher"],
    "spaceship": ["spaceship", "starship", "fighter", "cruiser", "shuttle", "craft"], "satellite": ["satellite"], "rover": ["rover"],
    "submarine": ["submarine"], "boat": ["boat", "ship", "sail", "canoe", "yacht", "raft", "kayak", "ferry", "galleon"],
    "bicycle": ["bicycle", "bike"], "motorcycle": ["motorcycle", "motorbike", "scooter"],
    "palm": ["palm"], "cactus": ["cactus"], "mushroom": ["mushroom"], "flower": ["flower", "tulip", "rose", "sunflower"],
    "tree": ["tree", "pine", "oak", "birch", "willow", "fir", "maple", "commontree"], "bush": ["bush", "shrub", "hedge"],
    "rock": ["rock", "stone", "boulder", "cliff"], "mountain": ["mountain"], "cloud": ["cloud"], "grass": ["grass"],
    "planet": ["planet"], "asteroid": ["asteroid", "meteor"], "moon": ["moon"],
    "skyscraper": ["skyscraper"], "castle": ["castle", "fortress"], "tower": ["tower"], "church": ["church", "chapel"],
    "factory": ["factory", "warehouse", "industrial"], "windmill": ["windmill"], "barn": ["barn"], "tent": ["tent"],
    "shop": ["shop", "store", "market", "stall"], "house": ["house", "cottage", "cabin", "home", "hut"],
    "building": ["building", "apartment", "office", "1story", "2story", "3story", "tower_block"],
    "chair": ["chair", "stool", "seat"], "table": ["table", "desk"], "bed": ["bed"], "sofa": ["sofa", "couch", "lounge"],
    "traffic_light": ["trafficlight", "traffic_light", "semaphore"], "lamp": ["lamp", "streetlight", "lantern", "torch"], "computer": ["computer", "laptop", "monitor", "pc"], "tv": ["television", "tv"],
    "phone": ["phone", "smartphone"], "bookcase": ["bookcase", "shelf", "bookshelf"], "book": ["book"], "plant": ["plant", "pot"],
    "fridge": ["fridge", "refrigerator"], "oven": ["oven", "stove"], "toilet": ["toilet"], "bathtub": ["bath"],
    "chest": ["chest", "treasure"], "barrel": ["barrel"], "crate": ["crate", "box"], "coin": ["coin"], "gold": ["gold", "ingot"],
    "gem": ["gem", "diamond", "crystal", "jewel", "ruby", "emerald"], "key": ["key"], "trophy": ["trophy", "cup_"],
    "flag": ["flag"], "sign": ["sign", "billboard"], "bench": ["bench"], "fence": ["fence"], "bridge": ["bridge"],
    "clock": ["clock"], "bomb": ["bomb", "dynamite"], "potion": ["potion", "flask", "bottle"], "money": ["money", "cash", "dollar", "bill"],
    "apple": ["apple"], "banana": ["banana"], "bread": ["bread", "baguette", "croissant"], "burger": ["burger", "hamburger"],
    "pizza": ["pizza"], "cake": ["cake", "cupcake", "donut", "doughnut", "muffin"], "coffee": ["coffee", "mug", "cup"],
    "cheese": ["cheese"], "egg": ["egg"], "meat": ["meat", "steak", "sausage", "ham", "chicken_leg"], "fruit": ["fruit", "orange", "pear",
    "grape", "strawberry", "cherry", "watermelon", "pineapple", "lemon", "avocado", "coconut"],
    "vegetable": ["carrot", "tomato", "potato", "onion", "pepper", "corn", "broccoli", "lettuce", "cabbage", "pumpkin", "eggplant"],
    "drink": ["soda", "can", "juice", "wine", "beer", "milk", "bottle"], "sweets": ["candy", "lollipop", "icecream", "ice_cream", "chocolate"],
    "sword": ["sword", "blade", "dagger"], "shield": ["shield"], "axe": ["axe"], "hammer": ["hammer"], "pickaxe": ["pickaxe"],
    "shovel": ["shovel"], "gun": ["gun", "blaster", "pistol", "rifle", "shotgun", "revolver"],
    "road": ["road", "street", "track"], "tile": ["tile", "floor", "ground", "terrain", "hex"],
}


def toks(s):
    s = re.sub(r"([a-z])([A-Z])", r"\1_\2", s)
    return re.findall(r"[a-z0-9]+", s.lower())


PARTS = {"wheel", "wheels", "tire", "tires", "debris", "bolt", "nut", "axle", "drivetrain", "spoiler", "bumper", "plate", "door",
         "doors", "window", "windows", "part", "parts", "piece", "pieces", "fragment", "broken", "roof", "wall", "walls", "floor",
         "corner", "edge", "segment", "connector", "without", "base", "frame", "panel", "trim", "rail", "beam", "stairs", "step",
         "handle", "lid", "cap", "glass", "seat", "mirror", "hinge", "pole", "post", "column", "pillar", "foundation",
         "cutter", "paddle", "trailer", "crop", "harvested", "seed", "seeds", "sapling", "machine", "holder", "stand", "rack",
         "egg_cup", "stem", "leaf", "leaves", "shadow", "outline", "icon", "preview"}
VEHICLES = {"car", "taxi", "police_car", "truck", "bus", "ambulance", "firetruck", "tractor", "race_car", "train", "boat"}


FOODS = {"apple", "banana", "bread", "burger", "pizza", "cake", "coffee", "cheese", "egg", "meat", "fruit", "vegetable", "drink", "sweets",
         "table", "chair", "oven", "fridge", "plant", "crate", "barrel", "sign", "lamp"}


THEMED = ("halloween", "graveyard", "dungeon", "skeletons", "holiday", "hexagon", "tower-defense", "marble", "coaster", "minigolf", "brick",
          "quaternius-crops")
ODD = {"dead", "broken", "burnt", "burned", "halloween", "spooky", "decorated", "pumpkin_carved", "ghost", "cursed", "trash"}


LANDAIR = {"bird", "duck", "dog", "cat", "cow", "horse", "pig", "sheep", "chicken", "rabbit", "person"}


def group_of(key):
    pack, name = key.split("/", 1)
    t = toks(name)
    if PARTS & set(t) or ODD & set(t) or any(k in pack for k in THEMED):
        return None
    joined = "_".join(t)
    food = any(k in pack for k in ("food", "restaurant", "crops"))
    for g, words in GROUPS.items():
        for w in words:
            if w.endswith("_"):
                if joined.startswith(w):
                    return g
            elif w in t or (len(w) >= 4 and any(x.endswith(w) and len(x) > len(w) + 2 for x in t)):
                if (food and g not in FOODS) or (g in VEHICLES and "space" in pack) or \
                        (("fish" in pack or "fish" in t) and g in LANDAIR):
                    continue
                return g
    if re.fullmatch(r"[a-z]?\d*|[a-z]_?\d+", "_".join(t)):  # nombres genericos ("a", "b2") en paquetes tematicos
        pt = toks(pack)
        for g, words in GROUPS.items():
            if any(w in pt for w in words):
                return g
    return None


models, groups = {}, {}
for m in sorted(LIB.glob("*/meta.json")):
    for it in json.loads(m.read_text(encoding="utf-8")):
        g = group_of(it["key"])
        it["group"] = g
        models[it["key"]] = it
        if g:
            groups.setdefault(g, []).append(it["key"])
idx = {"models": models, "groups": {k: sorted(v) for k, v in sorted(groups.items())},
       "packs": sorted({k.split("/")[0] for k in models}),
       "licenses": sorted({(m["source"], m["license"]) for m in models.values()})}
(LIB / "index.json").write_text(json.dumps(idx, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(f"{len(models)} modelos, {len(groups)} grupos, {len(idx['packs'])} paquetes")
for g, v in sorted(groups.items(), key=lambda x: -len(x[1]))[:60]:
    print(f"  {g:14s} {len(v)}")

if THUMBS and THUMBS.exists():
    from PIL import Image, ImageDraw
    sd = LIB / "sheets"; sd.mkdir(exist_ok=True)
    for pack in idx["packs"]:
        ims = sorted((THUMBS / pack).glob("*.png"))
        if not ims:
            continue
        W, T = 10, 160
        rows = (len(ims) + W - 1) // W
        sh = Image.new("RGB", (W * T, rows * (T + 18)), (12, 14, 22)); d = ImageDraw.Draw(sh)
        for i, p in enumerate(ims):
            x, y = (i % W) * T, (i // W) * (T + 18)
            sh.paste(Image.open(p).convert("RGB").resize((T, T)), (x, y))
            d.text((x + 3, y + T + 3), p.stem[:24], fill=(220, 220, 230))
        sh.save(sd / f"{pack}.jpg", quality=80)
    print("hojas de contacto en", sd)
