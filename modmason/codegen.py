"""Генерация исходников и ресурсов Fabric-мода (MC 1.21.1, Yarn build.3).

Каждый пресет добавляет самодостаточные классы и ресурсы; главный класс
ModContent собирает регистрацию. Шаблоны проверены по скомпилированным
референс-проектам workspace (starfall / forest-nights / everything / symbiote).
"""
import json
import os
import re

from . import pngutil


def const_name(s: str) -> str:
    """ruby_golem -> RUBY_GOLEM (без конфликтов с именами Java-классов)."""
    return re.sub(r"[^A-Za-z0-9]+", "_", str(s)).upper().strip("_")

PRESETS = {
    "classic": [],
    "sword": ["sword"],
    "food": ["food"],
    "magic": ["magic"],
    "armor": ["armor"],
    "mob": ["mob"],
    "funcblock": ["funcblock"],
    "mega": ["sword", "food", "magic", "armor", "mob", "funcblock"],
}

PRESET_RU = {
    "classic": "Классический каркас (предмет + блок)",
    "sword": "Клинок (инструмент/оружие)",
    "food": "Еда с эффектом (яблоко регенерации)",
    "magic": "Волшебный жезл (молния + лечение + кулдаун)",
    "armor": "Комплект брони (4 предмета, свой материал)",
    "mob": "Кастомный враждебный голем (модель, яйцо, лут)",
    "funcblock": "Функциональный блок-лампа (ПКМ: эффект)",
    "mega": "ВСЁ СРАЗУ: меч + еда + жезл + броня + моб + блок",
}

_RU_SUFFIX = {
    "sword": "Клинок",
    "apple": "Яблоко регенерации",
    "wand": "Волшебный жезл",
    "helmet": "Шлем",
    "chestplate": "Нагрудник",
    "leggings": "Поножи",
    "boots": "Ботинки",
    "golem": "Голем",
    "spawn_egg": "Яйцо призыва",
    "lamp": "Лампа",
}


def pascal(mod_id: str) -> str:
    parts = str(mod_id).replace("-", "_").split("_")
    return "".join(p[:1].upper() + p[1:] for p in parts if p) or "MyMod"


def _write(path: str, content) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(content, (dict, list)):
        content = json.dumps(content, ensure_ascii=False, indent=2)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def _human(name: str) -> str:
    return str(name).replace("_", " ").strip().title()


def _ru_name(item: str, suffix: str) -> str:
    return _RU_SUFFIX.get(suffix, _human(suffix))


def generate(*, target: str, mod_id: str, mod_name: str, pkg: str,
             main_class: str, item: str, block: str,
             item_color: str, block_color: str, features) -> dict:
    """Записывает Java/ресурсы. Возвращает список ключевых путей."""
    features = list(features or [])
    pkg_path = pkg.replace(".", "/")
    java_dir = os.path.join(target, "src", "main", "java", *pkg.split("."))
    res = os.path.join(target, "src", "main", "resources")
    assets = os.path.join(res, "assets", mod_id)
    data = os.path.join(res, "data", mod_id)

    ic = pngutil.hexrgb(item_color, (224, 64, 251))
    bc = pngutil.hexrgb(block_color, (123, 31, 162))
    accent = pngutil._shade(bc, 1.5)
    written = []

    has = lambda f: f in features  # noqa: E731

    # ------------------------------------------------------------ Java
    _write(os.path.join(java_dir, main_class + ".java"), _MAIN_JAVA
           .replace("@@PKG@@", pkg).replace("@@MAIN@@", main_class))

    mc = _build_content(mod_id, pkg, item, block, features)
    _write(os.path.join(java_dir, "ModContent.java"), mc)

    if has("magic"):
        _write(os.path.join(java_dir, "MagicWandItem.java"),
               _WAND_JAVA.replace("@@PKG@@", pkg))
    if has("mob"):
        mob = item + "_golem"
        _write(os.path.join(java_dir, pascal(mob) + "Entity.java"),
               _MOB_ENTITY_JAVA.replace("@@PKG@@", pkg)
               .replace("@@MOB_CLASS@@", pascal(mob)))
        _write(os.path.join(java_dir, pascal(mob) + "Model.java"),
               _MOB_MODEL_JAVA.replace("@@PKG@@", pkg)
               .replace("@@MOB_CLASS@@", pascal(mob)))
        _write(os.path.join(java_dir, pascal(mob) + "Renderer.java"),
               _MOB_RENDERER_JAVA.replace("@@PKG@@", pkg)
               .replace("@@MOB_CLASS@@", pascal(mob))
               .replace("@@MOB_ID@@", mob))
        _write(os.path.join(java_dir, "ClientMod.java"),
               _CLIENT_JAVA.replace("@@PKG@@", pkg)
               .replace("@@MOB_CLASS@@", pascal(mob))
               .replace("@@MOB_ID@@", mob)
               .replace("@@ENT_CONST@@", const_name(item + "_golem")))

    # ------------------------------------------------------------ textures
    def tex_item(name, shape="gem", base=ic):
        p = os.path.join(assets, "textures", "item", name + ".png")
        pngutil.write_png(p, 16, 16, pngutil.item_texture(
            base, pngutil._shade(base, 0.55), pngutil._shade(base, 1.5), shape))
        written.append(p)

    def tex_block(name, base=bc):
        p = os.path.join(assets, "textures", "block", name + ".png")
        pngutil.write_png(p, 16, 16, pngutil.block_texture(
            base, pngutil._shade(base, 0.5), pngutil._shade(base, 1.5)))
        written.append(p)

    tex_item(item, "gem", ic)
    tex_block(block, bc)
    if has("sword"):
        tex_item(item + "_sword", "tool", pngutil._shade(ic, 1.1))
    if has("food"):
        tex_item(item + "_apple", "gem", (230, 70, 90, 255))
    if has("magic"):
        tex_item(item + "_wand", "tool", (150, 90, 255, 255))
    if has("armor"):
        for part, col in (("helmet", ic), ("chestplate", pngutil._shade(ic, 1.05)),
                          ("leggings", pngutil._shade(ic, 0.9)),
                          ("boots", pngutil._shade(ic, 0.8))):
            tex_item(item + "_" + part, "gem", col)
    if has("mob"):
        p = os.path.join(assets, "textures", "entity", item + "_golem.png")
        pngutil.write_png(p, 64, 64, pngutil.mob_texture(
            bc, pngutil._shade(bc, 0.45), accent, (255, 80, 80, 255)))
        written.append(p)
    if has("funcblock"):
        tex_block(item + "_lamp", (240, 190, 70, 255))

    # ------------------------------------------------------------ models
    def item_model(name, parent="minecraft:item/generated", extra=None):
        m = {"parent": parent}
        if "generated" in parent:
            m["textures"] = {"layer0": f"{mod_id}:item/{name}"}
        elif parent == "minecraft:item/handheld":
            m["textures"] = {"layer0": f"{mod_id}:item/{name}"}
        if extra:
            m.update(extra)
        _write(os.path.join(assets, "models", "item", name + ".json"), m)

    item_model(item)
    # block item
    _write(os.path.join(assets, "models", "item", block + ".json"),
           {"parent": f"{mod_id}:block/{block}"})
    _write(os.path.join(assets, "models", "block", block + ".json"),
           {"parent": "minecraft:block/cube_all",
            "textures": {"all": f"{mod_id}:block/{block}"}})
    _write(os.path.join(assets, "blockstates", block + ".json"),
           {"variants": {"": {"model": f"{mod_id}:block/{block}"}}})

    if has("sword"):
        item_model(item + "_sword", "minecraft:item/handheld")
    if has("food"):
        item_model(item + "_apple")
    if has("magic"):
        item_model(item + "_wand", "minecraft:item/handheld")
    if has("armor"):
        for part in ("helmet", "chestplate", "leggings", "boots"):
            item_model(item + "_" + part)
    if has("mob"):
        item_model(item + "_golem_spawn_egg", "minecraft:item/template_spawn_egg")
    if has("funcblock"):
        fb = item + "_lamp"
        _write(os.path.join(assets, "models", "block", fb + ".json"),
               {"parent": "minecraft:block/cube_all",
                "textures": {"all": f"{mod_id}:block/{fb}"}})
        _write(os.path.join(assets, "models", "item", fb + ".json"),
               {"parent": f"{mod_id}:block/{fb}"})
        _write(os.path.join(assets, "blockstates", fb + ".json"),
               {"variants": {"": {"model": f"{mod_id}:block/{fb}"}}})

    # ------------------------------------------------------------ lang
    en = {f"itemGroup.{mod_id}.main": mod_name}
    ru = {f"itemGroup.{mod_id}.main": mod_name}
    en[f"item.{mod_id}.{item}"] = _human(item)
    ru[f"item.{mod_id}.{item}"] = item
    en[f"block.{mod_id}.{block}"] = _human(block)
    ru[f"block.{mod_id}.{block}"] = block
    if has("sword"):
        k = item + "_sword"
        en[f"item.{mod_id}.{k}"] = _human(item) + " Blade"
        ru[f"item.{mod_id}.{k}"] = f"{item} {_ru_name(item, 'sword')}"
    if has("food"):
        k = item + "_apple"
        en[f"item.{mod_id}.{k}"] = _human(item) + " Apple"
        ru[f"item.{mod_id}.{k}"] = f"{item} {_ru_name(item, 'apple')}"
    if has("magic"):
        k = item + "_wand"
        en[f"item.{mod_id}.{k}"] = _human(item) + " Wand"
        ru[f"item.{mod_id}.{k}"] = f"{item} {_ru_name(item, 'wand')}"
    if has("armor"):
        for part in ("helmet", "chestplate", "leggings", "boots"):
            k = item + "_" + part
            en[f"item.{mod_id}.{k}"] = _human(item) + " " + part.title()
            ru[f"item.{mod_id}.{k}"] = f"{item} {_ru_name(item, part)}"
    if has("mob"):
        en[f"entity.{mod_id}.{item}_golem"] = _human(item) + " Golem"
        ru[f"entity.{mod_id}.{item}_golem"] = f"{item} {_ru_name(item, 'golem')}"
        k = item + "_golem_spawn_egg"
        en[f"item.{mod_id}.{k}"] = _human(item) + " Golem Spawn Egg"
        ru[f"item.{mod_id}.{k}"] = f"Яйцо: {item} {_ru_name(item, 'golem')}"
    if has("funcblock"):
        k = item + "_lamp"
        en[f"block.{mod_id}.{k}"] = _human(item) + " Lamp"
        ru[f"block.{mod_id}.{k}"] = f"{item} {_ru_name(item, 'lamp')}"
    _write(os.path.join(assets, "lang", "en_us.json"), en)
    _write(os.path.join(assets, "lang", "ru_ru.json"), ru)

    # ------------------------------------------------------------ loot
    _write(os.path.join(data, "loot_table", "blocks", block + ".json"),
           _self_loot(mod_id, block))
    if has("funcblock"):
        _write(os.path.join(data, "loot_table", "blocks", item + "_lamp.json"),
               _self_loot(mod_id, item + "_lamp"))
    if has("mob"):
        _write(os.path.join(data, "loot_table", "entities", item + "_golem.json"), {
            "type": "minecraft:entity",
            "pools": [{"rolls": 1, "entries": [
                {"type": "minecraft:item", "name": f"{mod_id}:{item}",
                 "functions": [{"function": "minecraft:set_count",
                                "count": {"min": 0, "max": 2}}]}]}],
        })

    # ------------------------------------------------------------ recipes
    rec = os.path.join(data, "recipe")
    _write(os.path.join(rec, block + ".json"), {
        "type": "minecraft:crafting_shaped",
        "pattern": ["###", "###", "###"],
        "key": {"#": {"item": f"{mod_id}:{item}"}},
        "result": {"id": f"{mod_id}:{block}", "count": 1}})
    if has("sword"):
        _write(os.path.join(rec, item + "_sword.json"), {
            "type": "minecraft:crafting_shaped",
            "pattern": ["X", "X", "S"],
            "key": {"X": {"item": f"{mod_id}:{item}"}, "S": {"item": "minecraft:stick"}},
            "result": {"id": f"{mod_id}:{item}_sword", "count": 1}})
    if has("food"):
        _write(os.path.join(rec, item + "_apple.json"), {
            "type": "minecraft:crafting_shapeless",
            "ingredients": [{"item": f"{mod_id}:{item}"}, {"item": "minecraft:apple"}],
            "result": {"id": f"{mod_id}:{item}_apple", "count": 2}})
    if has("magic"):
        _write(os.path.join(rec, item + "_wand.json"), {
            "type": "minecraft:crafting_shaped",
            "pattern": ["  X", " S ", "S  "],
            "key": {"X": {"item": f"{mod_id}:{item}"}, "S": {"item": "minecraft:stick"}},
            "result": {"id": f"{mod_id}:{item}_wand", "count": 1}})
    if has("armor"):
        armor_patterns = {
            "helmet": ["XXX", "X X"],
            "chestplate": ["X X", "XXX", "XXX"],
            "leggings": ["XXX", "X X", "X X"],
            "boots": ["X X", "X X"],
        }
        for part, pat in armor_patterns.items():
            _write(os.path.join(rec, item + "_" + part + ".json"), {
                "type": "minecraft:crafting_shaped",
                "pattern": pat,
                "key": {"X": {"item": f"{mod_id}:{item}"}},
                "result": {"id": f"{mod_id}:{item}_{part}", "count": 1}})
    if has("funcblock"):
        _write(os.path.join(rec, item + "_lamp.json"), {
            "type": "minecraft:crafting_shapeless",
            "ingredients": [{"item": f"{mod_id}:{block}"},
                            {"item": "minecraft:glowstone_dust"}],
            "result": {"id": f"{mod_id}:{item}_lamp", "count": 1}})

    return {"java_dir": java_dir, "assets": assets, "data": data}


def _self_loot(mod_id: str, block: str) -> dict:
    return {
        "type": "minecraft:block",
        "pools": [{"rolls": 1, "entries": [
            {"type": "minecraft:item", "name": f"{mod_id}:{block}"}],
            "conditions": [{"condition": "minecraft:survives_explosion"}]}],
    }


# ====================================================================== JAVA

_MAIN_JAVA = """package @@PKG@@;

import net.fabricmc.api.ModInitializer;

public class @@MAIN@@ implements ModInitializer {
    @Override
    public void onInitialize() {
        ModContent.init();
    }
}
"""


def _build_content(mod_id: str, pkg: str, item: str, block: str, features) -> str:
    C = pascal(item)
    B = pascal(block)
    imports = set(_COMMON_IMPORTS)
    fields = []
    init = []
    tab = []
    post = []

    fields.append(
        f'    public static final Item {C} = item("{item}", new Item(new Item.Settings()));')
    fields.append(
        f'    public static final Block {B} = block("{block}",\n'
        f'            new Block(AbstractBlock.Settings.create().strength(2.0f)));')
    fields.append(
        f'    public static final Item {B}_ITEM = item("{block}", new BlockItem({B}, new Item.Settings()));')
    tab.append(f"                entries.add({C});")
    tab.append(f"                entries.add({B}_ITEM);")

    if "sword" in features:
        imports.update(_SWORD_IMPORTS)
        sc = pascal(item + "_sword")
        fields.append(
            f'    public static final Item {sc} = item("{item}_sword",\n'
            f'            new SwordItem(ToolMaterials.DIAMOND, new Item.Settings()\n'
            f'                    .attributeModifiers(SwordItem.createAttributeModifiers(\n'
            f'                            ToolMaterials.DIAMOND, 5, -2.4f))));')
        tab.append(f"                entries.add({sc});")

    if "food" in features:
        imports.update(_FOOD_IMPORTS)
        fc = pascal(item + "_food")
        ac = pascal(item + "_apple")
        fields.append(
            f'    public static final FoodComponent {fc} = new FoodComponent.Builder()\n'
            f'            .nutrition(8).saturationModifier(0.7f)\n'
            f'            .statusEffect(new StatusEffectInstance(StatusEffects.REGENERATION, 200, 0), 1.0f)\n'
            f'            .build();')
        fields.append(
            f'    public static final Item {ac} = item("{item}_apple",\n'
            f'            new Item(new Item.Settings().food({fc})));')
        tab.append(f"                entries.add({ac});")

    if "magic" in features:
        imports.add("net.minecraft.util.Rarity")
        wc = pascal(item + "_wand")
        fields.append(
            f'    public static final Item {wc} = item("{item}_wand",\n'
            f'            new MagicWandItem(new Item.Settings().maxCount(1).rarity(Rarity.RARE)));')
        tab.append(f"                entries.add({wc});")

    if "armor" in features:
        imports.update(_ARMOR_IMPORTS)
        mat = pascal(item) + "ArmorMaterial"
        fields.append(
            f'    public static final RegistryEntry<ArmorMaterial> {mat} = Registry.registerReference(\n'
            f'            Registries.ARMOR_MATERIAL, Identifier.of(MOD_ID, "{item}"),\n'
            f'            new ArmorMaterial(\n'
            f'                    Map.of(ArmorItem.Type.HELMET, 3, ArmorItem.Type.CHESTPLATE, 8,\n'
            f'                            ArmorItem.Type.LEGGINGS, 6, ArmorItem.Type.BOOTS, 3),\n'
            f'                    14, SoundEvents.ITEM_ARMOR_EQUIP_DIAMOND,\n'
            f'                    () -> Ingredient.ofItems({C}),\n'
            f'                    List.of(new ArmorMaterial.Layer(Identifier.of("minecraft", "diamond"))),\n'
            f'                    2.0f, 0.05f));')
        for part in ("helmet", "chestplate", "leggings", "boots"):
            pc = pascal(item + "_" + part)
            fields.append(
                f'    public static final Item {pc} = item("{item}_{part}",\n'
                f'            new ArmorItem({mat}, ArmorItem.Type.{part.upper()},\n'
                f'                    new Item.Settings().maxDamage(ArmorItem.Type.{part.upper()}.getMaxDamage(33))));')
            tab.append(f"                entries.add({pc});")

    if "mob" in features:
        imports.update(_MOB_IMPORTS)
        mc = pascal(item + "_golem")
        ec = const_name(item + "_golem")
        egg = pascal(item + "_golem_egg")
        fields.append(
            f'    public static final EntityType<{mc}Entity> {ec} = Registry.register(\n'
            f'            Registries.ENTITY_TYPE, Identifier.of(MOD_ID, "{item}_golem"),\n'
            f'            EntityType.Builder.create({mc}Entity::new, SpawnGroup.MONSTER)\n'
            f'                    .dimensions(0.85f, 2.0f).build("{item}_golem"));')
        fields.append(
            f'    public static final Item {egg} = item("{item}_golem_spawn_egg",\n'
            f'            new SpawnEggItem({ec}, 0x7b1fa2, 0x37d0c0, new Item.Settings()));')
        tab.append(f"                entries.add({egg});")
        post.append(
            f'        FabricDefaultAttributeRegistry.register({ec}, {mc}Entity.createAttributes());')

    if "funcblock" in features:
        imports.update(_FUNBLOCK_IMPORTS)
        lc = pascal(item + "_lamp")
        fields.append(
            f'    public static final Block {lc} = block("{item}_lamp",\n'
            f'            new Block(AbstractBlock.Settings.create().strength(1.5f).luminance(s -> 12)));')
        fields.append(
            f'    public static final Item {lc}_ITEM = item("{item}_lamp", new BlockItem({lc}, new Item.Settings()));')
        tab.append(f"                entries.add({lc}_ITEM);")
        init.append(_FUNBLOCK_CALLBACK.replace("@@LAMP@@", lc))

    norm_imports = []
    for imp in imports:
        imp = imp.strip()
        if imp.startswith("import "):
            if not imp.endswith(";"):
                imp += ";"
            norm_imports.append(imp)
        elif imp:
            norm_imports.append("import " + imp + ";")
    imports_str = "\n".join(sorted(norm_imports))
    fields_str = "\n".join(fields)
    tab_str = "\n".join(tab)
    init_str = "\n".join(init)
    post_str = "\n".join(post)

    return f"""package {pkg};

{imports_str}

public final class ModContent {{
    public static final String MOD_ID = "{mod_id}";

{fields_str}

    public static final ItemGroup GROUP = FabricItemGroup.builder()
            .icon(() -> new ItemStack({C}))
            .displayName(Text.translatable("itemGroup." + MOD_ID + ".main"))
            .entries((context, entries) -> {{
{tab_str}
            }})
            .build();

    private ModContent() {{}}

    public static void init() {{
{init_str}
        Registry.register(Registries.ITEM_GROUP, Identifier.of(MOD_ID, "main"), GROUP);
{post_str}
    }}

    public static Item item(String name, Item item) {{
        return Registry.register(Registries.ITEM, Identifier.of(MOD_ID, name), item);
    }}

    public static Block block(String name, Block block) {{
        return Registry.register(Registries.BLOCK, Identifier.of(MOD_ID, name), block);
    }}
}}
"""


_COMMON_IMPORTS = {
    "net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup",
    "net.minecraft.block.AbstractBlock",
    "net.minecraft.block.Block",
    "net.minecraft.item.BlockItem",
    "net.minecraft.item.Item",
    "net.minecraft.item.ItemGroup",
    "net.minecraft.item.ItemStack",
    "net.minecraft.registry.Registries",
    "net.minecraft.registry.Registry",
    "net.minecraft.text.Text",
    "net.minecraft.util.Identifier",
}
_SWORD_IMPORTS = {
    "net.minecraft.item.SwordItem",
    "net.minecraft.item.ToolMaterials",
}
_FOOD_IMPORTS = {
    "net.minecraft.component.type.FoodComponent",
    "net.minecraft.entity.effect.StatusEffectInstance",
    "net.minecraft.entity.effect.StatusEffects",
}
_ARMOR_IMPORTS = {
    "net.minecraft.item.ArmorItem",
    "net.minecraft.item.ArmorMaterial",
    "net.minecraft.recipe.Ingredient",
    "net.minecraft.registry.entry.RegistryEntry",
    "net.minecraft.sound.SoundEvents",
    "import java.util.List;",
    "import java.util.Map;",
}
_MOB_IMPORTS = {
    "net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry",
    "net.minecraft.entity.EntityType",
    "net.minecraft.entity.SpawnGroup",
    "net.minecraft.item.SpawnEggItem",
}
_FUNBLOCK_IMPORTS = {
    "net.fabricmc.fabric.api.event.player.UseBlockCallback",
    "net.minecraft.block.BlockState",
    "net.minecraft.util.ActionResult",
    "net.minecraft.entity.effect.StatusEffectInstance",
    "net.minecraft.entity.effect.StatusEffects",
}

_FUNBLOCK_CALLBACK = """        UseBlockCallback.EVENT.register((player, world, hand, hit) -> {
            BlockState state = world.getBlockState(hit.getBlockPos());
            if (state.isOf(@@LAMP@@)) {
                if (!world.isClient) {
                    player.addStatusEffect(new StatusEffectInstance(StatusEffects.GLOWING, 160, 0));
                    player.addStatusEffect(new StatusEffectInstance(StatusEffects.SPEED, 160, 1));
                    player.sendMessage(Text.literal("Лампа Мейзона заряжает тебя!"), true);
                }
                return ActionResult.SUCCESS;
            }
            return ActionResult.PASS;
        });"""


_WAND_JAVA = """package @@PKG@@;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.LightningEntity;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.util.Hand;
import net.minecraft.util.TypedActionResult;
import net.minecraft.util.hit.HitResult;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

public class MagicWandItem extends Item {
    public MagicWandItem(Settings settings) {
        super(settings);
    }

    @Override
    public TypedActionResult<ItemStack> use(World world, PlayerEntity user, Hand hand) {
        ItemStack stack = user.getStackInHand(hand);
        if (!world.isClient) {
            HitResult hit = user.raycast(48.0, 0.0F, false);
            Vec3d p = hit.getPos();
            LightningEntity bolt = EntityType.LIGHTNING_BOLT.create(world);
            if (bolt != null) {
                bolt.refreshPositionAfterTeleport(p.x, p.y, p.z);
                world.spawnEntity(bolt);
            }
            user.addStatusEffect(new StatusEffectInstance(StatusEffects.REGENERATION, 120, 1));
            user.getItemCooldownManager().set(this, 60);
        }
        return TypedActionResult.success(stack, world.isClient());
    }
}
"""


_MOB_ENTITY_JAVA = """package @@PKG@@;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.entity.ai.goal.RevengeGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.world.World;

public class @@MOB_CLASS@@Entity extends HostileEntity {
    public @@MOB_CLASS@@Entity(EntityType<? extends HostileEntity> type, World world) {
        super(type, world);
    }

    @Override
    protected void initGoals() {
        this.goalSelector.add(0, new SwimGoal(this));
        this.goalSelector.add(1, new MeleeAttackGoal(this, 1.2, false));
        this.goalSelector.add(2, new WanderAroundFarGoal(this, 0.8));
        this.goalSelector.add(3, new LookAtEntityGoal(this, PlayerEntity.class, 8.0F));
        this.goalSelector.add(4, new LookAroundGoal(this));
        this.targetSelector.add(1, new RevengeGoal(this));
        this.targetSelector.add(2, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 34.0)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.30)
                .add(EntityAttributes.GENERIC_ATTACK_DAMAGE, 6.0);
    }
}
"""


_MOB_MODEL_JAVA = """package @@PKG@@;

import net.minecraft.client.model.ModelData;
import net.minecraft.client.model.ModelPart;
import net.minecraft.client.model.ModelPartBuilder;
import net.minecraft.client.model.ModelPartData;
import net.minecraft.client.model.ModelTransform;
import net.minecraft.client.model.TexturedModelData;
import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.render.entity.model.EntityModel;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.math.MathHelper;

public class @@MOB_CLASS@@Model extends EntityModel<@@MOB_CLASS@@Entity> {
    private final ModelPart root;
    private final ModelPart head, body, armL, armR, legL, legR;

    public @@MOB_CLASS@@Model(ModelPart root) {
        this.root = root;
        this.head = root.getChild("head");
        this.body = root.getChild("body");
        this.armL = root.getChild("arm_l");
        this.armR = root.getChild("arm_r");
        this.legL = root.getChild("leg_l");
        this.legR = root.getChild("leg_r");
    }

    public static TexturedModelData texturedData() {
        ModelData md = new ModelData();
        ModelPartData r = md.getRoot();
        r.addChild("head", ModelPartBuilder.create().uv(0, 0).cuboid(-4f, -8f, -4f, 8, 8, 8), ModelTransform.pivot(0f, 0f, 0f));
        r.addChild("body", ModelPartBuilder.create().uv(16, 16).cuboid(-4f, 0f, -2f, 8, 12, 4), ModelTransform.pivot(0f, 0f, 0f));
        r.addChild("arm_l", ModelPartBuilder.create().uv(40, 16).cuboid(-1f, -2f, -2f, 4, 12, 4), ModelTransform.pivot(5f, 2f, 0f));
        r.addChild("arm_r", ModelPartBuilder.create().uv(40, 16).cuboid(-3f, -2f, -2f, 4, 12, 4), ModelTransform.pivot(-5f, 2f, 0f));
        r.addChild("leg_l", ModelPartBuilder.create().uv(0, 16).cuboid(-2f, 0f, -2f, 4, 12, 4), ModelTransform.pivot(2f, 12f, 0f));
        r.addChild("leg_r", ModelPartBuilder.create().uv(0, 16).cuboid(-2f, 0f, -2f, 4, 12, 4), ModelTransform.pivot(-2f, 12f, 0f));
        return TexturedModelData.of(md, 64, 64);
    }

    @Override
    public void setAngles(@@MOB_CLASS@@Entity e, float limbSwing, float limbSwingAmount,
                          float age, float headYaw, float headPitch) {
        this.head.yaw = headYaw * ((float) Math.PI / 180F);
        this.head.pitch = headPitch * ((float) Math.PI / 180F);
        float w = 0.6662F;
        this.legR.pitch = MathHelper.cos(limbSwing * w) * 1.0F * limbSwingAmount;
        this.legL.pitch = MathHelper.cos(limbSwing * w + (float) Math.PI) * 1.0F * limbSwingAmount;
        this.armR.pitch = MathHelper.cos(limbSwing * w + (float) Math.PI) * 0.9F * limbSwingAmount;
        this.armL.pitch = MathHelper.cos(limbSwing * w) * 0.9F * limbSwingAmount;
    }

    @Override
    public void render(MatrixStack matrices, VertexConsumer vertices, int light, int overlay, int color) {
        root.render(matrices, vertices, light, overlay, color);
    }
}
"""


_MOB_RENDERER_JAVA = """package @@PKG@@;

import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.MobEntityRenderer;
import net.minecraft.client.render.entity.model.EntityModelLayer;
import net.minecraft.util.Identifier;

public class @@MOB_CLASS@@Renderer extends MobEntityRenderer<@@MOB_CLASS@@Entity, @@MOB_CLASS@@Model> {
    public @@MOB_CLASS@@Renderer(EntityRendererFactory.Context ctx, EntityModelLayer layer) {
        super(ctx, new @@MOB_CLASS@@Model(ctx.getPart(layer)), 0.5f);
    }

    @Override
    public Identifier getTexture(@@MOB_CLASS@@Entity entity) {
        return Identifier.of(ModContent.MOD_ID, "textures/entity/@@MOB_ID@@.png");
    }
}
"""


_CLIENT_JAVA = """package @@PKG@@;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.EntityModelLayerRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.minecraft.client.render.entity.model.EntityModelLayer;
import net.minecraft.util.Identifier;

public class ClientMod implements ClientModInitializer {
    public static final EntityModelLayer GOLEM_LAYER =
            new EntityModelLayer(Identifier.of(ModContent.MOD_ID, "@@MOB_ID@@"), "main");

    @Override
    public void onInitializeClient() {
        EntityModelLayerRegistry.registerModelLayer(GOLEM_LAYER, @@MOB_CLASS@@Model::texturedData);
        EntityRendererRegistry.register(ModContent.@@MOB_CLASS@@_ENTITY,
                ctx -> new @@MOB_CLASS@@Renderer(ctx, GOLEM_LAYER));
    }
}
"""
# Note: ClientMod references ModContent.<MOB>_ENTITY constant; constant name is
# pascal(item+"_golem_entity") = e.g. RubyGolemEntity. Fix template token usage:
# the field constant generated is `pascal(item+"_golem_entity")` (RubyGolemEntity).
_CLIENT_JAVA = _CLIENT_JAVA.replace(
    "ModContent.@@MOB_CLASS@@_ENTITY", "ModContent.@@ENT_CONST@@")
