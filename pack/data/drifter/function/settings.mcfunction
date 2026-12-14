# No dialogs before 1.21.6: the settings screen is a clickable chat menu
execute unless entity @s[type=minecraft:player] run return fail
function drifter:menu
