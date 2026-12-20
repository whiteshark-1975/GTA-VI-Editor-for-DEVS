"""Observed favorite choices by category. No inventory or usage side effects.

Each tuple contains a saved ID, its co-occurring label when present, and
a name from the editor catalogs. See save-library/20-records-and-stats.md.
"""
CHOICES = {
    'watercraft': (
        (0x4f16d5ea, 0x1de8947d, 'Lure Predator L35P'),
        (0x6a4ce228, 0x4911a70e, 'Sea Enchantress'),
        (0x1518755b, 0xe1312110, 'Bombora S23 CCS'),
        (0xb118205b, 0x4128f758, 'Tao'),
        (0xbea7203b, 0x3dd24c11, 'Airgator Airboat 09'),
        (0xb1b1f166, 0x7146f599, 'Clarion'),
        (0xc7373323, 0x411d76, 'Shasa'),
        (0xc60abead, 0xf72559de, 'Squalo'),
    ),
    'aircraft': (
        (0xa02cf032, 0xe8c0e668, 'Buckingham Maverick'),
        (0x1b9c3588, 0xf6e39b35, 'Mallard'),
        (0x3e7a0633, 0x5b4ecfed, 'Mammoth Dodo'),
        (0x016159c9, 0x5c70521d, 'Volatus'),
        (0x402c0938, 0xf370254b, 'Bottcher 020'),
        (0xe40f7042, 0xf69228f2, 'Sea Sparrow'),
    ),
    'exercise': (
        (0xc98031bf, 0x7318e0ed, 'Treadmill Program'),
        (0xe77840dc, 0x19958f5, 'Exercise bike'),
        (0xf1e57a28, 0x333b92b, 'Bench Press'),
        (0xae295a5d, 0x1271da6a, 'Squat'),
        (0xafc64135, 0xcbb8525b, 'Deadlift'),
        (0x30b86c1c, 0x9d3ab20d, 'Kettlebell'),
    ),
    'healthstate': (
        (0x27e0ea64, 0xee2b6c83, 'Healthy'),
    ),
    'landcraft': (
        (0x6e011784, 0x6c96b42c, "'90 Elegy"),
        (0xf7a3be22, 0x196c2053, 'Contender'),
        (0x1ae1f4f1, 0x4b0a8e93, "'70 Vapid Ganado"),
        (0x8d3f20dc, 0x1f12c572, 'Vitello'),
        (0xcec05464, 0xdafd6e67, 'Bison'),
        (0x90680c90, 0xdf04b729, 'Gauntlet Hellfire'),
        (0xfd99cc83, 0x2adb8ea2, 'Caracara 4x4'),
        (0xfe19f982, 0xbf18f3f3, 'Carbonizzare'),
        (0xb662c1f3, 0xaa84c049, "'98 Burrito"),
        (0xab03ad79, 0x8c81a736, 'Thrax'),
        (0x1acae664, 0xc1d11afe, 'Toros'),
        (0x05565162, 0x1a3d59dd, "'97 Penumbra FF"),
        (0x6b06d49f, 0x78e22bb0, 'Sanchez'),
        (0x4348f11d, 0x7ae06d5e, 'Growler'),
        (0x4f76927a, 0xab74fb7e, 'Stanier G2'),
    ),
    'vehicle': (
        (0x6e011784, 0x6c96b42c, "'90 Elegy"),
        (0xf7a3be22, 0x196c2053, 'Contender'),
        (0x1ae1f4f1, 0x4b0a8e93, "'70 Vapid Ganado"),
        (0x8d3f20dc, 0x1f12c572, 'Vitello'),
        (0xcec05464, 0xdafd6e67, 'Bison'),
        (0x90680c90, 0xdf04b729, 'Gauntlet Hellfire'),
        (0x4f16d5ea, 0x1de8947d, 'Lure Predator L35P'),
        (0xfd99cc83, 0x2adb8ea2, 'Caracara 4x4'),
        (0xfe19f982, 0xbf18f3f3, 'Carbonizzare'),
        (0xb662c1f3, 0xaa84c049, "'98 Burrito"),
        (0xab03ad79, 0x8c81a736, 'Thrax'),
        (0x1acae664, 0xc1d11afe, 'Toros'),
        (0x05565162, 0x1a3d59dd, "'97 Penumbra FF"),
        (0x6b06d49f, 0x78e22bb0, 'Sanchez'),
        (0x4348f11d, 0x7ae06d5e, 'Growler'),
        (0x4f76927a, 0xab74fb7e, 'Stanier G2'),
    ),
    'weapon': (
        (0x3db03763, 0x3db03763, 'Shrewsbury SM-69'),
        (0x5875b5dc, 0x5875b5dc, 'Klose K17'),
        (0x362c337e, 0x362c337e, 'GIRARDI ES9'),
        (0xa0f6d6a7, 0xa0f6d6a7, 'Scorpio Nipper .38'),
        (0x298d4e30, 0x298d4e30, 'Duke 556'),
        (0x29e48687, 0x29e48687, 'BASEBALL BAT'),
        (0x5694b416, 0x5694b416, 'Wortham W-22'),
    ),
    'alcoholicdrink': (
        (0x82c50f74, None, 'Pindayho Beer'),
        (0xd8f22377, None, 'Steamboat Beer'),
        (0x9a754a3d, None, 'PATRIOT BEER'),
        (0x2649913b, None, 'Tequila Shot'),
        (0x083521e6, None, 'Whiskey Shot'),
        (0x5b8b48c4, None, 'ROSITA'),
        (0xd5d022e7, None, 'Tequila Sunrise'),
        (0xdd0ac33a, None, 'La Nuit Étoilée Champagne'),
    ),
    'drink': (
        (0xe3993ca6, None, 'Protein Shake · Counter'),
        (0x65136655, None, 'Sprunk Soda'),
        (0x559c7b9f, None, 'Protein Shake · Bottle'),
        (0x08c43c79, None, 'COFFEE'),
        (0x547dc52a, None, 'eCola Soda'),
        (0x5e920dc3, None, 'Slushie'),
        (0x85921911, None, 'Banana Shake'),
        (0xe05b994b, None, 'Protein Shake · Vending machine'),
    ),
    'food': (
        (0x2beda44a, None, 'Fuel Tank Protein Bar · Inventory'),
        (0xf7680b7a, None, 'Apple · Inventory'),
        (0x4406fed0, None, 'Apple · Dispenser'),
        (0x27d2f782, None, 'Koppe Pan'),
        (0x49833b94, None, 'Strawberry Ice Cream'),
        (0x52e1f510, None, "Flaming O's Chili Chips"),
        (0x63d38f18, None, 'Candybox Milk Chocolate'),
        (0xb63b38f6, None, 'Red Snapper Sandwich'),
        (0x918f1678, None, 'Fuel Tank Protein Bar · Dispenser'),
    ),
    'robbery': (
        (0x6a9ef610, 0x6a9ef610, 'Richardson Jewelry & Diamonds'),
        (0xa6bc8c2f, 0xa6bc8c2f, 'Three Sheets Liquor'),
        (0x6f11c9d9, 0x6f11c9d9, "Uncle Jack's Liquor - Port Gellhorn"),
        (0xaee411c4, 0xaee411c4, '247 - Key Lento'),
        (0x76ec4459, 0x76ec4459, 'Casa de Empeño'),
        (0xb1b87b00, 0xb1b87b00, 'Alpha Convenience Store - Gellhorn'),
        (0xc55cca6c, 0xc55cca6c, 'Lombank - Downtown'),
        (0x04ceda3c, 0x4ceda3c, "Hank's Waffles"),
        (0x3f25767f, 0x3f25767f, 'Pawn Stash'),
        (0xe9f95df9, 0xe9f95df9, 'Lombank - Ocean Beach'),
    ),
    'cafe': (
        (0xf836f261, None, "Po' Co Po'Boys"),
        (0x143a7aa8, None, 'Chihuahua Hotdogs - Key Lento'),
        (0xaf3bc026, None, 'AJAX GYM DELI/CAFE'),
        (0x8bf1e0de, None, 'Key Lento Candy'),
        (0x094d83bf, None, 'Drive-Thru Speaker'),
    ),
    'gunshop': (
        (0x0e43d9b9, None, 'Black Eagle'),
        (0xbdcb784e, None, "Chuck's Tackle & Shot"),
        (0xb6145e61, None, 'Rodgers Ranch & Shooting Range'),
        (0x89308092, None, 'Big Shots'),
        (0x1a7dca3d, None, 'Iron & Oak'),
        (0x55a97d21, None, 'GELLHORN OUTFITTERS'),
        (0x685c3489, None, 'Pawn & Gun - Port Gellhorn'),
        (0xb489bb73, None, 'Vice City Gun & Pawn'),
    ),
    'clothingshop': (
        (0xb6854c5f, None, 'Island Dreams Boat Charters'),
        (0x77dc764b, None, 'BARGAIN WORLD'),
        (0x1e1b9ed1, None, 'Stock 305'),
        (0xdbdefd6c, None, 'Eris'),
        (0x4c1cee71, None, 'Slinger - Peacock Bay'),
    ),
    'tattooshop': (
        (0x07d34097, None, 'THE INKED MERMAID'),
        (0xe6ea2da1, None, 'Inkomplete Tattoo Co.'),
        (0x392038c4, None, 'Freedom Tattoo'),
        (0x2ef99cd1, None, 'Electric Fang Tattoo'),
        (0x8c787910, None, 'Black Spot Tattoo'),
        (0x0d0374ef, None, 'Hyper Ink'),
    ),
    'modshop': (
        (0x22818a74, None, "One-Eyed Willie's Auto Shop"),
        (0x7ccf6b5b, None, 'Euroform Automotive'),
        (0xfab575e7, None, 'COASTAL AUTO CARE'),
        (0xa18dfe8c, None, 'Rideout Customs'),
        (0xa50a3046, None, 'Two Wheel Fury Motorsports'),
    ),
    'hairshop': (
        (0xb9a62751, None, 'Pearl House Hair Salon'),
        (0x48627a12, None, 'Au Courant'),
        (0xfd2d6d37, None, 'BARNACLE BEAUTIES'),
        (0x423683f1, None, "Sara's Unisex Salon"),
    ),
    'bar': (
        (0x06004f98, None, 'Y Hotel Indoor Bar'),
        (0xac4d0108, None, 'Jack of Hearts Bar · A'),
        (0x4d228969, None, 'The Rusty Anchor'),
        (0x1e936593, None, 'Jack of Hearts Bar · B'),
    ),
    'ganglocation': (
        (0xab25ee93, None, 'Kingpin Bowling'),
        (0x9571600d, None, 'Hog Stars Garage'),
        (0xd07a0139, None, 'La Cascara Motel'),
        (0x2e7a0f25, None, 'Fishing Shacks'),
        (0x5fe3c3ea, None, 'Leonida Carrier Warehouse'),
        (0x4a01380e, None, 'Stash House'),
        (0xae66d898, None, 'Sound4Sound Studio'),
        (0xc41c3def, None, 'Chatfield Storage & Logistics'),
        (0x56e1500e, None, 'Brooks Boatworks'),
        (0xca5c31e9, None, 'Exotic Animals Front'),
    ),
}


def decorate(editor, rows):
    import category_views
    import driving_records
    import gang_fields
    import item_photos

    specs = {q: name for q, name, _, _ in driving_records.specs(category_views.StatFields(editor).stats)}
    for row in rows:
        values = {v["favoriteField"]: int(v["value"]) for v in row["values"]}
        current = (values.get("favoriteid"), values.get("favoritelabel"))
        choices = []
        row["favoriteName"] = "Unset" if current[0] == 0 and not current[1] else "Custom or unidentified"
        for key, label, name in CHOICES.get(row["favoriteCategory"], ()):
            if "favoriteid" not in values or ("favoritelabel" in values) != (label is not None):
                continue
            fields = {"favoriteid": str(key)}
            if label is not None:
                fields["favoritelabel"] = str(label)
            choice = dict(name=name, fields=fields)
            category = row["favoriteCategory"]
            if category in ("vehicle", "landcraft", "watercraft", "aircraft") and key in specs:
                choice["photo"] = item_photos.PHOTOS.get("vehicles/" + item_photos.slug(specs[key]))
            elif category == "weapon":
                choice["photo"] = item_photos.PHOTOS.get("weapons/" + item_photos.slug(name))
            elif category == "ganglocation":
                choice["photo"] = gang_fields.PHOTOS["sites"].get(f"{key:08x}")
            choices.append(choice)
            if current == (key, label):
                row["favoriteName"] = name
        row["favoriteChoices"] = sorted(choices, key=lambda opt: opt["name"].casefold())
