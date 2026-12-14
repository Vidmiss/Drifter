function drifter:status/build
function drifter:status/rules with storage drifter:tmp st
tellraw @s [{"text":"  ","color":"gray"},{"text":"[Edit settings]","color":"gold","clickEvent":{"action":"run_command","value":"/function drifter:settings"}},{"text":"  "},{"text":"[Teleport me]","color":"aqua","clickEvent":{"action":"run_command","value":"/function drifter:teleport"}}]
