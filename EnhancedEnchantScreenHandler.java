package com.example.transcendence.screen;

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
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.inventory.DataSlot;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.Enchantments;

public class EnhancedEnchantScreenHandler extends AbstractContainerMenu {
    private final Container inputContainer = new SimpleContainer(1) {
        @Override
        public void setChanged() {
            super.setChanged();
            EnhancedEnchantScreenHandler.this.slotsChanged(this);
        }
    };
    private final ContainerLevelAccess access;
    public UpgradeCost slot1Cost = UpgradeCost.invalid();
    public UpgradeCost slot2Cost = UpgradeCost.invalid();

    // Client-synced fields: [0]=type(0:none,1:eff,2:sharp,3:prot), [1]=nextLvl, [2]=xp, [3]=shards, [4]=stars, [5]=isTrans
    // [6]=type2(0:none,4:unbreaking), [7]=nextLvl2, [8]=xp2, [9]=shards2, [10]=stars2, [11]=isTrans2
    private final int[] syncedData = new int[12];

    public EnhancedEnchantScreenHandler(int syncId, Inventory playerInventory) {
        this(syncId, playerInventory, ContainerLevelAccess.NULL);
    }

    public EnhancedEnchantScreenHandler(int syncId, Inventory playerInventory, ContainerLevelAccess access) {
        super(ModScreenHandlers.ENHANCED_ENCHANT_HANDLER, syncId);
        this.access = access;

        this.addSlot(new Slot(this.inputContainer, 0, 15, 47) {
            @Override
            public int getMaxStackSize() {
                return 1;
            }
        });

        for (int row = 0; row < 3; ++row) {
            for (int col = 0; col < 9; ++col) {
                this.addSlot(new Slot(playerInventory, col + row * 9 + 9, 8 + col * 18, 84 + row * 18));
            }
        }
        for (int col = 0; col < 9; ++col) {
            this.addSlot(new Slot(playerInventory, col, 8 + col * 18, 142));
        }

        for (int i = 0; i < 12; i++) {
            final int idx = i;
            this.addDataSlot(new DataSlot() {
                @Override
                public int get() {
                    return syncedData[idx];
                }

                @Override
                public void set(int value) {
                    syncedData[idx] = value;
                }
            });
        }
    }

    public int getSyncedValue(int idx) {
        return syncedData[idx];
    }

    private int encodeEnchant(ResourceKey<Enchantment> key) {
        if (key == Enchantments.EFFICIENCY) return 1;
        if (key == Enchantments.SHARPNESS) return 2;
        if (key == Enchantments.PROTECTION) return 3;
        if (key == Enchantments.UNBREAKING) return 4;
        return 0;
    }

    private void updateSyncedData() {
        if (slot1Cost.valid()) {
            syncedData[0] = encodeEnchant(slot1Cost.targetEnchant());
            syncedData[1] = slot1Cost.nextLevel();
            syncedData[2] = slot1Cost.xpLevels();
            syncedData[3] = slot1Cost.shardCount();
            syncedData[4] = slot1Cost.netherStarCount();
            syncedData[5] = slot1Cost.isTranscendence() ? 1 : 0;
        } else {
            for (int i = 0; i < 6; i++) syncedData[i] = 0;
        }

        if (slot2Cost.valid()) {
            syncedData[6] = encodeEnchant(slot2Cost.targetEnchant());
            syncedData[7] = slot2Cost.nextLevel();
            syncedData[8] = slot2Cost.xpLevels();
            syncedData[9] = slot2Cost.shardCount();
            syncedData[10] = slot2Cost.netherStarCount();
            syncedData[11] = slot2Cost.isTranscendence() ? 1 : 0;
        } else {
            for (int i = 6; i < 12; i++) syncedData[i] = 0;
        }
    }

    @Override
    public void slotsChanged(Container container) {
        if (container == this.inputContainer) {
            ItemStack stack = container.getItem(0);
            this.access.execute((level, pos) -> {
                ResourceKey<Enchantment> primary = TranscendenceLogic.getPrimaryEnchantment(stack, level);
                ResourceKey<Enchantment> secondary = TranscendenceLogic.getSecondaryEnchantment(stack, level);
                this.slot1Cost = TranscendenceLogic.calculateCost(stack, primary, level);
                this.slot2Cost = TranscendenceLogic.calculateCost(stack, secondary, level);
                updateSyncedData();
                broadcastChanges();
            });
        }
    }

    @Override
    public boolean clickMenuButton(Player player, int id) {
        UpgradeCost target = (id == 0) ? this.slot1Cost : (id == 1) ? this.slot2Cost : UpgradeCost.invalid();
        ItemStack stack = this.inputContainer.getItem(0);

        if (!target.valid() || stack.isEmpty()) return false;

        boolean isCreative = player.getAbilities().instabuild;
        if (!isCreative) {
            if (player.experienceLevel < target.xpLevels()) return false;
            if (!TranscendenceLogic.hasEnoughMaterials(player.getInventory(), target)) return false;
        }

        this.access.execute((level, pos) -> {
            if (!isCreative) {
                player.giveExperienceLevels(-target.xpLevels());
                TranscendenceLogic.consumeMaterials(player.getInventory(), target);
            }

            var registry = level.registryAccess().lookupOrThrow(Registries.ENCHANTMENT);
            var holder = registry.getOrThrow(target.targetEnchant());
            stack.enchant(holder, target.nextLevel());

            this.inputContainer.setChanged();
            level.playSound(null, pos, SoundEvents.ENCHANTMENT_TABLE_USE, SoundSource.BLOCKS, 1.0F, 1.0F);
        });
        return true;
    }

    @Override
    public ItemStack quickMoveStack(Player player, int index) {
        ItemStack itemstack = ItemStack.EMPTY;
        Slot slot = this.slots.get(index);
        if (slot != null && slot.hasItem()) {
            ItemStack raw = slot.getItem();
            itemstack = raw.copy();
            if (index == 0) {
                if (!this.moveItemStackTo(raw, 1, 37, true)) return ItemStack.EMPTY;
            } else if (!this.slots.get(0).hasItem()) {
                if (!this.moveItemStackTo(raw, 0, 1, false)) return ItemStack.EMPTY;
            } else {
                return ItemStack.EMPTY;
            }
            if (raw.isEmpty()) slot.setByPlayer(ItemStack.EMPTY);
            else slot.setChanged();
        }
        return itemstack;
    }

    @Override
    public boolean stillValid(Player player) {
        return true;
    }

    @Override
    public void removed(Player player) {
        super.removed(player);
        this.access.execute((level, pos) -> this.clearContainer(player, this.inputContainer));
    }
}
