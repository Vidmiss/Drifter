# Half-width of the Overworld border, minus a 16-block safety margin
execute in minecraft:overworld store result score #half drifter.v run worldborder get
scoreboard players operation #half drifter.v /= #2 drifter.v
scoreboard players remove #half drifter.v 16
execute if score #half drifter.v matches ..0 run scoreboard players set #half drifter.v 1

# Default: configured centre, configured area (0 = the whole border)
scoreboard players operation #x drifter.v = #cx drifter.cfg
scoreboard players operation #z drifter.v = #cz drifter.cfg
scoreboard players operation #r drifter.v = #radius drifter.cfg
execute if score #r drifter.v matches ..0 run scoreboard players operation #r drifter.v = #half drifter.v

# "Near" mode (not for first joins). After two failed tries it falls back to the world area.
execute if score #mode drifter.cfg matches 1 unless score @s drifter.pending matches 2 if score @s drifter.tries matches ..2 run function drifter:rtp/near

# Never reach past the border (assumes the border is centred on 0 0, as install sets it)
scoreboard players operation #r drifter.v < #half drifter.v
execute if score #r drifter.v matches ..0 run scoreboard players set #r drifter.v 1
scoreboard players operation #lim drifter.v = #half drifter.v
scoreboard players operation #lim drifter.v -= #r drifter.v
scoreboard players operation #x drifter.v < #lim drifter.v
scoreboard players operation #z drifter.v < #lim drifter.v
scoreboard players operation #lim drifter.v *= #-1 drifter.v
scoreboard players operation #x drifter.v > #lim drifter.v
scoreboard players operation #z drifter.v > #lim drifter.v

execute store result storage drifter:tmp spread.x int 1 run scoreboard players get #x drifter.v
execute store result storage drifter:tmp spread.z int 1 run scoreboard players get #z drifter.v
execute store result storage drifter:tmp spread.r int 1 run scoreboard players get #r drifter.v
