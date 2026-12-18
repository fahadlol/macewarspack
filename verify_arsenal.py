"""Run after building macewars.zip from the repository root."""
import json
import zipfile

weapons = "dash_mace pierce_spear grapple_spear shock_mace swap_axe rewind_wand shieldbreaker_axe flame_sword pierce_shield".split()
with zipfile.ZipFile("macewars.zip") as pack:
    def read(path):
        return json.loads(pack.read(path))

    assert read("pack.mcmeta")["pack"]["min_format"] == 75
    assert any(s.get("source") == "item" for s in read("assets/minecraft/atlases/items.json")["sources"])
    root = "assets/macewars/"
    seen = set()
    for name in weapons:
        definition = read(root + "items/" + name + ".json")["model"]
        key = "macewars:item/" + name
        nodes = [definition]
        if name.endswith("_spear"):
            assert definition["property"] == "minecraft:display_context"
            nodes = [definition["cases"][0]["model"], definition["fallback"]]
            assert nodes[1]["model"] == key + "_in_hand"
        if name == "pierce_shield":
            assert definition["property"] == "minecraft:using_item"
            nodes = [definition["on_false"], definition["on_true"]]
            assert nodes[1]["model"] == key + "_blocking"
        assert nodes[0]["model"] == key
        for node in nodes:
            assert node["type"] == "minecraft:model"
            model = read(root + "models/" + node["model"].split(":")[1] + ".json")
            if model["parent"] == key:
                assert "firstperson_lefthand" in model["display"]
                continue
            assert model["parent"] in {"minecraft:item/handheld", "minecraft:item/generated", "minecraft:item/spear_in_hand"}
            assert model["textures"]["layer0"] == key
        png = pack.read(root + "textures/item/" + name + ".png")
        assert png[:8] == b"\x89PNG\r\n\x1a\n" and png[16:24] == (32).to_bytes(4, "big") * 2
        assert png not in seen
        seen.add(png)
    print("Verified", len(seen), "unique weapons")
