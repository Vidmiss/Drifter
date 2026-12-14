# #samedim = 1 when the death point is in the player's current dimension; msg.dist = rough distance
data modify storage drifter:tmp here set from entity @s Dimension
execute store success score #samedim drifter.v run data modify storage drifter:tmp here set from storage drifter:tmp d.dimension
execute store success score #samedim drifter.v if score #samedim drifter.v matches 0
execute store result score #ax drifter.v run data get entity @s Pos[0]
execute store result score #az drifter.v run data get entity @s Pos[2]
execute store result score #bx drifter.v run data get storage drifter:tmp d.pos[0]
execute store result score #bz drifter.v run data get storage drifter:tmp d.pos[2]
function drifter:util/distance
scoreboard players operation #n drifter.v = #dist drifter.v
function drifter:util/fmt
data modify storage drifter:tmp msg.dist set from storage drifter:tmp out
# A Nether death seen from the Overworld: compare in Overworld coordinates (x8)
execute if score #samedim drifter.v matches 0 if data entity @s {Dimension:"minecraft:overworld"} if data storage drifter:tmp d{dimension:"minecraft:the_nether"} run function drifter:msg/dist_nether
