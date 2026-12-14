# Copies LastDeathLocation into drifter:tmp msg.dx/dy/dz/dim. Fails if there is none.
execute unless data entity @s LastDeathLocation run return fail
data modify storage drifter:tmp d set from entity @s LastDeathLocation
execute store result storage drifter:tmp msg.dx int 1 run data get storage drifter:tmp d.pos[0]
execute store result storage drifter:tmp msg.dy int 1 run data get storage drifter:tmp d.pos[1]
execute store result storage drifter:tmp msg.dz int 1 run data get storage drifter:tmp d.pos[2]
data modify storage drifter:tmp msg.dim set from storage drifter:tmp d.dimension
execute store result score #n drifter.v run data get storage drifter:tmp d.pos[0]
function drifter:util/fmt
data modify storage drifter:tmp msg.fdx set from storage drifter:tmp out
execute store result score #n drifter.v run data get storage drifter:tmp d.pos[1]
function drifter:util/fmt
data modify storage drifter:tmp msg.fdy set from storage drifter:tmp out
execute store result score #n drifter.v run data get storage drifter:tmp d.pos[2]
function drifter:util/fmt
data modify storage drifter:tmp msg.fdz set from storage drifter:tmp out
execute if data storage drifter:tmp d{dimension:"minecraft:overworld"} run data modify storage drifter:tmp msg.dim set value "the Overworld"
execute if data storage drifter:tmp d{dimension:"minecraft:the_nether"} run data modify storage drifter:tmp msg.dim set value "the Nether"
execute if data storage drifter:tmp d{dimension:"minecraft:the_end"} run data modify storage drifter:tmp msg.dim set value "the End"
return 1
