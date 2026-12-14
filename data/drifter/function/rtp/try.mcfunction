scoreboard players set @s drifter.v 0
function drifter:rtp/spread with storage drifter:tmp spread
execute if score @s drifter.v matches 1 at @s if block ~ ~-1 ~ #drifter:unsafe_landing run scoreboard players set @s drifter.v 2
execute if score @s drifter.v matches 1 at @s if block ~ ~ ~ #drifter:unsafe_landing run scoreboard players set @s drifter.v 2
