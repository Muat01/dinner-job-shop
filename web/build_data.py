"""Single source of truth for the recipes. Writes kitchen/recipes.json.
Step: (id, minutes, resources, after, nowait, names)   resources: h=hands b=burner o=oven
"""
import json, pathlib
D = {}
def dish(key, en, ar, idn, hot, steps, temp=None, group=""):
    out = []
    for sid, dur, res, after, nowait, names in steps:
        out.append(dict(id=sid, dur=dur, hands=int("h" in res), burner=int("b" in res), oven=int("o" in res),
                        temp=temp if "o" in res else None, after=after, nowait=nowait,
                        name=dict(zip(("en", "ar", "id"), names))))
    D[key] = dict(name=dict(en=en, ar=ar, id=idn), hot=hot, steps=out)

dish("roast_chicken", "Roast chicken", "دجاج مشوي بالفرن", "Ayam panggang", True, [
    ("season", 10, "h", [], False, ("Season the chicken", "تتبيل الدجاج", "Bumbui ayam")),
    ("roast", 60, "o", ["season"], False, ("Roast", "الشوي في الفرن", "Panggang")),
    ("rest", 10, "", ["roast"], True, ("Rest before carving", "إراحة الدجاج قبل التقطيع", "Diamkan sebelum dipotong"))], 200)
dish("spiced_rice", "Spiced rice", "أرز بالبهارات", "Nasi berbumbu", True, [
    ("prep", 8, "h", [], False, ("Slice onion, rinse rice", "تقطيع البصل وغسل الأرز", "Iris bawang, cuci beras")),
    ("fry", 7, "hb", ["prep"], False, ("Fry onion and spices", "قلي البصل والبهارات", "Tumis bawang dan bumbu")),
    ("simmer", 18, "b", ["fry"], True, ("Simmer, covered", "الطهي على نار هادئة", "Masak dengan api kecil")),
    ("steam", 10, "", ["simmer"], True, ("Steam off the heat", "التبخير بعيدا عن النار", "Tanak tanpa api"))])
dish("saltah", "Saltah (Yemeni stew)", "سلتة يمنية", "Saltah (semur Yaman)", True, [
    ("soak", 2, "h", [], False, ("Soak the fenugreek", "نقع الحلبة", "Rendam kelabat")),
    ("wait", 30, "", ["soak"], True, ("Fenugreek soaks", "الحلبة في الماء", "Kelabat direndam")),
    ("chop", 8, "h", [], False, ("Chop the vegetables", "تقطيع الخضار", "Potong sayuran")),
    ("brown", 10, "hb", ["chop"], False, ("Brown the meat", "تشويح اللحم", "Tumis daging")),
    ("simmer", 40, "b", ["brown"], True, ("Simmer the stew", "طهي المرق على نار هادئة", "Rebus semur")),
    ("whip", 5, "h", ["wait"], False, ("Whip the fenugreek", "خفق الحلبة", "Kocok kelabat")),
    ("finish", 4, "hb", ["simmer", "whip"], False, ("Top and bring to a bubble", "إضافة الحلبة حتى الغليان", "Tambahkan kelabat, didihkan"))])
dish("lentil_soup", "Lentil soup", "شوربة عدس", "Sup lentil", True, [
    ("chop", 6, "h", [], False, ("Chop the vegetables", "تقطيع الخضار", "Potong sayuran")),
    ("saute", 5, "hb", ["chop"], False, ("Soften in oil", "تذبيل الخضار بالزيت", "Tumis sayuran")),
    ("simmer", 25, "b", ["saute"], True, ("Simmer the lentils", "طهي العدس", "Rebus lentil")),
    ("blend", 4, "h", ["simmer"], False, ("Blend and season", "الخلط والتتبيل", "Blender dan bumbui"))])
dish("satay", "Chicken satay", "ساتيه دجاج", "Sate ayam", True, [
    ("skewer", 15, "h", [], False, ("Cut, marinate and skewer", "تقطيع وتتبيل ونظم الأسياخ", "Potong, bumbui, tusuk")),
    ("marinate", 20, "", ["skewer"], True, ("Marinate in the fridge", "النقع في الثلاجة", "Marinasi di kulkas")),
    ("grill", 12, "hb", ["marinate"], False, ("Grill on the pan", "الشوي على المقلاة", "Bakar di wajan"))])
dish("nasi_goreng", "Nasi goreng", "ناسي غورينغ", "Nasi goreng", True, [
    ("chop", 7, "h", [], False, ("Chop aromatics", "تقطيع البصل والثوم والفلفل", "Iris bumbu")),
    ("fry", 9, "hb", ["chop"], False, ("Stir-fry the rice", "تقليب الأرز على نار قوية", "Tumis nasi"))])
dish("tempeh", "Fried tempeh", "تمبيه مقلي", "Tempe goreng", True, [
    ("slice", 5, "h", [], False, ("Slice and season", "التقطيع والتتبيل", "Iris dan bumbui")),
    ("soak", 10, "", ["slice"], True, ("Soak up the seasoning", "امتصاص التتبيلة", "Diamkan meresap")),
    ("fry", 8, "hb", ["soak"], False, ("Fry until golden", "القلي حتى يصبح ذهبيا", "Goreng sampai keemasan"))])
dish("gado_gado", "Gado-gado", "غادو غادو", "Gado-gado", False, [
    ("boil", 3, "hb", [], False, ("Start vegetables and eggs", "وضع الخضار والبيض للسلق", "Rebus sayur dan telur")),
    ("cook", 12, "b", ["boil"], True, ("Boil", "السلق", "Rebus sampai matang")),
    ("sauce", 8, "hb", [], False, ("Cook the peanut sauce", "طهي صلصة الفول السوداني", "Masak saus kacang")),
    ("plate", 6, "h", ["cook", "sauce"], False, ("Peel, slice, assemble", "التقشير والتقطيع والترتيب", "Kupas, potong, sajikan"))])
dish("baked_fish", "Baked fish", "سمك بالفرن", "Ikan panggang", True, [
    ("prep", 8, "h", [], False, ("Season the fish", "تتبيل السمك", "Bumbui ikan")),
    ("bake", 22, "o", ["prep"], False, ("Bake", "الخبز في الفرن", "Panggang"))], 180)
dish("wedges", "Potato wedges", "بطاطس ودجز", "Kentang wedges", True, [
    ("cut", 8, "h", [], False, ("Cut and oil", "التقطيع والتزييت", "Potong dan beri minyak")),
    ("bake", 35, "o", ["cut"], False, ("Bake", "الخبز في الفرن", "Panggang"))], 200)
dish("flatbread", "Flatbread", "خبز بيتي", "Roti pipih", True, [
    ("knead", 10, "h", [], False, ("Mix and knead", "الخلط والعجن", "Campur dan uleni")),
    ("rise", 45, "", ["knead"], True, ("Let it rise", "تخمير العجين", "Diamkan mengembang")),
    ("shape", 8, "h", ["rise"], False, ("Shape", "التشكيل", "Bentuk")),
    ("bake", 10, "o", ["shape"], False, ("Bake", "الخبز في الفرن", "Panggang"))], 230)
dish("bint_al_sahn", "Bint al-sahn (honey cake)", "بنت الصحن", "Bint al-sahn (kue madu)", True, [
    ("dough", 15, "h", [], False, ("Make the dough", "تحضير العجين", "Buat adonan")),
    ("rest", 30, "", ["dough"], True, ("Rest the dough", "إراحة العجين", "Istirahatkan adonan")),
    ("layer", 12, "h", ["rest"], False, ("Stretch and layer", "فرد الطبقات", "Tipiskan dan susun")),
    ("bake", 30, "o", ["layer"], False, ("Bake", "الخبز في الفرن", "Panggang"))], 180)
dish("salad", "Green salad", "سلطة خضراء", "Salad hijau", False, [
    ("chop", 10, "h", [], False, ("Wash and chop", "الغسل والتقطيع", "Cuci dan potong"))])
dish("sahawiq", "Sahawiq (chilli salsa)", "سحاوق", "Sahawiq (sambal Yaman)", False, [
    ("blend", 8, "h", [], False, ("Blend tomato, chilli, herbs", "خلط الطماطم والفلفل والأعشاب", "Blender tomat, cabai, herba"))])

root = pathlib.Path(__file__).resolve().parents[1]
(root / "kitchen" / "recipes.json").write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(D), "dishes")
