package com.example.transcendence.util;

import com.example.transcendence.registry.ModItems;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraft.world.level.Level;

public class TranscendenceLogic {

    public record UpgradeCost(
            boolean valid,
            ResourceKey<Enchantment> targetEnchant,
            int currentLevel,
            int nextLevel,
            int xpLevels,
            int shardCount,
            int netherStarCount,
            boolean isTranscendence
    ) {
        public static UpgradeCost invalid() {
            return new UpgradeCost(false, null, 0, 0, 0, 0, 0, false);
        }
    }

    public static ResourceKey<Enchantment> getPrimaryEnchantment(ItemStack stack, Level level) {
        if (stack.isEmpty()) return null;
        var registry = level.registryAccess().lookupOrThrow(Registries.ENCHANTMENT);

        Holder<Enchantment> efficiency = registry.getOrThrow(Enchantments.EFFICIENCY);
        if (stack.supportsEnchantment(efficiency)) {
            return Enchantments.EFFICIENCY;
        }

        Holder<Enchantment> sharpness = registry.getOrThrow(Enchantments.SHARPNESS);
        if (stack.supportsEnchantment(sharpness)) {
            return Enchantments.SHARPNESS;
        }

        Holder<Enchantment> protection = registry.getOrThrow(Enchantments.PROTECTION);
        if (stack.supportsEnchantment(protection)) {
            return Enchantments.PROTECTION;
        }

        return null;
    }

    public static ResourceKey<Enchantment> getSecondaryEnchantment(ItemStack stack, Level level) {
        if (stack.isEmpty()) return null;
        var registry = level.registryAccess().lookupOrThrow(Registries.ENCHANTMENT);
        Holder<Enchantment> unbreaking = registry.getOrThrow(Enchantments.UNBREAKING);
        return stack.supportsEnchantment(unbreaking) ? Enchantments.UNBREAKING : null;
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

        var registry = level.registryAccess().lookupOrThrow(Registries.ENCHANTMENT);
        Holder<Enchantment> holder = registry.getOrThrow(key);
        int current = stack.getEnchantments().getLevel(holder);

        int vanillaMax = getVanillaMax(key);
        int maxCap = getTranscendenceMax(key);

        if (current < vanillaMax || current >= maxCap) {
            return UpgradeCost.invalid();
        }

        int next = current + 1;
        int stepIndex = next - vanillaMax;
        int totalSteps = maxCap - vanillaMax;
        boolean isFinal = (next == maxCap);

        int xpCost;
        int shards;
        int stars = isFinal ? 1 : 0;

        if (isFinal) {
            xpCost = 42;
            shards = (totalSteps - 1) + 2;
        } else if (next == maxCap - 1) {
            xpCost = 35;
            shards = stepIndex;
        } else {
            xpCost = Math.min(34, 30 + stepIndex);
            shards = stepIndex;
        }

        return new UpgradeCost(true, key, current, next, xpCost, shards, stars, isFinal);
    }

    public static boolean hasEnoughMaterials(Inventory inv, UpgradeCost cost) {
        int shardCount = inv.countItem(ModItems.ENHANCEMENT_SHARD);
        int starCount = inv.countItem(Items.NETHER_STAR);
        return shardCount >= cost.shardCount() && starCount >= cost.netherStarCount();
    }

    public static void consumeMaterials(Inventory inv, UpgradeCost cost) {
        removeItems(inv, ModItems.ENHANCEMENT_SHARD, cost.shardCount());
        if (cost.netherStarCount() > 0) {
            removeItems(inv, Items.NETHER_STAR, cost.netherStarCount());
        }
    }

    private static void removeItems(Inventory inv, Item item, int amount) {
        int remaining = amount;
        for (int i = 0; i < inv.getContainerSize(); i++) {
            ItemStack s = inv.getItem(i);
            if (s.is(item)) {
                int take = Math.min(remaining, s.getCount());
                s.shrink(take);
                remaining -= take;
                if (remaining <= 0) break;
            }
        }
    }
}
