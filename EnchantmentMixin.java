package com.example.transcendence.mixin;

import com.example.transcendence.util.TranscendenceLogic;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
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
                MutableComponent baseName = enchantment.value().description().copy();
                MutableComponent transcendenceTag = Component.literal(" 초월").withStyle(ChatFormatting.RED);
                cir.setReturnValue(baseName.append(transcendenceTag));
            }
        });
    }
}
