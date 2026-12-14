# #t = current landing radius in blocks, with "whole border" turned into the border's half-width
scoreboard players operation #t drifter.v = #radius drifter.cfg
execute in minecraft:overworld store result score #half drifter.v run worldborder get
scoreboard players operation #half drifter.v /= #2 drifter.v
scoreboard players remove #half drifter.v 16
execute if score #t drifter.v matches 0 run scoreboard players operation #t drifter.v = #half drifter.v
