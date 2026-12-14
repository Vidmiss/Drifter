# Writes score #n drifter.v into storage drifter:tmp out with dots between thousands: 1.234.567, -5.000, 42
data modify storage drifter:tmp f.s set value ""
execute if score #n drifter.v matches ..-1 run data modify storage drifter:tmp f.s set value "-"
execute if score #n drifter.v matches ..-1 run scoreboard players operation #n drifter.v *= #-1 drifter.v
scoreboard players operation #fm drifter.v = #n drifter.v
scoreboard players operation #fm drifter.v /= #1000000 drifter.v
scoreboard players operation #fk drifter.v = #n drifter.v
scoreboard players operation #fk drifter.v /= #1000 drifter.v
scoreboard players operation #fk drifter.v %= #1000 drifter.v
scoreboard players operation #fu drifter.v = #n drifter.v
scoreboard players operation #fu drifter.v %= #1000 drifter.v
execute store result storage drifter:tmp f.m int 1 run scoreboard players get #fm drifter.v
execute store result storage drifter:tmp f.k int 1 run scoreboard players get #fk drifter.v
execute store result storage drifter:tmp f.u int 1 run scoreboard players get #fu drifter.v
# Leading zeros inside a group: 1.005.020
data modify storage drifter:tmp f.kp set value ""
execute if score #fk drifter.v matches 10..99 run data modify storage drifter:tmp f.kp set value "0"
execute if score #fk drifter.v matches 0..9 run data modify storage drifter:tmp f.kp set value "00"
data modify storage drifter:tmp f.up set value ""
execute if score #fu drifter.v matches 10..99 run data modify storage drifter:tmp f.up set value "0"
execute if score #fu drifter.v matches 0..9 run data modify storage drifter:tmp f.up set value "00"
execute if score #fm drifter.v matches 1.. run return run function drifter:util/fmt_m with storage drifter:tmp f
execute if score #fk drifter.v matches 1.. run return run function drifter:util/fmt_k with storage drifter:tmp f
function drifter:util/fmt_u with storage drifter:tmp f
