tag @s add drifter.seen
execute if score #join drifter.cfg matches 0 run return 0
execute if entity @s[tag=drifter.exempt] run return 0
execute if entity @s[gamemode=spectator] run return 0

# Only brand-new players: never died, no levels, nothing in their inventory.
# This keeps people who were already playing where they are when the pack is added.
execute if data entity @s LastDeathLocation run return 0
execute unless entity @s[level=0] run return 0
execute if data entity @s Inventory[0] run return 0
scoreboard players set @s drifter.pending 2
