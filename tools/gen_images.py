# -*- coding: utf-8 -*-
"""meal-lab v3 이미지 생성기.

- 대표 요리 사진: images/dishes/{slug}.jpg  (원본 → .meal-lab-raw/{slug}.png)
- 공용 조리 동작 컷: images/steps/shared/{동작}.jpg (원본 → .meal-lab-raw/shared-{동작}.png)

이미 있는 원본은 건너뛰므로 중간에 끊겨도 이어서 실행할 수 있다.
Usage: python3 tools/gen_images.py [--only KEY] [--workers 5] [--time-budget 240]
"""
import argparse
import os
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.environ.get("MEAL_LAB_RAW") or os.path.join(os.path.dirname(ROOT), ".meal-lab-raw")

STYLE = ("on a light oak wooden table in a bright Korean home kitchen, soft natural window light, "
         "shallow depth of field, warm appetizing tones, photorealistic food photography, "
         "no text, no watermark, no people, no hands")

# 대표 요리 사진 28장 (기존 14종은 v2에서 만든 사진을 그대로 쓴다)
DISHES = {
    "chicken-seaweed-soup": "Korean chicken breast seaweed soup in a dark ceramic bowl, glossy broth with dark green wakame and sliced scallions, a small bowl of multigrain rice beside it, 45-degree angle",
    "chicken-tomato-stew": "Korean chicken breast tomato stew with onion and red paprika in a rich tomato sauce, shallow white bowl, multigrain rice on the side, 45-degree angle",
    "chicken-airfryer": "Air-fried chicken breast pieces with golden charred edges on a white plate, roasted paprika strips and blistered cherry tomatoes, lemon wedge, 45-degree angle",
    "chicken-microwave-steam": "Steamed chicken breast with broccoli and onion in a clear glass bowl, soy garlic sauce drizzled over, chopped scallions on top, 45-degree angle",
    "beef-seaweed-soup": "Korean beef seaweed soup with thin beef slices and dark green wakame in a dark bowl, sliced scallions, multigrain rice beside it, 45-degree angle",
    "pork-kimchi-stew": "Bubbling Korean pork kimchi stew in a black earthen pot with tofu cubes and scallions, steam rising, 45-degree angle",
    "beef-bean-sprout-stirfry": "Korean stir-fried beef with bean sprouts and onion on a white ceramic plate, toasted sesame seeds, 45-degree angle",
    "pork-suyuk": "Korean boiled pork slices arranged on a plate with fresh lettuce leaves, sliced radish and a sprinkle of cracked pepper, 45-degree angle",
    "salmon-airfryer": "Air-fried salmon fillet with crisp skin on a white plate, roasted broccoli and cherry tomatoes, lemon wedge, 45-degree angle",
    "cod-clear-soup": "Korean clear cod soup with radish slices and napa cabbage in a shallow pot, scallions on top, clean broth, 45-degree angle",
    "tuna-salad": "Tuna yogurt salad in a white bowl with lettuce, cherry tomatoes and cucumber slices, creamy dressing, 45-degree angle",
    "salmon-poke": "Salmon poke bowl with cubed raw salmon, avocado, cucumber and cherry tomato over multigrain rice in a ceramic bowl, 45-degree angle",
    "egg-steam": "Korean steamed egg custard in a small dark bowl, silky surface topped with chopped scallions and a drop of sesame oil, 45-degree angle",
    "egg-avocado-toast": "Whole wheat toast topped with mashed avocado and halved soft-boiled eggs, cherry tomatoes beside, cracked black pepper, 45-degree angle",
    "egg-vegetable-scramble": "Soft scrambled eggs with onion, red paprika and spinach on a white plate, cherry tomatoes on the side, 45-degree angle",
    "egg-cabbage-soup": "Korean egg drop soup with napa cabbage and tofu cubes in clear broth, chopped scallions, 45-degree angle",
    "tofu-soybean-soup": "Korean miso soup with tofu cubes and enoki mushrooms in a dark bowl, scallions on top, 45-degree angle",
    "tofu-egg-steam": "Steamed tofu and egg custard in a ceramic bowl topped with scallions and a drizzle of sesame oil, 45-degree angle",
    "tofu-salad": "Tofu salad bowl with cubed blanched tofu, lettuce, cucumber and cherry tomatoes, lemon soy dressing poured over, 45-degree angle",
    "tofu-mushroom-stirfry": "Pan-fried golden tofu with shiitake and king oyster mushrooms on a ceramic plate, scallions and sesame, 45-degree angle",
    "yogurt-oat-pancake": "Stack of three oat pancakes made with Greek yogurt on a white plate, topped with blueberries and a spoon of yogurt, 45-degree angle",
    "yogurt-smoothie": "Greek yogurt berry smoothie in a tall glass topped with banana slices and blueberries, dusted with cinnamon, 45-degree angle",
    "yogurt-tuna-dip": "Tuna yogurt dip in a small ceramic bowl surrounded by cucumber, paprika and celery sticks on a wooden board, 45-degree angle",
    "yogurt-cucumber-salad": "Cucumber yogurt salad with chickpeas and cherry tomatoes in a white bowl, lemon wedge beside, 45-degree angle",
    "mushroom-grill": "Air-fried mushrooms and golden tofu cubes with paprika on a white plate, sesame seeds sprinkled, 45-degree angle",
    "tomato-vegetable-soup": "Tomato vegetable soup with tofu cubes in a white bowl, a slice of whole wheat bread beside it, 45-degree angle",
    "cabbage-salad": "Shredded cabbage and carrot salad with chickpeas and creamy yogurt mustard dressing in a white bowl, chopped almonds on top, 45-degree angle",
    "mushroom-microwave-steam": "Steamed mushrooms and tofu in a clear glass bowl with soy sesame sauce, chopped scallions, 45-degree angle",
}

# 공용 조리 동작 컷 12장 — 신규 레시피의 단계 이미지로 매칭한다
SHARED = {
    "season": "raw protein and vegetables being seasoned with salt and pepper in a glass bowl, close-up 45-degree angle",
    "chop": "fresh vegetables being sliced on a wooden cutting board, onion paprika and mushrooms, chef knife resting, close-up 45-degree angle",
    "sear": "food searing to a golden crust in a black non-stick frying pan, wooden spatula, close-up 45-degree angle",
    "stirfry": "vegetables and protein stir-frying in a black pan, wooden spatula turning them, close-up 45-degree angle",
    "simmer": "broth simmering gently in a stainless pot with vegetables, steam rising, close-up 45-degree angle",
    "steam": "bamboo steamer basket over a pot with steam rising, vegetables and fish inside, close-up 45-degree angle",
    "boil": "eggs boiling in a pot of water with gentle bubbles, close-up 45-degree angle",
    "microwave": "a glass bowl of food covered with plastic wrap inside a clean white microwave oven, door closed, warm interior light",
    "airfryer": "food cooking in an air fryer basket pulled out, golden pieces inside, close-up 45-degree angle",
    "mix": "ingredients being tossed with dressing in a large ceramic mixing bowl, close-up 45-degree angle",
    "blanch": "bright green vegetables being blanched in boiling water, close-up 45-degree angle",
    "plate": "a finished Korean home-cooked dish being plated on a ceramic plate, sesame seeds sprinkled, close-up 45-degree angle",
}

JOBS = {}
for slug, prompt in DISHES.items():
    JOBS[slug] = (prompt, slug + ".png")
for key, prompt in SHARED.items():
    JOBS["shared-" + key] = (prompt, "shared-" + key + ".png")


def out_path(key):
    return os.path.join(RAW, JOBS[key][1])


def one(key):
    path = out_path(key)
    if os.path.exists(path) and os.path.getsize(path) > 200000:
        return (key, "skip")
    full = JOBS[key][0] + ", " + STYLE
    p = subprocess.run(["images", full, "--out", path], capture_output=True, text=True, cwd=ROOT)
    if p.returncode != 0 or not os.path.exists(path):
        return (key, "FAIL " + (p.stderr or p.stdout)[-200:])
    return (key, "ok")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None)
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--time-budget", type=float, default=240)
    args = ap.parse_args()
    os.makedirs(RAW, exist_ok=True)

    keys = [k for k in JOBS if not args.only or k == args.only]
    tasks = [k for k in keys if not (os.path.exists(out_path(k)) and os.path.getsize(out_path(k)) > 200000)]
    print("pending", len(tasks), "of", len(keys))
    if not tasks:
        return
    start = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(one, k): k for k in tasks}
        for f in as_completed(futs):
            key, st = f.result()
            if st != "skip":
                print("%-28s %s (%.0fs)" % (key, st, time.time() - start), flush=True)
            if time.time() - start > args.time_budget:
                print("time budget reached; resumable", flush=True)
                for g in futs:
                    g.cancel()
                break
    print("files", len([p for p in os.listdir(RAW) if p.endswith(".png")]))


if __name__ == "__main__":
    main()
