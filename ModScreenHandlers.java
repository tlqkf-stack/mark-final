package com.example.transcendence.registry;

import com.example.transcendence.TranscendenceMod;
import com.example.transcendence.screen.EnhancedEnchantScreenHandler;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.MenuType;

public class ModScreenHandlers {
    public static final MenuType<EnhancedEnchantScreenHandler> ENHANCED_ENCHANT_HANDLER =
            new MenuType<>(EnhancedEnchantScreenHandler::new, FeatureFlags.VANILLA_SET);

    public static void register() {
        Registry.register(
                BuiltInRegistries.MENU,
                ResourceLocation.fromNamespaceAndPath(TranscendenceMod.MOD_ID, "enhanced_enchant"),
                ENHANCED_ENCHANT_HANDLER
        );
    }
}
