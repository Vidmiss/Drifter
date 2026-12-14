execute unless entity @s[type=minecraft:player] run return fail
execute unless dimension minecraft:overworld run return run tellraw @s [{"text":"Drifter ","color":"aqua"},{"text":"Stand in the Overworld to set the centre.","color":"red"}]
execute store result storage drifter:config cx int 1 run data get entity @s Pos[0]
execute store result storage drifter:config cz int 1 run data get entity @s Pos[2]
function drifter:config/sync
function drifter:status/build
function drifter:config/center_msg with storage drifter:tmp st
