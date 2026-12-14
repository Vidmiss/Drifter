scoreboard players operation #reason drifter.v = @s drifter.pending
scoreboard players reset @s drifter.pending
scoreboard players reset @s drifter.tries
scoreboard players add @s drifter.count 1

execute store result storage drifter:tmp msg.x int 1 run data get entity @s Pos[0]
execute store result storage drifter:tmp msg.y int 1 run data get entity @s Pos[1]
execute store result storage drifter:tmp msg.z int 1 run data get entity @s Pos[2]
execute store result storage drifter:tmp msg.t int 1 run scoreboard players get #protect drifter.cfg
execute store result score #n drifter.v run data get entity @s Pos[0]
function drifter:util/fmt
data modify storage drifter:tmp msg.fx set from storage drifter:tmp out
execute store result score #n drifter.v run data get entity @s Pos[1]
function drifter:util/fmt
data modify storage drifter:tmp msg.fy set from storage drifter:tmp out
execute store result score #n drifter.v run data get entity @s Pos[2]
function drifter:util/fmt
data modify storage drifter:tmp msg.fz set from storage drifter:tmp out
data modify storage drifter:tmp msg.title set value "Somewhere new"
execute if score #reason drifter.v matches 2 run data modify storage drifter:tmp msg.title set value "Welcome, wanderer"
execute if score #reason drifter.v matches 3.. run data modify storage drifter:tmp msg.title set value "Scattered"

execute if score #protect drifter.cfg matches 1.. run function drifter:rtp/protect with storage drifter:tmp msg
execute at @s run playsound minecraft:entity.enderman.teleport player @a ~ ~ ~ 1 1
execute at @s run particle minecraft:reverse_portal ~ ~1 ~ 0.3 0.6 0.3 0.05 80
function drifter:msg/landed with storage drifter:tmp msg
execute if score #reason drifter.v matches 1 if score #coords drifter.cfg matches 1 run function drifter:msg/death_point
execute if score #reason drifter.v matches 2 run tellraw @s [{text:"Drifter ",color:"aqua"},{text:"Welcome! On this server every death drops you somewhere random, so keep your death point in mind. Press your Quick Actions key or type ",color:"gray"},{text:"/trigger drifter",color:"white",click_event:{action:"suggest_command",command:"/trigger drifter"}},{text:" to find it again.",color:"gray"}]
