scoreboard players operation #r drifter.v = #near drifter.cfg
execute if score @s drifter.tries matches 2 run scoreboard players operation #r drifter.v *= #4 drifter.v
execute if score @s drifter.pending matches 1 run return run function drifter:rtp/center_death
function drifter:rtp/center_here
