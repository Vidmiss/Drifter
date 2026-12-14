# /function drifter:radius/set {blocks:5000}   (0 = the whole world border)
$scoreboard players set #t drifter.v $(blocks)
execute if score #t drifter.v matches ..-1 run scoreboard players set #t drifter.v 0
execute if score #t drifter.v matches 1..15 run scoreboard players set #t drifter.v 16
function drifter:radius/apply
