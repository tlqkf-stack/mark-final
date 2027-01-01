package com.example.transcendence.registry;

import com.example.transcendence.TranscendenceMod;
import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;

public class ModItems {
    public static final ResourceKey<Item> SHARD_KEY = ResourceKey.create(
            Registries.ITEM,
            ResourceLocation.fromNamespaceAndPath(TranscendenceMod.MOD_ID, "enhancement_shard")
    );
    public static final ResourceKey<Item> TEMPLATE_KEY = ResourceKey.create(
            Registries.ITEM,
            ResourceLocation.fromNamespaceAndPath(TranscendenceMod.MOD_ID, "enhancement_template")
    );
    public static final ResourceKey<Item> TABLE_ITEM_KEY = ResourceKey.create(
            Registries.ITEM,
            ResourceLocation.fromNamespaceAndPath(TranscendenceMod.MOD_ID, "enhanced_enchanting_table")
    );

    public static final Item ENHANCEMENT_SHARD = new Item(new Item.Properties()
            .setId(SHARD_KEY)
            .rarity(Rarity.EPIC)
            .component(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, true));

    public static final Item ENHANCEMENT_TEMPLATE = new Item(new Item.Properties()
            .setId(TEMPLATE_KEY)
            .rarity(Rarity.RARE));

    public static final Item ENHANCED_ENCHANTING_TABLE_ITEM = new BlockItem(ModBlocks.ENHANCED_ENCHANTING_TABLE, new Item.Properties()
            .setId(TABLE_ITEM_KEY)
            .rarity(Rarity.EPIC));

    public static void register() {
        Registry.register(BuiltInRegistries.ITEM, SHARD_KEY, ENHANCEMENT_SHARD);
        Registry.register(BuiltInRegistries.ITEM, TEMPLATE_KEY, ENHANCEMENT_TEMPLATE);
        Registry.register(BuiltInRegistries.ITEM, TABLE_ITEM_KEY, ENHANCED_ENCHANTING_TABLE_ITEM);

        ItemGroupEvents.modifyEntriesEvent(CreativeModeTabs.FUNCTIONAL_BLOCKS).register(entries -> {
            entries.accept(ENHANCED_ENCHANTING_TABLE_ITEM);
        });
        ItemGroupEvents.modifyEntriesEvent(CreativeModeTabs.INGREDIENTS).register(entries -> {
            entries.accept(ENHANCEMENT_SHARD);
            entries.accept(ENHANCEMENT_TEMPLATE);
        });
    }
}
