package com.example.transcendence.client.screen;

import com.example.transcendence.registry.ModItems;
import com.example.transcendence.screen.EnhancedEnchantScreenHandler;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Items;

import java.util.ArrayList;
import java.util.List;

public class EnhancedEnchantScreen extends AbstractContainerScreen<EnhancedEnchantScreenHandler> {
    private static final ResourceLocation TEXTURE = ResourceLocation.withDefaultNamespace("textures/gui/container/enchanting_table.png");

    public EnhancedEnchantScreen(EnhancedEnchantScreenHandler handler, Inventory inventory, Component title) {
        super(handler, inventory, title);
    }

    @Override
    protected void renderBg(GuiGraphics graphics, float partialTick, int mouseX, int mouseY) {
        int x = (this.width - this.imageWidth) / 2;
        int y = (this.height - this.imageHeight) / 2;
        graphics.blit(TEXTURE, x, y, 0, 0, this.imageWidth, this.imageHeight, 256, 256);

        // Hide 3rd enchantment slot visually
        graphics.fill(x + 60, y + 14 + 38, x + 60 + 108, y + 14 + 57, 0xFFC6C6C6);

        for (int i = 0; i < 2; i++) {
            int offset = i * 6;
            int type = this.menu.getSyncedValue(offset);
            int slotX = x + 60;
            int slotY = y + 14 + 19 * i;

            if (type == 0) {
                graphics.blit(TEXTURE, slotX, slotY, 0, 185, 108, 19, 256, 256);
            } else {
                int xpReq = this.menu.getSyncedValue(offset + 2);
                int shardsReq = this.menu.getSyncedValue(offset + 3);
                int starsReq = this.menu.getSyncedValue(offset + 4);
                boolean isTrans = this.menu.getSyncedValue(offset + 5) == 1;

                boolean canAfford = this.minecraft.player.getAbilities().instabuild ||
                        (this.minecraft.player.experienceLevel >= xpReq &&
                         this.minecraft.player.getInventory().countItem(ModItems.ENHANCEMENT_SHARD) >= shardsReq &&
                         this.minecraft.player.getInventory().countItem(Items.NETHER_STAR) >= starsReq);

                boolean hovered = mouseX >= slotX && mouseX < slotX + 108 && mouseY >= slotY && mouseY < slotY + 19;

                if (!canAfford) {
                    graphics.blit(TEXTURE, slotX, slotY, 0, 185, 108, 19, 256, 256);
                } else if (hovered) {
                    graphics.blit(TEXTURE, slotX, slotY, 0, 204, 108, 19, 256, 256);
                } else {
                    graphics.blit(TEXTURE, slotX, slotY, 0, 166, 108, 19, 256, 256);
                }

                String name = switch (type) {
                    case 1 -> "효율";
                    case 2 -> "날카로움";
                    case 3 -> "보호";
                    case 4 -> "내구성";
                    default -> "";
                };
                int nextLvl = this.menu.getSyncedValue(offset + 1);
                String label = isTrans ? (name + " [초월]") : (name + " " + nextLvl);
                int color = isTrans ? 0xFF5555 : (canAfford ? 0xFFFF80 : 0x685E4A);

                graphics.drawString(this.font, label, slotX + 6, slotY + 5, color, true);
                String xpStr = String.valueOf(xpReq);
                graphics.drawString(this.font, xpStr, slotX + 104 - this.font.width(xpStr), slotY + 9, canAfford ? 0x80FF20 : 0x407F10, true);
            }
        }
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        int x = (this.width - this.imageWidth) / 2;
        int y = (this.height - this.imageHeight) / 2;

        for (int i = 0; i < 2; i++) {
            int slotX = x + 60;
            int slotY = y + 14 + 19 * i;
            if (mouseX >= slotX && mouseX < slotX + 108 && mouseY >= slotY && mouseY < slotY + 19) {
                if (this.menu.clickMenuButton(this.minecraft.player, i)) {
                    this.minecraft.gameMode.handleInventoryButtonClick(this.menu.containerId, i);
                    return true;
                }
            }
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        super.render(graphics, mouseX, mouseY, partialTick);
        this.renderTooltip(graphics, mouseX, mouseY);

        int x = (this.width - this.imageWidth) / 2;
        int y = (this.height - this.imageHeight) / 2;

        for (int i = 0; i < 2; i++) {
            int offset = i * 6;
            int type = this.menu.getSyncedValue(offset);
            int slotX = x + 60;
            int slotY = y + 14 + 19 * i;

            if (type != 0 && mouseX >= slotX && mouseX < slotX + 108 && mouseY >= slotY && mouseY < slotY + 19) {
                int xpReq = this.menu.getSyncedValue(offset + 2);
                int shardsReq = this.menu.getSyncedValue(offset + 3);
                int starsReq = this.menu.getSyncedValue(offset + 4);
                boolean isTrans = this.menu.getSyncedValue(offset + 5) == 1;

                List<Component> tooltip = new ArrayList<>();
                if (isTrans) {
                    tooltip.add(Component.literal("★ 최종 초월 강화 ★").withStyle(ChatFormatting.RED, ChatFormatting.BOLD));
                } else {
                    tooltip.add(Component.literal("초과 인챈트 강화").withStyle(ChatFormatting.GOLD));
                }
                tooltip.add(Component.literal("• 필요 경험치: " + xpReq + " 레벨").withStyle(ChatFormatting.GREEN));
                tooltip.add(Component.literal("• 필요 재료: 강화 조각 " + shardsReq + "개").withStyle(ChatFormatting.AQUA));
                if (starsReq > 0) {
                    tooltip.add(Component.literal("• 추가 재료: 네더의 별 " + starsReq + "개").withStyle(ChatFormatting.LIGHT_PURPLE));
                }
                graphics.renderComponentTooltip(this.font, tooltip, mouseX, mouseY);
            }
        }
    }
}
