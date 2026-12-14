# Doubles the landing radius; past the border it becomes the whole border again
execute if score #radius drifter.cfg matches 0 run return run tellraw @s [{"text":"Drifter ","color":"aqua"},{"text":"The landing area is already the whole world border.","color":"gray"}]
scoreboard players operation #t drifter.v = #radius drifter.cfg
scoreboard players operation #t drifter.v *= #2 drifter.v
function drifter:radius/apply
