execute if score @s drifter matches 1 run function drifter:player/info
execute if score @s drifter matches 2 run function drifter:player/rules
execute if score @s drifter matches 3 run dialog show @s drifter:player
scoreboard players set @s drifter 0
