# After a death teleport: where you died and roughly how far that is
execute unless function drifter:msg/fill_death run return 0
function drifter:msg/dist_from_here
execute if score #samedim drifter.v matches 1.. run scoreboard players operation @s drifter.far > #dist drifter.v
execute if score #samedim drifter.v matches 1 run return run function drifter:msg/death_far with storage drifter:tmp msg
execute if score #samedim drifter.v matches 2 run return run function drifter:msg/death_nether with storage drifter:tmp msg
function drifter:msg/death_other with storage drifter:tmp msg
