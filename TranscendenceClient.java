package com.example.transcendence.client;

import com.example.transcendence.client.screen.EnhancedEnchantScreen;
import com.example.transcendence.registry.ModScreenHandlers;
import net.fabricmc.api.ClientModInitializer;
import net.minecraft.client.gui.screens.MenuScreens;

public class TranscendenceClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        MenuScreens.register(ModScreenHandlers.ENHANCED_ENCHANT_HANDLER, EnhancedEnchantScreen::new);
    }
}
