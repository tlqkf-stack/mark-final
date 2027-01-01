package com.example.transcendence.registry;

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
    public static final ResourceKey<Block> TABLE_KEY = ResourceKey.create(
            Registries.BLOCK,
            ResourceLocation.fromNamespaceAndPath(TranscendenceMod.MOD_ID, "enhanced_enchanting_table")
    );

    public static final Block ENHANCED_ENCHANTING_TABLE = new EnhancedEnchantingTableBlock(
            BlockBehaviour.Properties.ofFullCopy(Blocks.ENCHANTING_TABLE).setId(TABLE_KEY)
    );

    public static void register() {
        Registry.register(BuiltInRegistries.BLOCK, TABLE_KEY, ENHANCED_ENCHANTING_TABLE);
    }
}
