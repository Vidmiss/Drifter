# Reasons (drifter.pending): 1 death, 2 first join, 3 admin, 4 chaos shuffle
scoreboard players add @s drifter.tries 1
function drifter:rtp/where
# drifter.v: 1 landed, 0 no safe spot found, 2 landed on something nasty (re-roll right away)
function drifter:rtp/try
execute if score @s drifter.v matches 2 run function drifter:rtp/try
execute if score @s drifter.v matches 2 run function drifter:rtp/try
execute if score @s drifter.v matches 1 run return run function drifter:rtp/landed
execute if score @s drifter.v matches 2 run effect give @s minecraft:resistance 2 4 true
execute if score @s drifter.tries matches 6.. run return run function drifter:rtp/give_up
title @s actionbar {"text":"Looking for solid ground...","color":"gray"}
