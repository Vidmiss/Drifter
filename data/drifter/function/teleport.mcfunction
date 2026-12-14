# Usage: /execute as <player> run function drifter:teleport
execute unless entity @s[type=minecraft:player] run return fail
scoreboard players set @s drifter.pending 3
scoreboard players set @s drifter.tries 0
