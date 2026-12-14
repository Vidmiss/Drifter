scoreboard players add @s drifter.count 0
scoreboard players add @s drifter.far 0
scoreboard players operation #n drifter.v = @s drifter.count
function drifter:util/fmt
data modify storage drifter:tmp msg.cnt set from storage drifter:tmp out
scoreboard players operation #n drifter.v = @s drifter.far
function drifter:util/fmt
data modify storage drifter:tmp msg.far set from storage drifter:tmp out
function drifter:player/stats with storage drifter:tmp msg
execute unless function drifter:msg/fill_death run return run tellraw @s [{"text":"Drifter ","color":"aqua"},{"text":"You haven't died yet.","color":"gray"}]
function drifter:msg/dist_from_here
execute if score #samedim drifter.v matches 1 run return run function drifter:msg/death_far with storage drifter:tmp msg
execute if score #samedim drifter.v matches 2 run return run function drifter:msg/death_nether with storage drifter:tmp msg
function drifter:msg/death_other with storage drifter:tmp msg
