scoreboard players operation #bx drifter.v *= #8 drifter.v
scoreboard players operation #bz drifter.v *= #8 drifter.v
function drifter:util/distance
scoreboard players operation #n drifter.v = #dist drifter.v
function drifter:util/fmt
data modify storage drifter:tmp msg.dist set from storage drifter:tmp out
scoreboard players set #samedim drifter.v 2
