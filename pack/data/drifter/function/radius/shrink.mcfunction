# Halves the landing radius (the whole border counts as its half-width)
function drifter:radius/current
scoreboard players operation #t drifter.v /= #2 drifter.v
execute if score #t drifter.v matches ..15 run scoreboard players set #t drifter.v 16
function drifter:radius/apply
