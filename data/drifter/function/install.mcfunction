# Runs once per world.
# Full-size vanilla border in every dimension. This also undoes packs that shrank it.
execute in minecraft:overworld run worldborder center 0 0
execute in minecraft:overworld run worldborder set 59999968
execute in minecraft:the_nether run worldborder center 0 0
execute in minecraft:the_nether run worldborder set 59999968
execute in minecraft:the_end run worldborder center 0 0
execute in minecraft:the_end run worldborder set 59999968

# Leftovers from the older Border RTP pack
scoreboard objectives remove brtp.deaths
scoreboard objectives remove brtp.ok
scoreboard objectives remove brtp.x
scoreboard objectives remove brtp.z

scoreboard players set #installed drifter.v 1
tellraw @a [{"text":"Drifter ","color":"aqua"},{"text":"is installed. Every death now drops you somewhere random in the world. ","color":"gray"},{"text":"[Settings]","color":"gold","clickEvent":{"action":"run_command","value":"/function drifter:settings"},"hoverEvent":{"action":"show_text","contents":"Operators only"}},{"text":" "},{"text":"[Commands]","color":"gold","clickEvent":{"action":"run_command","value":"/function drifter:help"},"hoverEvent":{"action":"show_text","contents":"Operators only"}}]
