scoreboard objectives add drifter.died deathCount
scoreboard objectives add drifter.pending dummy
scoreboard objectives add drifter.tries dummy
scoreboard objectives add drifter.count dummy "Drifts"
scoreboard objectives add drifter.far dummy "Longest drift"
scoreboard objectives add drifter.v dummy
scoreboard objectives add drifter.cfg dummy
scoreboard objectives add drifter trigger

scoreboard players set #-1 drifter.v -1
scoreboard players set #2 drifter.v 2
scoreboard players set #4 drifter.v 4
scoreboard players set #8 drifter.v 8
scoreboard players set #10 drifter.v 10
scoreboard players set #24 drifter.v 24
scoreboard players set #25 drifter.v 25
scoreboard players set #60 drifter.v 60
scoreboard players set #1000 drifter.v 1000
scoreboard players set #1000000 drifter.v 1000000

execute unless data storage drifter:config mode run function drifter:config/defaults
function drifter:config/sync
function drifter:ui/build
execute unless score #installed drifter.v matches 1 run function drifter:install
