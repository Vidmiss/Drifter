# Rough 2D distance between (#ax,#az) and (#bx,#bz), within about 4%.
# Uses 0.96*max + 0.4*min so it never overflows, even across the whole 60-million-block world.
scoreboard players operation #dx drifter.v = #ax drifter.v
scoreboard players operation #dx drifter.v -= #bx drifter.v
scoreboard players operation #dz drifter.v = #az drifter.v
scoreboard players operation #dz drifter.v -= #bz drifter.v
execute if score #dx drifter.v matches ..-1 run scoreboard players operation #dx drifter.v *= #-1 drifter.v
execute if score #dz drifter.v matches ..-1 run scoreboard players operation #dz drifter.v *= #-1 drifter.v
scoreboard players operation #hi drifter.v = #dx drifter.v
scoreboard players operation #hi drifter.v > #dz drifter.v
scoreboard players operation #lo drifter.v = #dx drifter.v
scoreboard players operation #lo drifter.v < #dz drifter.v
scoreboard players operation #hi drifter.v *= #24 drifter.v
scoreboard players operation #lo drifter.v *= #10 drifter.v
scoreboard players operation #hi drifter.v += #lo drifter.v
scoreboard players operation #hi drifter.v /= #25 drifter.v
scoreboard players operation #dist drifter.v = #hi drifter.v
