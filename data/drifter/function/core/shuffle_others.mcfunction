tag @s add drifter.self
execute as @e[type=minecraft:player,tag=!drifter.self,tag=!drifter.exempt,gamemode=!spectator] unless score @s drifter.pending matches 1.. run scoreboard players set @s drifter.pending 4
tag @s remove drifter.self
tellraw @a [{"text":"Drifter ","color":"aqua"},{"selector":"@s","color":"white"},{"text":" died, so everyone drifts!","color":"gold"}]
