# Around the last death point. Nether deaths are scaled x8 to Overworld coordinates.
# End and modded-dimension deaths keep the configured centre.
execute unless data entity @s LastDeathLocation run return 0
data modify storage drifter:tmp d set from entity @s LastDeathLocation
execute unless data storage drifter:tmp d{dimension:"minecraft:overworld"} unless data storage drifter:tmp d{dimension:"minecraft:the_nether"} run return 0
execute store result score #x drifter.v run data get storage drifter:tmp d.pos[0]
execute store result score #z drifter.v run data get storage drifter:tmp d.pos[2]
execute if data storage drifter:tmp d{dimension:"minecraft:the_nether"} run function drifter:rtp/scale_nether
