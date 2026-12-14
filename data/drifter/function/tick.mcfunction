scoreboard players enable @a drifter
execute as @a[scores={drifter=1..}] at @s run function drifter:player/menu

# @e never matches dead players, so these only fire once someone is alive again
execute as @e[type=minecraft:player,tag=!drifter.seen] at @s run function drifter:core/first_seen
execute as @e[type=minecraft:player,scores={drifter.died=1..}] at @s run function drifter:core/respawned
# At most 2 teleports per tick, so chaos mode on a full server doesn't freeze it
execute as @e[type=minecraft:player,scores={drifter.pending=1..},limit=2,sort=arbitrary] at @s run function drifter:rtp/attempt
