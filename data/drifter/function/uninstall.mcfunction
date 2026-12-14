# Removes every trace of Drifter. Disable the pack right after: /datapack disable <name>
scoreboard objectives remove drifter.died
scoreboard objectives remove drifter.pending
scoreboard objectives remove drifter.tries
scoreboard objectives remove drifter.count
scoreboard objectives remove drifter.far
scoreboard objectives remove drifter.v
scoreboard objectives remove drifter.cfg
scoreboard objectives remove drifter
data remove storage drifter:config mode
data remove storage drifter:config radius
data remove storage drifter:config near
data remove storage drifter:config protect
data remove storage drifter:config join
data remove storage drifter:config beds
data remove storage drifter:config shuffle
data remove storage drifter:config coords
data remove storage drifter:config cx
data remove storage drifter:config cz
data remove storage drifter:ui settings
data remove storage drifter:tmp spread
data remove storage drifter:tmp msg
data remove storage drifter:tmp st
data remove storage drifter:tmp d
data remove storage drifter:tmp here
tag @a remove drifter.seen
tellraw @s [{"text":"Drifter ","color":"aqua"},{"text":"removed. Now disable the pack: ","color":"gray"},{"text":"[/datapack list]","color":"white","clickEvent":{"action":"suggest_command","value":"/datapack list"}}]
