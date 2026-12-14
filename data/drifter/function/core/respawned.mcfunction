scoreboard players reset @s drifter.died
execute if entity @s[gamemode=spectator] run return 0
execute if entity @s[tag=drifter.exempt] run return 0

# Optional: a working bed, respawn anchor or /spawnpoint keeps you where you respawned
execute if score #beds drifter.cfg matches 1 if data entity @s SpawnX run return run tellraw @s [{"text":"Drifter ","color":"aqua"},{"text":"You respawned at your spawn point, so you stay put this time.","color":"gray"}]

scoreboard players set @s drifter.pending 1
scoreboard players set @s drifter.tries 0
execute if score #shuffle drifter.cfg matches 1 run function drifter:core/shuffle_others
