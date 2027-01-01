import os

files = {
    "settings.gradle": '''pluginManagement {
    repositories {
        maven { name = 'Fabric'; url = 'https://maven.fabricmc.net/' }
        mavenCentral()
        gradlePluginPortal()
    }
}
''',
    "gradle.properties": '''org.gradle.jvmargs=-Xmx2G
minecraft_version=26.2
loader_version=0.18.4
fabric_version=0.152.1+26.2
mod_version=1.0.0
maven_group=com.example
archives_base_name=transcendence-enchant
''',
    "build.gradle": '''plugins {
    id 'net.fabricmc.fabric-loom' version '1.20-SNAPSHOT'
    id 'maven-publish'
}
version = project.mod_version
group = project.maven_group
base { archivesName = project.archives_base_name }
repositories {
    mavenCentral()
    maven { url = 'https://maven.fabricmc.net/' }
}
loom {
    splitEnvironmentSourceSets()
    mods {
        "transcendence" {
            sourceSet sourceSets.main
            sourceSet sourceSets.client
        }
    }
}
dependencies {
    minecraft "com.mojang:minecraft:${project.minecraft_version}"
    implementation "net.fabricmc:fabric-loader:${project.loader_version}"
    implementation "net.fabricmc.fabric-api:fabric-api:${project.fabric_version}"
}
processResources {
    inputs.property "version", project.version
    filesMatching("fabric.mod.json") { expand "version": project.version }
}
tasks.withType(JavaCompile).configureEach { it.options.release = 25 }
''',
    "src/main/resources/fabric.mod.json": '''{
  "schemaVersion": 1,
  "id": "transcendence",
  "version": "${version}",
  "name": "Transcendence Enchant",
  "description": "Over-enchanting and Transcendence system for Minecraft 26.2",
  "authors": ["User"],
  "license": "MIT",
  "environment": "*",
  "entrypoints": {
    "main": ["com.example.transcendence.TranscendenceMod"],
    "client": ["com.example.transcendence.client.TranscendenceClient"]
  },
  "mixins": ["transcendence.mixins.json"],
  "depends": {
    "fabricloader": ">=0.18.0",
    "minecraft": "~26.2",
    "java": ">=25",
    "fabric-api": "*"
  }
}
''',
    "src/main/resources/transcendence.mixins.json": '''{
  "required": true,
  "minVersion": "0.8",
  "package": "com.example.transcendence.mixin",
  "compatibilityLevel": "JAVA_25",
  "mixins": ["EnchantmentMixin"],
  "injectors": { "defaultRequire": 1 }
}
''',
    "src/main/resources/assets/transcendence/lang/ko_kr.json": '''{
  "item.transcendence.enhancement_shard": "강화 조각",
  "item.transcendence.enhancement_template": "강화 형판",
  "block.transcendence.enhanced_enchanting_table": "강화된 마법 부여대",
  "container.transcendence.enhanced_enchanting": "강화된 마법 부여대"
}
''',
    "src/main/resources/assets/transcendence/models/item/enhancement_shard.json": '''{
  "parent": "minecraft:item/generated",
  "textures": { "layer0": "minecraft:item/echo_shard" }
}
''',
    "src/main/resources/assets/transcendence/models/item/enhancement_template.json": '''{
  "parent": "minecraft:item/generated",
  "textures": { "layer0": "minecraft:item/netherite_upgrade_smithing_template" }
}
''',
    "src/main/resources/assets/transcendence/models/item/enhanced_enchanting_table.json": '''{
  "parent": "minecraft:block/enchanting_table"
}
''',
    "src/main/resources/assets/transcendence/blockstates/enhanced_enchanting_table.json": '''{
  "variants": { "": { "model": "minecraft:block/enchanting_table" } }
}
''',
    "src/main/resources/data/transcendence/recipe/enhanced_enchanting_table.json": '''{
  "type": "minecraft:crafting_shaped",
  "category": "misc",
  "pattern": ["ENE", "CTS", "EGE"],
  "key": {
    "E": "minecraft:enchanting_table",
    "N": "minecraft:netherite_block",
    "C": "minecraft:end_crystal",
    "T": "transcendence:enhancement_template",
    "S": "minecraft:nether_star",
    "G": "transcendence:enhancement_shard"
  },
  "result": { "id": "transcendence:enhanced_enchanting_table", "count": 1 }
}
''',
    "src/main/resources/data/minecraft/tags/block/mineable/pickaxe.json": '''{
  "replace": false,
  "values": ["transcendence:enhanced_enchanting_table"]
}
''',
    "src/main/java/com/example/transcendence/TranscendenceMod.java": '''package com.example.transcendence;
import com.example.transcendence.registry.*;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.loot.v3.LootTableEvents;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.storage.loot.LootPool;
import net.minecraft.world.level.storage.loot.entries.LootItem;
import net.minecraft.world.level.storage.loot.predicates.LootItemRandomChanceCondition;
import net.minecraft.world.level.storage.loot.providers.number.ConstantValue;

public class TranscendenceMod implements ModInitializer {
    public static final String MOD_ID = "transcendence";
    @Override
    public void onInitialize() {
        ModBlocks.register();
        ModItems.register();
        ModScreenHandlers.register();
        LootTableEvents.MODIFY.register((key, tableBuilder, source, registries) -> {
            if (EntityType.WARDEN.getDefaultLootTable().orElse(null) == key) {
                tableBuilder.withPool(LootPool.lootPool().setRolls(ConstantValue.exactly(1)).add(LootItem.lootTableItem(ModItems.ENHANCEMENT_SHARD)));
                tableBuilder.withPool(LootPool.lootPool().setRolls(ConstantValue.exactly(1)).when(LootItemRandomChanceCondition.randomChance(0.35f)).add(LootItem.lootTableItem(ModItems.ENHANCEMENT_SHARD)));
                tableBuilder.withPool(LootPool.lootPool().setRolls(ConstantValue.exactly(1)).when(LootItemRandomChanceCondition.randomChance(0.15f)).add(LootItem.lootTableItem(ModItems.ENHANCEMENT_TEMPLATE)));
            }
        });
    }
}
''',
    "src/main/java/com/example/transcendence/registry/ModBlocks.java": '''package com.example.transcendence.registry;
import com.example.transcendence.TranscendenceMod;
import com.example.transcendence.block.EnhancedEnchantingTableBlock;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockBehaviour;

public class ModBlocks {
    public static final ResourceKey<Block> TABLE_KEY = ResourceKey.create(Registries.BLOCK, ResourceLocation.fromNamespaceAndPath(TranscendenceMod.MOD_ID, "enhanced_enchanting_table"));
    public static final Block ENHANCED_ENCHANTING_TABLE = new EnhancedEnchantingTableBlock(BlockBehaviour.Properties.ofFullCopy(Blocks.ENCHANTING_TABLE).setId(TABLE_KEY));
    public static void register() { Registry.register(BuiltInRegistries.BLOCK, TABLE_KEY, ENHANCED_ENCHANTING_TABLE); }
}
''',
    "src/main/java/com/example/transcendence/registry/ModItems.java": '''package com.example.transcendence.registry;
import com.example.transcendence.TranscendenceMod;
import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.*;

public class ModItems {
    public static final ResourceKey<Item> SHARD_KEY = ResourceKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath(TranscendenceMod.MOD_ID, "enhancement_shard"));
    public static final ResourceKey<Item> TEMPLATE_KEY = ResourceKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath(TranscendenceMod.MOD_ID, "enhancement_template"));
    public static final ResourceKey<Item> TABLE_ITEM_KEY = ResourceKey.create(Registries.ITEM, ResourceLocation.fromNamespaceAndPath(TranscendenceMod.MOD_ID, "enhanced_enchanting_table"));
    public static final Item ENHANCEMENT_SHARD = new Item(new Item.Properties().setId(SHARD_KEY).rarity(Rarity.EPIC).component(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, true));
    public static final Item ENHANCEMENT_TEMPLATE = new Item(new Item.Properties().setId(TEMPLATE_KEY).rarity(Rarity.RARE));
    public static final Item ENHANCED_ENCHANTING_TABLE_ITEM = new BlockItem(ModBlocks.ENHANCED_ENCHANTING_TABLE, new Item.Properties().setId(TABLE_ITEM_KEY).rarity(Rarity.EPIC));
    public static void register() {
        Registry.register(BuiltInRegistries.ITEM, SHARD_KEY, ENHANCEMENT_SHARD);
        Registry.register(BuiltInRegistries.ITEM, TEMPLATE_KEY, ENHANCEMENT_TEMPLATE);
        Registry.register(BuiltInRegistries.ITEM, TABLE_ITEM_KEY, ENHANCED_ENCHANTING_TABLE_ITEM);
        ItemGroupEvents.modifyEntriesEvent(CreativeModeTabs.FUNCTIONAL_BLOCKS).register(e -> e.accept(ENHANCED_ENCHANTING_TABLE_ITEM));
        ItemGroupEvents.modifyEntriesEvent(CreativeModeTabs.INGREDIENTS).register(e -> { e.accept(ENHANCEMENT_SHARD); e.accept(ENHANCEMENT_TEMPLATE); });
    }
}
''',
    "src/main/java/com/example/transcendence/registry/ModScreenHandlers.java": '''package com.example.transcendence.registry;
import com.example.transcendence.TranscendenceMod;
import com.example.transcendence.screen.EnhancedEnchantScreenHandler;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.MenuType;

public class ModScreenHandlers {
    public static final MenuType<EnhancedEnchantScreenHandler> ENHANCED_ENCHANT_HANDLER = new MenuType<>(EnhancedEnchantScreenHandler::new, FeatureFlags.VANILLA_SET);
    public static void register() { Registry.register(BuiltInRegistries.MENU, ResourceLocation.fromNamespaceAndPath(TranscendenceMod.MOD_ID, "enhanced_enchant"), ENHANCED_ENCHANT_HANDLER); }
}
''',
    "src/main/java/com/example/transcendence/block/EnhancedEnchantingTableBlock.java": '''package com.example.transcendence.block;
import com.example.transcendence.screen.EnhancedEnchantScreenHandler;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

public class EnhancedEnchantingTableBlock extends Block {
    protected static final VoxelShape SHAPE = Block.box(0.0, 0.0, 0.0, 16.0, 12.0, 16.0);
    public EnhancedEnchantingTableBlock(Properties properties) { super(properties); }
    @Override protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) { return SHAPE; }
    @Override protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hitResult) {
        if (level.isClientSide) return InteractionResult.SUCCESS;
        player.openMenu(getMenuProvider(state, level, pos));
        return InteractionResult.CONSUME;
    }
    @Override protected MenuProvider getMenuProvider(BlockState state, Level level, BlockPos pos) {
        return new SimpleMenuProvider((id, inv, p) -> new EnhancedEnchantScreenHandler(id, inv, ContainerLevelAccess.create(level, pos)), Component.translatable("container.transcendence.enhanced_enchanting"));
    }
}
''',
    "src/main/java/com/example/transcendence/util/TranscendenceLogic.java": '''package com.example.transcendence.util;
import com.example.transcendence.registry.ModItems;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.*;
import net.minecraft.world.item.enchantment.*;
import net.minecraft.world.level.Level;

public class TranscendenceLogic {
    public record UpgradeCost(boolean valid, ResourceKey<Enchantment> targetEnchant, int currentLevel, int nextLevel, int xpLevels, int shardCount, int netherStarCount, boolean isTranscendence) {
        public static UpgradeCost invalid() { return new UpgradeCost(false, null, 0, 0, 0, 0, 0, false); }
    }
    public static ResourceKey<Enchantment> getPrimaryEnchantment(ItemStack stack, Level level) {
        if (stack.isEmpty()) return null;
        var reg = level.registryAccess().lookupOrThrow(Registries.ENCHANTMENT);
        if (stack.supportsEnchantment(reg.getOrThrow(Enchantments.EFFICIENCY))) return Enchantments.EFFICIENCY;
        if (stack.supportsEnchantment(reg.getOrThrow(Enchantments.SHARPNESS))) return Enchantments.SHARPNESS;
        if (stack.supportsEnchantment(reg.getOrThrow(Enchantments.PROTECTION))) return Enchantments.PROTECTION;
        return null;
    }
    public static ResourceKey<Enchantment> getSecondaryEnchantment(ItemStack stack, Level level) {
        if (stack.isEmpty()) return null;
        var reg = level.registryAccess().lookupOrThrow(Registries.ENCHANTMENT);
        return stack.supportsEnchantment(reg.getOrThrow(Enchantments.UNBREAKING)) ? Enchantments.UNBREAKING : null;
    }
    public static int getVanillaMax(ResourceKey<Enchantment> key) {
        if (key == Enchantments.SHARPNESS) return 5;
        if (key == Enchantments.EFFICIENCY) return 5;
        if (key == Enchantments.PROTECTION) return 4;
        if (key == Enchantments.UNBREAKING) return 3;
        return 999;
    }
    public static int getTranscendenceMax(ResourceKey<Enchantment> key) {
        if (key == Enchantments.SHARPNESS) return 10;
        if (key == Enchantments.EFFICIENCY) return 7;
        if (key == Enchantments.PROTECTION) return 7;
        if (key == Enchantments.UNBREAKING) return 5;
        return 0;
    }
    public static UpgradeCost calculateCost(ItemStack stack, ResourceKey<Enchantment> key, Level level) {
        if (stack.isEmpty() || key == null) return UpgradeCost.invalid();
        var reg = level.registryAccess().lookupOrThrow(Registries.ENCHANTMENT);
        int current = stack.getEnchantments().getLevel(reg.getOrThrow(key));
        int vMax = getVanillaMax(key);
        int mCap = getTranscendenceMax(key);
        if (current < vMax || current >= mCap) return UpgradeCost.invalid();
        int next = current + 1;
        int step = next - vMax;
        int totalSteps = mCap - vMax;
        boolean isFinal = (next == mCap);
        int xp = isFinal ? 42 : (next == mCap - 1 ? 35 : Math.min(34, 30 + step));
        int shards = isFinal ? ((totalSteps - 1) + 2) : step;
        return new UpgradeCost(true, key, current, next, xp, shards, isFinal ? 1 : 0, isFinal);
    }
    public static boolean hasEnoughMaterials(Inventory inv, UpgradeCost cost) {
        return inv.countItem(ModItems.ENHANCEMENT_SHARD) >= cost.shardCount() && inv.countItem(Items.NETHER_STAR) >= cost.netherStarCount();
    }
    public static void consumeMaterials(Inventory inv, UpgradeCost cost) {
        removeItems(inv, ModItems.ENHANCEMENT_SHARD, cost.shardCount());
        if (cost.netherStarCount() > 0) removeItems(inv, Items.NETHER_STAR, cost.netherStarCount());
    }
    private static void removeItems(Inventory inv, Item item, int amount) {
        int rem = amount;
        for (int i = 0; i < inv.getContainerSize(); i++) {
            ItemStack s = inv.getItem(i);
            if (s.is(item)) { int take = Math.min(rem, s.getCount()); s.shrink(take); rem -= take; if (rem <= 0) break; }
        }
    }
}
''',
    "src/main/java/com/example/transcendence/screen/EnhancedEnchantScreenHandler.java": '''package com.example.transcendence.screen;
import com.example.transcendence.registry.ModScreenHandlers;
import com.example.transcendence.util.TranscendenceLogic;
import com.example.transcendence.util.TranscendenceLogic.UpgradeCost;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.*;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.*;

public class EnhancedEnchantScreenHandler extends AbstractContainerMenu {
    private final Container inputContainer = new SimpleContainer(1) {
        @Override public void setChanged() { super.setChanged(); EnhancedEnchantScreenHandler.this.slotsChanged(this); }
    };
    private final ContainerLevelAccess access;
    public UpgradeCost slot1Cost = UpgradeCost.invalid();
    public UpgradeCost slot2Cost = UpgradeCost.invalid();
    private final int[] syncedData = new int[12];
    public EnhancedEnchantScreenHandler(int syncId, Inventory playerInventory) { this(syncId, playerInventory, ContainerLevelAccess.NULL); }
    public EnhancedEnchantScreenHandler(int syncId, Inventory playerInventory, ContainerLevelAccess access) {
        super(ModScreenHandlers.ENHANCED_ENCHANT_HANDLER, syncId);
        this.access = access;
        this.addSlot(new Slot(this.inputContainer, 0, 15, 47) { @Override public int getMaxStackSize() { return 1; } });
        for (int r = 0; r < 3; ++r) for (int c = 0; c < 9; ++c) this.addSlot(new Slot(playerInventory, c + r * 9 + 9, 8 + c * 18, 84 + r * 18));
        for (int c = 0; c < 9; ++c) this.addSlot(new Slot(playerInventory, c, 8 + c * 18, 142));
        for (int i = 0; i < 12; i++) {
            final int idx = i;
            this.addDataSlot(new DataSlot() { @Override public int get() { return syncedData[idx]; } @Override public void set(int v) { syncedData[idx] = v; } });
        }
    }
    public int getSyncedValue(int idx) { return syncedData[idx]; }
    private int encodeEnchant(ResourceKey<Enchantment> key) {
        if (key == Enchantments.EFFICIENCY) return 1;
        if (key == Enchantments.SHARPNESS) return 2;
        if (key == Enchantments.PROTECTION) return 3;
        if (key == Enchantments.UNBREAKING) return 4;
        return 0;
    }
    private void updateSyncedData() {
        if (slot1Cost.valid()) {
            syncedData[0] = encodeEnchant(slot1Cost.targetEnchant()); syncedData[1] = slot1Cost.nextLevel();
            syncedData[2] = slot1Cost.xpLevels(); syncedData[3] = slot1Cost.shardCount();
            syncedData[4] = slot1Cost.netherStarCount(); syncedData[5] = slot1Cost.isTranscendence() ? 1 : 0;
        } else for (int i = 0; i < 6; i++) syncedData[i] = 0;
        if (slot2Cost.valid()) {
            syncedData[6] = encodeEnchant(slot2Cost.targetEnchant()); syncedData[7] = slot2Cost.nextLevel();
            syncedData[8] = slot2Cost.xpLevels(); syncedData[9] = slot2Cost.shardCount();
            syncedData[10] = slot2Cost.netherStarCount(); syncedData[11] = slot2Cost.isTranscendence() ? 1 : 0;
        } else for (int i = 6; i < 12; i++) syncedData[i] = 0;
    }
    @Override public void slotsChanged(Container container) {
        if (container == this.inputContainer) {
            ItemStack stack = container.getItem(0);
            this.access.execute((level, pos) -> {
                this.slot1Cost = TranscendenceLogic.calculateCost(stack, TranscendenceLogic.getPrimaryEnchantment(stack, level), level);
                this.slot2Cost = TranscendenceLogic.calculateCost(stack, TranscendenceLogic.getSecondaryEnchantment(stack, level), level);
                updateSyncedData();
                broadcastChanges();
            });
        }
    }
    @Override public boolean clickMenuButton(Player player, int id) {
        UpgradeCost target = (id == 0) ? this.slot1Cost : (id == 1) ? this.slot2Cost : UpgradeCost.invalid();
        ItemStack stack = this.inputContainer.getItem(0);
        if (!target.valid() || stack.isEmpty()) return false;
        boolean creative = player.getAbilities().instabuild;
        if (!creative && (player.experienceLevel < target.xpLevels() || !TranscendenceLogic.hasEnoughMaterials(player.getInventory(), target))) return false;
        this.access.execute((level, pos) -> {
            if (!creative) { player.giveExperienceLevels(-target.xpLevels()); TranscendenceLogic.consumeMaterials(player.getInventory(), target); }
            var reg = level.registryAccess().lookupOrThrow(Registries.ENCHANTMENT);
            stack.enchant(reg.getOrThrow(target.targetEnchant()), target.nextLevel());
            this.inputContainer.setChanged();
            level.playSound(null, pos, SoundEvents.ENCHANTMENT_TABLE_USE, SoundSource.BLOCKS, 1.0F, 1.0F);
        });
        return true;
    }
    @Override public ItemStack quickMoveStack(Player player, int index) {
        ItemStack itemstack = ItemStack.EMPTY; Slot slot = this.slots.get(index);
        if (slot != null && slot.hasItem()) {
            ItemStack raw = slot.getItem(); itemstack = raw.copy();
            if (index == 0) { if (!this.moveItemStackTo(raw, 1, 37, true)) return ItemStack.EMPTY; }
            else if (!this.slots.get(0).hasItem()) { if (!this.moveItemStackTo(raw, 0, 1, false)) return ItemStack.EMPTY; }
            else return ItemStack.EMPTY;
            if (raw.isEmpty()) slot.setByPlayer(ItemStack.EMPTY); else slot.setChanged();
        }
        return itemstack;
    }
    @Override public boolean stillValid(Player player) { return true; }
    @Override public void removed(Player player) { super.removed(player); this.access.execute((l, p) -> this.clearContainer(player, this.inputContainer)); }
}
''',
    "src/main/java/com/example/transcendence/mixin/EnchantmentMixin.java": '''package com.example.transcendence.mixin;
import com.example.transcendence.util.TranscendenceLogic;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.enchantment.Enchantment;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(Enchantment.class)
public abstract class EnchantmentMixin {
    @Inject(method = "getFullname", at = @At("RETURN"), cancellable = true)
    private static void modifyTranscendenceName(Holder<Enchantment> enchantment, int level, CallbackInfoReturnable<Component> cir) {
        enchantment.unwrapKey().ifPresent(key -> {
            int maxCap = TranscendenceLogic.getTranscendenceMax(key);
            if (maxCap > 0 && level >= maxCap) {
                cir.setReturnValue(enchantment.value().description().copy().append(Component.literal(" 초월").withStyle(ChatFormatting.RED)));
            }
        });
    }
}
''',
    "src/client/java/com/example/transcendence/client/TranscendenceClient.java": '''package com.example.transcendence.client;
import com.example.transcendence.client.screen.EnhancedEnchantScreen;
import com.example.transcendence.registry.ModScreenHandlers;
import net.fabricmc.api.ClientModInitializer;
import net.minecraft.client.gui.screens.MenuScreens;

public class TranscendenceClient implements ClientModInitializer {
    @Override public void onInitializeClient() { MenuScreens.register(ModScreenHandlers.ENHANCED_ENCHANT_HANDLER, EnhancedEnchantScreen::new); }
}
''',
    "src/client/java/com/example/transcendence/client/screen/EnhancedEnchantScreen.java": '''package com.example.transcendence.client.screen;
import com.example.transcendence.registry.ModItems;
import com.example.transcendence.screen.EnhancedEnchantScreenHandler;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Items;
import java.util.*;

public class EnhancedEnchantScreen extends AbstractContainerScreen<EnhancedEnchantScreenHandler> {
    private static final ResourceLocation TEXTURE = ResourceLocation.withDefaultNamespace("textures/gui/container/enchanting_table.png");
    public EnhancedEnchantScreen(EnhancedEnchantScreenHandler handler, Inventory inventory, Component title) { super(handler, inventory, title); }
    @Override protected void renderBg(GuiGraphics graphics, float partialTick, int mouseX, int mouseY) {
        int x = (this.width - this.imageWidth) / 2;
        int y = (this.height - this.imageHeight) / 2;
        graphics.blit(TEXTURE, x, y, 0, 0, this.imageWidth, this.imageHeight, 256, 256);
        graphics.fill(x + 60, y + 52, x + 168, y + 71, 0xFFC6C6C6);
        for (int i = 0; i < 2; i++) {
            int off = i * 6;
            int type = this.menu.getSyncedValue(off);
            int sx = x + 60;
            int sy = y + 14 + 19 * i;
            if (type == 0) {
                graphics.blit(TEXTURE, sx, sy, 0, 185, 108, 19, 256, 256);
            } else {
                int xp = this.menu.getSyncedValue(off + 2);
                int sh = this.menu.getSyncedValue(off + 3);
                int st = this.menu.getSyncedValue(off + 4);
                boolean tr = this.menu.getSyncedValue(off + 5) == 1;
                boolean ok = this.minecraft.player.getAbilities().instabuild || (this.minecraft.player.experienceLevel >= xp && this.minecraft.player.getInventory().countItem(ModItems.ENHANCEMENT_SHARD) >= sh && this.minecraft.player.getInventory().countItem(Items.NETHER_STAR) >= st);
                boolean hov = mouseX >= sx && mouseX < sx + 108 && mouseY >= sy && mouseY < sy + 19;
                graphics.blit(TEXTURE, sx, sy, 0, !ok ? 185 : (hov ? 204 : 166), 108, 19, 256, 256);
                String name = switch (type) { case 1 -> "효율"; case 2 -> "날카로움"; case 3 -> "보호"; case 4 -> "내구성"; default -> ""; };
                String lbl = tr ? (name + " [초월]") : (name + " " + this.menu.getSyncedValue(off + 1));
                graphics.drawString(this.font, lbl, sx + 6, sy + 5, tr ? 0xFF5555 : (ok ? 0xFFFF80 : 0x685E4A), true);
                String xpS = String.valueOf(xp);
                graphics.drawString(this.font, xpS, sx + 104 - this.font.width(xpS), sy + 9, ok ? 0x80FF20 : 0x407F10, true);
            }
        }
    }
    @Override public boolean mouseClicked(double mouseX, double mouseY, int button) {
        int x = (this.width - this.imageWidth) / 2;
        int y = (this.height - this.imageHeight) / 2;
        for (int i = 0; i < 2; i++) {
            int sx = x + 60;
            int sy = y + 14 + 19 * i;
            if (mouseX >= sx && mouseX < sx + 108 && mouseY >= sy && mouseY < sy + 19 && this.menu.clickMenuButton(this.minecraft.player, i)) {
                this.minecraft.gameMode.handleInventoryButtonClick(this.menu.containerId, i);
                return true;
            }
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }
    @Override public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        super.render(graphics, mouseX, mouseY, partialTick);
        this.renderTooltip(graphics, mouseX, mouseY);
        int x = (this.width - this.imageWidth) / 2;
        int y = (this.height - this.imageHeight) / 2;
        for (int i = 0; i < 2; i++) {
            int off = i * 6;
            int type = this.menu.getSyncedValue(off);
            int sx = x + 60;
            int sy = y + 14 + 19 * i;
            if (type != 0 && mouseX >= sx && mouseX < sx + 108 && mouseY >= sy && mouseY < sy + 19) {
                List<Component> tip = new ArrayList<>();
                tip.add(this.menu.getSyncedValue(off + 5) == 1 ? Component.literal("★ 최종 초월 강화 ★").withStyle(ChatFormatting.RED, ChatFormatting.BOLD) : Component.literal("초과 인챈트 강화").withStyle(ChatFormatting.GOLD));
                tip.add(Component.literal("• 필요 경험치: " + this.menu.getSyncedValue(off + 2) + " 레벨").withStyle(ChatFormatting.GREEN));
                tip.add(Component.literal("• 필요 재료: 강화 조각 " + this.menu.getSyncedValue(off + 3) + "개").withStyle(ChatFormatting.AQUA));
                if (this.menu.getSyncedValue(off + 4) > 0) tip.add(Component.literal("• 추가 재료: 네더의 별 " + this.menu.getSyncedValue(off + 4) + "개").withStyle(ChatFormatting.LIGHT_PURPLE));
                graphics.renderComponentTooltip(this.font, tip, mouseX, mouseY);
            }
        }
    }
}
'''
}

for path, content in files.items():
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

print("All project files generated successfully.")
