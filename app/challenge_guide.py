"""Short objective hints indexed by observed menu order, not verified completion conditions.
Reference: https://www.powerpyx.com/gta-6-all-challenges-guide/
Keep the engine name when known. Reject a changed sequence rather than mislabelling it.
"""
GUIDE = {
    'combat': (
        ('624b005d', '3 enemies in 30 seconds'),
        ('726a4cf5', '5 consecutive melee takedowns'),
        ('5f886578', '3 targets with one explosion'),
        ('a6abcdba', '4 headshots in one focus'),
        ('b929673a', '5 drive-by kills in a minute'),
        ('43854504', '7 stealth sniper kills'),
        ('b2e700a1', '5 fire hits in 15 seconds'),
        ('f8dcbde9', '6 revolver headshots without reloading'),
        ('b64b6fce', '3 sniper kills from 300 ft'),
        ('64931d58', '8 explosive hits in 20 seconds'),
    ),
    'criminal': (
        ('9cc2329b', '5 pedestrian robberies'),
        ('341ae274', '3 stores in one day'),
        ('f3b67054', '3 stolen cars to Pay ’n’ Spray'),
        ('0066eb23', '$500 from pedestrians in one day'),
        ('80d469b2', '5 minutes wanted in a police vehicle'),
        ('0a14d084', 'Weapons from 5 police trunks'),
        ('91cbb130', '2 stores per county in 20 minutes'),
        ('87336139', 'Tow an occupied police vehicle one mile'),
        ('1ff400b2', '10 stolen vehicle brands in 30 minutes'),
        ('78548c10', '$100,000 from stolen vehicles'),
    ),
    'exploration': (
        ('8244cf1e', '4 WAiNK scans'),
        ('51084c2d', '5 tallest Vice-Dale towers'),
        ('8de0c3a5', '3 cards per county'),
        ('0147271e', '100 discoveries'),
        ('e64060c8', '25 underwater sites'),
        ('b16dd145', 'Train ride in each county'),
        ('8def09a8', '85 underwater treasures'),
        ('50c27cf9', '11 black hole wrecks'),
        ('c9a86291', 'Every town in one day'),
        ('9c598532', '41 low helipad flyovers'),
    ),
    'fitness': (
        ('d5dae49d', 'First gym membership'),
        ('59608f0f', '5 miles on foot in one day'),
        ('e81c5dc9', '15 miles cycling in one day'),
        ('6083a6d9', '3 miles swimming in one day'),
        ('070eb8fb', 'Every gym station in one day'),
        ('d23b086d', 'Both at strength 4 for 5 days'),
        ('9bdb2031', 'Both at cardio 4 for 5 days'),
        ('7ff7fb02', 'Waning Sands run under 13 minutes'),
        ('a793efe7', 'Starfish Island swim under 15 minutes'),
        ('fa52daca', 'Southwind ride under 22 minutes'),
    ),
    'shopping': (
        ('c58c59c7', '5 vehicle modifications'),
        ('941836cd', 'Over $250 at stores in one day'),
        ('393bf588', '3 sidearms and 3 long guns'),
        ('550fb604', 'Over $1,000 on grooming'),
        ('3bdf17a0', 'Cosmetics for 5 sidearms and 5 long guns'),
        ('170d6062', 'Over $5,000 on clothes'),
        ('7a352a80', 'Over $20,000 in one garage visit'),
        ('74a66fa1', 'Over $50,000 at Ammu-Nation'),
        ('2903af4e', 'Over $125,000 on vehicle mods'),
        ('dc60d2e9', '$1,500,000 in checking'),
    ),
    'sports': (
        ('a3649639', 'Score at 3 hoops in one day'),
        ('1e06cdf5', '18 holes at −3 in under 30 minutes'),
        ('2364960b', '10 baskets in a row under 2 minutes'),
        ('c553eeb4', 'Win at 3 pool venues in one day'),
        ('9f75f7b8', 'Score in every county'),
        ('839ce7f5', 'Both golf courses at par or better'),
        ('bb624e8f', '3-cushion pool shot'),
        ('d63524c0', 'Score at all 100 hoops'),
        ('2bc7eeb2', '8-ball on the break'),
        ('0075d078', 'Consecutive holes in one'),
    ),
    'survival': (
        ('2621d002', '3 wild alligators'),
        ('42a0430b', 'Land a 20 lb fish'),
        ('db113ef9', 'Medals at both ranges in one day'),
        ('52484a84', '3 fish per lure type'),
        ('1862fa69', 'Study 20 species'),
        ('54ba88c9', '4 fish species in 6 minutes'),
        ('0588acf9', '3 consecutive Master golds'),
        ('1d8a2302', 'Boar, rattlesnake and panther in 15 minutes'),
        ('5559283c', 'Catch every fish species'),
        ('64f04359', 'Hunt all 8 unique animals'),
    ),
    'vehicle': (
        ('450d7231', '6 vehicle discoveries'),
        ('7c793100', 'Quarter-mile wheelie'),
        ('9ca97a70', 'Muscle, sports and supercar wins'),
        ('93abfedb', '2 miles above 100 mph'),
        ('7229b536', '3 drawbridge jumps over 100 ft'),
        ('3421d80f', 'Reach 175 mph'),
        ('c923cbcc', 'Land a plane on a moving train'),
        ('572fd17e', 'Parachute into an Oceanarium tank'),
        ('4f076ffa', 'Three-venue race streak'),
        ('02cabaef', 'Two motorcycle landings on trains'),
    ),
}


def enrich(records, group):
    guide = GUIDE.get(group["key"], ())
    entries = group["challenges"]
    if tuple(item["id"] for item in entries) != tuple(key for key, hint in guide):
        return
    for row, item, (_, hint) in zip(records, entries, guide):
        row["challengeNumber"] = item["n"]
        if not item["description"]:
            row["description"] = hint
            row["orderHint"] = True
