# Around where the player stands now (admin teleports and chaos shuffles)
execute unless dimension minecraft:overworld unless dimension minecraft:the_nether run return 0
execute store result score #x drifter.v run data get entity @s Pos[0]
execute store result score #z drifter.v run data get entity @s Pos[2]
execute if dimension minecraft:the_nether run function drifter:rtp/scale_nether
