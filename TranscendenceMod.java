package com.example.transcendence;

import com.example.transcendence.registry.ModBlocks;
import com.example.transcendence.registry.ModItems;
import com.example.transcendence.registry.ModScreenHandlers;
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
                LootPool.Builder guaranteedShardPool = LootPool.lootPool()
                        .setRolls(ConstantValue.exactly(1))
                        .add(LootItem.lootTableItem(ModItems.ENHANCEMENT_SHARD));

                LootPool.Builder bonusShardPool = LootPool.lootPool()
                        .setRolls(ConstantValue.exactly(1))
                        .when(LootItemRandomChanceCondition.randomChance(0.35f))
                        .add(LootItem.lootTableItem(ModItems.ENHANCEMENT_SHARD));

                LootPool.Builder templatePool = LootPool.lootPool()
                        .setRolls(ConstantValue.exactly(1))
                        .when(LootItemRandomChanceCondition.randomChance(0.15f))
                        .add(LootItem.lootTableItem(ModItems.ENHANCEMENT_TEMPLATE));

                tableBuilder.withPool(guaranteedShardPool);
                tableBuilder.withPool(bonusShardPool);
                tableBuilder.withPool(templatePool);
            }
        });
    }
}
