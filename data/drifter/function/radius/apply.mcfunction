# Saves #t as the landing radius. Anything as big as the border becomes "whole border" (0).
execute in minecraft:overworld store result score #half drifter.v run worldborder get
scoreboard players operation #half drifter.v /= #2 drifter.v
scoreboard players remove #half drifter.v 16
execute if score #t drifter.v >= #half drifter.v run scoreboard players set #t drifter.v 0
execute store result storage drifter:config radius int 1 run scoreboard players get #t drifter.v
function drifter:config/sync
function drifter:status/build
function drifter:radius/tell with storage drifter:tmp st
