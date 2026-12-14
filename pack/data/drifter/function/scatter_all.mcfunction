execute as @e[type=minecraft:player,tag=!drifter.exempt,gamemode=!spectator] run scoreboard players set @s drifter.tries 0
execute as @e[type=minecraft:player,tag=!drifter.exempt,gamemode=!spectator] run scoreboard players set @s drifter.pending 4
tellraw @a [{"text":"Drifter ","color":"aqua"},{"text":"Everyone is being scattered!","color":"gold"}]
