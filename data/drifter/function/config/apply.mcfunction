# Called by the settings dialog's Save button. radius -1 means "keep the current custom size".
execute store result score #oldr drifter.v run data get storage drifter:config radius
$data merge storage drifter:config {mode:$(mode),radius:$(radius),near:$(near),protect:$(protect),join:$(join),beds:$(beds),shuffle:$(shuffle),coords:$(coords)}
function drifter:config/sync
execute if data storage drifter:config {radius:-1} store result storage drifter:config radius int 1 run scoreboard players get #oldr drifter.v
function drifter:config/sync
tellraw @s [{"text":"Drifter ","color":"aqua"},{"text":"settings saved.","color":"gray"}]
function drifter:status
